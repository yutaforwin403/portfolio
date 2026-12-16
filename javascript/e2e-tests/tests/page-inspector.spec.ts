import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

// Tests the analysis logic of the Chrome extension on real pages.
const analyzeSrc = readFileSync(fileURLToPath(new URL("../../page-inspector/analyze.js", import.meta.url)), "utf8");

type Report = { score: number; issues: { level: string; msg: string }[]; stats: { links: number } };

async function inspect(page: import("@playwright/test").Page, url: string): Promise<Report> {
  await page.goto(url);
  await page.addScriptTag({ content: analyzeSrc });
  return page.evaluate(() => (window as unknown as { analyzePage: () => Report }).analyzePage());
}

test.describe("Page Inspector analysis", () => {
  test.skip(({ isMobile }) => isMobile, "Logic test, one browser is enough");

  test("finds every planted problem on a messy page", async ({ page }) => {
    await page.route("**/messy.html", (r) =>
      r.fulfill({ body: readFileSync(fileURLToPath(new URL("../../page-inspector/tests/fixtures/messy-page.html", import.meta.url))), contentType: "text/html" }));
    const r = await inspect(page, "/messy.html");
    const msgs = r.issues.map((i) => i.msg).join("\n");
    for (const expected of ["Title is long", "Missing meta description", "2 <h1> headings", "skipped",
                            "without alt text", "broken image", "link(s) with no text", "without a label",
                            "Missing lang", "No viewport"]) {
      expect(msgs).toContain(expected);
    }
    expect(r.score).toBeLessThan(40);
  });

  test("gives a perfect score to the cafe landing page", async ({ page }) => {
    const r = await inspect(page, "/cafe-landing/index.html");
    expect(r.issues, JSON.stringify(r.issues)).toEqual([]);
    expect(r.score).toBe(100);
  });
});
