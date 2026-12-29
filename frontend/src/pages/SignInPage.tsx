import { Link, useLocation } from "react-router";
import AccountForm, { Field } from "../components/AccountForm";
import { useAuth } from "../hooks/useAuth";

export default function SignInPage() {
  const { signIn } = useAuth();
  const { state } = useLocation();
  return (
    <AccountForm
      title="Sign in"
      button="Sign in"
      onSubmit={({ email, password }) => signIn(email, password)}
      footer={
        <>
          New here?{" "}
          <Link to="/register" className="font-medium text-brand underline dark:text-brand-light">
            Create an account
          </Link>
        </>
      }
    >
      {state?.passwordChanged && (
        <p role="status" className="font-medium">Your password was changed. Sign in with the new one.</p>
      )}
      <Field label="Email" name="email" type="email" autoComplete="username" />
      <Field label="Password" name="password" type="password" autoComplete="current-password" />
      <Link to="/forgot-password" className="block w-fit text-sm font-medium text-brand underline dark:text-brand-light">
        Forgot your password?
      </Link>
    </AccountForm>
  );
}
