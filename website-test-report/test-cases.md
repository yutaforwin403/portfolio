# Test Cases – Sauce Demo (saucedemo.com)

**Tester:** Samet Işık
**Test date:** 2026-12-16
**Browser / OS:** Chrome 158.0.8127.37 / Windows 11 Pro 26H2
**Default test account:** `standard_user` / `secret_sauce` (public demo account shown on the login page)

**Status values:** Pass / Fail / Blocked

## Summary

| ID | Title | Status |
|----|-------|--------|
| TC-001 | Login with valid credentials | Pass |
| TC-002 | Login with locked-out user | Pass |
| TC-003 | Login with empty username and password | Pass |
| TC-004 | Login with empty password | Pass |
| TC-005 | Login with wrong password | Pass |
| TC-006 | Product list displays all products | Pass |
| TC-007 | Sort products by price (low to high) | Pass |
| TC-008 | Sort products by name (Z to A) | Pass |
| TC-009 | Open product detail page | Pass |
| TC-010 | Add products to cart | Pass |
| TC-011 | Remove product from cart | Pass |
| TC-012 | Checkout form validation (empty fields) | Pass |
| TC-013 | Complete checkout successfully | Pass |
| TC-014 | Logout | Pass |
| TC-015 | Basic mobile view | Pass |

---

## Login

### TC-001: Login with valid credentials

- **Preconditions:** Browser is open at https://www.saucedemo.com. User is logged out.
- **Steps:**
  1. Enter username `standard_user`.
  2. Enter password `secret_sauce`.
  3. Click **Login**.
- **Expected result:** User is redirected to the **Products** page (`/inventory.html`). Product list is visible.
- **Actual result:** As expected. Products page opened after login; product list is visible.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-001.png`

### TC-002: Login with locked-out user

- **Preconditions:** Login page is open.
- **Steps:**
  1. Enter username `locked_out_user`.
  2. Enter password `secret_sauce`.
  3. Click **Login**.
- **Expected result:** User stays on the login page. Error message is shown: "Epic sadface: Sorry, this user has been locked out."
- **Actual result:** As expected. User stayed on login page. Error shown: "Epic sadface: Sorry, this user has been locked out." Fields highlighted in red.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-002.png`

### TC-003: Login with empty username and password

- **Preconditions:** Login page is open. Both fields are empty.
- **Steps:**
  1. Leave username and password empty.
  2. Click **Login**.
- **Expected result:** User stays on the login page. Error message: "Epic sadface: Username is required". Fields are highlighted in red.
- **Actual result:** As expected. User stayed on login page. Error shown: "Epic sadface: Username is required". Both fields highlighted in red.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-003.png`

### TC-004: Login with empty password

- **Preconditions:** Login page is open.
- **Steps:**
  1. Enter username `standard_user`.
  2. Leave password empty.
  3. Click **Login**.
- **Expected result:** User stays on the login page. Error message: "Epic sadface: Password is required".
- **Actual result:** As expected. User stayed on login page. Error shown: "Epic sadface: Password is required".
- **Status:** Pass
- **Screenshot:** `screenshots/TC-004.png`

### TC-005: Login with wrong password

- **Preconditions:** Login page is open.
- **Steps:**
  1. Enter username `standard_user`.
  2. Enter password `wrong_password`.
  3. Click **Login**.
- **Expected result:** User stays on the login page. Error message: "Epic sadface: Username and password do not match any user in this service".
- **Actual result:** Functionally as expected. User stayed on login page. Error shown: "Epic sadface: Username and password do not match any user in this service". Minor UI issue: the 3-line message text is cut off at the top and bottom of the red box (see BUG-001).
- **Status:** Pass
- **Screenshot:** `screenshots/TC-005.png`

---

## Products

### TC-006: Product list displays all products

- **Preconditions:** Logged in as `standard_user`.
- **Steps:**
  1. Look at the Products page.
  2. Check each product card.
- **Expected result:** 6 products are shown. Each product has a correct image, name, description, price and an **Add to cart** button. No broken or duplicate images.
- **Actual result:** As expected. 6 products shown, each with image, name, description, price and Add to cart button. No broken images.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-001.png`

### TC-007: Sort products by price (low to high)

- **Preconditions:** Logged in as `standard_user`, on the Products page.
- **Steps:**
  1. Open the sort dropdown (top right).
  2. Select **Price (low to high)**.
- **Expected result:** Products are ordered from the lowest price to the highest price.
- **Actual result:** As expected. Order (left to right, top to bottom): $7.99, $9.99, $15.99, $15.99, $29.99, $49.99.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-007.png`

### TC-008: Sort products by name (Z to A)

- **Preconditions:** Logged in as `standard_user`, on the Products page.
- **Steps:**
  1. Open the sort dropdown.
  2. Select **Name (Z to A)**.
- **Expected result:** Products are ordered alphabetically in reverse (Z to A).
- **Actual result:** As expected. Order: Test.allTheThings() T-Shirt (Red), Sauce Labs Onesie, Fleece Jacket, Bolt T-Shirt, Bike Light, Backpack.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-008.png`

