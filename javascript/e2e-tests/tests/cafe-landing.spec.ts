import { test, expect } from "@playwright/test";

test.describe("Cafe landing page", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/cafe-landing/index.html");
  });

  test("has the right title, one h1 and a meta description", async ({ page }) => {
    await expect(page).toHaveTitle(/Moss & Bean/);
    await expect(page.locator("h1")).toHaveCount(1);
    await expect(page.locator('meta[name="description"]')).toHaveAttribute("content", /coffee/i);
  });

  test("menu section lists four items with prices", async ({ page }) => {
    const cards = page.locator("#menu .card");
    await expect(cards).toHaveCount(4);
    for (const price of await cards.locator(".price").allTextContents()) {
      expect(price).toMatch(/^\$\d+\.\d{2}$/);
    }
  });

  test("navigation links scroll to their sections", async ({ page, isMobile }) => {
    if (isMobile) await page.getByRole("button", { name: "Open menu" }).click();
    await page.getByRole("link", { name: "Reviews" }).click();
    await expect(page.locator("#reviews")).toBeInViewport();
  });

  test("mobile menu opens and closes", async ({ page, isMobile }) => {
    test.skip(!isMobile, "Hamburger menu only exists on small screens");
    const toggle = page.getByRole("button", { name: "Open menu" });
    const links = page.locator("#nav-links");
    await expect(links).toBeHidden();
    await toggle.click();
    await expect(links).toBeVisible();
    await expect(toggle).toHaveAttribute("aria-expanded", "true");
    await links.getByRole("link", { name: "About" }).click();
    await expect(links).toBeHidden();
  });

  test("newsletter: rejects empty email, accepts a valid one", async ({ page }) => {
    const email = page.locator("#email");
    await page.getByRole("button", { name: "Subscribe" }).click();
    expect(await email.evaluate((el: HTMLInputElement) => el.validity.valid)).toBe(false);
    await email.fill("guest@example.com");
    await page.getByRole("button", { name: "Subscribe" }).click();
    await expect(page.getByText("Thanks! See you at the counter.")).toBeVisible();
  });

  test("every link has an href", async ({ page }) => {
    const hrefs = await page.locator("a").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    for (const href of hrefs) expect(href, "link without href").toBeTruthy();
  });
});
