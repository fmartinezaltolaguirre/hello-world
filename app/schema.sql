-- Schema for the publications application.
-- Run once after the database is provisioned.

CREATE DATABASE IF NOT EXISTS `publicaciones`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `publicaciones`;

CREATE TABLE IF NOT EXISTS `publicaciones` (
    `id`         INT          NOT NULL AUTO_INCREMENT,
    `titulo`     VARCHAR(255) NOT NULL,
    `contenido`  TEXT         NOT NULL,
    `creado_en`  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
