<?php
// Booking logic: database, validation and slots. No HTML here, so it can be tested.
declare(strict_types=1);

const SLOTS = ['09:00', '10:00', '11:00', '12:00', '14:00', '15:00', '16:00', '17:00'];
const SERVICES = ['Haircut' => 25, 'Beard trim' => 15, 'Haircut + Beard' => 35, 'Kids haircut' => 18];

function db(string $path = __DIR__ . '/data/bookings.sqlite'): PDO
{
    $pdo = new PDO('sqlite:' . $path);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    $pdo->exec('CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT NOT NULL,
        service TEXT NOT NULL, day TEXT NOT NULL, slot TEXT NOT NULL,
        note TEXT, status TEXT NOT NULL DEFAULT "pending",
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(day, slot))');
    return $pdo;
}

/** Returns an array of field => error message. Empty array = valid. */
function validate_booking(array $in, ?string $today = null): array
{
    $today ??= date('Y-m-d');
    $errors = [];
    $name = trim($in['name'] ?? '');
    if (mb_strlen($name) < 2) $errors['name'] = 'Please enter your name.';
    if (!filter_var(trim($in['email'] ?? ''), FILTER_VALIDATE_EMAIL)) $errors['email'] = 'Please enter a valid email.';
    $digits = preg_replace('/\D/', '', $in['phone'] ?? '');
    if (strlen($digits) < 7 || strlen($digits) > 15) $errors['phone'] = 'Please enter a valid phone number.';
    if (!array_key_exists($in['service'] ?? '', SERVICES)) $errors['service'] = 'Please choose a service.';

    $day = $in['day'] ?? '';
    $d = DateTime::createFromFormat('Y-m-d', $day);
    if (!$d || $d->format('Y-m-d') !== $day) {
        $errors['day'] = 'Please choose a date.';
    } elseif ($day < $today) {
        $errors['day'] = 'Date cannot be in the past.';
    } elseif ($d->format('N') === '7') {
        $errors['day'] = 'We are closed on Sundays.';
    }
    if (!in_array($in['slot'] ?? '', SLOTS, true)) $errors['slot'] = 'Please choose a time.';
    if (mb_strlen($in['note'] ?? '') > 500) $errors['note'] = 'Note is too long (max 500 characters).';
    return $errors;
}

function taken_slots(PDO $pdo, string $day): array
{
    $st = $pdo->prepare('SELECT slot FROM bookings WHERE day = ? AND status != "cancelled"');
    $st->execute([$day]);
    return $st->fetchAll(PDO::FETCH_COLUMN);
}

/** Saves a booking. Returns the new id, or throws RuntimeException if the slot is taken. */
function create_booking(PDO $pdo, array $in): int
{
    if (in_array($in['slot'], taken_slots($pdo, $in['day']), true)) {
        throw new RuntimeException('Sorry, this time was just booked. Please choose another.');
    }
    // A cancelled booking may still hold the UNIQUE(day, slot) row: free it first.
    $pdo->prepare('DELETE FROM bookings WHERE day = ? AND slot = ? AND status = "cancelled"')
        ->execute([$in['day'], $in['slot']]);
    $st = $pdo->prepare('INSERT INTO bookings (name, email, phone, service, day, slot, note)
                         VALUES (?, ?, ?, ?, ?, ?, ?)');
    $st->execute([trim($in['name']), strtolower(trim($in['email'])), trim($in['phone']),
                  $in['service'], $in['day'], $in['slot'], trim($in['note'] ?? '')]);
    return (int) $pdo->lastInsertId();
}

function set_status(PDO $pdo, int $id, string $status): void
{
    if (!in_array($status, ['pending', 'confirmed', 'cancelled'], true)) {
        throw new InvalidArgumentException('Unknown status');
    }
    $pdo->prepare('UPDATE bookings SET status = ? WHERE id = ?')->execute([$status, $id]);
}

function e(?string $s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
}

function csrf_token(): string
{
    if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(16));
    return $_SESSION['csrf'];
}

function csrf_ok(): bool
{
    return hash_equals($_SESSION['csrf'] ?? '', $_POST['csrf'] ?? '');
}
