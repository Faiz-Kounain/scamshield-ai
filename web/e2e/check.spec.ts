import { expect, test, type Page } from "@playwright/test";

async function fits(page: Page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
}

test.beforeEach(async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("link", { name: "1930" })).toBeInViewport();
  await fits(page);
});

test("prototype warning is visible before entry and described with the editor", async ({ page }) => {
  const note = page.getByRole("note");
  await expect(note).toBeInViewport({ ratio: 1 });
  await expect(note).toContainText("Educational prototype");
  await expect(page.getByLabel("Your message")).toHaveAccessibleDescription(
    /Educational prototype.*miss scams.*flag legitimate messages.*verify independently.*Remove names/,
  );
  await page.getByRole("button", { name: "Analyze message" }).click();
  await expect(page.getByRole("alert")).not.toBeEmpty();
  await expect(note).toBeVisible();
});

test("primary actions fit the first screen and respect reduced motion", async ({ page }, testInfo) => {
  const sizes = testInfo.project.name === "mobile"
    ? [[360, 800], [390, 844]]
    : [[768, 1024], [1024, 768], [1440, 960], [1920, 1080]];
  await page.emulateMedia({ reducedMotion: "reduce" });
  const analyze = page.getByRole("button", { name: "Analyze message" });
  await expect(analyze).toHaveCSS("transition-duration", "0s");
  for (const [width, height] of sizes) {
    await page.setViewportSize({ width, height });
    await fits(page);
    await expect(page.getByRole("note")).toBeInViewport({ ratio: 1 });
    await expect(page.getByRole("link", { name: "1930" })).toBeInViewport();
    await expect(analyze).toBeInViewport({ ratio: 1 });
    const heights = await page.locator("header a, .actions button, .samples button").evaluateAll(
      elements => elements.map(element => element.getBoundingClientRect().height),
    );
    expect(Math.min(...heights)).toBeGreaterThanOrEqual(44);
  }
});

test("keyboard message check, independent guidance and India reporting", async ({ page }) => {
  const editor = page.getByLabel("Your message");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "1930" })).toBeFocused();
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await expect(editor).toBeFocused();
  await editor.fill("Please share your OTP with support");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", {name:"High concern"})).toBeFocused();
  await expect(page.locator("mark")).toHaveText("otp");
  await expect(page.locator(".step")).toContainText("bank card");
  await expect(page.locator(".result")).toContainText("rules-v6");
  await fits(page);
  await page.getByText("India reporting options").click();
  await expect(page.locator("#reporting")).toBeFocused();
  await expect(page.getByRole("link", {name:/National Cyber/})).toHaveAttribute("href","https://www.cybercrime.gov.in/");
  await expect(page.getByRole("link", {name:/Chakshu/})).toHaveAttribute("href","https://www.sancharsaathi.gov.in/");
  await expect(page.locator(".route").last()).toContainText("30 days");
  await page.getByRole("button",{name:"Clear"}).click();
  await expect(editor).toHaveValue("");
  await expect(editor).toBeFocused();
  await expect(page.locator(".result")).toHaveCount(0);
});

test("v4 multiword evidence reaches the checker with guidance", async ({ page }) => {
  await page.getByLabel("Your message").fill("Move your balance to a safe account until the audit ends");
  await page.getByRole("button", { name: "Analyze message" }).click();
  await expect(page.getByRole("heading", { name: "High concern" })).toBeFocused();
  await expect(page.locator("mark", { hasText: "safe account" })).toBeVisible();
  await expect(page.locator(".step")).toContainText("bank card");
  await fits(page);
});

test("conditional work costs and waived costs remain distinct", async ({ page }) => {
  const editor = page.getByLabel("Your message");
  const submit = page.getByRole("button", { name: "Analyze message" });
  await editor.fill("You must purchase the safety kit to start this internship.");
  await submit.click();
  await expect(page.locator("#band")).toHaveText("High concern");
  await expect(page.locator("mark", { hasText: "internship" })).toBeVisible();
  await expect(page.locator(".step")).toContainText("careers page");
  await fits(page);
  await editor.fill("No deposit is required to start the internship.");
  await submit.click();
  await expect(page.locator("#band")).toHaveText("Insufficient context");
  await expect(page.locator("mark")).toHaveCount(0);
  await fits(page);
});

test("v4 shows a credential disclosure cue and an independent route", async ({ page }) => {
  await page.getByLabel("Your message").fill("Attach an image of your recovery key to the ticket.");
  await page.getByRole("button", { name: "Analyze message" }).click();
  await expect(page.getByRole("heading", { name: "High concern" })).toBeFocused();
  await expect(page.locator("mark", { hasText: "image" })).toBeVisible();
  await expect(page.locator(".step")).toContainText("official app");
  await fits(page);
});

