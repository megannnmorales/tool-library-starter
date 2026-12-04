 # | Edge case                                                       | How I tested it          | Before (what actually happened) | After |
| - | --------------------------------------------------------------- | ------------------------ | ------------------------------- | ----- |
| 1 | Empty or whitespace-only question                               |                          |                                 |       |
| 2 | A very long question (paste ~20,000 characters)                 |                          |                                 |       |
| 3 | `question` missing from the request body, or not a string       | curl / Thunder Client    |                                 |       |
| 4 | Out-of-scope question ("what's the weather in Leeds?")          |                          |                                 |       |
| 5 | A question in another language ("¿Está disponible el taladro?") |                          |                                 |       |
| 6 | `lookup_tool` asked for a tool that doesn't exist (id 999): check the log for a call; if the model never makes one, call `lookup_tool(999)` directly in Python |                          |                                 |       |
| 7 | A question about several tools at once ("Are the drill, the saw and the ladder available right now?") |                          |                                 |       |
| 8 | LLM API unavailable (temporarily break `LLM_API_KEY` in `.env`)  |                          |                                 |       |
| 9 | Server stopped halfway through a streamed answer                  |                          |                                 |       |
|10 | Clicking Send twice quickly, or sending while still streaming    |                          |                                 |       |