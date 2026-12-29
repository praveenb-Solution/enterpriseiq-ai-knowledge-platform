import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../App";
import { setAccessToken } from "../services/api";
import { queryClient } from "../services/queryClient";

const TIME = "2026-12-29T21:00:00Z";
const FIRST = [
  { id: "1", created_at: TIME, person: "Victor Ruiz", action: "sign_in_failed", details: {} },
  {
    id: "2",
    created_at: TIME,
    person: "Helen Park",
    action: "access_changed",
    details: { file: "salaries.txt", visibility: "restricted", readers: ["Maya Chen"] },
  },
];
const SECOND = [{ id: "3", created_at: TIME, person: null, action: "signed_in", details: {} }];

let role: string;

async function pretendApi(url: string) {
  const path = url.replace("/api/v1", "");
  if (path === "/auth/refresh") return Response.json({ access_token: "t" });
  if (path === "/auth/me") {
    const memberships = [{ organization_id: "b", organization_name: "Bluebird Supply", role }];
    return Response.json({ id: "1", email: "helen@example.com", full_name: "Helen Park", memberships });
  }
  if (path.endsWith("audit-log?page=1")) return Response.json({ entries: FIRST, has_more: true });
  if (path.endsWith("audit-log?page=2")) return Response.json({ entries: SECOND, has_more: false });
  return Response.json({ detail: "Only an organization admin can do this." }, { status: 403 });
}

function open(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  role = "admin";
  queryClient.clear();
  setAccessToken(null);
  vi.stubGlobal("fetch", pretendApi);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("an admin reads what happened in plain sentences", async () => {
  open("/org/b");
  fireEvent.click(await screen.findByRole("link", { name: "Activity" }));
  expect(await screen.findByText("Set who can read salaries.txt: admins and Maya Chen")).toBeTruthy();
  expect(screen.getByText("Sign-in failed: wrong password or blocked account")).toBeTruthy();
});

test("older records are on the next page", async () => {
  open("/org/b/activity");
  fireEvent.click(await screen.findByRole("button", { name: "Older" }));
  expect(await screen.findByText("Deleted account")).toBeTruthy();
  expect((screen.getByRole("button", { name: "Older" }) as HTMLButtonElement).disabled).toBe(true);
  expect(screen.getByText("Page 2")).toBeTruthy();
});

test("a member does not see the link", async () => {
  role = "member";
  open("/org/b");
  await screen.findByRole("heading", { name: /^Welcome/ });
  expect(screen.queryByRole("link", { name: "Activity" })).toBeNull();
});
