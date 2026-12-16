# End-to-End Test Suite (Playwright + TypeScript)

Automated browser tests for the demo websites in this portfolio, run on **desktop Chrome and a mobile device profile**.

![Test report](report-screenshot.png)

## Coverage — 37 tests
| Spec | What is tested |
| --- | --- |
| `cafe-landing.spec.ts` | title / h1 / meta, menu prices, nav scrolling, mobile hamburger menu, newsletter validation, links |
| `restaurant-menu.spec.ts` | category tabs, combined diet filters, search + empty state, order total and remove |
| `php-booking.spec.ts` | validation errors, form keeps input, successful booking, booked slot disabled, **HTML/XSS escaping**, admin login, confirm flow |
| `page-inspector.spec.ts` | the Chrome extension's analysis finds every planted problem and passes a clean page |

## Bugs these tests found (and were fixed)
1. **Admin table broken on mobile** – action buttons were covered by other cells, so "Confirm" could not be tapped. Fixed with a horizontally scrollable table.
2. **Logo link pointed to `#`** on the cafe page – flagged by the Page Inspector check. Fixed.

## Tech
Playwright Test · TypeScript (strict) · PHP built-in server started automatically (`webServer` in the config) · HTML report, screenshots and traces on failure

## Run
```bash
npm install
npx playwright install chromium   # first time only
npm test                          # runs all tests (PHP must be installed)
npm run report                    # opens the HTML report
```

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
