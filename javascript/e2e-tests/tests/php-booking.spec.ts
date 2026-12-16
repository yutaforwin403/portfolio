import { test, expect, type Page } from "@playwright/test";

// Next Monday–Saturday date, so the test never lands on a Sunday or in the past.
function nextOpenDay(offset = 1): string {
  const d = new Date();
  d.setDate(d.getDate() + offset);
  if (d.getDay() === 0) d.setDate(d.getDate() + 1);
  return d.toISOString().slice(0, 10);
}

async function fillBooking(page: Page, day: string, slot: string, name = "Test User") {
  await page.goto(`/php-booking/index.php?day=${day}`);
  await page.locator("label.choice", { hasText: "Beard trim" }).click();
  await page.locator("label.slot", { hasText: slot }).click();
  await page.locator("#name").fill(name);
  await page.locator("#phone").fill("+1 555 010 2030");
  await page.locator("#email").fill("test.user@example.com");
}

test.describe("PHP booking app", () => {
  test.describe.configure({ mode: "serial" });
  // Each browser project books on its own day, so the runs don't block each other's slots.
  const dayFor = () => nextOpenDay(test.info().project.name === "mobile" ? 5 : 3);

  test("shows validation errors for an empty form", async ({ page }) => {
    await page.goto("/php-booking/index.php");
    await page.getByRole("button", { name: "Confirm booking" }).click();
    await expect(page.getByText("Please choose a service.")).toBeVisible();
    await expect(page.getByText("Please choose a time.")).toBeVisible();
    await expect(page.getByText("Please enter your name.")).toBeVisible();
    await expect(page.getByText("Please enter a valid email.")).toBeVisible();
  });

  test("keeps typed values after a validation error", async ({ page }) => {
    await page.goto("/php-booking/index.php");
    await page.locator("#name").fill("Ana Lima");
    await page.locator("#email").fill("not-an-email");
    await page.getByRole("button", { name: "Confirm booking" }).click();
    await expect(page.locator("#name")).toHaveValue("Ana Lima");
    await expect(page.locator("#email")).toHaveValue("not-an-email");
  });

  test("books a free slot", async ({ page }) => {
    const day = dayFor();
    await fillBooking(page, day, "15:00");
    await page.getByRole("button", { name: "Confirm booking" }).click();
    await expect(page.getByTestId("success")).toContainText("You're booked!");
    await expect(page.getByTestId("success")).toContainText("15:00");
  });

  test("a booked slot is shown as unavailable", async ({ page }) => {
    const day = dayFor();
    await page.goto(`/php-booking/index.php?day=${day}`);
    await expect(page.locator("label.slot", { hasText: "15:00" })).toHaveClass(/busy/);
    await expect(page.locator('input[name="slot"][value="15:00"]')).toBeDisabled();
  });

  test("HTML in the name is escaped, not executed", async ({ page }) => {
    const day = dayFor();
    await fillBooking(page, day, "16:00", "<b>Bold</b>");
    await page.getByRole("button", { name: "Confirm booking" }).click();
    await page.goto("/php-booking/admin.php");
    await page.locator("#password").fill("demo123");
    await page.getByRole("button", { name: "Log in" }).click();
    await expect(page.locator("tr", { hasText: day }).getByText("<b>Bold</b>")).toBeVisible();
    await expect(page.locator("td b")).toHaveCount(0);
  });

  test("admin: wrong password is rejected", async ({ page }) => {
    await page.goto("/php-booking/admin.php");
    await page.locator("#password").fill("wrong");
    await page.getByRole("button", { name: "Log in" }).click();
    await expect(page.getByText("Wrong password.")).toBeVisible();
  });

  test("admin: confirm a booking updates the counters", async ({ page }) => {
    const day = dayFor();
    await page.goto("/php-booking/admin.php");
    await page.locator("#password").fill("demo123");
    await page.getByRole("button", { name: "Log in" }).click();
    const row = page.locator("tr", { hasText: day }).filter({ hasText: "15:00" });
    await row.getByRole("button", { name: "Confirm" }).click();
    await expect(page.locator("tr", { hasText: day }).filter({ hasText: "15:00" }).locator(".status")).toHaveText("confirmed");
    await expect(page.locator(".kpi", { hasText: "CONFIRMED REVENUE" })).not.toContainText("$0");
  });
});
