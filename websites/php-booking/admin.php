<?php
declare(strict_types=1);
session_start();
require __DIR__ . '/lib.php';

// Demo login. In a real project set the ADMIN_PASSWORD environment variable.
$password = getenv('ADMIN_PASSWORD') ?: 'demo123';

if (isset($_POST['password'])) {
    if (csrf_ok() && hash_equals($password, $_POST['password'])) {
        session_regenerate_id(true);
        $_SESSION['admin'] = true;
    } else {
        $loginError = 'Wrong password.';
    }
}
if (isset($_GET['logout'])) {
    session_destroy();
    header('Location: admin.php');
    exit;
}

$pdo = db();
if (!empty($_SESSION['admin']) && isset($_POST['id'], $_POST['status']) && csrf_ok()) {
    set_status($pdo, (int) $_POST['id'], $_POST['status']);
}

$filter = $_GET['status'] ?? 'all';
$sql = 'SELECT * FROM bookings' . ($filter !== 'all' ? ' WHERE status = :s' : '') . ' ORDER BY day, slot';
$st = $pdo->prepare($sql);
$filter !== 'all' ? $st->execute([':s' => $filter]) : $st->execute();
$rows = !empty($_SESSION['admin']) ? $st->fetchAll(PDO::FETCH_ASSOC) : [];
$counts = $pdo->query('SELECT status, COUNT(*) FROM bookings GROUP BY status')->fetchAll(PDO::FETCH_KEY_PAIR);
$revenue = 0;
foreach ($pdo->query('SELECT service FROM bookings WHERE status = "confirmed"') as $r) $revenue += SERVICES[$r['service']] ?? 0;
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Admin – Sharp Studio</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="wrap wide">
  <header class="top">
    <div class="brand"><span class="mark">✂</span> Sharp Studio <span class="muted">/ Admin</span></div>
    <?php if (!empty($_SESSION['admin'])): ?><a class="btn ghost" href="?logout=1">Log out</a><?php endif; ?>
  </header>

<?php if (empty($_SESSION['admin'])): ?>
  <section class="card narrow">
    <h1>Admin login</h1>
    <?php if (!empty($loginError)): ?><p class="alert"><?= e($loginError) ?></p><?php endif; ?>
    <form method="post">
      <input type="hidden" name="csrf" value="<?= e(csrf_token()) ?>">
      <label for="password">Password</label>
      <input id="password" type="password" name="password" autofocus>
      <button class="btn full" type="submit">Log in</button>
    </form>
  </section>
<?php else: ?>
  <div class="kpis">
    <div class="card kpi"><span>PENDING</span><strong class="warn"><?= (int) ($counts['pending'] ?? 0) ?></strong></div>
    <div class="card kpi"><span>CONFIRMED</span><strong class="ok"><?= (int) ($counts['confirmed'] ?? 0) ?></strong></div>
    <div class="card kpi"><span>CANCELLED</span><strong class="bad"><?= (int) ($counts['cancelled'] ?? 0) ?></strong></div>
    <div class="card kpi"><span>CONFIRMED REVENUE</span><strong class="ok">$<?= $revenue ?></strong></div>
  </div>

  <section class="card">
    <div class="table-head">
      <h1>Bookings</h1>
      <nav class="tabs">
        <?php foreach (['all', 'pending', 'confirmed', 'cancelled'] as $f): ?>
          <a href="?status=<?= $f ?>" class="<?= $filter === $f ? 'active' : '' ?>"><?= ucfirst($f) ?></a>
        <?php endforeach; ?>
      </nav>
    </div>
    <div class="table-wrap"><table>
      <thead><tr><th>Date</th><th>Time</th><th>Client</th><th>Service</th><th>Status</th><th></th></tr></thead>
      <tbody>
      <?php foreach ($rows as $r): ?>
        <tr>
          <td class="mono"><?= e($r['day']) ?></td>
          <td class="mono"><?= e($r['slot']) ?></td>
          <td><strong><?= e($r['name']) ?></strong><br><span class="muted small"><?= e($r['email']) ?> · <?= e($r['phone']) ?></span></td>
          <td><?= e($r['service']) ?></td>
          <td><span class="status <?= e($r['status']) ?>"><?= e($r['status']) ?></span></td>
          <td><div class="actions">
            <?php foreach (['confirmed' => 'Confirm', 'cancelled' => 'Cancel'] as $s => $label): if ($r['status'] === $s) continue; ?>
              <form method="post">
                <input type="hidden" name="csrf" value="<?= e(csrf_token()) ?>">
                <input type="hidden" name="id" value="<?= (int) $r['id'] ?>">
                <button name="status" value="<?= $s ?>" class="btn small <?= $s === 'cancelled' ? 'danger' : '' ?>"><?= $label ?></button>
              </form>
            <?php endforeach; ?>
          </div></td>
        </tr>
      <?php endforeach; ?>
      <?php if (!$rows): ?><tr><td colspan="6" class="muted">No bookings yet.</td></tr><?php endif; ?>
      </tbody>
    </table></div>
  </section>
<?php endif; ?>
</div>
</body>
</html>
