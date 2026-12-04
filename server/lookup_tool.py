# server/lookup_tool.py
# The ONE internal function the model is allowed to ask for today.
# Read-only, and it returns only the fields the model needs: no member
# names or emails ever leave this function.
from data.loans import loans
from data.tools import tools


# The arguments come from the model, so never trust them. Some models send
# the id as a string ("3"), so accept a whole number in either form. Anything
# else (3.7, True, "three", None) is passed on unchanged, and lookup_tool
# rejects it. (Python's int() would quietly turn 3.7 into 3, so it isn't used.)
def to_tool_id(raw):
    if isinstance(raw, str) and raw.strip().isdecimal():
        return int(raw)
    return raw


def lookup_tool(id):
    # bool is a kind of int in Python (True == 1), so rule it out by name.
    if not isinstance(id, int) or isinstance(id, bool):
        return {"error": "id must be a whole number."}

    tool = next((t for t in tools if t["id"] == id), None)
    if tool is None:
        return {"error": f"No tool found with id {id}."}

    open_loan = next((loan for loan in loans if loan["tool_id"] == id and loan["returned_date"] is None), None)
    return {
        "id": tool["id"],
        "name": tool["name"],
        "available": tool["available"],
        "loan_period_days": tool["loan_period_days"],
        "due_back": open_loan["due_date"] if open_loan else None,
    }


# The description the model sees. It never sees the code above - only this.
LOOKUP_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "lookup_tool",
        "description": "Look up one tool in the Neighbourhood Tool Library by its id and get its live status: whether it is available right now, its loan period in days, and the date it is due back if it is currently on loan.",
        "parameters": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "description": "The tool's id number, e.g. 3"},
            },
            "required": ["id"],
        },
    },
}
