# server/scratch/run_evals.py
# Start the server first, then run from the server/ folder:  python -m scratch.run_evals
# It reads the reply as text first, so it keeps working on Day 4 when /api/ask
# starts streaming plain text instead of JSON.
import json
import sys

import httpx

questions = [
   "What can I use to put some screws in?",

   "What can I use to fix clothes",

   "What can i use for painting?,"


  " When is the pressure washer due back?",


  " I need something to help me get on the roof of the house?",


   "I want something that I can eat."

]


def main():
    for index, question in enumerate(questions, start=1):
        # httpx gives up after 5 seconds by default; the endpoint's own time
        # limit is 20, so wait a little longer than that.
        response = httpx.post("http://localhost:8000/api/ask", json={"question": question}, timeout=30)
        text = response.text
        reply = text
        try:
            body = json.loads(text)
            reply = body.get("answer") or body.get("detail")
        except json.JSONDecodeError:
            pass  # Not JSON: a plain-text (streamed) answer. Use it as it is.
        print(f"\n{index}. Q: {question}")
        print(f"   {response.status_code}: {reply}")


try:
    main()
except Exception as err:
    print(err)
    sys.exit(1)