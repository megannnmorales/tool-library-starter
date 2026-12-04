import { useState } from "react";
import { streamAnswer } from "../api/ask/ask";
import type { AssistantMessage, ChatMessage } from "../types";

type AssistantFields = Partial<Omit<AssistantMessage, "role">>;

export const useChat = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const last = messages.at(-1);
  const busy = last?.role === "assistant" && (last.status === "waiting" || last.status === "streaming");

  // Update the newest message with the updater form of setMessages, so we
  // always change the latest state, not a stale copy from an earlier render.
  const updateLastMessage = (fields: AssistantFields) => {
    setMessages((prev) => {
      const newest = prev.at(-1);
      if (newest?.role !== "assistant") return prev;
      return [...prev.slice(0, -1), { ...newest, ...fields }];
    });
  };

  const ask = async (question: string) => {
    setMessages((prev) => [
      ...prev,
      { role: "user", content: question },
      { role: "assistant", content: "", status: "waiting", error: null },
    ]);

    try {
      await streamAnswer(question, (text) => updateLastMessage({ content: text, status: "streaming" }));
      updateLastMessage({ status: "done" });
    } catch (err: unknown) {
      updateLastMessage({ status: "error", error: err instanceof Error ? err.message : String(err) });
    }
  };

  return { messages, busy, ask };
};
