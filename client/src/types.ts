// Shapes of the API's request and response bodies. Field names match the
// server exactly (snake_case), because these are the JSON keys it sends.

export interface Tool {
  id: number;
  name: string;
  category: string;
  description: string;
  loan_period_days: number;
  available: boolean;
}

export interface Member {
  id: number;
  name: string;
  email: string;
  joined_date: string;
}

export interface Loan {
  id: number;
  tool_id: number;
  member_id: number;
  borrowed_date: string;
  due_date: string;
  returned_date: string | null;
}

export interface ToolsResponse {
  tools: Tool[];
}

export interface ToolResponse {
  tool: Tool;
}

export interface MembersResponse {
  members: Member[];
}

export interface LoansResponse {
  loans: Loan[];
}

// Every error response from the server has this shape.
export interface ApiErrorBody {
  detail: string;
}

// POST /api/ask request body. Since Task 2 the answer comes back as a
// plain-text stream, not JSON, so there is no response type for it.
export interface AskRequest {
  question: string;
}

// Where an assistant message is up to:
// "waiting"   - request sent, nothing back yet
// "streaming" - text is arriving
// "done"      - the stream closed normally
// "error"     - the server said no before any text
export type AssistantStatus = "waiting" | "streaming" | "done" | "error";

export interface UserMessage {
  role: "user";
  content: string;
}

export interface AssistantMessage {
  role: "assistant";
  content: string;
  status: AssistantStatus;
  error: string | null;
}

export type ChatMessage = UserMessage | AssistantMessage;
