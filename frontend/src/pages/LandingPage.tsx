import { useEffect, useState } from "react";
import { Link } from "react-router";
import ApiStatus from "../components/ApiStatus";
import DocumentStack, { type PageId } from "../components/DocumentStack";

const EXAMPLES: { page: PageId; question: string; answer: string; note: string }[] = [
  {
    page: "security",
    question: "What if my laptop is stolen?",
    answer: "Report it to the security team within one hour.",
    note: "Source: Security Policy",
  },
  {
    page: "travel",
    question: "What can I spend on a hotel in New York?",
    answer: "Up to 320 dollars per night.",
    note: "Source: Travel Policy",
  },
  {
    page: "salaries",
    question: "What does the director earn?",
    answer: "There is not enough information in the documents you can read.",
    note: "This file isn't shared with the person asking, so the AI never receives it.",
  },
];

const PROMISES = [
  { title: "Every answer shows its source", text: "Open the passage behind each sentence and check it yourself." },
  { title: "People see only what they may", text: "Permissions are checked before the AI reads anything." },
  { title: "It says when it doesn't know", text: "No guessing when the documents have no answer." },
];

export default function LandingPage() {
  const [chosen, setChosen] = useState<number | null>(null);
  const example = EXAMPLES[chosen ?? 0];

  // The first page lifts out shortly after the visitor arrives.
  useEffect(() => {
    const timer = setTimeout(() => setChosen((current) => current ?? 0), 500);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="overflow-x-clip">
      <div className="bg-pine text-white">
        <header className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <span className="wide text-xl font-bold">EnterpriseIQ</span>
          <Link to="/sign-in" className="font-medium underline-offset-4 hover:underline">
            Sign in
          </Link>
        </header>

        <main className="mx-auto grid max-w-7xl items-center gap-x-8 px-6 pt-8 pb-12 lg:grid-cols-[1fr_1.1fr] lg:pb-16">
          <div>
            <h1 className="max-w-xl text-4xl leading-[1.05] font-bold tracking-tight text-balance sm:text-6xl">
              Ask your company's documents, and check the answer
            </h1>
            <p className="mt-6 max-w-md text-lg text-slate-200">
              A knowledge assistant that runs on your own computer. Choose a question to see how it works.
            </p>
            <ul className="mt-7 flex flex-col items-start gap-4">
              {EXAMPLES.map(({ question }, index) => (
                <li key={question}>
                  <button
                    aria-pressed={chosen === index}
                    onClick={() => setChosen(index)}
                    className="key rounded-md bg-white px-4 py-2 text-left font-medium text-pine [--side:#8fb0ad] aria-pressed:bg-highlight aria-pressed:[--side:#b3950a]"
                  >
                    {question}
                  </button>
                </li>
              ))}
            </ul>
            <div aria-live="polite" className="mt-8 min-h-28 max-w-md">
              <p className="text-xl font-semibold text-balance">{example.answer}</p>
              <p className="mt-2 text-slate-200">{example.note}</p>
            </div>
          </div>
          <DocumentStack chosen={chosen === null ? null : example.page} />
        </main>
      </div>

      <section className="mx-auto max-w-7xl px-6 py-16">
        <dl className="grid gap-10 md:grid-cols-3">
          {PROMISES.map(({ title, text }) => (
            <div key={title}>
              <dt className="wide text-xl font-bold text-balance">{title}</dt>
              <dd className="mt-2 max-w-xs text-slate-600 dark:text-slate-300">{text}</dd>
            </div>
          ))}
        </dl>
        <Link
          to="/register"
          className="key mt-12 inline-block rounded-md bg-highlight px-6 py-3 text-lg font-semibold text-pine [--side:#b3950a]"
        >
          Create an account
        </Link>
      </section>
      <footer className="mx-auto flex max-w-7xl flex-wrap justify-between gap-4 px-6 pb-10 text-sm text-slate-600 dark:text-slate-300">
        <p>A portfolio project. All companies and documents are invented.</p>
        <ApiStatus />
      </footer>
    </div>
  );
}
