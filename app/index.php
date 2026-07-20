<?php
/**
 * Main page: lists all publications and provides a form to create new ones.
 */
require_once 'config.php';

$conn = get_connection();

// Fetch all publications ordered by newest first.
$result = $conn->query('SELECT id, titulo, contenido, creado_en FROM publicaciones ORDER BY creado_en DESC');
$publicaciones = $result ? $result->fetch_all(MYSQLI_ASSOC) : [];

$conn->close();
?>
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Publicaciones</title>
    <style>
        *, *::before, *::after { box-sizing: border-box; }
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; background: #f5f5f5; color: #333; }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        h2 { color: #2c3e50; }
        form { background: #fff; padding: 20px; border-radius: 6px; box-shadow: 0 2px 4px rgba(0,0,0,.1); margin-bottom: 30px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input[type="text"], textarea { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; font-size: 14px; margin-bottom: 15px; }
        textarea { min-height: 100px; resize: vertical; }
        button[type="submit"] { background: #3498db; color: #fff; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; font-size: 15px; }
        button[type="submit"]:hover { background: #2980b9; }
        .publicacion { background: #fff; padding: 20px; border-radius: 6px; box-shadow: 0 2px 4px rgba(0,0,0,.1); margin-bottom: 15px; position: relative; }
        .publicacion h3 { margin: 0 0 8px; color: #2c3e50; }
        .publicacion p { margin: 0 0 10px; line-height: 1.5; }
        .meta { font-size: 12px; color: #999; }
        .btn-delete { position: absolute; top: 15px; right: 15px; background: #e74c3c; color: #fff; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-size: 13px; }
        .btn-delete:hover { background: #c0392b; }
        .empty { color: #999; font-style: italic; }
    </style>
</head>
<body>
    <h1>Publicaciones</h1>

    <h2>Nueva publicación</h2>
    <form action="create.php" method="POST">
        <label for="titulo">Título</label>
        <input type="text" id="titulo" name="titulo" required maxlength="255" placeholder="Título de la publicación" />

        <label for="contenido">Contenido</label>
        <textarea id="contenido" name="contenido" required placeholder="Escribe el contenido aquí..."></textarea>

        <button type="submit">Publicar</button>
    </form>

    <h2>Publicaciones recientes</h2>
    <?php if (empty($publicaciones)): ?>
        <p class="empty">No hay publicaciones todavía. ¡Sé el primero en publicar!</p>
    <?php else: ?>
        <?php foreach ($publicaciones as $pub): ?>
            <div class="publicacion">
                <h3><?= htmlspecialchars($pub['titulo'], ENT_QUOTES, 'UTF-8') ?></h3>
                <p><?= nl2br(htmlspecialchars($pub['contenido'], ENT_QUOTES, 'UTF-8')) ?></p>
                <span class="meta">Publicado el <?= htmlspecialchars($pub['creado_en'], ENT_QUOTES, 'UTF-8') ?></span>
                <form action="delete.php" method="POST" style="display:inline;">
                    <input type="hidden" name="id" value="<?= (int) $pub['id'] ?>" />
                    <button type="submit" class="btn-delete" onclick="return confirm('¿Eliminar esta publicación?')">Eliminar</button>
                </form>
            </div>
        <?php endforeach; ?>
    <?php endif; ?>
</body>
</html>
