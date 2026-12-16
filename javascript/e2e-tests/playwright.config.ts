import { defineConfig, devices } from "@playwright/test";

// Serves the demo sites from ../../websites with PHP's built-in server
// (PHP is needed anyway for the booking app). Each run uses a fresh database.
const SITES = "../../websites";

export default defineConfig({
  testDir: "./tests",
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"], ["html", { open: "never" }]],
  use: {
    baseURL: "http://127.0.0.1:8090",
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
    // Optional: use an installed Chrome instead of `npx playwright install`
    launchOptions: process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {},
  },
  webServer: {
    command: `node -e "require('fs').rmSync('${SITES}/php-booking/data/bookings.sqlite',{force:true})" && php -S 127.0.0.1:8090 -t ${SITES}`,
    url: "http://127.0.0.1:8090/cafe-landing/index.html",
    reuseExistingServer: false,
  },
  projects: [
    { name: "desktop-chrome", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 7"] } },
  ],
});
