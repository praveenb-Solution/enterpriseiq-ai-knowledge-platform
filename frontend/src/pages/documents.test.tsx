import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../App";
import { setAccessToken } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { DocumentDetails } from "../types/documents";

const VICTOR = { user_id: "2", full_name: "Victor Ruiz", email: "victor@example.com", role: "member" };

let role: string;
let documents: DocumentDetails[];
let sent: { method: string; path: string; body: unknown }[];

function example(id: string, filename: string, changes: Partial<DocumentDetails> = {}): DocumentDetails {
  return {
    id,
    filename,
    content_type: "application/pdf",
    size_bytes: 2048,
    status: "ready",
    error_message: null,
    visibility: "restricted",
    created_at: "2026-01-05T10:00:00Z",
    passages: 3,
    reader_ids: [],
    ...changes,
  };
}

// A small pretend API that remembers what the page sent.
async function pretendApi(url: string, { method = "GET", body }: RequestInit = {}) {
  const path = url.replace("/api/v1", "");
  if (path === "/auth/refresh") return Response.json({ access_token: "t" });
  if (path === "/auth/me") {
    const memberships = [{ organization_id: "b", organization_name: "Bluebird Supply", role }];
    return Response.json({ id: "1", email: "helen@example.com", full_name: "Helen Park", memberships });
  }
  if (path.endsWith("/members")) return Response.json([VICTOR]);

  const [id, action] = path.split("/").slice(4);
  const document = documents.find((d) => d.id === id);
  if (method !== "GET") sent.push({ method, path, body: typeof body === "string" ? JSON.parse(body) : body });
  if (method === "POST" && !id) {
    const { name } = (body as FormData).get("file") as File;
    if (name === "photo.png") return Response.json({ detail: "Not supported." }, { status: 422 });
    documents = [example("new", name, { status: "processing" }), ...documents];
    return Response.json(documents[0], { status: 201 });
  }
  if (id && !document) return Response.json({ detail: "Document not found." }, { status: 404 });
  if (method === "DELETE") documents = documents.filter((d) => d.id !== id);
  if (action === "process") Object.assign(document!, { status: "ready", error_message: null });
  if (method === "GET" || action === "process") return Response.json(document ?? documents);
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
  role = "admin";
  documents = [example("1", "travel-policy.pdf"), example("2", "handbook.txt")];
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

test("documents can be searched by name", async () => {
  open("/org/b/documents");
  fireEvent.change(await screen.findByLabelText("Search by file name"), { target: { value: "TRAVEL" } });
  expect(screen.getByRole("link", { name: "travel-policy.pdf" })).toBeTruthy();
  expect(screen.queryByRole("link", { name: "handbook.txt" })).toBeNull();
});

test("dropped files are uploaded with the chosen readers, and one bad file does not stop the rest", async () => {
  open("/org/b/documents");
  fireEvent.click(await screen.findByLabelText("Victor Ruiz"));
  const files = [new File(["x"], "photo.png"), new File(["y"], "plan.txt")];
  fireEvent.drop(screen.getByText("Drop files here, or click to choose"), { dataTransfer: { files } });
  expect(await screen.findByRole("link", { name: "plan.txt" })).toBeTruthy();
  expect(screen.getByRole("alert").textContent).toBe("photo.png: Not supported.");
  const form = sent[1].body as FormData;
  expect(form.get("visibility")).toBe("restricted");
  expect(form.getAll("reader_ids")).toEqual(["2"]);
});

test("the status changes by itself when processing ends", async () => {
  documents = [example("1", "travel-policy.pdf", { status: "processing" })];
  open("/org/b/documents");
  expect(await screen.findByText("Processing")).toBeTruthy();
  documents = [example("1", "travel-policy.pdf")];
  expect(await screen.findByText("Ready", {}, { timeout: 4000 })).toBeTruthy();
});

test("a failed document shows the reason and can be processed again", async () => {
  documents = [example("1", "broken.pdf", { status: "failed", error_message: "The file is damaged." })];
  open("/org/b/documents/1");
  expect(await screen.findByText("The file is damaged.")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Process again" }));
  expect(await screen.findByText("Ready")).toBeTruthy();
});

test("an admin changes who can read a document", async () => {
  open("/org/b/documents/1");
  fireEvent.click(await screen.findByLabelText("Victor Ruiz"));
  fireEvent.click(screen.getByRole("button", { name: "Save sharing" }));
  expect(await screen.findByText("Saved")).toBeTruthy();
  expect(sent[0]).toEqual({
    method: "PUT",
    path: "/organizations/b/documents/1/access",
    body: { visibility: "restricted", reader_ids: ["2"] },
  });
});

test("an admin deletes a document and returns to the list", async () => {
  open("/org/b/documents/1");
  fireEvent.click(await screen.findByRole("button", { name: "Delete" }));
  expect(await screen.findByRole("link", { name: "handbook.txt" })).toBeTruthy();
  await waitFor(() => expect(screen.queryByRole("link", { name: "travel-policy.pdf" })).toBeNull());
});

test("a member can read but not upload or manage", async () => {
  role = "member";
  documents = [example("1", "travel-policy.pdf", { reader_ids: null })];
  open("/org/b/documents");
  fireEvent.click(await screen.findByRole("link", { name: "travel-policy.pdf" }));
  expect(await screen.findByRole("button", { name: "Download" })).toBeTruthy();
  for (const name of ["Delete", "Process again", "Save sharing"]) {
    expect(screen.queryByRole("button", { name })).toBeNull();
  }
  fireEvent.click(screen.getByRole("link", { name: "All documents" }));
  await screen.findByLabelText("Search by file name");
  expect(screen.queryByLabelText("Choose files")).toBeNull();
});

test("a document that is not shared shows a clear message", async () => {
  open("/org/b/documents/someone-elses");
  expect((await screen.findByRole("alert")).textContent).toBe("Document not found.");
});
