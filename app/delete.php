<?php
/**
 * Handles deletion of a publication (POST only).
 * Redirects back to index.php after processing.
 */
require_once 'config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: index.php');
    exit;
}

$id = (int) ($_POST['id'] ?? 0);

if ($id <= 0) {
    header('Location: index.php');
    exit;
}

$conn = get_connection();

$stmt = $conn->prepare('DELETE FROM publicaciones WHERE id = ?');
$stmt->bind_param('i', $id);
$stmt->execute();
$stmt->close();
$conn->close();

header('Location: index.php');
exit;
