import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "./App";
import { api, setAccessToken } from "./services/api";

const HELEN = {
  id: "1",
  email: "helen@example.com",
  full_name: "Helen Park",
  is_super_admin: false,
  memberships: [{ organization_id: "9", organization_name: "Bluebird Supply", role: "admin" }],
};

// A small pretend API. "signedIn" plays the part of the refresh cookie.
let signedIn: boolean;
let calls: string[];

async function pretendApi(url: string, options: RequestInit) {
  const path = url.replace("/api/v1", "");
  const token = new Headers(options?.headers).get("Authorization");
  calls.push(path);
  const refused = (detail: string) => Response.json({ detail }, { status: 401 });

  if (path === "/health") return Response.json({ status: "ok" });
  if (path === "/auth/refresh") {
    return signedIn ? Response.json({ access_token: "fresh" }) : refused("Please sign in.");
  }
  if (path === "/auth/login") {
    if ((options.body as URLSearchParams).get("password") !== "right password") {
      return refused("Wrong email or password.");
    }
    signedIn = true;
    return Response.json({ access_token: "fresh" });
  }
  if (path === "/auth/logout") {
    signedIn = false;
    return new Response(null, { status: 204 });
  }
  return token === "Bearer fresh" ? Response.json(HELEN) : refused("Please sign in.");
}

function open(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

async function signInWith(password: string) {
  fireEvent.change(await screen.findByLabelText("Email"), { target: { value: HELEN.email } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: password } });
  fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
}

beforeEach(() => {
  signedIn = false;
  calls = [];
  setAccessToken(null);
  vi.stubGlobal("fetch", pretendApi);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("the dashboard sends signed-out people to the sign-in page", async () => {
  open("/dashboard");
  expect(await screen.findByRole("heading", { name: "Sign in" })).toBeTruthy();
});

test("a wrong password shows a message", async () => {
  open("/sign-in");
  await signInWith("wrong password");
  expect((await screen.findByRole("alert")).textContent).toBe("Wrong email or password.");
});

test("a person can sign in and sign out", async () => {
  open("/sign-in");
  await signInWith("right password");
  expect(await screen.findByText("Welcome, Helen Park")).toBeTruthy();
  expect(screen.getByText("Bluebird Supply")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Sign out" }));
  expect(await screen.findByRole("heading", { name: "Sign in" })).toBeTruthy();
});

test("a page reload keeps the person signed in", async () => {
  signedIn = true;
  open("/dashboard");
  expect(await screen.findByText("Welcome, Helen Park")).toBeTruthy();
});

test("requests with an expired token share one refresh and then succeed", async () => {
  signedIn = true;
  setAccessToken("expired");
  const replies = await Promise.all([api("/auth/me"), api("/auth/me")]);
  expect(replies).toEqual([HELEN, HELEN]);
  expect(calls.filter((path) => path === "/auth/refresh")).toHaveLength(1);
});

test("when the session has ended, the person returns to the sign-in page", async () => {
  signedIn = true;
  open("/dashboard");
  await screen.findByText("Welcome, Helen Park");
  signedIn = false;
  setAccessToken("expired");
  await expect(api("/auth/me")).rejects.toThrow("Please sign in.");
  await waitFor(() => expect(screen.getByRole("heading", { name: "Sign in" })).toBeTruthy());
});
