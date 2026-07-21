<?php
/**
 * Database connection configuration.
 * Values are injected as environment variables by Azure App Service.
 */

define('DB_HOST', getenv('DB_HOST') ?: 'localhost');
define('DB_NAME', getenv('DB_NAME') ?: 'publicaciones');
define('DB_USER', getenv('DB_USER') ?: 'root');
define('DB_PASS', getenv('DB_PASS') ?: '');
define('DB_PORT', getenv('DB_PORT') ?: '3306');

/**
 * Returns an active MySQLi connection or terminates with an error.
 */
function get_connection(): mysqli {
    $conn = new mysqli(DB_HOST, DB_USER, DB_PASS, DB_NAME, (int) DB_PORT);

    if ($conn->connect_error) {
        http_response_code(503);
        die('Error de conexión a la base de datos: ' . $conn->connect_error);
    }

    $conn->set_charset('utf8mb4');
    return $conn;
}
