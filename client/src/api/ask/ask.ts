import type { AskRequest } from "../../types";
import { toApiError } from "../client";

// POST /api/ask and read the answer as it arrives. Calls onText with
// everything received so far, and resolves with the whole text once the
// stream closes. Rejects with an ApiError if the server says no before
// streaming starts.
export const streamAnswer = async (
  question: string,
  onText: (received: string) => void,
): Promise<string> => {
  const response = await fetch("/api/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question } satisfies AskRequest),
  });

  if (!response.ok) throw await toApiError(response); // errors before streaming are still JSON
  if (!response.body) throw new Error("The response had no body to read.");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let received = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const text = decoder.decode(value, { stream: true });
    if (!text) continue; // half a character: wait for the rest
    received += text;
    onText(received);
  }

  return received;
};
