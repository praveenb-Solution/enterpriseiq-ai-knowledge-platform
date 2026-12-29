import { Link, useLocation, useNavigate } from "react-router";
import AccountForm, { Field } from "../components/AccountForm";
import { useAuth } from "../hooks/useAuth";
import { postJson } from "../services/api";

export default function ResetPasswordPage() {
  const { user, signOut } = useAuth();
  const { hash } = useLocation();
  const navigate = useNavigate();

  return (
    <AccountForm
      title="Choose a new password"
      button="Change password"
      onSubmit={async ({ password, repeated }) => {
        if (password !== repeated) throw new Error("The two passwords are different.");
        await postJson("/auth/reset-password", { token: hash.slice(1), password });
        if (user) await signOut(); // someone may still be signed in on this computer
        await navigate("/sign-in", { replace: true, state: { passwordChanged: true } });
      }}
      footer={
        <>
          Link not working?{" "}
          <Link to="/forgot-password" className="font-medium text-brand underline dark:text-brand-light">
            Ask for a new one
          </Link>
        </>
      }
    >
      <p className="text-slate-600 dark:text-slate-400">You will be signed out on every device.</p>
      <Field
        label="New password"
        name="password"
        type="password"
        autoComplete="new-password"
        minLength={12}
        hint="At least 12 characters."
      />
      <Field label="Repeat the new password" name="repeated" type="password" autoComplete="new-password" />
    </AccountForm>
  );
}
