<?php
declare(strict_types=1);

/**
 * TaskySaaS - Flat-file single-file version
 * - JSON flat-file storage (users.json + tasks.json)
 * - Strong password hashing (Argon2id when available)
 * - Default credentials: username = lisa / password = testme
 * - Modern PHP 8+ practices
 */

session_start();

const DATA_DIR   = __DIR__ . '/data';
const USERS_FILE = DATA_DIR . '/users.json';
const TASKS_FILE = DATA_DIR . '/tasks.json';

// Ensure data directory and files exist, seed default user
if (!is_dir(DATA_DIR)) {
    mkdir(DATA_DIR, 0755, true);
}

function loadJson(string $file): array {
    if (!file_exists($file)) {
        return [];
    }
    $data = json_decode(file_get_contents($file), true);
    return is_array($data) ? $data : [];
}

function saveJson(string $file, array $data): void {
    $fp = fopen($file, 'c+');
    if ($fp === false) {
        throw new RuntimeException('Cannot open data file');
    }
    if (flock($fp, LOCK_EX)) {
        ftruncate($fp, 0);
        fwrite($fp, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE));
        fflush($fp);
        flock($fp, LOCK_UN);
    }
    fclose($fp);
}

function hashPassword(string $password): string {
    $algo = defined('PASSWORD_ARGON2ID') ? PASSWORD_ARGON2ID : PASSWORD_DEFAULT;
    return password_hash($password, $algo);
}

// Seed default user "lisa" / "testme" if users file is empty
$users = loadJson(USERS_FILE);
if (empty($users)) {
    $users = [
        [
            'id'       => 1,
            'username' => 'lisa',
            'password' => hashPassword('testme'),
        ]
    ];
    saveJson(USERS_FILE, $users);
}

$tasks = loadJson(TASKS_FILE);

// ---------- Auth helpers ----------
function isLoggedIn(): bool {
    return isset($_SESSION['user_id']);
}

function currentUserId(): ?int {
    return $_SESSION['user_id'] ?? null;
}

function currentUsername(): ?string {
    return $_SESSION['username'] ?? null;
}

function findUserByUsername(string $username): ?array {
    global $users;
    foreach ($users as $user) {
        if (strcasecmp($user['username'], $username) === 0) {
            return $user;
        }
    }
    return null;
}

function nextId(array $items): int {
    if (empty($items)) return 1;
    return max(array_column($items, 'id')) + 1;
}

// ---------- Request handling ----------
$action = $_POST['action'] ?? $_GET['action'] ?? '';
$message = '';

if ($action === 'register' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim($_POST['username'] ?? '');
    $password = $_POST['password'] ?? '';

    if ($username === '' || $password === '') {
        $message = 'All fields are required';
    } elseif (findUserByUsername($username)) {
        $message = 'Username already exists';
    } else {
        $users[] = [
            'id'       => nextId($users),
            'username' => $username,
            'password' => hashPassword($password),
        ];
        saveJson(USERS_FILE, $users);
        $message = 'Registration successful';
    }
}

if ($action === 'login' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim($_POST['username'] ?? '');
    $password = $_POST['password'] ?? '';

    if ($username === '' || $password === '') {
        $message = 'All fields are required';
    } else {
        $user = findUserByUsername($username);
        if ($user && password_verify($password, $user['password'])) {
            $_SESSION['user_id']  = $user['id'];
            $_SESSION['username'] = $user['username'];
            header('Location: ' . $_SERVER['PHP_SELF']);
            exit;
        }
        $message = 'Invalid username or password';
    }
}

if ($action === 'logout') {
    session_destroy();
    header('Location: ' . $_SERVER['PHP_SELF']);
    exit;
}

if ($action === 'add_task' && isLoggedIn() && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $taskText = trim($_POST['task'] ?? '');
    if ($taskText === '') {
        $message = 'Task cannot be empty';
    } else {
        $tasks[] = [
            'id'      => nextId($tasks),
            'user_id' => currentUserId(),
            'task'    => $taskText,
        ];
        saveJson(TASKS_FILE, $tasks);
        $message = 'Task added';
    }
}

