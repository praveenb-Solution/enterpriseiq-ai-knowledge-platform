import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../App";
import { setAccessToken } from "../services/api";
import { queryClient } from "../services/queryClient";

const BLUEBIRD = { organization_id: "b", organization_name: "Bluebird Supply", role: "admin" };
const HARBOR = { organization_id: "h", organization_name: "Harbor Logistics", role: "member" };
const VICTOR = { user_id: "2", full_name: "Victor Ruiz", email: "victor@example.com", role: "member" };

let signedIn: boolean;
let memberships: object[];
let members: object[];
let sent: { method: string; path: string; body: unknown }[];

// A small pretend API that remembers what the page sent.
async function pretendApi(url: string, options: RequestInit = {}) {
  const path = url.replace("/api/v1", "");
  const method = options.method ?? "GET";
  const body = typeof options.body === "string" ? JSON.parse(options.body) : null;
  if (method !== "GET" && !path.startsWith("/auth")) sent.push({ method, path, body });

  if (path === "/auth/refresh" && !signedIn) return Response.json({ detail: "No" }, { status: 401 });
  if (path === "/auth/login") signedIn = true;
  if (path === "/auth/refresh" || path === "/auth/login") return Response.json({ access_token: "t" });
  if (path === "/auth/me") {
    return Response.json({ id: "1", email: "helen@example.com", full_name: "Helen Park", memberships });
  }
  if (path === "/invitations/preview") {
    return body.token === "good"
      ? Response.json({ organization_name: "Harbor Logistics", email: "helen@example.com", role: "member" })
      : Response.json({ detail: "This invitation is no longer valid." }, { status: 404 });
  }
  if (path.startsWith("/invitations/")) memberships = [BLUEBIRD, HARBOR];
  if (path.endsWith("/invitations") && method === "POST") {
    return Response.json({ id: "i", ...body, expires_at: "2030-01-01T00:00:00Z", token: "secret" });
  }
  if (path.endsWith("/invitations")) return Response.json([]);
  if (path.endsWith("/members")) return Response.json(members);
  if (method === "DELETE") members = [];
  return new Response(null, { status: 204 });
}

function open(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  signedIn = true;
  memberships = [BLUEBIRD];
  members = [VICTOR];
  sent = [];
  queryClient.clear();
  setAccessToken(null);
  vi.stubGlobal("fetch", pretendApi);
  vi.stubGlobal("confirm", () => true);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("an admin creates an invitation and sees the link", async () => {
  open("/org/b/people");
  fireEvent.change(await screen.findByLabelText("Invite by email"), { target: { value: "new@example.com" } });
  fireEvent.click(screen.getByRole("button", { name: "Create invitation" }));
  const link = (await screen.findByLabelText("Invitation link")) as HTMLInputElement;
  expect(link.value).toMatch(/\/join#secret$/);
  expect(sent[0].body).toEqual({ email: "new@example.com", role: "member" });
});

test("an admin changes a role and removes a person", async () => {
  open("/org/b/people");
  fireEvent.change(await screen.findByLabelText("Role of Victor Ruiz"), { target: { value: "admin" } });
  await waitFor(() =>
    expect(sent[0]).toEqual({ method: "PATCH", path: "/organizations/b/members/2", body: { role: "admin" } }),
  );
  const button = screen.getByRole("button", { name: "Remove Victor Ruiz" }) as HTMLButtonElement;
  await waitFor(() => expect(button.disabled).toBe(false));
  fireEvent.click(button);
  await waitFor(() => expect(screen.queryByText("Victor Ruiz")).toBeNull());
});

test("a member does not see the People link", async () => {
  memberships = [HARBOR];
  open("/org/h");
  await screen.findByText("Welcome, Helen Park");
  expect(screen.queryByRole("link", { name: "People" })).toBeNull();
});

test("a person can switch between organizations", async () => {
  memberships = [BLUEBIRD, HARBOR];
  open("/org/b");
  fireEvent.change(await screen.findByLabelText("Organization"), { target: { value: "h" } });
  expect(await screen.findByText(/You are a member here/)).toBeTruthy();
});

test("the address of another organization leads back to your own", async () => {
  open("/org/someone-else/people");
  expect(await screen.findByText("Bluebird Supply")).toBeTruthy();
  expect(sent).toEqual([]);
});

test("a signed-in person accepts an invitation", async () => {
  open("/join#good");
  fireEvent.click(await screen.findByRole("button", { name: "Accept invitation" }));
  expect(await screen.findByText(/You are a member here/)).toBeTruthy();
});

test("a signed-out person returns to the invitation after signing in", async () => {
  signedIn = false;
  open("/join#good");
  fireEvent.click(await screen.findByRole("link", { name: "Sign in to accept" }));
  fireEvent.change(await screen.findByLabelText("Email"), { target: { value: "helen@example.com" } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: "any password" } });
  fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
  expect(await screen.findByRole("button", { name: "Accept invitation" })).toBeTruthy();
});

test("an old invitation link shows a clear message", async () => {
  open("/join#old");
  expect((await screen.findByRole("alert")).textContent).toBe("This invitation is no longer valid.");
});
