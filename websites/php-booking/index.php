<?php
declare(strict_types=1);
session_start();
require __DIR__ . '/lib.php';

$pdo = db();
$errors = [];
$done = null;
$old = $_POST + ['day' => $_GET['day'] ?? date('Y-m-d', strtotime('+1 day')), 'service' => '', 'slot' => ''];
if (!DateTime::createFromFormat('Y-m-d', (string) $old['day'])) $old['day'] = date('Y-m-d', strtotime('+1 day'));

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!csrf_ok()) {
        $errors['form'] = 'Your session expired. Please try again.';
    } else {
        $errors = validate_booking($_POST);
        if (!$errors) {
            try {
                $id = create_booking($pdo, $_POST);
                $done = ['id' => $id] + $_POST;
            } catch (RuntimeException $ex) {
                $errors['slot'] = $ex->getMessage();
            }
        }
    }
}
$taken = taken_slots($pdo, $old['day']);
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Book an appointment – Sharp Studio</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="wrap">
  <header class="top">
    <div class="brand"><span class="mark">✂</span> Sharp Studio</div>
    <span class="pill">● Online booking</span>
  </header>

  <?php if ($done): ?>
    <section class="card success" data-testid="success">
      <h1>You're booked! ✓</h1>
      <p><strong><?= e($done['service']) ?></strong> on <strong><?= e(date('l, j F Y', strtotime($done['day']))) ?></strong> at <strong><?= e($done['slot']) ?></strong>.</p>
      <p class="muted">Booking #<?= (int) $done['id'] ?> · We'll confirm by email at <?= e($done['email']) ?>.</p>
      <a class="btn" href="index.php">Book another</a>
    </section>
  <?php else: ?>
  <div class="grid">
    <section class="card">
      <h1>Book an appointment</h1>
      <p class="muted">Pick a service and a free time. Takes 30 seconds.</p>
      <?php if (isset($errors['form'])): ?><p class="alert"><?= e($errors['form']) ?></p><?php endif; ?>

      <form method="post" novalidate>
        <input type="hidden" name="csrf" value="<?= e(csrf_token()) ?>">
        <label>Service</label>
        <div class="services">
          <?php foreach (SERVICES as $name => $price): ?>
            <label class="choice">
              <input type="radio" name="service" value="<?= e($name) ?>" <?= $old['service'] === $name ? 'checked' : '' ?>>
              <span><?= e($name) ?><small>$<?= $price ?></small></span>
            </label>
          <?php endforeach; ?>
        </div>
        <?php if (isset($errors['service'])): ?><p class="error"><?= e($errors['service']) ?></p><?php endif; ?>

        <div class="row">
          <div>
            <label for="day">Date</label>
            <input id="day" type="date" name="day" min="<?= date('Y-m-d') ?>" value="<?= e($old['day']) ?>"
                   onchange="location.href='?day='+this.value" >
            <?php if (isset($errors['day'])): ?><p class="error"><?= e($errors['day']) ?></p><?php endif; ?>
          </div>
        </div>

        <label>Time</label>
        <div class="slots">
          <?php foreach (SLOTS as $s): $busy = in_array($s, $taken, true); ?>
            <label class="choice slot <?= $busy ? 'busy' : '' ?>">
              <input type="radio" name="slot" value="<?= $s ?>" <?= $busy ? 'disabled' : '' ?> <?= $old['slot'] === $s ? 'checked' : '' ?>>
              <span><?= $s ?></span>
            </label>
          <?php endforeach; ?>
        </div>
        <?php if (isset($errors['slot'])): ?><p class="error"><?= e($errors['slot']) ?></p><?php endif; ?>

        <div class="row two">
          <div>
            <label for="name">Name</label>
            <input id="name" name="name" value="<?= e($old['name'] ?? '') ?>" autocomplete="name">
            <?php if (isset($errors['name'])): ?><p class="error"><?= e($errors['name']) ?></p><?php endif; ?>
          </div>
          <div>
            <label for="phone">Phone</label>
            <input id="phone" name="phone" value="<?= e($old['phone'] ?? '') ?>" autocomplete="tel">
            <?php if (isset($errors['phone'])): ?><p class="error"><?= e($errors['phone']) ?></p><?php endif; ?>
          </div>
        </div>
        <label for="email">Email</label>
        <input id="email" type="email" name="email" value="<?= e($old['email'] ?? '') ?>" autocomplete="email">
        <?php if (isset($errors['email'])): ?><p class="error"><?= e($errors['email']) ?></p><?php endif; ?>

        <label for="note">Note (optional)</label>
        <textarea id="note" name="note" rows="2"><?= e($old['note'] ?? '') ?></textarea>

        <button class="btn full" type="submit">Confirm booking</button>
      </form>
    </section>

    <aside class="card side">
      <h2>Opening hours</h2>
      <dl><dt>Mon – Sat</dt><dd>09:00 – 18:00</dd><dt>Sunday</dt><dd>Closed</dd></dl>
      <h2>Good to know</h2>
      <ul class="checks">
        <li>Free cancellation up to 2 hours before</li>
        <li>Card and cash accepted</li>
        <li>Grey slots are already booked</li>
      </ul>
    </aside>
  </div>
  <?php endif; ?>
  <footer class="muted foot">Demo project · PHP + SQLite · <a href="admin.php">Admin</a></footer>
</div>
</body>
</html>
