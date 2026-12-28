import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../App";
import { setAccessToken } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { Conversation, Message } from "../types/conversations";

let conversations: Conversation[];
let sent: { method: string; path: string; body: unknown }[];
let modelFails: boolean;
let copied: string;

function message(role: Message["role"], content: string, changes: Partial<Message> = {}): Message {
  return {
    id: `${role}-${content}`,
    role,
    content,
    created_at: "2026-01-05T10:00:00Z",
    answered: role === "assistant" ? true : null,
    seconds: role === "assistant" ? 5.21 : null,
    feedback: null,
    sources: [],
    ...changes,
  };
}

const SOURCE = {
  number: 1,
  document_id: "d1",
  filename: "security-policy.docx",
  page_number: null,
  content: "Report a stolen laptop within one hour.",
};
const ANSWER = message("assistant", "Report it within one hour. [1]", { id: "a1", sources: [SOURCE] });

// A small pretend API that remembers what the page sent.
async function pretendApi(url: string, { method = "GET", body }: RequestInit = {}) {
  const path = url.replace("/api/v1", "");
  if (path === "/auth/refresh") return Response.json({ access_token: "t" });
  if (path === "/auth/me") {
    const memberships = [{ organization_id: "b", organization_name: "Bluebird Supply", role: "member" }];
    return Response.json({ id: "1", email: "v@example.com", full_name: "Victor Ruiz", memberships });
  }
  const [id, action] = path.split("/").slice(4);
  const conversation = conversations.find((c) => c.id === id);
  const data = body ? JSON.parse(body as string) : undefined;
  if (method !== "GET") sent.push({ method, path, body: data });
  if (id && !conversation) return Response.json({ detail: "Conversation not found." }, { status: 404 });
  if (method === "POST") {
    if (modelFails) return Response.json({ detail: "The AI model is not running." }, { status: 503 });
    const messages = [message("user", data.question), ANSWER];
    if (action) conversation!.messages.push(...messages);
    else conversations.unshift({ id: "new", title: data.question, created_at: "2026-01-06", messages });
    return Response.json(conversation ?? conversations[0], { status: 201 });
  }
  if (method === "PUT") conversation!.messages = [{ ...ANSWER, feedback: data.feedback }];
  if (method === "DELETE") conversations = conversations.filter((c) => c.id !== id);
  return method === "GET" ? Response.json(conversation ?? conversations) : new Response(null, { status: 204 });
}

function open(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

async function type(text: string) {
  fireEvent.change(await screen.findByLabelText("Your question"), { target: { value: text } });
}

beforeEach(() => {
  const messages = [message("user", "Stolen laptop?"), ANSWER];
  conversations = [{ id: "c1", title: "Stolen laptop?", created_at: "2026-01-05", messages }];
  sent = [];
  modelFails = false;
  copied = "";
  queryClient.clear();
  setAccessToken(null);
  vi.stubGlobal("fetch", pretendApi);
  vi.stubGlobal("confirm", () => true);
  vi.stubGlobal("navigator", { clipboard: { writeText: async (text: string) => void (copied = text) } });
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("a first question starts a conversation and shows the answer", async () => {
  open("/org/b/chat");
  await type("What if my laptop is stolen?");
  fireEvent.click(screen.getByRole("button", { name: "Ask" }));
  expect((await screen.findByRole("status")).textContent).toBe("Reading your documents…");
  expect(await screen.findByText(/Report it within one hour/)).toBeTruthy();
  expect(sent[0].path).toBe("/organizations/b/conversations");
  expect(screen.getByRole("link", { name: "What if my laptop is stolen?" })).toBeTruthy();
});

test("Enter sends and Shift+Enter does not", async () => {
  open("/org/b/chat/c1");
  await type("And a phone?");
  const box = screen.getByLabelText("Your question");
  fireEvent.keyDown(box, { key: "Enter", shiftKey: true });
  expect(sent).toEqual([]);
  fireEvent.keyDown(box, { key: "Enter" });
  await waitFor(() => expect(sent).toHaveLength(1));
  expect(sent[0]).toEqual({
    method: "POST",
    path: "/organizations/b/conversations/c1/messages",
    body: { question: "And a phone?" },
  });
});

test("a question is kept when the model fails", async () => {
  modelFails = true;
  open("/org/b/chat");
  await type("Hello?");
  fireEvent.click(screen.getByRole("button", { name: "Ask" }));
  expect((await screen.findByRole("alert")).textContent).toBe("The AI model is not running.");
  expect((screen.getByLabelText("Your question") as HTMLTextAreaElement).value).toBe("Hello?");
});

test("clicking a number shows the passage and a link to its document", async () => {
  open("/org/b/chat/c1");
  fireEvent.click(await screen.findByRole("button", { name: "Show source 1" }));
  expect(screen.getByText(SOURCE.content)).toBeTruthy();
  const link = screen.getByRole("link", { name: "Open security-policy.docx" });
  expect(link.getAttribute("href")).toBe("/org/b/documents/d1");
});

test("a source that is no longer available is explained", async () => {
  conversations[0].messages = [message("assistant", "Report it. [1]")];
  open("/org/b/chat/c1");
  expect(await screen.findByText("A source of this answer is no longer available to you.")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Show source 1" })).toBeNull();
});

test("text from the model is never treated as HTML", async () => {
  conversations[0].messages = [message("assistant", "<img src=x onerror=alert(1)>")];
  open("/org/b/chat/c1");
  expect(await screen.findByText("<img src=x onerror=alert(1)>")).toBeTruthy();
  expect(document.querySelector("img")).toBeNull();
});

test("feedback can be given and taken back", async () => {
  open("/org/b/chat/c1");
  const pressed = () => screen.getByRole("button", { name: "Good answer" }).getAttribute("aria-pressed");
  fireEvent.click(await screen.findByRole("button", { name: "Good answer" }));
  await waitFor(() => expect(pressed()).toBe("true"));
  fireEvent.click(screen.getByRole("button", { name: "Good answer" }));
  await waitFor(() => expect(pressed()).toBe("false"));
  expect(sent.map((request) => request.body)).toEqual([{ feedback: "good" }, { feedback: null }]);
});

test("an answer is copied together with its sources", async () => {
  open("/org/b/chat/c1");
  fireEvent.click(await screen.findByRole("button", { name: "Copy answer" }));
  expect(await screen.findByText("Copied")).toBeTruthy();
  expect(copied).toBe("Report it within one hour. [1]\n[1] security-policy.docx");
});

test("a conversation can be deleted", async () => {
  open("/org/b/chat/c1");
  fireEvent.click(await screen.findByRole("button", { name: "Delete" }));
  expect(await screen.findByRole("heading", { name: "Ask your documents" })).toBeTruthy();
  await waitFor(() => expect(screen.queryByRole("link", { name: "Stolen laptop?" })).toBeNull());
});

test("someone else's conversation shows a clear message", async () => {
  open("/org/b/chat/other");
  expect((await screen.findByRole("alert")).textContent).toBe("Conversation not found.");
  expect(screen.queryByLabelText("Your question")).toBeNull();
});
