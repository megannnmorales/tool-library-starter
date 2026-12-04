import ChatForm from "./components/ChatForm";
import MessageList from "./components/MessageList";
import { useChat } from "./hooks/useChat";

function App() {
  const { messages, busy, ask } = useChat();

  return (
    <div className="page">
      <h1>Neighbourhood Tool Library</h1>
      <MessageList messages={messages} />
      <ChatForm busy={busy} onAsk={(question) => void ask(question)} />
    </div>
  );
}

export default App;
