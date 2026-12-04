import { useState } from "react";
import { llmSendQuestionStream } from "./api/ask/original";
import './App.css'

export interface LLMResponse {
  answer: string
}

type RequestState =
  | { status: "loading" }
  | { status: "success" }
  | { status: "error", msg: string }
  | { status: "idle" }


export type RequestStateStream =
  | { status: "receiving" }
  | { status: "success" }
  | { status: "error", msg: string }
  | { status: "idle" }

type ConversationType =
  | { role: "user", msg: string }
  | { role: "llm", msg: string }

function App() {



  const [requestState, setRequestState] = useState<RequestState>({ status: "idle" })
  const [text, setText] = useState("");
  const [conversation, setConversation] = useState<ConversationType[]>([]);
  const [currMessage, setCurrMessage] = useState("");
  const [streamState, setstreamState] = useState<RequestStateStream>({ status: "idle" })


  function onChangeHandler(event: React.ChangeEvent<HTMLInputElement, HTMLInputElement>) {
    setText(event.target.value);
  }

  async function onSubmitHandler(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    setRequestState({ status: "loading" })

    const question = text.trim()
    if (!question) return

    setConversation((prev) => [...prev, { role: "user", msg: question }])
    setText("")

    try {
      const response = await llmSendQuestionStream(question, setCurrMessage, setstreamState); // llmSendQuestionStream sets the current message as it receives it and sets the state for it the streamRequest
      setConversation((prev) => [...prev, { role: "llm", msg: response }]) // once the message is received in full -> append it to the conversation
      setRequestState({ status: "success" })
    } catch (err) {
      if (err instanceof Error) {
        setRequestState({ status: "error", msg: "An error has occurred when trying to respond" })
      }
    } finally {
      setCurrMessage("") //reset current Message to not keep appending
    }
  }
  return (
    <div className="chat">
      {conversation.map((message) => <p key={Math.random()} className={message.role}>{message.msg}</p>)}
      {streamState.status === "receiving" && <p className="llm">{currMessage}</p>}{/*keep rendering the current message as it comes in*/}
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
