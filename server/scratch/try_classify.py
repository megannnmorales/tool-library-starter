import asyncio

from dotenv import load_dotenv

from classify_request import classify_request

load_dotenv()

requests = [
    "Do I need to renew my membership before I can borrow anything else?"]


async def main():
    for request in requests:
        try:
            print(await classify_request(request), "<-", request)
        except Exception as err:
            print(f"FAILED ({type(err).__name__}): {err} <- {request}")


asyncio.run(main())

    # "The pressure washer I borrowed is leaking petrol and smells like it might be a fire hazard. What should I do?",
    # "I'll be returning the circular saw tomorrow morning when the library opens.",
    # "Are you open on bank holidays?",
    # "I noticed the tile saw blade is cracked. I don't think I caused it, but wanted to flag it before returning.",
    # "Can I reserve the rototiller for next month? No rush, just planning ahead.",
    # "How much does an annual membership cost, and is there a discount for students?",
    # "I need a ladder urgently. A tree branch fell on my roof and I need to inspect the damage today.",