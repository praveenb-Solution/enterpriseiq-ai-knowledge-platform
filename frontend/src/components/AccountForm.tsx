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
        className="mt-1 w-full rounded-md border border-slate-400 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-900"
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

// The sheet of paper that every sign-in page is written on.
export function AccountSheet({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="grid min-h-screen place-items-center bg-pine px-5 py-12">
      <main className="sheet w-full max-w-md px-8 py-9">
        <Link to="/" className="wide font-bold text-brand dark:text-brand-light">
          EnterpriseIQ
        </Link>
        <h1 className="mt-6 text-3xl font-semibold tracking-tight">{title}</h1>
        {children}
      </main>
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
    <AccountSheet title={title}>
      <form onSubmit={submit} className="mt-8 space-y-5">
        {children}
        {error && (
          <p role="alert" className="text-sm font-medium text-red-700 dark:text-red-400">
            {error}
          </p>
        )}
        <button
          disabled={busy}
          className="key w-full rounded-md bg-highlight px-4 py-2.5 font-semibold text-pine [--side:#b3950a] disabled:opacity-60"
        >
          {busy ? "Please wait…" : button}
        </button>
      </form>
      <p className="mt-6 text-sm text-slate-600 dark:text-slate-400">{footer}</p>
    </AccountSheet>
  );
}
