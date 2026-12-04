import type { AssistantMessage, ChatMessage } from "../types";

interface MessageListProps {
  messages: ChatMessage[];
}

function MessageList({ messages }: MessageListProps) {
  return (
    <ul className="message-list" aria-live="polite">
      {messages.map((message, index) => (
        <li key={index} className={message.role}>
          <strong>{message.role === "user" ? "You" : "Assistant"}:</strong> {message.content}
          {message.role === "assistant" && <AssistantState message={message} />}
        </li>
      ))}
    </ul>
  );
}

// What the user sees for each state of an assistant message.
function AssistantState({ message }: { message: AssistantMessage }) {
  return (
    <>
      {message.status === "waiting" && <em>Thinking…</em>}
      {message.status === "streaming" && <span aria-hidden="true"> ▍</span>}
      {message.status === "error" && <small role="alert"> [no answer - {message.error}]</small>}
    </>
  );
}

export default MessageList;