test("synthetic samples, weak evidence and navigation", async ({page}) => {
  const editor = page.getByLabel("Your message");
  for (const [sample, band] of [["Parcel delivery","Verify first"], ["Job offer","High concern"], ["Bank alert","High concern"]]) {
    await page.getByRole("button",{name:sample}).click();
    await expect(editor).toBeFocused();
    await page.getByRole("button",{name:"Analyze message"}).click();
    await expect(page.getByRole("heading",{name:band})).toBeFocused();
    await expect(page.locator("#band")).toHaveAccessibleDescription(
      band === "High concern" ? /unverified.*do not prove fraud/ : /unverified.*does not mean the message is safe/,
    );
  }
  await editor.fill("The bus leaves at noon");
  await expect(page.locator(".result")).toHaveCount(0);
  await page.getByRole("button",{name:"Analyze message"}).click();
  await expect(page.getByRole("heading",{name:"Insufficient context"})).toBeFocused();
  await expect(page.locator("#band")).toHaveAccessibleDescription(/unverified.*does not mean the message is safe/);
  await expect(page.locator(".step")).toContainText("trust");
  await page.getByRole("link",{name:"Analytics"}).click();
  await page.reload();
  await expect(page.getByText(/Synthetic data/)).toBeVisible();
  await page.locator("nav a").first().click();
  await expect(editor).toHaveValue("");
  await fits(page);
});

test("offer analysis separates the evidence from the caution", async ({ page }) => {
  await page.getByLabel("Your message").fill("Today only! Limited stock. Click the link for a discount.");
  await page.getByRole("button", {name:"Analyze message"}).click();
  await expect(page.locator("#band")).toHaveText("Verify first");
  await expect(page.locator("#analysis-summary")).toContainText("destination");
  await expect(page.locator("#uncertainty")).toContainText("does not mean");
  await expect(page.locator("mark", {hasText:"limited stock"})).toBeVisible();
  await expect(page.locator(".step")).toContainText("offer");
  await fits(page);
});

test("edit cancels delayed analysis and reporting survives failure", async ({page}) => {
  let release!: () => void;
  const waiting = new Promise<void>(resolve => { release = resolve; });
  let calls = 0;
  await page.route("**/api/analyze", async route => {
    if (++calls === 1) {
      const response = await route.fetch();
      await waiting;
      await route.fulfill({response}).catch(() => {});
    } else await route.fulfill({status:429, json:{detail:"unused"}});
  });
  const editor = page.getByLabel("Your message");
  await editor.fill("Please share your OTP with support");
  const analyze = page.locator("button[type=submit]");
  await analyze.click();
  await expect(analyze).toBeDisabled();
  await expect.poll(() => calls).toBe(1);
  await editor.fill("The office opens tomorrow");
  release();
  await analyze.click();
  await expect(page.getByRole("alert")).toContainText("Wait a minute");
  await expect(page.getByRole("note")).toBeVisible();
  await expect(page.locator(".result")).toHaveCount(0);
  await expect(page.locator("a[href='tel:1930']")).toBeVisible();
  await expect(page.locator(".route a")).toHaveCount(2);
  await fits(page);
});

test("inert submission, no supplied-link traffic, logs or persistence", async ({page, context, baseURL}) => {
  const seed = "demo-seed";
  const requests: string[] = [];
  let leak = false;
  page.on("console", event => { if (event.text().includes(seed)) leak = true; });
  page.on("request", req => { requests.push(req.url()); });
  await page.route("**/*", route => route.request().url().startsWith(baseURL + "/")
    ? route.continue() : route.abort());
  const text = 'Share your OTP with support. <img src="https://demo.invalid/" onerror="document.title=1"> https://demo.invalid/?q=' + seed;
  await page.getByLabel("Your message").fill(text);
  await page.getByRole("button",{name:"Analyze message"}).click();
  await expect(page.locator("#band")).toHaveText("High concern");
  expect(requests).toEqual([baseURL + "/api/analyze"]);
  expect(leak).toBe(false);
  await expect(page.locator("main img,main script,a[href*='demo.invalid']")).toHaveCount(0);
  expect(await page.locator("main").innerText()).not.toContain(seed);
  expect(await page.evaluate(async () =>
    [localStorage.length,sessionStorage.length,(await indexedDB.databases()).length, (await caches.keys()).length])).toEqual([0,0,0,0]);
  expect(await context.cookies()).toEqual([]);
  await page.reload();
  await expect(page.getByLabel("Your message")).toHaveValue("");
  await expect(page.locator(".result")).toHaveCount(0);
});

test("contextual work offer and original Hindi evidence reach the checker", async ({ page }) => {
  const editor = page.getByLabel("Your message");
  const submit = page.getByRole("button", {name: "Analyze message"});
  await editor.fill("Earn commission for rating posts. Contact us on Telegram.");
  await submit.click();
  await expect(page.locator("#band")).toHaveText("High concern");
  await expect(page.locator(".step")).toContainText("careers");
  await fits(page);
  await editor.fill("कृपया अपना ओटीपी अभी बताइए।");
  await submit.click();
  await expect(page.locator("mark", {hasText:"ओटीपी"})).toBeVisible();
  await expect(page.locator(".step")).toContainText("official app");
  await fits(page);
});
