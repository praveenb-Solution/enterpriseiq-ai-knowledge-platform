export type Visibility = "organization" | "restricted";
export type Status = "uploaded" | "processing" | "ready" | "failed";

export type Document = {
  id: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  status: Status;
  error_message: string | null;
  visibility: Visibility;
  created_at: string;
};

export type DocumentDetails = Document & {
  passages: number;
  reader_ids: string[] | null; // only admins receive this
};

export type Access = { visibility: Visibility; reader_ids: string[] };
