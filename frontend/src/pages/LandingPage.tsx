import { FileText, LockKeyhole, SearchX } from "lucide-react";
import ApiStatus from "../components/ApiStatus";

const PROMISES = [
  { Icon: FileText, title: "Every answer shows its source", text: "Open the document and page behind each sentence." },
  { Icon: LockKeyhole, title: "People see only what they may", text: "Permissions are checked before the AI reads anything." },
  { Icon: SearchX, title: "It says when it doesn't know", text: "No guessing when the documents have no answer." },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <header className="border-b border-slate-200 dark:border-slate-800">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <span className="text-lg font-semibold text-brand dark:text-brand-light">EnterpriseIQ</span>
          <ApiStatus />
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-20">
        <h1 className="max-w-2xl text-4xl font-semibold tracking-tight text-balance sm:text-5xl">
          Ask your company's documents, and check the answer
        </h1>
        <p className="mt-6 max-w-xl text-lg text-slate-600 dark:text-slate-400">
          A secure knowledge assistant for organizations. This version is in development, so sign-in and
          questions are not available yet.
        </p>

        <ul className="mt-16 grid gap-10 border-t border-slate-200 pt-10 sm:grid-cols-3 dark:border-slate-800">
          {PROMISES.map(({ Icon, title, text }) => (
            <li key={title}>
              <Icon aria-hidden="true" className="size-6 text-brand dark:text-brand-light" />
              <h2 className="mt-4 font-semibold">{title}</h2>
              <p className="mt-1 text-slate-600 dark:text-slate-400">{text}</p>
            </li>
          ))}
        </ul>
      </main>
    </div>
  );
}
