import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { DayNumbers } from "../types/analytics";

export type Series = { key: "answered" | "refused" | "typical_seconds"; name: string; color: string };

type DayChartProps = { title: string; days: DayNumbers[]; series: Series[]; unit?: string };

// "2026-12-29" is a day, not a moment, so it is read as local midnight to keep the date right.
export function shortDay(day: string): string {
  return new Date(`${day}T00:00`).toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

export function DayChart({ title, days, series, unit = "" }: DayChartProps) {
  const quietColor = "var(--color-slate-500)";
  return (
    <figure className="sheet mt-8 mr-2 p-5">
      <figcaption className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-2">
        <h2 className="text-lg font-semibold">{title}</h2>
        {series.length > 1 && (
          <ul className="flex gap-4 text-sm">
            {series.map(({ key, name, color }) => (
              <li key={key} className="flex items-center gap-2">
                <span aria-hidden="true" className="size-3 rounded-xs" style={{ background: color }} />
                {name}
              </li>
            ))}
          </ul>
        )}
      </figcaption>
      {/* The table below holds the same numbers for people who can't see the chart. */}
      <div aria-hidden="true" className="mt-4 h-60">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={days} margin={{ top: 8, right: 0, bottom: 0, left: -20 }} accessibilityLayer={false}>
            <CartesianGrid vertical={false} stroke="var(--edge)" strokeOpacity={0.6} />
            <XAxis
              dataKey="day"
              tickFormatter={shortDay}
              tickLine={false}
              axisLine={{ stroke: quietColor }}
              tick={{ fill: "currentColor", fontSize: 12 }}
              interval="equidistantPreserveStart"
              minTickGap={24}
            />
            <YAxis
              allowDecimals={false}
              tickLine={false}
              axisLine={false}
              tick={{ fill: "currentColor", fontSize: 12 }}
            />
            <Tooltip
              cursor={{ fill: "currentColor", fillOpacity: 0.08 }}
              isAnimationActive={false}
              content={({ active, payload }) => {
                const day = payload?.[0]?.payload as DayNumbers | undefined;
                if (!active || !day) return null;
                return (
                  <div className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm shadow-md dark:border-slate-700 dark:bg-slate-950">
                    <p className="font-semibold">{shortDay(day.day)}</p>
                    {series.map(({ key, name }) => (
                      <p key={key}>
                        {name}: {key === "typical_seconds" ? (day[key]?.toFixed(1) ?? "no answers") : day[key]}
                        {day[key] === null ? "" : unit}
                      </p>
                    ))}
                  </div>
                );
              }}
            />
            {series.map(({ key, color }, index) => (
              <Bar
                key={key}
                dataKey={key}
                stackId="day"
                fill={color}
                stroke="var(--face)"
                strokeWidth={series.length > 1 ? 2 : 0}
                maxBarSize={24}
                radius={index === series.length - 1 ? [4, 4, 0, 0] : 0}
                isAnimationActive={false}
              />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </figure>
  );
}
