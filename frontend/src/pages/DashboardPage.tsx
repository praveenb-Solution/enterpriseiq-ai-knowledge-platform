import { useState } from "react";
import { useAuth } from "../hooks/useAuth";

const ROLES = { admin: "Admin", member: "Member" };

export default function DashboardPage() {
  const { user, signOut } = useAuth();
  const [error, setError] = useState("");
  if (!user) return null;

  return (
    <>
      <header className="border-b border-slate-200 dark:border-slate-800">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-6 py-4">
          <span className="text-lg font-semibold text-brand dark:text-brand-light">EnterpriseIQ</span>
          <div className="flex items-center gap-4 text-sm">
            <span>{user.email}</span>
            <button
              onClick={() => signOut().catch((problem: Error) => setError(problem.message))}
              className="rounded-md border border-slate-400 px-3 py-1.5 hover:border-brand dark:border-slate-600"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-6 py-12">
        {error && (
          <p role="alert" className="mb-6 font-medium text-red-700 dark:text-red-400">
            {error}
          </p>
        )}
        <h1 className="text-3xl font-semibold tracking-tight">Welcome, {user.full_name}</h1>
        <h2 className="mt-10 font-semibold">Your organizations</h2>
        <ul className="mt-3 divide-y divide-slate-200 border-y border-slate-200 dark:divide-slate-800 dark:border-slate-800">
          {user.memberships.map((m) => (
            <li key={m.organization_id} className="flex justify-between py-3">
              <span>{m.organization_name}</span>
              <span className="text-slate-600 dark:text-slate-400">{ROLES[m.role]}</span>
            </li>
          ))}
        </ul>
        <p className="mt-10 max-w-xl text-slate-600 dark:text-slate-400">
          Managing people, uploading documents and asking questions are still in development.
        </p>
      </main>
    </>
  );
}
