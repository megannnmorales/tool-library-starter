import { useState } from "react";
import { llmSendQuestion } from "./api/ask";
import './App.css'

export interface LLMResponse {
  answer: string
}

type RequestState =
  | { status: "loading" }
  | { status: "success", response: LLMResponse }
  | { status: "error", msg: string }
  | {status: "idle"}

type ConversationType =
  | { role: "user", msg: string }
  | { role: "llm", msg: string }

function App() {



  const [requestState, setRequestState] = useState<RequestState>({ status: "idle" })
  const [text, setText] = useState("");
  const [conversation, setConversation] = useState<ConversationType[]>([]);

  function onChangeHandler(event: React.ChangeEvent<HTMLInputElement, HTMLInputElement>) {
    setText(event.target.value);
  }

  async function onSubmitHandler(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    setRequestState({status: "loading"})

    const question = text.trim()
    if (!question) return

    setConversation((prev) => [...prev, { role: "user", msg: question }])
    setText("")

    try {
      const response = await llmSendQuestion(question)
      setConversation((prev) => [...prev, { role: "llm", msg: response.answer }])
      setRequestState({ status: "success", response: response })
    } catch (err){
      if(err instanceof Error){
      setRequestState({ status: "error", msg: "An error has occurred when trying to respond" })
      }
    }
  }


  return (
    <div className="chat">
      {conversation.map((message) => <p key={Math.random()} className={message.role}>{message.msg}</p>)}
      {requestState.status === "loading" ? <p>Thinking...</p> : ""}
      {requestState.status === "error" ? <p>{requestState.msg}</p> : ""}
      <form onSubmit={(event) => onSubmitHandler(event)}>
        <input type="text" value={text} onChange={(event) => onChangeHandler(event)}></input>
        <button>Send</button>
      </form>
    </div>
  );
}

export default App;
