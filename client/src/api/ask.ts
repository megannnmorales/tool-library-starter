import { LLMResponse } from '../App';
import {apiPost} from './client'


export function llmSendQuestion(question: string, signal?: AbortSignal): Promise<LLMResponse>{
return apiPost('/api/ask',{question: question}, signal);
}