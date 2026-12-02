import math
from llm import embed
from data.tools import tools

def dot_product(vector_1, vector_2):
    total = 0
    for index in range(len(vector_1)):
        total = total + vector_1[index] * vector_2[index]
    return total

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

        