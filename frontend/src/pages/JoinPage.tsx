import { useMutation, useQuery } from "@tanstack/react-query";
import { Link, useLocation, useNavigate } from "react-router";
import AccountForm, { Field } from "../components/AccountForm";
import { Button, ErrorMessage } from "../components/ui";
import { useAuth } from "../hooks/useAuth";
import { postJson } from "../services/api";
import type { InvitationPreview } from "../types/organizations";

export default function JoinPage() {
  const { user, signIn, signOut, reloadUser } = useAuth();
  const { hash } = useLocation();
  const navigate = useNavigate();
  const token = hash.slice(1);
  const preview = useQuery({
    queryKey: ["invitation", token],
    queryFn: () => postJson<InvitationPreview>("/invitations/preview", { token }),
    staleTime: Infinity,
  });
  const accept = useMutation({
    mutationFn: async (invitation: InvitationPreview) => {
      await postJson("/invitations/accept", { token });
      const { memberships } = await reloadUser();
      const joined = memberships.find((m) => m.organization_name === invitation.organization_name);
      navigate(`/org/${joined?.organization_id}`);
    },
  });

  if (preview.isPending || user === undefined) return <p className="p-10 text-center">Loading…</p>;
  if (preview.error) {
    return (
      <main className="mx-auto max-w-sm px-6 py-16">
        <h1 className="text-3xl font-semibold tracking-tight">Invitation</h1>
        <ErrorMessage error={preview.error} />
        <Link to="/" className="font-medium text-brand underline dark:text-brand-light">
          Go to the home page
        </Link>
      </main>
    );
  }

  const invitation = preview.data;
  if (user) {
    return (
      <main className="mx-auto max-w-sm px-6 py-16">
        <h1 className="text-3xl font-semibold tracking-tight">Join {invitation.organization_name}</h1>
        <p className="mt-4 text-slate-600 dark:text-slate-400">You are signed in as {user.email}.</p>
        <ErrorMessage error={accept.error} />
        <div className="mt-6 flex items-center gap-3">
          <Button disabled={accept.isPending} onClick={() => accept.mutate(invitation)}>
            Accept invitation
          </Button>
          <Button look="secondary" onClick={() => signOut()}>
            Use another account
          </Button>
        </div>
      </main>
    );
  }

  return (
    <AccountForm
      title={`Join ${invitation.organization_name}`}
      button="Create account and join"
      onSubmit={async ({ full_name, password }) => {
        await postJson("/invitations/register", { token, full_name, password });
        await signIn(invitation.email, password);
        navigate("/dashboard");
      }}
      footer={
        <>
          Already have an account?{" "}
          <Link
            to="/sign-in"
            state={{ returnTo: `/join${hash}` }}
            className="font-medium text-brand underline dark:text-brand-light"
          >
            Sign in to accept
          </Link>
        </>
      }
    >
      <p className="text-slate-600 dark:text-slate-400">Your account will use {invitation.email}.</p>
      <Field label="Full name" name="full_name" autoComplete="name" minLength={2} />
      <Field
        label="Password"
        name="password"
        type="password"
        autoComplete="new-password"
        minLength={12}
        hint="At least 12 characters."
      />
    </AccountForm>
  );
}
