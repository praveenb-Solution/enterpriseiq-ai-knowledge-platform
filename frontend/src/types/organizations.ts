export type Role = "admin" | "member";

export type Member = { user_id: string; full_name: string; email: string; role: Role };

export type Invitation = { id: string; email: string; role: Role; expires_at: string };

export type NewInvitation = Invitation & { token: string };

export type InvitationPreview = { organization_name: string; email: string; role: Role };
