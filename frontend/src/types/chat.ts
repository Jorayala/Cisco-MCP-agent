export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  tools_used?: string[];
}

export interface ChatState {
  messages: Message[];
  loading: boolean;
  threadId: string;
}

