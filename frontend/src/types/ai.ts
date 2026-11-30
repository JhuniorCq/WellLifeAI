export interface ChatRequest {
  message: string;
  thread_id?: string;
}

export interface WellnessProposal {
  title: string;
  description: string;
  category: string;
  frequency: string;
  justification: string;
}

export interface ChatResponse {
  thread_id: string;
  response: string;
  status: "completed" | "pending_approval";
  pending_approval: WellnessProposal | null;
}

export interface ApprovalRequest {
  thread_id: string;
  decision: "approved" | "rejected";
}
