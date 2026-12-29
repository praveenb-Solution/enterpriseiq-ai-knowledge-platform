import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, expect, test, vi } from "vitest";
import LandingPage from "./LandingPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows when the API is running", async () => {
  vi.stubGlobal("fetch", async () => Response.json({ status: "ok" }));
  render(<LandingPage />, { wrapper: MemoryRouter });
  expect(await screen.findByText("API is running")).toBeTruthy();
});

test("shows when the API is not running", async () => {
  vi.stubGlobal("fetch", async () => {
    throw new Error("no connection");
  });
  render(<LandingPage />, { wrapper: MemoryRouter });
  expect(await screen.findByText("API is not running")).toBeTruthy();
});

test("choosing a question shows its answer and lifts the right page", () => {
  vi.stubGlobal("fetch", async () => Response.json({ status: "ok" }));
  const { container } = render(<LandingPage />, { wrapper: MemoryRouter });
  fireEvent.click(screen.getByRole("button", { name: "What can I spend on a hotel in New York?" }));
  expect(screen.getByText("Up to 320 dollars per night.")).toBeTruthy();
  const open = container.querySelectorAll('[data-open="true"]');
  expect([...open].map((page) => page.querySelector("h3")?.textContent)).toEqual(["Travel Policy"]);
});

test("the locked file never opens", () => {
  vi.stubGlobal("fetch", async () => Response.json({ status: "ok" }));
  const { container } = render(<LandingPage />, { wrapper: MemoryRouter });
  fireEvent.click(screen.getByRole("button", { name: "What does the director earn?" }));
  expect(screen.getByText("There is not enough information in the documents you can read.")).toBeTruthy();
  expect(container.querySelector('[data-open="true"]')).toBeNull();
});
