# Bug Report Template

Use one block per bug. Copy the template below for each new bug.

---

## Template

### BUG-XXX: [Short, clear title — what is wrong and where]

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-XXX |
| **Related test case** | TC-XXX |
| **Reported by** | Samet Işık |
| **Date** | YYYY-MM-DD |
| **Severity** | Critical / High / Medium / Low |
| **Priority** | High / Medium / Low |
| **Status** | Open |

**Environment**
- URL:
- Browser + version:
- OS:
- Device / screen size:
- Test account:

**Preconditions**
-

**Steps to reproduce**
1.
2.
3.

**Expected result**
-

**Actual result**
-

**Evidence**
- Screenshot: `screenshots/BUG-XXX.png`

**Notes**
- (Does it happen every time? Only with one user or browser?)

---

## Severity guide

| Severity | Meaning | Example |
|----------|---------|---------|
| **Critical** | Main function is broken, no workaround | User cannot complete checkout at all |
| **High** | Important function broken, hard workaround | Wrong product is added to cart |
| **Medium** | Function works partly or looks wrong | Sorting gives wrong order |
| **Low** | Cosmetic issue, typo, small layout problem | Misaligned button, wrong image |

---

## Bugs found during testing

_Add your real bugs here, using the template above._

### BUG-001: Login error message text is cut off when it wraps to 3 lines

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-001 |
| **Related test case** | TC-005 |
| **Reported by** | Samet Işık |
| **Date** | 2026-12-16 |
| **Severity** | Low |
| **Priority** | Low |
| **Status** | Open |

**Environment**
- URL: https://www.saucedemo.com
- Browser + version: Chrome 158.0.8127.37 (64-bit)
- OS: Windows 11 Pro 26H2
- Device / screen size: Desktop
- Test account: standard_user

**Preconditions**
- Login page is open.

**Steps to reproduce**
1. Enter username `standard_user`.
2. Enter a wrong password, e.g. `yanlis123`.
3. Click **Login**.

**Expected result**
- The full error message "Epic sadface: Username and password do not match any user in this service" is readable inside the red error box.

**Actual result**
- The message wraps to 3 lines. The top of the first line and the bottom of the last line are cut off by the red box, so part of the text is not readable.

**Evidence**
- Screenshot: `screenshots/BUG-001.png`

**Notes**
- Cosmetic only; login validation works correctly.
- The shorter 1–2 line messages (TC-002, TC-003, TC-004) display correctly.
- Also reproduced in TC-014: the 3-line message "You can only access '/inventory.html' when you are logged in." is clipped the same way (`screenshots/TC-014.png`).

### BUG-002: Checkout form marks correctly filled fields as invalid

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-002 |
| **Related test case** | TC-012 |
| **Reported by** | Samet Işık |
| **Date** | 2026-12-16 |
| **Severity** | Low |
| **Priority** | Low |
| **Status** | Open |

**Environment**
- URL: https://www.saucedemo.com/checkout-step-one.html
- Browser + version: Chrome 158.0.8127.37 (64-bit)
- OS: Windows 11 Pro 26H2
- Device / screen size: Desktop
- Test account: standard_user

**Preconditions**
- Logged in as `standard_user`, 1 product in the cart, on "Checkout: Your Information" page.

**Steps to reproduce**
1. Enter First Name `Test`.
2. Enter Last Name `User`.
3. Leave Zip/Postal Code empty.
4. Click **Continue**.

**Expected result**
- Only the empty Zip/Postal Code field is highlighted as invalid.

**Actual result**
- The error "Error: Postal Code is required" is shown correctly, but the already filled First Name and Last Name fields are also shown with a red underline and a red error icon. The user cannot easily see which field is the problem.

**Evidence**
- Screenshot: `screenshots/BUG-002.png`

**Notes**
- Usability issue only; validation logic works correctly.
- Same behaviour seen in step 3 of TC-012 (First Name filled, still marked red).

### BUG-003: All products show the same wrong image (dog photo) for problem_user

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-003 |
| **Related test case** | TC-006 (repeated with `problem_user`) |
| **Reported by** | Samet Işık |
| **Date** | 2026-12-16 |
| **Severity** | High |
| **Priority** | High |
| **Status** | Open |

**Environment**
- URL: https://www.saucedemo.com/inventory.html
- Browser + version: Chrome 158.0.8127.37 (64-bit)
- OS: Windows 11 Pro 26H2
- Device / screen size: Desktop
- Test account: problem_user

**Preconditions**
- Login page is open.

**Steps to reproduce**
1. Log in with `problem_user` / `secret_sauce`.
2. Look at the product images on the Products page.

**Expected result**
- Each product shows its own correct image (backpack, bike light, t-shirt, jacket, onesie, red t-shirt), as with `standard_user`.

**Actual result**
- All 6 products show the same photo of a dog holding a tennis ball. Customers cannot see what the product looks like.

**Evidence**
- Screenshot: `screenshots/BUG-003.png`
- Correct behaviour for comparison: `screenshots/TC-001.png` (standard_user)

**Notes**
- Happens every time with `problem_user`. Not seen with `standard_user`.

### BUG-004: Product sorting does not work for problem_user

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-004 |
| **Related test case** | TC-007 (repeated with `problem_user`) |
| **Reported by** | Samet Işık |
| **Date** | 2026-12-16 |
| **Severity** | Medium |
| **Priority** | Medium |
| **Status** | Open |

