import type { ButtonHTMLAttributes } from "react";

const STYLES = {
  primary: "key bg-brand px-5 py-2 text-white [--side:#063d40] dark:bg-brand-light dark:text-slate-950 dark:[--side:#38898b]",
  secondary: "key border border-slate-300 bg-white px-3 py-1.5 text-sm [--side:var(--color-slate-300)] hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:[--side:#051e22] dark:hover:bg-slate-700",
};

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { look?: keyof typeof STYLES };

export function Button({ look = "primary", className = "", ...rest }: ButtonProps) {
  return <button className={`rounded-md font-medium disabled:opacity-60 ${STYLES[look]} ${className}`} {...rest} />;
}

export function ErrorMessage({ error }: { error: Error | null }) {
  if (!error) return null;
  return (
    <p role="alert" className="my-4 text-sm font-medium text-red-700 dark:text-red-400">
      {error.message}
    </p>
  );
}

export const inputStyle =
  "rounded-md border border-slate-400 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-900";
