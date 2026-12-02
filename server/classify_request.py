from llm import send_message

from llm_errors import MalformedReplyError

from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError

import json


# The allowed values. strict=True means nothing gets converted on the way
# in: a value must already be exactly one of these strings.
class Classification(BaseModel):
    model_config = ConfigDict(strict=True)

    category: Literal["borrow_request", "return_notice", "damage_report", "membership_question", "other"]
    urgency: Literal["low", "medium", "high"]
    next_action: Literal["approve_loan", "schedule_pickup", "escalate_to_staff", "send_info_packet", "no_action_needed"]


# Your SCHEMA_PROMPT, a parse_and_check(text) helper that parses and checks
# a reply, and classify_request(message) go here.

SCHEMA_PROMPT = """You are the assistant for a tool library. You should classify and order the incoming messages by only these three categories: category, urgency, and next action. 
Reply with a JSON object with three keys: category, urgency, and next_action. No markdown code fences. No explanation befre or after the JSON. 
Use exactly this shape: 
{"category":  "borrow_request" | "return_notice" | "damage_report" | "membership_question" | "other", "urgency": "low" | "medium" | "high", "next_action": "approve_loan" | "schedule_pickup" | "escalate_to_staff" | "send_info_packet" | "no_action_needed"}."""

SETTINGS = {"temperature": 0, "top_p": 0.1}


def parse_and_check(text: str) -> Classification:
    """Parse the text as JSON and check it against the Classification model."""
    return Classification.model_validate_json(text)


async def classify_request(message: str):
    history = [{"role": "user", "content": message}]
    attempt_one = await send_message(system=SCHEMA_PROMPT, messages= history, **SETTINGS)

    try: 
        return parse_and_check(attempt_one).model_dump()
    except (json.JSONDecodeError, ValidationError) as err:
        print(f" bad reply ({err}), retrying once")
        error = err

    history.append({"role": "assistant", "content": attempt_one})
    history.append({"role": "user", "content": f"That reply was invalid ({error}). Reply again with ONLY the JSON object."})
    
    attempt_two = await send_message(system=SCHEMA_PROMPT, messages=history,
        **SETTINGS,
    )
    try:
        return parse_and_check(attempt_two["content"]).model_dump()
    except (json.JSONDecodeError, ValidationError) as err:
        raise MalformedReplyError(f"second reply also invalid: {err}") from err
  