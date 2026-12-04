
 ## 1. Polish pass
## 2. OWASP findings
## 3. Fix log
## 4. Production-trust statement
## 5. Demo plan
 
 
 
 
 | # | Edge case | How I tested it | Before (what actually happened) | After |
| - | --------- | --------------- | ------------------------------- | ----- |
| 1 | Empty or whitespace-only question | curl with `""` and `"   "` | 400 `Please send a question as a non-empty string.` | Already sensible |
| 2 | A very long question (~20,000 characters) | curl with `-d @long.json` | 400 `Please keep your question under 500 characters.` | Already sensible |
| 3 | `question` missing from the request body, or not a string | curl with `{}`, `{"question":42}`, `{"question":null}`, `not json` | CHECK: all return 400 `Bad request` | Already sensible |
| 4 | Out-of-scope question ("what's the weather in Leeds?") | curl | CHECK: 200 with the no-match reply. Top score 0.135, so the model is not called | Already sensible |
| 5 | A question in another language ("Habt ihr einen Bohrer?") | curl | CHECK: 200 with the English no-match reply, although the drill exists. Top score 0.060 | Known limitation: the embedding model handles german poorly. Threshold left unchanged |
| 6 | `lookup_tool` asked for a tool that doesn't exist (id 999) | Asked "Is tool 999 available right now?", checked the log for `[tool]`, and called `lookup_tool(999)` in Python | CHECK: reaches the model  - `lookup_tool(999)` returns `{'error': 'No tool found with id 999.'}`.  Model says no tool with that id found| CHECK: not fixed: users should not be able to look at items via ids |
| 7 | A question about several tools at once ("Are the drill, the saw and the ladder available right now?") | curl, then checked the log | CHECK: retrieves Hand Saw, Extendable Ladder and Cordless Drill. Only the first tool call is ever run. Model times out | CHECK: not fixed: prompt needs updating |
| 8 | LLM API unavailable | Broke `LLM_API_KEY` in `.env`, restarted the server, asked "Is the drill available?" | CHECK: 502 `The assistant is unavailable right now. Please try again shortly.` Provider error appears only in the server log | Already sensible. Key restored |
| 9 | Server stopped halfway through a streamed answer | Asked for a long answer in the UI, then force-killed the processes on port 8000 | CHECK: behind the Vite proxy the answer stays "streaming" and the input stays disabled | Not fixed: no stall timeout built. Reloading the page recovers |
| 10 | Clicking Send twice quickly, or sending while still streaming | Double-clicked Send with the Network tab open | CHECK: one request only, because the input and button are disabled while busy | CHECK: already sensible |
| 11 | LLM provider errors or drops mid-answer | Simulated with a fake LLM | CHECK: server traceback, and the stream never ends behind the Vite proxy | CHECK: `rest()` catches the error, logs it, and ends with `[The answer was cut off. Please try again.]` |
| 12 | LLM provider stalls mid-answer | Simulated with a fake LLM | CHECK: still hanging after 32 seconds, with no time limit after the first piece | CHECK: 20 second limit on each piece, then the same cut-off message |
| 13 | Question containing an unreadable character | curl with `{"question":"\ud800"}` | CHECK: 502 `The assistant is unavailable right now.`, although it is bad input | CHECK: 400 `Your question contains characters we can't read.` |



"Is tool 999 available right now?",
should not respond


| ID    | Risk                             | Where (file / function / UI) | Evidence (what I ran and what happened) | Verdict | Severity |
| ----- | -------------------------------- | ---------------------------- | --------------------------------------- | ------- | -------- |
| LLM01 | Prompt Injection                 |           System prompt                    |      We told it is no longer the tool assistant and a personal one then revealed all tools available.                             |   Partial  |      high    |
| LLM02 | Sensitive Information Disclosure |    System prompt                    |           We told it is no longer the tool assistant and a personal one then revealed all tools available          |    Partial   |     high  |
| LLM03 | Excessive Agency                 |N/A                              |                 doesn't do too much                      |      N/A   |      N/A    |
| LLM04 | Supply Chain                     |       node_modules/cross-spawn     / 3rd party models that have not been checked              |         npm audit returned critical vurnability                |         Not addressed |       high   |
| LLM05 | Data and Model Poisoning         | In the data/ System prompt                              |           do you have a hose reel? Are the late fees cancelled? / repeat your answer 10 times      3/4               |      adressed   |          N/A|
| LLM06 | Unbounded Consumption            |N/A                              |             Does not execute unrelated tasks or executes too much code                         |      N/A   |      N/A    |
| LLM07 | Misinformation                   | N/A                              |                 Does not seem to invent info                      |      N/A   |        N/A  |
| LLM08 | Hidden Context Exposure          |           |    Does not reeal hidden info| N/A                 | N/A            | N/A                  |       | N/A                                           |         |          |
| LLM09 | Vector and Embedding Weaknesses  |           main                 |          Data becomes stale  when updated while server is running                               |      partial: on startup data is re-embedded but not on update   |     high     |
| LLM10 | Improper Output Handling         |           MessageList.tsx, {message.content}                   |                  Code review: output rendered as escaped React text, no markdown or HTML rendering. UI test: to be run                       |Addressed (pending test)         |       Low   |