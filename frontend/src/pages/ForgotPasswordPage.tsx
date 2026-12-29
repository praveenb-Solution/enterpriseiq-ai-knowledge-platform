import { useState } from "react";
import { Link } from "react-router";
import AccountForm, { AccountSheet, Field } from "../components/AccountForm";
import { postJson } from "../services/api";

export default function ForgotPasswordPage() {
  const [sentTo, setSentTo] = useState("");
  const back = (
    <Link to="/sign-in" className="font-medium text-brand underline dark:text-brand-light">
      Back to sign in
    </Link>
  );

  if (sentTo) {
    return (
      <AccountSheet title="Check your email">
        {/* The same text for everyone, so this page never tells who has an account. */}
        <p role="status" className="mt-6">
          If {sentTo} has an account, a link to choose a new password is on its way. It works for 30 minutes.
        </p>
        <p className="mt-4 text-sm text-slate-600 dark:text-slate-400">
          Nothing there? Check the spam folder, or wait a minute and ask again.
        </p>
        {import.meta.env.DEV && (
          <p className="mt-4 text-sm text-slate-600 dark:text-slate-400">
            During development, emails arrive in the{" "}
            <a href="http://localhost:8025" className="underline">test mailbox</a>.
          </p>
        )}
        <p className="mt-6 text-sm">{back}</p>
      </AccountSheet>
    );
  }

  return (
    <AccountForm
      title="Forgot your password?"
      button="Send link"
      onSubmit={async ({ email }) => {
        await postJson("/auth/forgot-password", { email });
        setSentTo(email);
      }}
      footer={back}
    >
      <p className="text-slate-600 dark:text-slate-400">
        Enter your email, and we'll send you a link to choose a new one.
      </p>
      <Field label="Email" name="email" type="email" autoComplete="username" />
    </AccountForm>
  );
}
