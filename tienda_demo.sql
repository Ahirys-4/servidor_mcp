CREATE DATABASE IF NOT EXISTS tienda_demo;
USE tienda_demo;

CREATE TABLE IF NOT EXISTS clientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) NOT NULL,
    ciudad VARCHAR(50)
);

INSERT INTO clientes (nombre, correo, ciudad) VALUES
('Ana Torres',     'ana.torres@example.com',     'Puebla'),
('Luis Hernández',  'luis.hdz@example.com',       'CDMX'),
('María López',     'maria.lopez@example.com',    'Guadalajara'),
('Carlos Ramírez',  'carlos.ramirez@example.com', 'Puebla'),
('Sofía Jiménez',   'sofia.jimenez@example.com',  'Monterrey');

CREATE TABLE IF NOT EXISTS productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    precio DECIMAL(10,2) NOT NULL,
    stock INT DEFAULT 0
);

INSERT INTO productos (nombre, precio, stock) VALUES
('Laptop 15"',        12500.00, 8),
('Mouse inalámbrico',   250.50, 40),
('Teclado mecánico',    899.99, 15),
('Monitor 24"',        3200.00, 10),
('Audífonos Bluetooth', 650.00, 25);

CREATE TABLE IF NOT EXISTS pedidos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT NOT NULL,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL DEFAULT 1,
    fecha DATE NOT NULL,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

INSERT INTO pedidos (cliente_id, producto_id, cantidad, fecha) VALUES
(1, 1, 1, '2026-06-01'),
(2, 3, 2, '2026-06-03'),
(3, 2, 1, '2026-06-05'),
(4, 4, 1, '2026-06-08'),
(5, 5, 3, '2026-06-10'),
(1, 5, 1, '2026-06-12');
