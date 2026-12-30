// Takes the screenshots for the README with the demo company and your own Google Chrome.
// The API, the website and Ollama must be running. Run: npm run screenshots
import { mkdirSync, readFileSync } from "node:fs";
import { chromium } from "@playwright/test";

const SITE = "http://localhost:5173";
const FOLDER = new URL("../../docs/screenshots/", import.meta.url).pathname;
const SECRET = "What does the operations director earn?";

let password;
try {
  password = JSON.parse(readFileSync(new URL("../../storage/demo-login.json", import.meta.url))).password;
} catch {
  console.error("Create the demo company first: python -m scripts.make_demo");
  process.exit(1);
}

mkdirSync(FOLDER, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH, channel: process.env.CHROME_PATH ? undefined : "chrome" });

async function openPage(email) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, colorScheme: "light" });
  const page = await context.newPage();
  page.setDefaultTimeout(15_000);
  if (email) {
    await page.goto(`${SITE}/sign-in`);
    await page.getByLabel("Email").fill(email);
    await page.getByLabel("Password").fill(password);
    await page.getByRole("button", { name: "Sign in" }).click();
    await page.getByRole("heading", { name: /^Welcome/ }).waitFor();
  }
  return page;
}

async function ask(page, question) {
  await page.getByRole("link", { name: "Ask", exact: true }).click();
  await page.getByLabel("Your question").fill(question);
  await page.getByRole("button", { name: "Ask", exact: true }).click();
  // The first answer can be slow, because the models have to load.
  await page.getByRole("button", { name: "Copy answer" }).waitFor({ timeout: 180_000 });
}

async function deleteConversation(page) {
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete" }).click();
  await page.getByRole("heading", { name: "Ask your documents" }).waitFor();
}

async function save(page, name) {
  await page.mouse.move(0, 0);
  await page.evaluate(() => (document.activeElement?.blur(), window.scrollTo(0, 0)));
  await page.waitForTimeout(1800); // let the movement finish
  await page.screenshot({ path: `${FOLDER}${name}.png` });
  console.log(`Saved ${name}.png`);
}

try {
  const home = await openPage();
  await home.goto(SITE);
  await save(home, "home");

  const victor = await openPage("victor@bluebird.example");
  await ask(victor, "What should I do if my computer is stolen?");
  await victor.getByRole("button", { name: "Show source 1" }).first().click();
  await save(victor, "answer-with-source");
  await deleteConversation(victor);
  await ask(victor, SECRET);
  if (await victor.getByText("148,000").count()) throw new Error("Victor can see a salary. Do not publish this.");
  await save(victor, "same-question-without-access");
  await deleteConversation(victor);

  const maya = await openPage("maya@bluebird.example");
  await ask(maya, SECRET);
  if (!(await maya.getByText("148,000").count())) throw new Error("Maya got no answer. Run this again.");
  await save(maya, "same-question-with-access");
  await deleteConversation(maya);

  const helen = await openPage("helen@bluebird.example");
  await helen.getByRole("link", { name: "Documents", exact: true }).click();
  await helen.getByRole("link", { name: "director-salaries.txt" }).waitFor();
  await save(helen, "documents");
} finally {
  await browser.close();
}