### TC-009: Open product detail page

- **Preconditions:** Logged in as `standard_user`, on the Products page.
- **Steps:**
  1. Click the name of any product (e.g. "Sauce Labs Backpack").
  2. Check the detail page.
  3. Click **Back to products**.
- **Expected result:** Detail page shows the same name, description, price and image as on the list. **Back to products** returns to the Products page.
- **Actual result:** As expected. Detail page shows same name, description, price ($29.99) and image as the list. "Back to products" returns to the Products page.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-009.png`

---

## Cart

### TC-010: Add products to cart

- **Preconditions:** Logged in as `standard_user`. Cart is empty.
- **Steps:**
  1. Click **Add to cart** on 2 different products.
  2. Check the cart icon (top right).
  3. Click the cart icon.
- **Expected result:** Buttons change to **Remove**. Cart badge shows **2**. Cart page lists both products with correct names and prices.
- **Actual result:** As expected. Buttons changed to Remove, cart badge shows 2. Cart page lists Sauce Labs Bolt T-Shirt ($15.99) and Sauce Labs Backpack ($29.99), qty 1 each.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-010a.png, screenshots/TC-010b.png`

### TC-011: Remove product from cart

- **Preconditions:** Logged in as `standard_user`. 2 products are in the cart (TC-010).
- **Steps:**
  1. Open the cart page.
  2. Click **Remove** on one product.
- **Expected result:** The product disappears from the cart. Cart badge shows **1**.
- **Actual result:** As expected. Sauce Labs Backpack removed from cart; only Bolt T-Shirt remains. Cart badge shows 1.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-011.png`

---

## Checkout

### TC-012: Checkout form validation (empty fields)

- **Preconditions:** Logged in as `standard_user`. At least 1 product in the cart.
- **Steps:**
  1. Open the cart and click **Checkout**.
  2. Leave all fields empty and click **Continue**.
  3. Fill only First Name and click **Continue**.
  4. Fill First Name and Last Name, leave Postal Code empty, click **Continue**.
- **Expected result:** Step 2: "Error: First Name is required". Step 3: "Error: Last Name is required". Step 4: "Error: Postal Code is required". User cannot continue until all fields are filled.
- **Actual result:** Functionally as expected. Step 2: "Error: First Name is required". Step 3: "Error: Last Name is required". Step 4: "Error: Postal Code is required". User could not continue. Minor UI issue: fields that are already filled are also marked red with an error icon (see BUG-002).
- **Status:** Pass
- **Screenshot:** `screenshots/TC-012a.png, screenshots/TC-012b.png, screenshots/TC-012c.png`

### TC-013: Complete checkout successfully

- **Preconditions:** Logged in as `standard_user`. At least 1 product in the cart.
- **Steps:**
  1. Open the cart and click **Checkout**.
  2. Enter First Name `Test`, Last Name `User`, Postal Code `12345`. Click **Continue**.
  3. On the overview page, check items, Item total, Tax and Total.
  4. Click **Finish**.
- **Expected result:** Overview shows the correct items. Total = Item total + Tax. After Finish, the page shows "Thank you for your order!" and the cart badge is gone.
- **Actual result:** As expected. Overview showed Sauce Labs Bolt T-Shirt; Item total $15.99 + Tax $1.28 = Total $17.27 (correct). After Finish: "Checkout: Complete!" page with "Thank you for your order!"; cart badge removed.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-013a.png, screenshots/TC-013b.png`

---

## Session and layout

### TC-014: Logout

- **Preconditions:** Logged in as `standard_user`.
- **Steps:**
  1. Click the menu button (☰, top left).
  2. Click **Logout**.
  3. Press the browser **Back** button, or open `https://www.saucedemo.com/inventory.html` directly.
- **Expected result:** User returns to the login page. After logout, the Products page cannot be opened without logging in again (an error message is shown).
- **Actual result:** As expected. Logout returned to login page. Opening /inventory.html directly showed "Epic sadface: You can only access '/inventory.html' when you are logged in." Same text clipping as BUG-001 observed.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-014.png`

### TC-015: Basic mobile view

- **Preconditions:** Chrome is open at https://www.saucedemo.com.
- **Steps:**
  1. Press **F12** to open DevTools, then **Ctrl+Shift+M** for device mode.
  2. Select **iPhone 16** from the Dimensions list.
  3. Log in as `standard_user`, scroll the product list, open the cart.
- **Expected result:** Login form, product list and cart fit the screen. No horizontal scrolling, no overlapping text or buttons. All buttons can be clicked.
- **Actual result:** As expected. On iPhone 16 emulation, product list shows one product per row, cart page fits the screen, buttons are full width and clickable, no horizontal scrolling or overlapping. Observation: large empty space between product description and price on product cards.
- **Status:** Pass
- **Screenshot:** `screenshots/TC-015a.png, screenshots/TC-015b.png`
