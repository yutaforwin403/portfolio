<?php
// Minimal test runner: php tests/run_tests.php
declare(strict_types=1);
require __DIR__ . '/../lib.php';

$passed = 0; $failed = 0;
function check(string $name, bool $ok): void {
    global $passed, $failed;
    $ok ? $passed++ : $failed++;
    echo ($ok ? "  ✓ " : "  ✗ ") . $name . PHP_EOL;
}

$good = ['name' => 'Ana Lima', 'email' => 'ana@example.com', 'phone' => '+1 555 123 4567',
         'service' => 'Haircut', 'day' => '2026-12-18', 'slot' => '10:00', 'note' => ''];
$today = '2026-12-16';

echo "Validation\n";
check('valid booking has no errors', validate_booking($good, $today) === []);
check('short name rejected', isset(validate_booking(['name' => 'A'] + $good, $today)['name']));
check('bad email rejected', isset(validate_booking(['email' => 'ana@'] + $good, $today)['email']));
check('short phone rejected', isset(validate_booking(['phone' => '123'] + $good, $today)['phone']));
check('unknown service rejected', isset(validate_booking(['service' => 'Massage'] + $good, $today)['service']));
check('past date rejected', isset(validate_booking(['day' => '2026-12-01'] + $good, $today)['day']));
check('Sunday rejected', isset(validate_booking(['day' => '2026-12-20'] + $good, $today)['day']));
check('invalid date rejected', isset(validate_booking(['day' => '2026-02-30'] + $good, $today)['day']));
check('unknown slot rejected', isset(validate_booking(['slot' => '13:00'] + $good, $today)['slot']));

echo "Database\n";
$pdo = db(':memory:');
$id = create_booking($pdo, $good);
check('booking saved', $id === 1);
check('slot now taken', taken_slots($pdo, '2026-12-18') === ['10:00']);
try { create_booking($pdo, $good); $dup = false; } catch (RuntimeException) { $dup = true; }
check('double booking blocked', $dup);
set_status($pdo, $id, 'cancelled');
check('cancelled slot is free again', taken_slots($pdo, '2026-12-18') === []);
check('cancelled slot can be rebooked', create_booking($pdo, $good) > 0);
try { set_status($pdo, $id, 'hacked'); $bad = false; } catch (InvalidArgumentException) { $bad = true; }
check('unknown status rejected', $bad);
check('HTML is escaped', e('<script>') === '&lt;script&gt;');

echo PHP_EOL . "$passed passed, $failed failed" . PHP_EOL;
exit($failed ? 1 : 0);
