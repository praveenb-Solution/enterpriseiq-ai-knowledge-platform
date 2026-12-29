export type AuditEntry = {
  id: string;
  created_at: string;
  person: string | null;
  action: string;
  details: {
    file?: string;
    visibility?: "organization" | "restricted";
    readers?: string[];
    person?: string;
    role?: string;
    email?: string;
  };
};

export type AuditPage = { entries: AuditEntry[]; has_more: boolean };
