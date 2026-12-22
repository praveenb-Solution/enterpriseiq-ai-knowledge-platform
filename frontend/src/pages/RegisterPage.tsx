import { Link } from "react-router";
import AccountForm, { Field } from "../components/AccountForm";
import { useAuth } from "../hooks/useAuth";
import type { Registration } from "../types/auth";

export default function RegisterPage() {
  const { register } = useAuth();
  return (
    <AccountForm
      title="Create your account"
      button="Create account"
      onSubmit={(values) => register(values as Registration)}
      footer={
        <>
          Already have an account?{" "}
          <Link to="/sign-in" className="font-medium text-brand underline dark:text-brand-light">
            Sign in
          </Link>
        </>
      }
    >
      <Field label="Full name" name="full_name" autoComplete="name" minLength={2} />
      <Field label="Work email" name="email" type="email" autoComplete="username" />
      <Field
        label="Organization"
        name="organization_name"
        autoComplete="organization"
        minLength={2}
        hint="This creates a new organization, and you become its admin."
      />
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
