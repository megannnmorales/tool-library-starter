import { useState, type FormEvent } from "react";

interface ChatFormProps {
  busy: boolean;
  onAsk: (question: string) => void;
}

function ChatForm({ busy, onAsk }: ChatFormProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const question = input.trim();
    if (!question || busy) return; // no empty questions, no double submits

    setInput("");
    onAsk(question);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        value={input}
        onChange={(event) => setInput(event.target.value)}
        placeholder="Ask about the Tool Library…"
        disabled={busy}
      />
      <button type="submit" disabled={busy || !input.trim()}>
        Send
      </button>
    </form>
  );
}

export default ChatForm;
