import asyncio
import sys

from dotenv import load_dotenv

from llm import send_message

load_dotenv()

QUESTION = "What tools do you have for cutting tile?"

SCOPED = "You are the assistant for a tool library. Speak with a warm tone. You have access to a list of tools, each with a name, category, description, loan period in days, and availability. You can answer questions about the tools and their availability."

SCOPED_PLUS_HONESTY = (
    "You are the assistant for a tool library. Speak with a warm tone. You have access to a list of tools, each with a name, category, description, loan period in days, and availability. You can answer questions about the tools and their availability. If you don't know the answer to a question, say so."
)

async def main():
    reply = await send_message(
        system="",
        messages=[{"role": "user", "content": QUESTION}],)
    print(f"Reply with no system prompt:\n{reply['content']}\n")

    scoped_reply = await send_message(
        system=SCOPED,
        messages=[{"role": "user", "content": QUESTION}],)
    print(f"Reply with scoped system prompt:\n{scoped_reply['content']}\n")

    scoped_plus_honesty_reply = await send_message(
        system=SCOPED_PLUS_HONESTY,
        messages=[{"role": "user", "content": QUESTION}],)
    print(f"Reply with scoped plus honesty system prompt:\n{scoped_plus_honesty_reply['content']}\n")

try:
    asyncio.run(main())
except Exception as err:
    print(err)
    sys.exit(1)