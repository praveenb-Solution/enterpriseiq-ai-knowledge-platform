import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import LandingPage from "./LandingPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows when the API is running", async () => {
  vi.stubGlobal("fetch", async () => Response.json({ status: "ok" }));
  render(<LandingPage />);
  expect(await screen.findByText("API is running")).toBeTruthy();
});

test("shows when the API is not running", async () => {
  vi.stubGlobal("fetch", async () => {
    throw new Error("no connection");
  });
  render(<LandingPage />);
  expect(await screen.findByText("API is not running")).toBeTruthy();
});
