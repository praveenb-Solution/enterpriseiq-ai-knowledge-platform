import { expect, test } from "@playwright/test";
import { ANSWER, ask, emailOf, goTo, PASSWORD, QUESTION, REFUSAL, register, signIn, uploadPolicy } from "./steps";

test("an admin uploads a document, gets an answer with its source, and sees it counted", async ({ page }) => {
  await register(page, "Helen Park", "Bluebird Supply");
  await uploadPolicy(page);

  await ask(page);
  await expect(page.getByText(ANSWER)).toBeVisible();
  await page.getByRole("button", { name: "Show source 1" }).click();
  await expect(page.getByRole("blockquote")).toContainText("Report more expensive gifts");
  await page.getByRole("button", { name: "Good answer" }).click();
  await expect(page.getByRole("button", { name: "Good answer" })).toHaveAttribute("aria-pressed", "true");

  await page.reload(); // still signed in, and the conversation was saved
  await expect(page.getByText(ANSWER)).toBeVisible();

  await goTo(page, "Dashboard");
  await expect(page.getByText("1 of 1", { exact: true })).toHaveCount(2); // answered, and thumbs up
  await expect(page.locator(".recharts-bar-rectangle path").first()).toBeVisible();

  await goTo(page, "Activity");
  await expect(page.getByText("Uploaded purchasing-policy.txt for admins only")).toBeVisible();
  await expect(page.getByText(QUESTION)).toHaveCount(0);
});

test("a member gets answers only from documents that are shared with them", async ({ page, browser }) => {
  page.on("dialog", (dialog) => dialog.accept());
  await register(page, "Nadia Stone", "Harbor Logistics");
  await uploadPolicy(page);
  await goTo(page, "People");
  await page.getByLabel("Invite by email").fill(emailOf("Omar Reed"));
  await page.getByRole("button", { name: "Create invitation" }).click();
  const link = await page.getByLabel("Invitation link").inputValue();

  const omar = await (await browser.newContext()).newPage();
  await omar.goto(link);
  await omar.getByLabel("Full name").fill("Omar Reed");
  await omar.getByLabel("Password").fill(PASSWORD);
  await omar.getByRole("button", { name: "Create account and join" }).click();
  await expect(omar.getByText("You are a member here.")).toBeVisible();
  await expect(omar.getByRole("link", { name: "Dashboard" })).toHaveCount(0);

  // Not shared: the document is invisible, and its answer too.
  await goTo(omar, "Documents");
  await expect(omar.getByText("No documents are shared with you yet.")).toBeVisible();
  await ask(omar);
  await expect(omar.getByText(REFUSAL)).toBeVisible();

  // Shared: the same question gets an answer.
  async function share(chosen: boolean) {
    await goTo(page, "Documents");
    await page.getByRole("link", { name: "purchasing-policy.txt" }).click();
    await expect(page.getByRole("heading", { name: "purchasing-policy.txt" })).toBeVisible();
    await page.getByLabel("Omar Reed").setChecked(chosen);
    await page.getByRole("button", { name: "Save sharing" }).click();
    await expect(page.getByText("Saved", { exact: true })).toBeVisible();
  }
  await share(true);
  await ask(omar);
  await expect(omar.getByText(ANSWER)).toBeVisible();
  await expect(omar.getByRole("button", { name: "[1] purchasing-policy.txt" })).toBeVisible();

  // Access ends: the source disappears from the old conversation too.
  await share(false);
  await omar.reload();
  await expect(omar.getByText("A source of this answer is no longer available to you.")).toBeVisible();
  await expect(omar.getByRole("button", { name: "[1] purchasing-policy.txt" })).toHaveCount(0);
});

test("someone from another organization sees nothing", async ({ page, browser }) => {
  await register(page, "Ines Moore", "Cedar Clinic");
  const address = page.url();
  const stranger = await (await browser.newContext()).newPage();
  await register(stranger, "Leo Grant", "Other Company");
  await stranger.goto(`${address}/documents`);
  // The website brings them back to their own organization.
  await expect(stranger.getByRole("heading", { name: "Welcome, Leo Grant" })).toBeVisible();
  await expect(stranger.getByText("Other Company")).toBeVisible();
  await expect(stranger.getByText("Cedar Clinic")).toHaveCount(0);
});

test("a forgotten password is changed with the link from the email", async ({ page, request }) => {
  await register(page, "Priya Shah", "Maple Foods");
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByRole("button", { name: "Sign out" })).toHaveCount(0);
  await page.goto("/sign-in");
  await page.getByRole("link", { name: "Forgot your password?" }).click();
  await expect(page.getByRole("heading", { name: "Forgot your password?" })).toBeVisible();
  await page.getByLabel("Email").fill(emailOf("Priya Shah"));
  await page.getByRole("button", { name: "Send link" }).click();
  await expect(page.getByRole("heading", { name: "Check your email" })).toBeVisible();

  let link: string | undefined;
  await expect(async () => {
    const emails: { to: string; text: string }[] = await (await request.get("/api/test/emails")).json();
    link = emails.find(({ to }) => to === emailOf("Priya Shah"))?.text.match(/http\S+#\S+/)?.[0];
    expect(link).toBeTruthy();
  }).toPass();
  await page.goto(link!);
  await page.getByLabel("New password", { exact: true }).fill("a brand new password");
  await page.getByLabel("Repeat the new password").fill("a brand new password");
  await page.getByRole("button", { name: "Change password" }).click();
  await expect(page.getByText("Your password was changed.")).toBeVisible();

  await signIn(page, "Priya Shah"); // the old password
  await expect(page.getByRole("alert")).toHaveText("Wrong email or password.");
  await signIn(page, "Priya Shah", "a brand new password");
  await expect(page.getByRole("heading", { name: "Welcome, Priya Shah" })).toBeVisible();
});

test("every page fits on a phone", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 700 });
  await register(page, "Tom Baker", "Oak Furniture");
  await uploadPolicy(page);
  await ask(page);
  for (const name of ["Overview", "Ask", "Documents", "People", "Dashboard", "Activity"]) {
    await goTo(page, name);
    const tooWide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    expect(tooWide, name).toBeLessThanOrEqual(0);
  }
});
