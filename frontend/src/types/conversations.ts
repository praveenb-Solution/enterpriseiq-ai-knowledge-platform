export type Feedback = "good" | "bad" | null;

export type Source = {
  number: number;
  document_id: string;
  filename: string;
  page_number: number | null;
  content: string;
};

export type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
  answered: boolean | null;
  seconds: number | null;
  feedback: Feedback;
  sources: Source[];
};

export type ConversationSummary = { id: string; title: string; created_at: string };
export type Conversation = ConversationSummary & { messages: Message[] };
