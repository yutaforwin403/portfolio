# Appointment Booking System (PHP + SQLite)

An online booking page for a small business (demo: a barber studio) with an admin panel to confirm or cancel appointments.

| Booking form (with validation) | Admin panel |
| --- | --- |
| ![Booking](screenshot-booking.png) | ![Admin](screenshot-admin.png) |

## Features
**Customers**
- Choose service, date and a free time slot; booked slots are shown as unavailable
- Server-side validation with friendly messages; typed values are kept after an error
- Blocks past dates, Sundays and double bookings

**Admin** (`admin.php`)
- Password login, list of all bookings with filters (pending / confirmed / cancelled)
- Confirm or cancel with one click; counters and confirmed revenue at the top

**Security**
- Prepared statements (no SQL injection), all output escaped (no XSS)
- CSRF tokens on every form, session regeneration on login
- Admin password from the `ADMIN_PASSWORD` environment variable (demo default: `demo123`)

## Tech
PHP 8 · SQLite (PDO) · HTML/CSS · no framework

## Run
```bash
php -S localhost:8000
# open http://localhost:8000/index.php  and  http://localhost:8000/admin.php
```

## Tests
```bash
php tests/run_tests.php      # 16 unit tests for validation and booking rules
```
Browser tests (desktop + mobile) are in [`javascript/e2e-tests`](../../javascript/e2e-tests/).

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
