export interface StepEvent {
  type: "intent" | "plan" | "sql_execution" | "vector_search" | "synthesis" | "evaluation";
  title: string;
  thought: string;
  result?: Record<string, unknown>;
  tool_call?: Record<string, unknown>;
}

export interface DoneEvent {
  groundedness_score: number;
  is_grounded: boolean;
  route: string;
  conversation_id: string;
}

export interface ConversationSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface MessageRecord {
  id: number;
  conversation_id: string;
  role: "user" | "assistant";
  query?: string;
  answer?: string;
  route?: string;
  steps?: StepEvent[];
  groundedness_score?: number;
  is_grounded?: boolean;
  created_at: string;
}

export interface ConversationDetail {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages: MessageRecord[];
}
