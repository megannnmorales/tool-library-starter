import sys

from llm import embed
from retrieval import build_store, cosine_similarity
from retrieval import store


def retrieve(question, k=3):
    question_vector = embed(question)

    scored_entries = []
    for entry in store:
        similarity_score = cosine_similarity(question_vector, entry["vector"])
        scored_entries.append({**entry, "score": similarity_score})

    scored_entries.sort(key=lambda scored_entry: scored_entry["score"], reverse=True)
    return scored_entries[:k]


if __name__ == "__main__":
    build_store()

    for question in sys.argv[1:]:
        print(f"\n{question}")
        top_matches = retrieve(question)
        for match in top_matches:
            print(f"  {match['score']:.3f}  {match['tool']['name']}")
