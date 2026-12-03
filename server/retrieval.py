import math
from llm import embed
from data.tools import tools

def dot_product(vector_1, vector_2):
    number_1 = vector_1[0] * vector_2[0]
    number_2 = vector_1[1] * vector_2[1]
    return number_1 + number_2

def magnitude(vector):
    return math.sqrt(dot_product(vector, vector))

def cosine_similarity(vector_1, vector_2):

    return dot_product(vector_1, vector_2) / (magnitude(vector_1) * magnitude(vector_2))


def tool_to_text(tool):
    return f"{tool["name"]} + {tool["category"]} + {tool["description"]}"

# question = embed("something to dig up my vegetable patch")
# name_only = embed("Rototiller")
# full_text = embed(tool_to_text( {"id": 15, "name": "Rototiller", "category": "garden", "description": "Petrol rototiller for breaking up soil before planting. Requires some experience to operate safely.", "loan_period_days": 3, "available": False}))

# score_name = cosine_similarity(question, name_only)
# score_full = cosine_similarity(question, full_text)
# print(score_name, score_full)
store = []


def build_store(): 
    store.clear()
    for tool in tools:
        text = tool_to_text(tool)
        vector = embed(text)
        store.append({"tool": tool, "text": text, "vector": vector})

import math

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
# the store. Day 4 gives the model a live lookup for those instead.
def tool_to_context(tool):
    return f"- {tool_to_text(tool)}"


# ---- Store, built once at startup (Task 2) ----

# A module-level list. build_store() changes it in place (clear, append) and
# never assigns a new list to the name, so every module that did
# `from retrieval import store` keeps seeing the same, up-to-date list.
store = []


def build_store():
    store.clear()  # so calling it a second time rebuilds instead of duplicating
    for tool in tools:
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
