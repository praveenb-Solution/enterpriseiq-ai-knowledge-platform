import { Copy, ThumbsDown, ThumbsUp } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";
import type { Feedback, Message, Source } from "../types/conversations";
import { Button } from "./ui";

type AnswerProps = {
  message: Message;
  documentsAddress: string;
  onFeedback: (feedback: Feedback) => void;
};

export function Answer({ message, documentsAddress, onFeedback }: AnswerProps) {
  const [open, setOpen] = useState<number | null>(null);
  const [copied, setCopied] = useState("");
  const { content, sources, feedback } = message;
  const shown = sources.find((source) => source.number === open);
  const toggle = (number: number) => setOpen(open === number ? null : number);

  // Splits "Free parking. [1]" into text and markers. Text is never treated as HTML.
  const parts = content.split(/(\[\d+\])/).filter(Boolean);
  const numberOf = (part: string) => Number(/^\[(\d+)\]$/.exec(part)?.[1]);
  const isKnown = (number: number) => sources.some((source) => source.number === number);
  const someHidden = parts.some((part) => numberOf(part) && !isKnown(numberOf(part)));

  async function copy() {
    const list = sources.map((source) => `[${source.number}] ${describe(source)}`);
    try {
      await navigator.clipboard.writeText([content, ...list].join("\n"));
      setCopied("Copied");
    } catch {
      setCopied("Copying isn't allowed in this browser.");
    }
  }

  return (
    <div>
      <p className="whitespace-pre-wrap">
        {parts.map((part, index) => {
          const number = numberOf(part);
          if (!number || !isKnown(number)) return part;
          return (
            <button
              key={index}
              aria-label={`Show source ${number}`}
              onClick={() => toggle(number)}
              className="rounded px-0.5 font-medium text-brand hover:underline dark:text-brand-light"
            >
              {part}
            </button>
          );
        })}
      </p>
      {message.answered === false && (
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          Try other words, or ask an admin whether the right document is shared with you.
        </p>
      )}
      {someHidden && (
        <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">
          A source of this answer is no longer available to you.
        </p>
      )}

      {sources.length > 0 && (
        <ul aria-label="Sources" className="mt-3 flex flex-wrap gap-2">
          {sources.map((source) => (
            <li key={source.number}>
              <Button
                look="secondary"
                aria-expanded={open === source.number}
                onClick={() => toggle(source.number)}
                className="text-left break-all"
              >
                [{source.number}] {describe(source)}
              </Button>
            </li>
          ))}
        </ul>
      )}
      {shown && (
        <figure className="mt-3 rounded-md border border-slate-300 p-4 text-sm dark:border-slate-700">
          <blockquote className="max-h-64 overflow-y-auto whitespace-pre-wrap">{shown.content}</blockquote>
          <figcaption className="mt-3">
            <Link to={`${documentsAddress}/${shown.document_id}`} className="underline">
              Open {shown.filename}
            </Link>
          </figcaption>
        </figure>
      )}

      <div className="mt-3 flex items-center gap-1 text-sm text-slate-600 dark:text-slate-400">
        <IconButton label="Good answer" pressed={feedback === "good"} onClick={() => onFeedback(feedback === "good" ? null : "good")}>
          <ThumbsUp aria-hidden="true" className="size-4" />
        </IconButton>
        <IconButton label="Bad answer" pressed={feedback === "bad"} onClick={() => onFeedback(feedback === "bad" ? null : "bad")}>
          <ThumbsDown aria-hidden="true" className="size-4" />
        </IconButton>
        <IconButton label="Copy answer" onClick={() => void copy()}>
          <Copy aria-hidden="true" className="size-4" />
        </IconButton>
        {message.seconds !== null && <span className="ml-2">{message.seconds.toFixed(1)} seconds</span>}
        <span role="status" className="ml-2">{copied}</span>
      </div>
    </div>
  );
}

function describe(source: Source): string {
  return source.page_number ? `${source.filename}, page ${source.page_number}` : source.filename;
}

type IconButtonProps = { label: string; pressed?: boolean; onClick: () => void; children: React.ReactNode };

function IconButton({ label, pressed, onClick, children }: IconButtonProps) {
  return (
    <button
      aria-label={label}
      title={label}
      aria-pressed={pressed}
      onClick={onClick}
      className="rounded p-2 hover:bg-slate-200 aria-pressed:bg-brand/15 aria-pressed:text-brand dark:hover:bg-slate-800 dark:aria-pressed:bg-brand-light/20 dark:aria-pressed:text-brand-light"
    >
      {children}
    </button>
  );
}
