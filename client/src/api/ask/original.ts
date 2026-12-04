import React, { Dispatch, SetStateAction } from 'react';
import { LLMResponse, RequestStateStream } from '../../App-original';
import { apiPost, apiPostStream } from '../client'


export function llmSendQuestion(question: string, signal?: AbortSignal): Promise<LLMResponse> {
    return apiPost('/api/ask', { question: question }, signal);
}


export async function llmSendQuestionStream(question: string, stateMessage: Dispatch<SetStateAction<string>>, stateRequest: Dispatch<SetStateAction<RequestStateStream>>, signal?: AbortSignal) { //function takes the two setFunctions
    try {
        const response = await apiPostStream("/api/ask", { question }, signal);

        if (!response.body) throw new Error("The response has no body to read.");
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let received = "";

        while (true) {
            stateRequest({ status: "receiving" })
            const { done, value } = await reader.read();
            if (done) break;
            const text = decoder.decode(value, { stream: true });
            stateMessage((prev) => prev + decoder.decode(value, { stream: true })); // setting the state aka currMessage
            received += text;
        }
        console.log("Stream closed. Full text:", received)
        stateRequest({ status: "success" }) // stream closed - text received in full, report it as such to the state request
        return received;
    } catch (err) {
        console.error("apiPost failed", err)
        stateRequest({ status: "error", msg: "error with the stream" })
        throw err
    }
}