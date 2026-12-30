import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router";
import { DayChart, shortDay, type Series } from "../components/DayChart";
import { Button, ErrorMessage } from "../components/ui";
import { useOrganization } from "../layouts/OrganizationLayout";
import { api } from "../services/api";
import type { Analytics } from "../types/analytics";

const PERIODS = [7, 30, 90];
const QUESTIONS: Series[] = [
  { key: "answered", name: "Answered", color: "var(--chart-answered)" },
  { key: "refused", name: "Not enough information", color: "var(--chart-refused)" },
];
const SECONDS: Series[] = [{ key: "typical_seconds", name: "Typical time", color: "var(--chart-answered)" }];
const cell = "border-b border-slate-200 py-2 pr-4 dark:border-slate-800";
const seconds = (value: number | null) => (value === null ? "–" : `${value.toFixed(1)} s`);

export default function DashboardPage() {
  const { organization_id: id } = useOrganization();
  const [days, setDays] = useState(30);
  const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  const { data, error, isPending } = useQuery({
    queryKey: [id, "analytics", days],
    queryFn: () =>
      api<Analytics>(`/organizations/${id}/analytics?days=${days}&time_zone=${encodeURIComponent(zone)}`),
    placeholderData: keepPreviousData, // the old numbers stay until the new ones are here
  });

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-3xl font-semibold tracking-tight">Dashboard</h1>
        <div role="group" aria-label="Period" className="flex gap-2">
          {PERIODS.map((period) => (
            <Button
              key={period}
              look="secondary"
              aria-pressed={days === period}
              className="aria-pressed:border-brand aria-pressed:font-bold dark:aria-pressed:border-brand-light"
              onClick={() => setDays(period)}
            >
              {period} days
            </Button>
          ))}
        </div>
      </div>
      <p className="mt-3 max-w-prose text-slate-600 dark:text-slate-400">
        Totals only. Nobody can see here what a person asked. Deleted conversations are not counted.
      </p>
      <ErrorMessage error={error} />
      {isPending && <p className="mt-8">Loading…</p>}
      {data && <Numbers data={data} />}
    </>
  );
}

function Numbers({ data }: { data: Analytics }) {
  const { questions, answered, people, good, bad, documents } = data;
  const rated = good + bad;
  return (
    <>
      <dl className="mt-8 grid grid-cols-2 gap-x-8 gap-y-6 lg:grid-cols-4">
        <Figure name="Questions" value={questions} note={`from ${people} ${people === 1 ? "person" : "people"}`} />
        <Figure
          name="Answered"
          value={questions ? `${Math.round((100 * answered) / questions)}%` : "–"}
          note={`${answered} of ${questions}`}
        />
        <Figure name="Typical time" value={seconds(data.typical_seconds)} note="half of the replies were faster" />
        <Figure
          name="Thumbs up"
          value={rated ? `${good} of ${rated}` : "–"}
          note={rated ? "rated answers" : "no answers rated yet"}
        />
      </dl>

      {questions === 0 ? (
        <p className="sheet mt-8 mr-2 p-6">
          No questions in this period. Ask one on the <Link to="../chat" className="underline">Ask page</Link>, and
          it is counted here.
        </p>
      ) : (
        <>
          <DayChart title="Questions each day" days={data.days} series={QUESTIONS} />
          <DayChart title="Typical seconds for a reply" days={data.days} series={SECONDS} unit=" seconds" />
          <details className="mt-8">
            <summary className="cursor-pointer font-medium">Show the numbers as a table</summary>
            <div className="sheet mt-4 mr-2 overflow-x-auto px-5 py-2">
              <table className="w-full text-left">
                <caption className="sr-only">Days with at least one question</caption>
                <thead className="text-sm text-slate-600 dark:text-slate-400">
                  <tr>
                    <th className={cell}>Day</th>
                    <th className={cell}>Answered</th>
                    <th className={cell}>Not enough information</th>
                    <th className={cell}>Typical time</th>
                  </tr>
                </thead>
                <tbody>
                  {data.days
                    .filter((day) => day.answered + day.refused > 0)
                    .map((day) => (
                      <tr key={day.day}>
                        <td className={cell}>{shortDay(day.day)}</td>
                        <td className={cell}>{day.answered}</td>
                        <td className={cell}>{day.refused}</td>
                        <td className={cell}>{seconds(day.typical_seconds)}</td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </details>
        </>
      )}

      <section className="mt-12">
        <h2 className="text-lg font-semibold">All documents</h2>
        <dl className="mt-4 grid gap-x-8 gap-y-6 sm:grid-cols-3">
          <Figure name="Ready to search" value={documents.ready} />
          <Figure name="Being processed" value={documents.waiting} />
          <Figure
            name="Failed"
            value={documents.failed}
            note={documents.failed > 0 ? "open Documents to see why" : undefined}
          />
        </dl>
      </section>
    </>
  );
}

function Figure({ name, value, note }: { name: string; value: string | number; note?: string }) {
  return (
    <div className="border-t-2 border-slate-300 pt-3 dark:border-slate-700">
      <dt className="text-sm text-slate-600 dark:text-slate-400">{name}</dt>
      <dd className="wide text-3xl font-bold">{value}</dd>
      {note && <dd className="text-sm text-slate-600 dark:text-slate-400">{note}</dd>}
    </div>
  );
}