if ($action === 'delete_task' && isLoggedIn() && isset($_GET['id'])) {
    $taskId = (int)$_GET['id'];
    $userId = currentUserId();
    $tasks = array_values(array_filter($tasks, function ($t) use ($taskId, $userId) {
        return !($t['id'] === $taskId && $t['user_id'] === $userId);
    }));
    saveJson(TASKS_FILE, $tasks);
    header('Location: ' . $_SERVER['PHP_SELF']);
    exit;
}

// Filter tasks for current user
$userTasks = [];
if (isLoggedIn()) {
    $uid = currentUserId();
    $userTasks = array_filter($tasks, fn($t) => $t['user_id'] === $uid);
}

// ---------- HTML output ----------
header('Content-Type: text/html; charset=utf-8');
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TaskySaaS – Flat File</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
        body { background: #f4f4f9; display: flex; justify-content: center; padding: 20px; min-height: 100vh; }
        .container { max-width: 640px; width: 100%; background: #fff; padding: 28px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,.08); }
        h1 { color: #222; margin-bottom: 8px; font-size: 1.8rem; }
        h2 { color: #444; margin: 20px 0 12px; font-size: 1.25rem; }
        p { margin: 8px 0; }
        .auth-box, .task-box { margin-top: 16px; }
        form { display: flex; flex-direction: column; gap: 12px; }
        input { padding: 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 16px; }
        button { padding: 12px; background: #007bff; color: #fff; border: none; border-radius: 6px; cursor: pointer; font-size: 16px; font-weight: 500; }
        button:hover { background: #0056b3; }
        .message { color: #d9534f; margin-top: 10px; font-weight: 500; }
        .success { color: #28a745; }
        ul#taskList { list-style: none; text-align: left; margin-top: 12px; }
        ul#taskList li { padding: 12px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
        ul#taskList li a { color: #d9534f; text-decoration: none; font-weight: 500; }
        ul#taskList li a:hover { text-decoration: underline; }
        .welcome { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
        .note { background: #f8f9fa; padding: 12px; border-radius: 6px; font-size: 0.9rem; color: #555; margin-top: 20px; }
        @media (max-width: 480px) { .container { padding: 16px; } input, button { font-size: 14px; } }
    </style>
</head>
<body>
<div class="container">
    <h1>TaskySaaS</h1>

    <?php if (!isLoggedIn()): ?>
        <p class="note">Default account: <strong>lisa</strong> / <strong>testme</strong></p>

        <div class="auth-box">
            <h2>Login</h2>
            <form method="POST">
                <input type="hidden" name="action" value="login">
                <input type="text" name="username" placeholder="Username" required autofocus>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Login</button>
            </form>
        </div>

        <div class="auth-box">
            <h2>Register</h2>
            <form method="POST">
                <input type="hidden" name="action" value="register">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Register</button>
            </form>
        </div>

        <?php if ($message): ?>
            <p class="message <?= str_contains($message, 'successful') ? 'success' : '' ?>"><?= htmlspecialchars($message) ?></p>
        <?php endif; ?>

    <?php else: ?>
        <div class="welcome">
            <p>Welcome, <strong><?= htmlspecialchars(currentUsername()) ?></strong>!</p>
            <a href="?action=logout">Logout</a>
        </div>

        <div class="task-box">
            <h2>Add Task</h2>
            <form method="POST">
                <input type="hidden" name="action" value="add_task">
                <input type="text" name="task" placeholder="Enter task" required>
                <button type="submit">Add Task</button>
            </form>

            <?php if ($message && $message !== 'Task added'): ?>
                <p class="message"><?= htmlspecialchars($message) ?></p>
            <?php endif; ?>

            <h2>Your Tasks</h2>
            <?php if (empty($userTasks)): ?>
                <p>No tasks yet.</p>
            <?php else: ?>
                <ul id="taskList">
                    <?php foreach ($userTasks as $task): ?>
                        <li>
                            <span><?= htmlspecialchars($task['task']) ?></span>
                            <a href="?action=delete_task&id=<?= (int)$task['id'] ?>"
                               onclick="return confirm('Delete this task?')">Delete</a>
                        </li>
                    <?php endforeach; ?>
                </ul>
            <?php endif; ?>
        </div>
    <?php endif; ?>
</div>
</body>
</html>
