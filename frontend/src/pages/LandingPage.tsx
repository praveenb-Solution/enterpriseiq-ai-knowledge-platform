import { FileText, LockKeyhole, SearchX } from "lucide-react";
import { Link } from "react-router";
import ApiStatus from "../components/ApiStatus";

const PROMISES = [
  { Icon: FileText, title: "Every answer shows its source", text: "Open the document and page behind each sentence." },
  { Icon: LockKeyhole, title: "People see only what they may", text: "Permissions are checked before the AI reads anything." },
  { Icon: SearchX, title: "It says when it doesn't know", text: "No guessing when the documents have no answer." },
];

export default function LandingPage() {
  return (
    <div>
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
          A secure knowledge assistant for organizations. This version is in development. You can create
          an account, but you can't ask questions yet.
        </p>
        <div className="mt-8 flex flex-wrap items-center gap-6">
          <Link to="/register" className="rounded-md bg-brand px-5 py-2.5 font-medium text-white hover:brightness-110">
            Create an account
          </Link>
          <Link to="/sign-in" className="font-medium text-brand underline dark:text-brand-light">
            Sign in
          </Link>
        </div>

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
