# Manual Website Test Report – Sauce Demo

> **Personal demo project.** This is a portfolio sample, not client work.
> The site under test, [saucedemo.com](https://www.saucedemo.com), is a public practice website made for QA training.

## About

This project shows how I plan, run and document **manual functional testing** of a web shop.
It covers the main user flows of an e-commerce site: login, product list, product details, cart, checkout and logout, plus a basic mobile view check.

## What is included

| File | Content |
|------|---------|
| [test-cases.md](test-cases.md) | 15 manual test cases with steps, expected and actual results, status |
| [bug-report-template.md](bug-report-template.md) | Reusable bug report format, plus bugs found during testing |
| [screenshots/](screenshots/) | Evidence screenshots for test results and bugs |

## Scope

- **In scope:** login, product list and sorting, product details, cart, checkout form validation, order completion, logout, mobile layout (basic check)
- **Out of scope:** performance/load testing, security testing, payment processing, automated tests

## Test environment

- **Website:** https://www.saucedemo.com
- **Browser:** Google Chrome 158.0.8127.37 (64-bit)
- **OS:** Windows 11 Pro 26H2
- **Mobile view:** Chrome DevTools device emulation (iPhone 16)
- **Test accounts:** public demo accounts listed on the site's login page

## Summary of results

Tested on 2026-12-16 with `standard_user`.

| Total | Passed | Failed | Blocked |
|-------|--------|--------|---------|
| 15 | 15 | 0 | 0 |

**Bugs found:** 7 (see [bug-report-template.md](bug-report-template.md))

| ID | Title | Severity | User |
|----|-------|----------|------|
| BUG-001 | Login error message text is cut off when it wraps to 3 lines | Low | standard_user |
| BUG-002 | Checkout form marks correctly filled fields as invalid | Low | standard_user |
| BUG-003 | All products show the same wrong image | High | problem_user |
| BUG-004 | Product sorting does not work | Medium | problem_user |
| BUG-005 | "Add to cart" does nothing for some products | High | problem_user |
| BUG-006 | "Remove" button on Products page does not work | High | problem_user |
| BUG-007 | Typing in Last Name overwrites First Name; checkout blocked | Critical | problem_user |

The 15 test cases were run with `standard_user`. Key flows were then repeated with `problem_user` (a demo account with known defects) for exploratory bug hunting.

## Tools used

- Google Chrome + Chrome DevTools (device emulation)
- Windows Snipping Tool (screenshots)
- Markdown + GitHub for documentation

## Note on AI assistance

An AI assistant (Claude) helped me draft the structure and wording of these documents.
**I executed every test myself** in the browser and recorded the actual results, statuses and screenshots by hand.

## Author

**Samet Işık** — Manual QA / web testing, Python automation
