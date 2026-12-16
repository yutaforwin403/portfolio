import { test, expect } from "@playwright/test";

test.describe("Restaurant menu", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/restaurant-menu/index.html");
  });

  test("shows all 12 dishes by default", async ({ page }) => {
    await expect(page.getByTestId("dish")).toHaveCount(12);
    await expect(page.locator("#count")).toHaveText("12 dishes");
  });

  test("category tabs filter the list", async ({ page }) => {
    await page.getByRole("tab", { name: "Pizza" }).click();
    await expect(page.getByTestId("dish")).toHaveCount(3);
    await expect(page.getByRole("tab", { name: "Pizza" })).toHaveAttribute("aria-selected", "true");
  });

  test("vegetarian + gluten-free filters combine", async ({ page }) => {
    await page.getByLabel("Vegetarian").check();
    await page.getByLabel("Gluten-free").check();
    const names = await page.getByTestId("dish").locator("h3").allTextContents();
    expect(names).toEqual(["Burrata & Heirloom Tomato", "Aubergine Parmigiana", "Fresh Mint Lemonade"]);
  });

  test("search is case-insensitive and shows an empty state", async ({ page }) => {
    await page.getByPlaceholder("Search dishes…").fill("TRUFFLE");
    await expect(page.getByTestId("dish")).toHaveCount(1);
    await page.getByPlaceholder("Search dishes…").fill("sushi");
    await expect(page.getByText("No dishes match your filters.")).toBeVisible();
    await expect(page.locator("#count")).toHaveText("0 dishes");
  });

  test("order total adds up and items can be removed", async ({ page }) => {
    await page.getByRole("button", { name: "Add Margherita" }).click();
    await page.getByRole("button", { name: "Add Margherita" }).click();
    await page.getByRole("button", { name: "Add Sea Bass Fillet" }).click();
    await expect(page.locator("#order-count")).toHaveText("3");
    await expect(page.locator("#order-total")).toHaveText("$50.00"); // 2 × 13 + 24
    await page.getByRole("button", { name: "Remove one Margherita" }).click();
    await expect(page.locator("#order-total")).toHaveText("$37.00");
  });
});
