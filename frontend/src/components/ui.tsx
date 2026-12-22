import type { ButtonHTMLAttributes } from "react";

const STYLES = {
  primary: "bg-brand px-4 py-2 text-white hover:brightness-110",
  secondary: "border border-slate-400 px-3 py-1.5 text-sm hover:border-brand dark:border-slate-600",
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
