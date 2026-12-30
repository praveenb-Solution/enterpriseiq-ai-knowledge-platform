import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../App";
import { shortDay } from "../components/DayChart";
import { setAccessToken } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { Analytics } from "../types/analytics";

const BUSY: Analytics = {
  questions: 8,
  answered: 6,
  people: 2,
  typical_seconds: 5.24,
  good: 3,
  bad: 1,
  days: [
    { day: "2026-12-27", answered: 0, refused: 0, typical_seconds: null },
    { day: "2026-12-28", answered: 6, refused: 2, typical_seconds: 5.24 },
  ],
  documents: { ready: 10, waiting: 0, failed: 1 },
};
const QUIET: Analytics = {
  ...BUSY,
  questions: 0,
  answered: 0,
  people: 0,
  typical_seconds: null,
  good: 0,
  bad: 0,
  days: [BUSY.days[0]],
};

let numbers: Analytics;
let asked: URLSearchParams[];

async function pretendApi(url: string) {
  const [path, choices] = url.replace("/api/v1", "").split("?");
  if (path === "/auth/refresh") return Response.json({ access_token: "t" });
  if (path === "/auth/me") {
    const memberships = [{ organization_id: "b", organization_name: "Bluebird Supply", role: "admin" }];
    return Response.json({ id: "1", email: "helen@example.com", full_name: "Helen Park", memberships });
  }
  asked.push(new URLSearchParams(choices));
  return Response.json(numbers);
}

function open(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

const valueOf = (name: string) => screen.getByText(name, { selector: "dt" }).nextElementSibling?.textContent;

beforeEach(() => {
  numbers = BUSY;
  asked = [];
  queryClient.clear();
  setAccessToken(null);
  vi.stubGlobal("fetch", pretendApi);
  // The pretend browser has no layout, and the charts ask for their size.
  vi.stubGlobal("ResizeObserver", class { observe() {} unobserve() {} disconnect() {} });
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("an admin sees the totals and the same numbers in a table", async () => {
  open("/org/b");
  fireEvent.click(await screen.findByRole("link", { name: "Dashboard" }));
  expect(await screen.findByRole("heading", { name: "Questions each day" }, { timeout: 10_000 })).toBeTruthy();
  expect(["Questions", "Answered", "Typical time", "Thumbs up", "Failed"].map(valueOf)).toEqual([
    "8", "75%", "5.2 s", "3 of 4", "1",
  ]);
  const row = screen.getByText(shortDay("2026-12-28")).closest("tr");
  expect([...row!.cells].map((c) => c.textContent)).toEqual([shortDay("2026-12-28"), "6", "2", "5.2 s"]);
}, 15_000);

test("another period asks for new numbers", async () => {
  open("/org/b/dashboard");
  fireEvent.click(await screen.findByRole("button", { name: "7 days" }));
  await waitFor(() => expect(asked.at(-1)?.get("days")).toBe("7"));
  expect(asked[0].get("days")).toBe("30");
  expect(asked[0].get("time_zone")).toBe(Intl.DateTimeFormat().resolvedOptions().timeZone);
});

test("without questions there is no chart and no invented number", async () => {
  numbers = QUIET;
  open("/org/b/dashboard");
  expect(await screen.findByText(/^No questions in this period/)).toBeTruthy();
  expect(["Answered", "Typical time", "Thumbs up"].map(valueOf)).toEqual(["–", "–", "–"]);
  expect(screen.queryByRole("heading", { name: "Questions each day" })).toBeNull();
});
