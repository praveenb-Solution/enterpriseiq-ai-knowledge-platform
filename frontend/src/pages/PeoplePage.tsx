import { useMutation, useQuery } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Button, ErrorMessage, inputStyle } from "../components/ui";
import { useAuth } from "../hooks/useAuth";
import { useOrganization } from "../layouts/OrganizationLayout";
import { api, postJson } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { Invitation, Member, NewInvitation, Role } from "../types/organizations";

const cell = "border-b border-slate-200 py-3 pr-4 dark:border-slate-800";

export default function PeoplePage() {
  const { organization_id: id } = useOrganization();
  const { user, reloadUser } = useAuth();
  const base = `/organizations/${id}`;
  const members = useQuery({ queryKey: [id, "members"], queryFn: () => api<Member[]>(`${base}/members`) });
  const waiting = useQuery({
    queryKey: [id, "invitations"],
    queryFn: () => api<Invitation[]>(`${base}/invitations`),
  });
  const refresh = () => queryClient.invalidateQueries({ queryKey: [id] });

  const invite = useMutation({
    mutationFn: (body: { email: string; role: string }) =>
      postJson<NewInvitation>(`${base}/invitations`, body),
    onSuccess: refresh,
  });
  // Used for changing a role, removing a person and cancelling an invitation.
  const change = useMutation({
    mutationFn: ({ path, ...options }: { path: string; method: string; body?: string; userId?: string }) =>
      api(`${base}/${path}`, { ...options, headers: { "Content-Type": "application/json" } }),
    onSuccess: async (_, { userId }) => {
      if (userId === user?.id) await reloadUser();
      await refresh();
    },
  });

  function submitInvitation(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    invite.mutate(
      { email: String(values.get("email")), role: String(values.get("role")) },
      { onSuccess: () => form.reset() },
    );
  }

  function changeRole(member: Member, role: Role) {
    change.mutate({
      path: `members/${member.user_id}`,
      method: "PATCH",
      body: JSON.stringify({ role }),
      userId: member.user_id,
    });
  }

  function remove(member: Member) {
    if (!confirm(`Remove ${member.full_name} from this organization?`)) return;
    change.mutate({ path: `members/${member.user_id}`, method: "DELETE", userId: member.user_id });
  }

  return (
    <>
      <h1 className="text-3xl font-semibold tracking-tight">People</h1>

      <form onSubmit={submitInvitation} className="mt-8 flex flex-wrap items-end gap-3">
        <label className="grow text-sm font-medium">
          Invite by email
          <input name="email" type="email" required className={`mt-1 w-full font-normal ${inputStyle}`} />
        </label>
        <label className="text-sm font-medium">
          Role
          <select name="role" className={`mt-1 block font-normal ${inputStyle}`}>
            <option value="member">Member</option>
            <option value="admin">Admin</option>
          </select>
        </label>
        <Button disabled={invite.isPending}>Create invitation</Button>
      </form>
      <ErrorMessage error={invite.error} />
      {invite.data && <InvitationLink key={invite.data.id} invitation={invite.data} />}

      <ErrorMessage error={members.error ?? waiting.error ?? change.error} />
      {members.isPending && <p className="mt-8">Loading…</p>}
      {members.data && (
        <div className="sheet mt-10 mr-2 overflow-x-auto px-5 py-2">
          <table className="w-full text-left">
            <thead className="text-sm text-slate-600 dark:text-slate-400">
              <tr>
                <th className={cell}>Name</th>
                <th className={cell}>Role</th>
                <th className={cell}><span className="sr-only">Actions</span></th>
              </tr>
            </thead>
            <tbody>
              {members.data.map((member) => (
                <tr key={member.user_id}>
                  <td className={cell}>
                    {member.full_name}
                    <span className="block text-sm text-slate-600 dark:text-slate-400">{member.email}</span>
                  </td>
                  <td className={cell}>
                    <select
                      aria-label={`Role of ${member.full_name}`}
                      value={member.role}
                      disabled={change.isPending}
                      onChange={(event) => changeRole(member, event.target.value as Role)}
                      className={inputStyle}
                    >
                      <option value="member">Member</option>
                      <option value="admin">Admin</option>
                    </select>
                  </td>
                  <td className={`${cell} text-right`}>
                    <Button
                      look="secondary"
                      disabled={change.isPending}
                      aria-label={`Remove ${member.full_name}`}
                      onClick={() => remove(member)}
                    >
                      Remove
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {waiting.data && waiting.data.length > 0 && (
        <section className="mt-12">
          <h2 className="font-semibold">Waiting for an answer</h2>
          <ul className="mt-2">
            {waiting.data.map((invitation) => (
              <li key={invitation.id} className={`flex items-center justify-between gap-4 ${cell}`}>
                <span>
                  {invitation.email}
                  <span className="block text-sm text-slate-600 dark:text-slate-400">
                    Invited as {invitation.role}, until {new Date(invitation.expires_at).toLocaleDateString()}
                  </span>
                </span>
                <Button
                  look="secondary"
                  disabled={change.isPending}
                  aria-label={`Cancel the invitation for ${invitation.email}`}
                  onClick={() => change.mutate({ path: `invitations/${invitation.id}`, method: "DELETE" })}
                >
                  Cancel
                </Button>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}

function InvitationLink({ invitation }: { invitation: NewInvitation }) {
  const [copied, setCopied] = useState(false);
  // The part after # stays in the browser. It is never sent to a server or saved in its logs.
  const link = `${location.origin}/join#${invitation.token}`;
  return (
    <div className="mt-6 rounded-md border border-brand/40 bg-brand/5 p-4 dark:bg-brand-light/10">
      <p>
        Send this link to <strong>{invitation.email}</strong>. It works once, and you won't see it again.
      </p>
      <div className="mt-3 flex gap-3">
        <input readOnly aria-label="Invitation link" value={link} className={`grow text-sm ${inputStyle}`} />
        <Button
          look="secondary"
          onClick={() => navigator.clipboard.writeText(link).then(() => setCopied(true))}
        >
          {copied ? "Copied" : "Copy link"}
        </Button>
      </div>
    </div>
  );
}
