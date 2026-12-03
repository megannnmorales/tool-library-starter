import time
from contextlib import asynccontextmanager
from datetime import date

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from data.loans import loans
from data.members import members
from data.tools import tools
from llm import stream_message
from llm_errors import MalformedReplyError, to_http_error, with_timeout
from retrieval import build_store, retrieve, store, tool_to_context
from fastapi.responses import StreamingResponse
import asyncio
import os

STREAM_ERROR = "\n[[stream-error]]"
BREAK_STREAM_AFTER = int(os.getenv("BREAK_STREAM_AFTER") or 0)

load_dotenv()


# Runs once when the server starts, before it accepts any requests: embed
# every tool now, not on every question. If build_store() raises, the
# server doesn't start ("Application startup failed"), rather than running
# with an empty store.
@asynccontextmanager
async def lifespan(app):
    started = time.perf_counter()
    build_store()
    print(f"Embedded {len(store)} tools in {round((time.perf_counter() - started) * 1000)}ms")
    yield


app = FastAPI(lifespan=lifespan)

#I was getting error responses... idk if this is needed or a misconfiguration on my part
#so i needed to add this...
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Tool(BaseModel):
    id: int
    name: str
    category: str
    description: str
    loan_period_days: int
    available: bool


class ToolsResponse(BaseModel):
    tools: list[Tool]


class ToolResponse(BaseModel):
    tool: Tool


class Member(BaseModel):
    id: int
    name: str
    email: str
    joined_date: str


class MembersResponse(BaseModel):
    members: list[Member]


class MemberResponse(BaseModel):
    member: Member


class Loan(BaseModel):
    id: int
    tool_id: int
    member_id: int
    borrowed_date: str
    due_date: str
    returned_date: str | None


class LoansResponse(BaseModel):
    loans: list[Loan]


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str


# FastAPI responds 422 to an invalid request (e.g. a non-integer id) by
# default; this API uses 400 Bad Request instead.
@app.exception_handler(RequestValidationError)
def handle_validation_error(request, exc):
    return JSONResponse(status_code=400, content={"detail": "Bad request"})


@app.get("/api/tools")
def get_tools() -> ToolsResponse:
    return {"tools": tools}


@app.get("/api/tools/{id}")
def get_tool_by_id(id: int) -> ToolResponse:
    tool = next((t for t in tools if t["id"] == id), None)
    if tool is None:
        raise HTTPException(status_code=404, detail="Tool not found")
    return {"tool": tool}


@app.get("/api/members")
def get_members() -> MembersResponse:
    return {"members": members}


@app.get("/api/members/{id}")
def get_member_by_id(id: int) -> MemberResponse:
    member = next((m for m in members if m["id"] == id), None)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return {"member": member}


@app.get("/api/loans")
def get_loans() -> LoansResponse:
    return {"loans": loans}


@app.get("/api/loans/overdue")
def get_overdue_loans() -> LoansResponse:
    today = date.today().isoformat()
    overdue = [loan for loan in loans if loan["returned_date"] is None and loan["due_date"] < today]
    return {"loans": overdue}


MAX_QUESTION_LENGTH = 500

# Chosen from measured top scores on this data. Clearly out-of-scope
# questions scored 0.12-0.25; weak but genuine paraphrases scored 0.21-0.30.
# They overlap, so 0.25 is a trade-off: it turns away weather, prices and
# trivia, refuses a couple of vague in-scope questions ("gutters", "bike
# bolt"), and leaves near misses ("lawnmower", "chainsaw") to the system
# prompt's "only answer from these records".
RELEVANCE_THRESHOLD = 0.25

NO_MATCH_ANSWER = "I don't have information about that in the Tool Library's records. Try asking about a specific tool, or check with a volunteer."

# Day 2's role-scoping, kept. Day 2's "you cannot see the catalogue" line
# is gone: the model can now see the records it's given, and that line
# would make it refuse to use them.
SYSTEM_PROMPT = """You are the assistant for the Neighbourhood Tool Library, a community library where members borrow tools instead of buying them.
Help members with questions about borrowing, returning and looking after tools.
Answer using ONLY the tool records below. If the records don't contain the answer, say you don't have that information and suggest asking a volunteer. Never invent tools, loan periods, availability or dates.
Keep answers to two or three friendly sentences."""


# Unchanged from Day 2. Returns an error message for an unusable question,
# or None if it's fine. (A missing or non-string question never gets this
# far: AskRequest rejects it with the 400 "Bad request" above.)
def validate_question(question):
    if question.strip() == "":
        return "Please send a question as a non-empty string."
    if len(question) > MAX_QUESTION_LENGTH:
        return f"Please keep your question under {MAX_QUESTION_LENGTH} characters."
    return None


@app.post("/api/ask")
async def ask(body: AskRequest) -> AskResponse:
    problem = validate_question(body.question)
    if problem:
        raise HTTPException(status_code=400, detail=problem)
    question = body.question.strip()

    try:
        # retrieve() is an ordinary (sync) function: embedding one short
        # question takes a few milliseconds, which is fine at this scale.
        # It's inside the try, so an embedding error gets the same handling
        # as a model error.
        matches = retrieve(question, 3)
        print(f'[ask] "{question}" ->', " | ".join(f"{m['tool']['name']} {m['score']:.2f}" for m in matches))

        if matches[0]["score"] < RELEVANCE_THRESHOLD:
            return PlainTextResponse(NO_MATCH_ANSWER)

            # return {"answer": NO_MATCH_ANSWER}
        records = "\n".join(tool_to_context(m["tool"]) for m in matches)


        tokens = (
            stream_message(
                system=f"{SYSTEM_PROMPT}\n\nTool records:\n{records}",
                messages=[{"role": "user", "content": question}],
                # Answering from records is a consistency task: keep it low.
                temperature=0.2,
                top_p=0.9,
            )
        )
        try:
            first = await with_timeout(anext(tokens), 20)
        except StopAsyncIteration:
            raise MalformedReplyError("The model returned an empty reply")
        
        # if not tokens["content"] or not tokens["content"].strip():
        #     raise MalformedReplyError("The model returned an empty reply")

        # return {"answer": tokens["content"].strip()}
    
    except Exception as err:
        print("POST /api/ask failed:", type(err).__name__, err)
        status, message = to_http_error(err)
        raise HTTPException(status_code=status, detail=message)

    
    async def rest():
        try: 
            yield first
            # sent = 0
            async for token in tokens:
                # if BREAK_STREAM_AFTER and sent >= BREAK_STREAM_AFTER:
                #     raise RuntimeError("test: stream broken on purpose")
                yield token
                # sent += 1
        except asyncio.CancelledError:
            print("Client disconnected - stream stopping")
            raise
        except Exception as err:
            print("API failed partway:", type(err).__name__, err)
            yield STREAM_ERROR
        finally: 
            await tokens.aclose()
        
    return StreamingResponse(rest(), media_type="text/plain")
