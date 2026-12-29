import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../App";
import { setAccessToken } from "../services/api";

let sent: { path: string; body: unknown }[];

async function pretendApi(url: string, { body }: RequestInit = {}) {
  const path = url.replace("/api/v1", "");
  if (path === "/auth/refresh") return Response.json({ detail: "Please sign in." }, { status: 401 });
  const data = JSON.parse(body as string);
  sent.push({ path, body: data });
  if (path === "/auth/forgot-password") return Response.json(null, { status: 202 });
  if (data.token === "good") return new Response(null, { status: 204 });
  return Response.json({ detail: "This link is no longer valid. Ask for a new one." }, { status: 404 });
}

function open(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

async function choose(password: string, repeated = password) {
  fireEvent.change(await screen.findByLabelText("New password"), { target: { value: password } });
  fireEvent.change(screen.getByLabelText("Repeat the new password"), { target: { value: repeated } });
  fireEvent.click(screen.getByRole("button", { name: "Change password" }));
}

beforeEach(() => {
  sent = [];
  setAccessToken(null);
  vi.stubGlobal("fetch", pretendApi);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("the sign-in page leads to the forgot password page, which never says who has an account", async () => {
  open("/sign-in");
  fireEvent.click(await screen.findByRole("link", { name: "Forgot your password?" }));
  fireEvent.change(await screen.findByLabelText("Email"), { target: { value: "helen@example.com" } });
  fireEvent.click(screen.getByRole("button", { name: "Send link" }));
  expect((await screen.findByRole("status")).textContent).toMatch(/^If helen@example.com has an account/);
  expect(sent).toEqual([{ path: "/auth/forgot-password", body: { email: "helen@example.com" } }]);
});

test("a new password is saved and the person can sign in", async () => {
  open("/reset-password#good");
  await choose("a brand new password");
  expect((await screen.findByRole("status")).textContent).toMatch(/^Your password was changed/);
  expect(screen.getByRole("heading", { name: "Sign in" })).toBeTruthy();
  expect(sent[0].body).toEqual({ token: "good", password: "a brand new password" });
});

test("two different passwords are not sent", async () => {
  open("/reset-password#good");
  await choose("a brand new password", "a brand new passwort");
  expect((await screen.findByRole("alert")).textContent).toBe("The two passwords are different.");
  expect(sent).toEqual([]);
});

test("an old link shows a clear message", async () => {
  open("/reset-password#old");
  await choose("a brand new password");
  expect((await screen.findByRole("alert")).textContent).toBe("This link is no longer valid. Ask for a new one.");
});
