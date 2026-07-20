<?php
/**
 * Handles creation of a new publication (POST only).
 * Redirects back to index.php after processing.
 */
require_once 'config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: index.php');
    exit;
}

$titulo    = trim($_POST['titulo']    ?? '');
$contenido = trim($_POST['contenido'] ?? '');

if ($titulo === '' || $contenido === '') {
    header('Location: index.php');
    exit;
}

$conn = get_connection();

$stmt = $conn->prepare('INSERT INTO publicaciones (titulo, contenido) VALUES (?, ?)');
$stmt->bind_param('ss', $titulo, $contenido);
$stmt->execute();
$stmt->close();
$conn->close();

header('Location: index.php');
exit;
