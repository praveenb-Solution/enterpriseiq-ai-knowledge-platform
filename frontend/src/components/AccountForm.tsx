import { useState, type FormEvent, type ReactNode } from "react";
import { Link } from "react-router";

type FieldProps = {
  label: string;
  name: string;
  type?: string;
  autoComplete?: string;
  minLength?: number;
  hint?: string;
};

export function Field({ label, name, type = "text", hint, ...rest }: FieldProps) {
  return (
    <div>
      <label htmlFor={name} className="text-sm font-medium">
        {label}
      </label>
      <input
        id={name}
        name={name}
        type={type}
        required
        aria-describedby={hint ? `${name}-hint` : undefined}
        className="mt-1 w-full rounded-md border border-slate-400 bg-white px-3 py-2 focus:outline-2 focus:outline-offset-1 focus:outline-brand dark:border-slate-600 dark:bg-slate-900 dark:focus:outline-brand-light"
        {...rest}
      />
      {hint && (
        <p id={`${name}-hint`} className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          {hint}
        </p>
      )}
    </div>
  );
}

type FormProps = {
  title: string;
  button: string;
  onSubmit: (values: Record<string, string>) => Promise<void>;
  children: ReactNode;
  footer: ReactNode;
};

export default function AccountForm({ title, button, onSubmit, children, footer }: FormProps) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
    setBusy(true);
    setError("");
    try {
      await onSubmit(values);
    } catch (problem) {
      setError((problem as Error).message);
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-sm px-6 py-16">
      <Link to="/" className="font-semibold text-brand dark:text-brand-light">
        EnterpriseIQ
      </Link>
      <h1 className="mt-6 text-3xl font-semibold tracking-tight">{title}</h1>
      <form onSubmit={submit} className="mt-8 space-y-5">
        {children}
        {error && (
          <p role="alert" className="text-sm font-medium text-red-700 dark:text-red-400">
            {error}
          </p>
        )}
        <button
          disabled={busy}
          className="w-full rounded-md bg-brand px-4 py-2.5 font-medium text-white hover:brightness-110 disabled:opacity-60"
        >
          {busy ? "Please wait…" : button}
        </button>
      </form>
      <p className="mt-6 text-sm text-slate-600 dark:text-slate-400">{footer}</p>
    </main>
  );
}
