# Page Inspector – Chrome Extension for Quick QA Checks

A Manifest V3 Chrome extension that checks the current page in one click and gives it a score out of 100.

![Popup](screenshot.png)

*(Screenshot: the extension's popup showing its real analysis of the test page in `tests/fixtures/messy-page.html`.)*

## What it checks
- **SEO:** title present and ≤ 60 chars, meta description, single `h1`, skipped heading levels
- **Accessibility:** images without `alt`, links without text, form fields without a label, `lang` attribute
- **Broken things:** broken images, empty or `#` links, missing viewport tag
- **Stats:** word count, reading time, links, images
- **Copy report** button to paste the results into a bug ticket

## Tech
JavaScript · Chrome Extensions API (Manifest V3, `activeTab` + `scripting` only — no access to other sites) · HTML/CSS

The popup builds the issue list with `textContent`, never `innerHTML`, so a page can't inject HTML into the extension.

## Install (developer mode)
1. Open `chrome://extensions` and turn on **Developer mode**
2. Click **Load unpacked** and select this folder
3. Open any website and click the extension icon

## Tests
The analysis logic is tested on a page with planted problems and on a clean page — see [`javascript/e2e-tests/tests/page-inspector.spec.ts`](../e2e-tests/tests/page-inspector.spec.ts).

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
