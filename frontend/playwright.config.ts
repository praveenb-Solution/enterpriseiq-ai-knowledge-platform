import { defineConfig } from "@playwright/test";

// Clicks through the real website with Google Chrome. Both programs below are started for the
// tests and stopped afterwards. They use other ports than the ones for daily work.
const python = process.env.CI ? "python" : ".venv/bin/python";

export default defineConfig({
  testDir: "e2e",
  forbidOnly: Boolean(process.env.CI),
  retries: 0, // a test that fails sometimes should be repaired, not repeated
  workers: 2,
  timeout: 60_000,
  expect: { timeout: 10_000 },
  reporter: process.env.CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: "http://localhost:5174",
    channel: process.env.CHROME_PATH ? undefined : "chrome",
    launchOptions: { executablePath: process.env.CHROME_PATH },
    colorScheme: "light",
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: `${python} -m tests.browser_server`,
      cwd: "../backend",
      url: "http://127.0.0.1:8001/api/v1/health/ready",
      timeout: 60_000,
    },
    {
      // The finished website, as people get it. It can run next to the one for daily work.
      command: "npx vite build && npx vite preview --port 5174 --strictPort",
      env: { API_URL: "http://127.0.0.1:8001" },
      url: "http://localhost:5174",
      timeout: 60_000,
    },
  ],
});
