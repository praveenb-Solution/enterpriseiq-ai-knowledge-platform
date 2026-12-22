import { Link } from "react-router";
import AccountForm, { Field } from "../components/AccountForm";
import { useAuth } from "../hooks/useAuth";

export default function SignInPage() {
  const { signIn } = useAuth();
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
      <Field label="Email" name="email" type="email" autoComplete="username" />
      <Field label="Password" name="password" type="password" autoComplete="current-password" />
    </AccountForm>
  );
}
