import asyncio

from pydantic import ValidationError

LLM_TIMEOUT_SECONDS = 20


class MalformedReplyError(Exception):
    """The model answered, but not with anything we can use."""


# Pydantic's own error text runs over several lines. For a log line, take
# just the first problem: which field, and what was wrong with it.
def describe_problem(err):
    if isinstance(err, ValidationError):
        problem = err.errors()[0]
        field = ".".join(str(part) for part in problem["loc"])
        return f"{field}: {problem['msg']}" if field else problem["msg"]
    return str(err)


# llm.py has no timeout of its own, so stop waiting after `seconds`.
# asyncio.wait_for cancels the call when time runs out, so it doesn't carry
# on in the background.
async def with_timeout(awaitable, seconds=LLM_TIMEOUT_SECONDS):
    try:
        return await asyncio.wait_for(awaitable, timeout=seconds)
    except asyncio.TimeoutError:
        # Raise the built-in TimeoutError, with a message for the log.
        raise TimeoutError(f"LLM call timed out after {seconds}s") from None


# Turn any failure from an LLM call into a status code and a user-safe message.
# The raw error text is logged by the caller, never sent to the browser.
def to_http_error(err):
    if isinstance(err, TimeoutError):
        return 504, "The assistant took too long to answer. Please try again."
    if str(err).startswith("LLM API error 429"):
        return 503, "The assistant is busy right now. Please wait a moment and try again."
    if isinstance(err, MalformedReplyError):
        return 502, "The assistant gave a reply we couldn't use. Please try again."
    return 502, "The assistant is unavailable right now. Please try again shortly."
