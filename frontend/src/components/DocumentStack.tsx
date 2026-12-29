import { LockKeyhole } from "lucide-react";
import { useRef, type PointerEvent, type ReactNode } from "react";

type Page = { id: string; title: string; text: ReactNode };

// Real passages from the invented sample documents of this project.
const PAGES: Page[] = [
  {
    id: "office",
    title: "Office Guide",
    text: (
      <>
        <p>The head office is open from 6 am to 10 pm. At weekends you need your access card.</p>
        <p>Register every visitor one day in advance. Visitors must wear a badge.</p>
        <p>Parking spaces are free but limited to 120 cars.</p>
      </>
    ),
  },
  { id: "salaries", title: "Salaries", text: null },
  {
    id: "travel",
    title: "Travel Policy",
    text: (
      <>
        <p>Book flights at least 14 days before departure. Economy class is standard for flights under six hours.</p>
        <p>
          The hotel limit is 220 dollars per night before tax.{" "}
          <mark>In New York and San Francisco the hotel limit is 320 dollars per night.</mark>
        </p>
        <p>The daily meal allowance is 65 dollars. Alcohol is not reimbursed.</p>
      </>
    ),
  },
  {
    id: "security",
    title: "Security Policy",
    text: (
      <>
        <p>Passwords must have at least 14 characters. Multi-factor authentication is required.</p>
        <p>
          <mark>Report a lost or stolen laptop to the security team within one hour.</mark> Call extension 4400 at any
          time.
        </p>
        <p>Customer data must not be sent by personal email.</p>
      </>
    ),
  },
];

export type PageId = "office" | "salaries" | "travel" | "security";

// Only a picture of what the text beside it says, so screen readers skip it.
export default function DocumentStack({ chosen }: { chosen: PageId | null }) {
  const stack = useRef<HTMLDivElement>(null);
  const drag = useRef({ x: 0, turn: -38 });

  function move(event: PointerEvent) {
    if (!event.buttons) return;
    const turn = drag.current.turn + (event.clientX - drag.current.x) * 0.25;
    drag.current = { x: event.clientX, turn: Math.min(-8, Math.max(-75, turn)) };
    stack.current?.style.setProperty("--turn", `${drag.current.turn}deg`);
  }

  return (
    <div
      aria-hidden="true"
      className="stage"
      onPointerDown={(event) => (drag.current.x = event.clientX)}
      onPointerMove={move}
    >
      <div ref={stack} className="stack">
        {PAGES.map(({ id, title, text }, level) => {
          const locked = text === null;
          return (
            <div
              key={id}
              className="page"
              style={{ "--level": level } as React.CSSProperties}
              data-locked={locked}
              data-open={!locked && chosen === id}
              data-refused={locked && chosen === id}
            >
              {locked ? (
                <>
                  <LockKeyhole className="size-14" />
                  {title}
                </>
              ) : (
                <>
                  <h3>{title}</h3>
                  {text}
                </>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