**Environment**
- URL: https://www.saucedemo.com/inventory.html
- Browser + version: Chrome 158.0.8127.37 (64-bit)
- OS: Windows 11 Pro 26H2
- Device / screen size: Desktop
- Test account: problem_user

**Preconditions**
- Logged in as `problem_user`, on the Products page.

**Steps to reproduce**
1. Open the sort dropdown (top right).
2. Select **Price (low to high)**.

**Expected result**
- Products are re-ordered from lowest to highest price ($7.99 first, $49.99 last). The dropdown shows "Price (low to high)".

**Actual result**
- Nothing changes. Products stay in Name (A to Z) order ($29.99 Backpack first) and the dropdown still shows "Name (A to Z)".

**Evidence**
- Screenshot: `screenshots/BUG-004.png` (dropdown open with "Price (low to high)" selected, list unchanged)
- Correct behaviour for comparison: `screenshots/TC-007.png` (standard_user)

**Notes**
- Sorting works correctly with `standard_user` (TC-007, TC-008).

### BUG-005: "Add to cart" does nothing for some products (problem_user)

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-005 |
| **Related test case** | TC-010 (repeated with `problem_user`) |
| **Reported by** | Samet Işık |
| **Date** | 2026-12-16 |
| **Severity** | High |
| **Priority** | High |
| **Status** | Open |

**Environment**
- URL: https://www.saucedemo.com/inventory.html
- Browser + version: Chrome 158.0.8127.37 (64-bit)
- OS: Windows 11 Pro 26H2
- Device / screen size: Desktop
- Test account: problem_user

**Preconditions**
- Logged in as `problem_user`, on the Products page.

**Steps to reproduce**
1. Click **Add to cart** on Sauce Labs Bolt T-Shirt.
2. Click **Add to cart** on Sauce Labs Fleece Jacket.
3. Click **Add to cart** on Test.allTheThings() T-Shirt (Red).

**Expected result**
- Each product is added to the cart, its button changes to **Remove** and the cart badge number goes up.

**Actual result**
- For these 3 products nothing happens: button stays "Add to cart" and the cart badge does not change. Other products (Backpack, Bike Light, Onesie) can be added normally.

**Evidence**
- Screenshot: `screenshots/BUG-005.png` (badge shows 3; Bolt T-Shirt, Fleece Jacket and Red T-Shirt still show "Add to cart")

**Notes**
- Customers cannot buy half of the products. Works correctly with `standard_user` (TC-010).

---

### BUG-006: "Remove" button on Products page does not remove items (problem_user)

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-006 |
| **Related test case** | TC-011 (repeated with `problem_user`) |
| **Reported by** | Samet Işık |
| **Date** | 2026-12-16 |
| **Severity** | High |
| **Priority** | High |
| **Status** | Open |

**Environment**
- URL: https://www.saucedemo.com/inventory.html
- Browser + version: Chrome 158.0.8127.37 (64-bit)
- OS: Windows 11 Pro 26H2
- Device / screen size: Desktop
- Test account: problem_user

**Preconditions**
- Logged in as `problem_user`. Backpack, Bike Light and Onesie are in the cart (badge shows 3).

**Steps to reproduce**
1. On the Products page, click **Remove** on Sauce Labs Backpack.
2. Click **Remove** on Sauce Labs Bike Light.
3. Click **Remove** on Sauce Labs Onesie.

**Expected result**
- The product is removed from the cart, the button changes back to **Add to cart** and the badge number goes down.

**Actual result**
- Nothing happens. Buttons stay "Remove" and the badge stays at 3.

**Evidence**
- Screenshot: `screenshots/BUG-005.png` (same screen, taken after clicking Remove)

**Notes**
- Customers cannot remove unwanted products from the Products page. Works correctly with `standard_user` (TC-011).

### BUG-007: Typing in Last Name overwrites First Name; Last Name stays empty (problem_user)

| Field | Value |
|-------|-------|
| **Bug ID** | BUG-007 |
| **Related test case** | TC-013 (repeated with `problem_user`) |
| **Reported by** | Samet Işık |
| **Date** | 2026-12-16 |
| **Severity** | Critical |
| **Priority** | High |
| **Status** | Open |

**Environment**
- URL: https://www.saucedemo.com/checkout-step-one.html
- Browser + version: Chrome 158.0.8127.37 (64-bit)
- OS: Windows 11 Pro 26H2
- Device / screen size: Desktop
- Test account: problem_user

**Preconditions**
- Logged in as `problem_user`, at least 1 product in the cart, on "Checkout: Your Information" page.

**Steps to reproduce**
1. Click First Name and type `Test`.
2. Click Last Name and type `User`.
3. Click Zip/Postal Code and type `12345`.

**Expected result**
- First Name = `Test`, Last Name = `User`, Postal Code = `12345`.

**Actual result**
- While typing in Last Name, each letter replaces the First Name value. At the end First Name shows only `r` (last letter of "User") and Last Name is empty. Postal Code is correct.
- Because Last Name cannot be filled, the user cannot complete checkout.

**Evidence**
- Screenshot: `screenshots/BUG-007.png`

**Notes**
- Blocks the purchase flow completely for this user. Works correctly with `standard_user` (TC-012, TC-013).
