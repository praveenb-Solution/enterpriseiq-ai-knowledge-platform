import { expect, type Page } from "@playwright/test";

export const PASSWORD = "correct horse battery";
export const POLICY = "../sample_documents/purchasing-policy.txt";
export const QUESTION = "What gifts may employees accept from suppliers?";
export const ANSWER = "Employees may accept gifts from suppliers worth up to 50 dollars.";
export const REFUSAL = "There is not enough information in the documents you can read.";

export async function register(page: Page, name: string, organization: string) {
  await page.goto("/register");
  await page.getByLabel("Full name").fill(name);
  await page.getByLabel("Work email").fill(emailOf(name));
  await page.getByLabel("Organization").fill(organization);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("heading", { name: `Welcome, ${name}` })).toBeVisible();
}

export async function signIn(page: Page, name: string, password = PASSWORD) {
  await page.getByLabel("Email").fill(emailOf(name));
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
}

export function emailOf(name: string): string {
  return `${name.toLowerCase().replaceAll(" ", ".")}@example.com`;
}

const TITLES: Record<string, string | RegExp> = { Overview: /^Welcome/, Ask: "Ask your documents" };

// Waits for the new page. Otherwise a fast computer still types into the old one.
export async function goTo(page: Page, name: string) {
  await page.getByRole("link", { name, exact: true }).click();
  await expect(page.getByRole("heading", { level: 1, name: TITLES[name] ?? name })).toBeVisible();
}

export async function uploadPolicy(page: Page) {
  await goTo(page, "Documents");
  await page.getByLabel("Choose files").setInputFiles(POLICY);
  await expect(page.getByRole("row", { name: /purchasing-policy.txt/ })).toContainText("Ready");
}

export async function ask(page: Page, question = QUESTION) {
  await goTo(page, "Ask");
  await page.getByLabel("Your question").fill(question);
  await page.getByRole("button", { name: "Ask", exact: true }).click();
  await expect(page.getByRole("button", { name: "Copy answer" })).toBeVisible();
}
