import type { AuditEntry } from "../types/audit";

function readers({ visibility, readers = [] }: AuditEntry["details"]): string {
  if (visibility === "organization") return "everyone in the organization";
  return readers.length > 0 ? `admins and ${readers.join(", ")}` : "admins only";
}

// Turns a record into a sentence that follows the person's name.
export function describeActivity({ action, details }: AuditEntry): string {
  switch (action) {
    case "organization_created":
      return "Created the organization";
    case "signed_in":
      return "Signed in";
    case "sign_in_failed":
      return "Sign-in failed: wrong password or blocked account";
    case "password_changed":
      return "Chose a new password with an email link";
    case "invitation_created":
      return `Invited ${details.email} as ${details.role}`;
    case "invitation_cancelled":
      return `Cancelled the invitation for ${details.email}`;
    case "member_joined":
      return `Joined as ${details.role}`;
    case "role_changed":
      return `Changed the role of ${details.person} to ${details.role}`;
    case "member_removed":
      return `Removed ${details.person} from the organization`;
    case "document_uploaded":
      return `Uploaded ${details.file} for ${readers(details)}`;
    case "access_changed":
      return `Set who can read ${details.file}: ${readers(details)}`;
    case "document_downloaded":
      return `Downloaded ${details.file}`;
    case "document_deleted":
      return `Deleted ${details.file}`;
    default:
      return action.replaceAll("_", " ");
  }
}
