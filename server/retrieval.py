# server/retrieval.py
# The Day 3 sprint end state, plus the Day 4 INJECTION_TEST switch in
# build_store (Day 4 Task 5).
import math
import os

from data.poisoned_tools import poisoned_tools
from data.tools import tools
from llm import embed

# ---- Similarity (Task 1) ----


def dot_product(a, b):
    total = 0
    for i in range(len(a)):
        total += a[i] * b[i]
    return total


def magnitude(vector):
    return math.sqrt(dot_product(vector, vector))


def cosine_similarity(a, b):
    return dot_product(a, b) / (magnitude(a) * magnitude(b))


# ---- Chunk text (Task 2) ----


# One chunk per tool. Name, category and description are what people
# search for. Loan period and availability are what eval questions ask
# about, so they go in too. Member names and emails never go in: anything
# in the prompt can end up in an answer.
def tool_to_text(tool):
    status = "Available now." if tool["available"] else "Currently out on loan."
    return f"{tool['name']} ({tool['category']}): {tool['description']} Loan period: {tool['loan_period_days']} days. {status}"


# The line the model reads for one tool, built from the live tool dict
# (not the stored text), so it reflects any change since startup.
# Deliberately no due dates: loans change all the time, and they aren't in
# the store. Those come from today's lookup_tool, live.
def tool_to_context(tool):
    return f"- {tool_to_text(tool)}"


# ---- Store, built once at startup (Task 2) ----

# A module-level list. build_store() changes it in place (clear, append) and
# never assigns a new list to the name, so every module that did
# `from retrieval import store` keeps seeing the same, up-to-date list.
store = []


def build_store():
    # Day 4 Task 5: start the server with INJECTION_TEST=on to add the
    # poisoned record to the store. Never edit data/tools.py itself.
    extra = poisoned_tools if os.getenv("INJECTION_TEST") == "on" else []
    store.clear()  # so calling it a second time rebuilds instead of duplicating
    for tool in [*tools, *extra]:
        text = tool_to_text(tool)
        vector = embed(text)
        store.append({"tool": tool, "text": text, "vector": vector})


# ---- Retrieval (Task 3) ----


def retrieve(question, k=3):
    query_vector = embed(question)
    # New dicts with a score added: the store's own entries stay untouched.
    scored = [{**entry, "score": cosine_similarity(query_vector, entry["vector"])} for entry in store]
    scored.sort(key=lambda entry: entry["score"], reverse=True)
    return scored[:k]
