export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  tools_used?: string[];
  // HITL fields
  hitl_pending?: boolean;
  approval_id?: string;
  approval_tool?: string;
  approval_args?: string;       // JSON string
  hitl_resolved?: 'approved' | 'rejected';
}

export interface ChatState {
  messages: Message[];
  loading: boolean;
  threadId: string;
}







