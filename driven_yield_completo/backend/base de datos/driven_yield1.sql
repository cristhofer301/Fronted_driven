-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 19-03-2026 a las 04:15:58
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

create database 'driven_yield1'
SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `driven_yield1`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `administrador`
--

CREATE TABLE `administrador` (
  `id_admin` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `apellido` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `contrasena` varchar(255) NOT NULL,
  `token` varchar(100) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `administrador`
--

INSERT INTO `administrador` (`id_admin`, `nombre`, `apellido`, `email`, `contrasena`, `token`, `created_at`) VALUES
(1, 'Juan', 'Gamba', 'admin@driven.com', 'admin123', '1', '2026-03-18 12:47:04'),
(2, 'Duvan', 'Gonzales', 'soporte@driven.com', 'admin1234', '2', '2026-03-18 12:47:04');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `carrito`
--

CREATE TABLE `carrito` (
  `id_carrito` int(11) NOT NULL,
  `id_usuario` int(11) DEFAULT NULL,
  `id_producto` int(11) DEFAULT NULL,
  `cantidad` int(11) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `carrito`
--

INSERT INTO `carrito` (`id_carrito`, `id_usuario`, `id_producto`, `cantidad`, `created_at`) VALUES
(1, 1, 1, 2, '2026-03-18 12:47:04'),
(2, 1, 3, 1, '2026-03-18 12:47:04'),
(3, 2, 2, 1, '2026-03-18 12:47:04'),
(4, 3, 5, 1, '2026-03-18 12:47:04');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cita`
--

CREATE TABLE `cita` (
  `id_cita` int(11) NOT NULL,
  `fecha` date NOT NULL,
  `hora` time NOT NULL,
  `notas` text DEFAULT NULL,
  `monto` decimal(10,2) DEFAULT 0.00,
  `estado` enum('pendiente','confirmada','completada','cancelada') DEFAULT 'pendiente',
  `id_usuario` int(11) DEFAULT NULL,
  `id_vehiculo` int(11) DEFAULT NULL,
  `id_servicio` int(11) DEFAULT NULL,
  `id_mecanico` int(11) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `cita`
--

INSERT INTO `cita` (`id_cita`, `fecha`, `hora`, `notas`, `monto`, `estado`, `id_usuario`, `id_vehiculo`, `id_servicio`, `id_mecanico`, `created_at`) VALUES
(1, '2025-04-01', '09:00:00', 'Cliente solicita revisión urgente', 45000.00, 'pendiente', 1, 1, 1, 1, '2026-03-18 12:47:04'),
(2, '2025-04-02', '10:30:00', 'Segunda alineación del mes', 60000.00, 'confirmada', 2, 3, 2, 2, '2026-03-18 12:47:04'),
(3, '2025-04-03', '14:00:00', 'Revision de aire acondicionado', 35000.00, 'completada', 3, 4, 3, 3, '2026-03-18 12:47:04'),
(4, '2025-04-04', '08:00:00', 'Cambio de pastillas traseras', 80000.00, 'cancelada', 1, 2, 4, 1, '2026-03-18 12:47:04'),
(5, '2025-04-05', '11:00:00', 'Lavado con encerado incluido', 25000.00, 'pendiente', 2, 3, 5, 2, '2026-03-18 12:47:04');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `detalle_factura`
--

CREATE TABLE `detalle_factura` (
  `id_detalle` int(11) NOT NULL,
  `id_pedido` int(11) DEFAULT NULL,
  `id_producto` int(11) DEFAULT NULL,
  `cantidad` int(11) DEFAULT 1,
  `precio_unit` decimal(10,2) DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `detalle_factura`
--

INSERT INTO `detalle_factura` (`id_detalle`, `id_pedido`, `id_producto`, `cantidad`, `precio_unit`) VALUES
(1, 1, 1, 2, 25000.00),
(2, 1, 3, 1, 15000.00),
(3, 2, 2, 1, 15000.00),
(4, 3, 5, 1, 95000.00),
(5, 4, 3, 1, 45000.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `historial_cita`
--

CREATE TABLE `historial_cita` (
  `id_historial` int(11) NOT NULL,
  `id_cita` int(11) DEFAULT NULL,
  `estado_anterior` varchar(20) DEFAULT NULL,
  `estado_nuevo` varchar(20) DEFAULT NULL,
  `cambiado_por` varchar(100) DEFAULT NULL,
  `fecha_cambio` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `historial_cita`
--

INSERT INTO `historial_cita` (`id_historial`, `id_cita`, `estado_anterior`, `estado_nuevo`, `cambiado_por`, `fecha_cambio`) VALUES
(1, 2, 'pendiente', 'confirmada', 'admin@driven.com', '2026-03-18 12:47:04'),
(2, 3, 'pendiente', 'confirmada', 'admin@driven.com', '2026-03-18 12:47:04'),
(3, 3, 'confirmada', 'completada', 'soporte@driven.com', '2026-03-18 12:47:04'),
(4, 4, 'pendiente', 'cancelada', 'ana@email.com', '2026-03-18 12:47:04');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `mecanico`
--

CREATE TABLE `mecanico` (
  `id_mecanico` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `disponible` tinyint(1) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `mecanico`
--

INSERT INTO `mecanico` (`id_mecanico`, `nombre`, `disponible`) VALUES
(1, 'Carlos Pérez', 1),
(2, 'Juan Rodríguez', 1),
(3, 'Luis Martínez', 1),
(4, 'Andrés Gómez', 1),
(5, 'Ricardo Vargas', 0);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedido`
--

CREATE TABLE `pedido` (
  `id_pedido` int(11) NOT NULL,
  `id_usuario` int(11) DEFAULT NULL,
  `total` decimal(10,2) DEFAULT 0.00,
  `estado` enum('pendiente','pagado','cancelado') DEFAULT 'pendiente',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `pedido`
--

INSERT INTO `pedido` (`id_pedido`, `id_usuario`, `total`, `estado`, `created_at`) VALUES
(1, 1, 65000.00, 'pagado', '2026-03-18 12:47:04'),
(2, 2, 15000.00, 'pendiente', '2026-03-18 12:47:04'),
(3, 3, 95000.00, 'pagado', '2026-03-18 12:47:04'),
(4, 1, 45000.00, 'cancelado', '2026-03-18 12:47:04');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `producto`
--

CREATE TABLE `producto` (
  `id_producto` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `precio` decimal(10,2) DEFAULT 0.00,
  `stock` int(11) DEFAULT 0,
  `activo` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `producto`
--

INSERT INTO `producto` (`id_producto`, `nombre`, `descripcion`, `precio`, `stock`, `activo`, `created_at`) VALUES
(1, 'Aceite 5W-30', 'Aceite sintético para motor', 25000.00, 50, 1, '2026-03-18 12:47:04'),
(2, 'Filtro de aire', 'Filtro de aire universal', 15000.00, 30, 1, '2026-03-18 12:47:04'),
(3, 'Pastillas de freno', 'Kit pastillas delanteras y traseras', 45000.00, 20, 1, '2026-03-18 12:47:04'),
(4, 'Líquido refrigerante', 'Refrigerante concentrado 1L', 12000.00, 40, 1, '2026-03-18 12:47:04'),
(5, 'Batería 12V', 'Batería de alto rendimiento', 95000.00, 10, 1, '2026-03-18 12:47:04');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `servicio`
--

CREATE TABLE `servicio` (
  `id_servicio` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `categoria` varchar(50) DEFAULT NULL,
  `precio` decimal(10,2) DEFAULT 0.00,
  `duracion` varchar(50) DEFAULT NULL,
  `descripcion` text DEFAULT NULL,
  `imagen` varchar(500) DEFAULT NULL,
  `activo` tinyint(1) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `servicio`
--

INSERT INTO `servicio` (`id_servicio`, `nombre`, `categoria`, `precio`, `duracion`, `descripcion`, `imagen`, `activo`) VALUES
(1, 'Cambio de aceite', 'Mantenimiento', 45000.00, NULL, NULL, NULL, 1),
(2, 'Alineación y balanceo', 'Llantas', 60000.00, NULL, NULL, NULL, 1),
(3, 'Revisión general', 'Diagnóstico', 35000.00, NULL, NULL, NULL, 1),
(4, 'Cambio de frenos', 'Seguridad', 80000.00, NULL, NULL, NULL, 1),
(5, 'Lavado completo', 'Estética', 25000.00, NULL, NULL, NULL, 1),
(6, 'Cambio de batería', 'Eléctrico', 55000.00, NULL, NULL, NULL, 1),
(7, 'Diagnóstico electrónico', 'Diagnóstico', 40000.00, NULL, NULL, NULL, 1),
(8, 'Cambio de filtros', 'Mantenimiento', 30000.00, NULL, NULL, NULL, 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuario`
--

CREATE TABLE `usuario` (
  `id_usuario` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `username` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `contrasena` varchar(255) NOT NULL,
  `token` varchar(100) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuario`
--

INSERT INTO `usuario` (`id_usuario`, `nombre`, `username`, `email`, `telefono`, `contrasena`, `token`, `created_at`) VALUES
(1, 'Ana García', 'ana.garcia', 'ana@email.com', '3001234567', 'hashed_password_1', '1', '2026-03-18 12:47:04'),
(2, 'Pedro López', 'pedro.lopez', 'pedro@email.com', '3009876543', 'hashed_password_2', '2', '2026-03-18 12:47:04'),
(3, 'María Torres', 'maria.torres', 'maria@email.com', '3005554433', 'hashed_password_3', '3', '2026-03-18 12:47:04'),
(4, 'mateo', 'mateo606', 'mateo@gmail.com', '3114839267', 'a0ce84d37c3879f40a82a4cc54492f9122e39b9713605418e079c27e5d204171', NULL, '2026-03-19 03:10:07'),
(5, 'juan', 'pablo1234', 'juanpablo123@gmail.com', '321305478', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', NULL, '2026-03-19 03:12:15');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `vehiculo`
--

CREATE TABLE `vehiculo` (
  `id_vehiculo` int(11) NOT NULL,
  `marca` varchar(50) DEFAULT NULL,
  `modelo` varchar(50) DEFAULT NULL,
  `año` varchar(10) DEFAULT NULL,
  `color` varchar(30) DEFAULT NULL,
  `numero_de_placa` varchar(20) NOT NULL,
  `id_usuario` int(11) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `vehiculo`
--

INSERT INTO `vehiculo` (`id_vehiculo`, `marca`, `modelo`, `año`, `color`, `numero_de_placa`, `id_usuario`, `created_at`) VALUES
(1, 'Toyota', 'Corolla', '2020', 'Blanco', 'ABC-123', 1, '2026-03-18 12:47:04'),
(2, 'Chevrolet', 'Spark', '2018', 'Rojo', 'DEF-456', 1, '2026-03-18 12:47:04'),
(3, 'Mazda', 'CX-5', '2021', 'Gris', 'GHI-789', 2, '2026-03-18 12:47:04'),
(4, 'Ford', 'Explorer', '2019', 'Negro', 'JKL-012', 3, '2026-03-18 12:47:04');

-- --------------------------------------------------------

--
-- Estructura Stand-in para la vista `vista_citas`
-- (Véase abajo para la vista actual)
--
CREATE TABLE `vista_citas` (
`id_cita` int(11)
,`cliente` varchar(100)
,`cliente_email` varchar(100)
,`vehiculo` varchar(101)
,`placa` varchar(20)
,`servicio` varchar(100)
,`fecha` date
,`hora` time
,`notas` text
,`monto` decimal(10,2)
,`estado` enum('pendiente','confirmada','completada','cancelada')
,`mecanico` varchar(100)
);

-- --------------------------------------------------------

--
-- Estructura para la vista `vista_citas`
--
DROP TABLE IF EXISTS `vista_citas`;

CREATE ALGORITHM=UNDEFINED DEFINER=`root`@`localhost` SQL SECURITY DEFINER VIEW `vista_citas`  AS SELECT `c`.`id_cita` AS `id_cita`, concat(`u`.`nombre`) AS `cliente`, `u`.`email` AS `cliente_email`, concat(`v`.`marca`,' ',`v`.`modelo`) AS `vehiculo`, `v`.`numero_de_placa` AS `placa`, `s`.`nombre` AS `servicio`, `c`.`fecha` AS `fecha`, `c`.`hora` AS `hora`, `c`.`notas` AS `notas`, `c`.`monto` AS `monto`, `c`.`estado` AS `estado`, `m`.`nombre` AS `mecanico` FROM ((((`cita` `c` left join `usuario` `u` on(`c`.`id_usuario` = `u`.`id_usuario`)) left join `vehiculo` `v` on(`c`.`id_vehiculo` = `v`.`id_vehiculo`)) left join `servicio` `s` on(`c`.`id_servicio` = `s`.`id_servicio`)) left join `mecanico` `m` on(`c`.`id_mecanico` = `m`.`id_mecanico`)) ;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `administrador`
--
ALTER TABLE `administrador`
  ADD PRIMARY KEY (`id_admin`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indices de la tabla `carrito`
--
ALTER TABLE `carrito`
  ADD PRIMARY KEY (`id_carrito`),
  ADD KEY `id_usuario` (`id_usuario`),
  ADD KEY `id_producto` (`id_producto`);

--
-- Indices de la tabla `cita`
--
ALTER TABLE `cita`
  ADD PRIMARY KEY (`id_cita`),
  ADD KEY `id_usuario` (`id_usuario`),
  ADD KEY `id_vehiculo` (`id_vehiculo`),
  ADD KEY `id_servicio` (`id_servicio`),
  ADD KEY `id_mecanico` (`id_mecanico`);

--
-- Indices de la tabla `detalle_factura`
--
ALTER TABLE `detalle_factura`
  ADD PRIMARY KEY (`id_detalle`),
  ADD KEY `id_pedido` (`id_pedido`),
  ADD KEY `id_producto` (`id_producto`);

--
-- Indices de la tabla `historial_cita`
--
ALTER TABLE `historial_cita`
  ADD PRIMARY KEY (`id_historial`),
  ADD KEY `id_cita` (`id_cita`);

--
-- Indices de la tabla `mecanico`
--
ALTER TABLE `mecanico`
  ADD PRIMARY KEY (`id_mecanico`);

--
-- Indices de la tabla `pedido`
--
ALTER TABLE `pedido`
  ADD PRIMARY KEY (`id_pedido`),
  ADD KEY `id_usuario` (`id_usuario`);

--
-- Indices de la tabla `producto`
--
ALTER TABLE `producto`
  ADD PRIMARY KEY (`id_producto`);

--
-- Indices de la tabla `servicio`
--
ALTER TABLE `servicio`
  ADD PRIMARY KEY (`id_servicio`);

--
-- Indices de la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD PRIMARY KEY (`id_usuario`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indices de la tabla `vehiculo`
--
ALTER TABLE `vehiculo`
  ADD PRIMARY KEY (`id_vehiculo`),
  ADD KEY `id_usuario` (`id_usuario`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `administrador`
--
ALTER TABLE `administrador`
  MODIFY `id_admin` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `carrito`
--
ALTER TABLE `carrito`
  MODIFY `id_carrito` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `cita`
--
ALTER TABLE `cita`
  MODIFY `id_cita` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `detalle_factura`
--
ALTER TABLE `detalle_factura`
  MODIFY `id_detalle` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `historial_cita`
--
ALTER TABLE `historial_cita`
  MODIFY `id_historial` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `mecanico`
--
ALTER TABLE `mecanico`
  MODIFY `id_mecanico` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `pedido`
--
ALTER TABLE `pedido`
  MODIFY `id_pedido` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `producto`
--
ALTER TABLE `producto`
  MODIFY `id_producto` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `servicio`
--
ALTER TABLE `servicio`
  MODIFY `id_servicio` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT de la tabla `usuario`
--
ALTER TABLE `usuario`
  MODIFY `id_usuario` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `vehiculo`
--
ALTER TABLE `vehiculo`
  MODIFY `id_vehiculo` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `carrito`
--
ALTER TABLE `carrito`
  ADD CONSTRAINT `carrito_ibfk_1` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`),
  ADD CONSTRAINT `carrito_ibfk_2` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`);

--
-- Filtros para la tabla `cita`
--
ALTER TABLE `cita`
  ADD CONSTRAINT `cita_ibfk_1` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`),
  ADD CONSTRAINT `cita_ibfk_2` FOREIGN KEY (`id_vehiculo`) REFERENCES `vehiculo` (`id_vehiculo`),
  ADD CONSTRAINT `cita_ibfk_3` FOREIGN KEY (`id_servicio`) REFERENCES `servicio` (`id_servicio`),
  ADD CONSTRAINT `cita_ibfk_4` FOREIGN KEY (`id_mecanico`) REFERENCES `mecanico` (`id_mecanico`);

--
-- Filtros para la tabla `detalle_factura`
--
ALTER TABLE `detalle_factura`
  ADD CONSTRAINT `detalle_factura_ibfk_1` FOREIGN KEY (`id_pedido`) REFERENCES `pedido` (`id_pedido`),
  ADD CONSTRAINT `detalle_factura_ibfk_2` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`);

--
-- Filtros para la tabla `historial_cita`
--
ALTER TABLE `historial_cita`
  ADD CONSTRAINT `historial_cita_ibfk_1` FOREIGN KEY (`id_cita`) REFERENCES `cita` (`id_cita`);

--
-- Filtros para la tabla `pedido`
--
ALTER TABLE `pedido`
  ADD CONSTRAINT `pedido_ibfk_1` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`);

--
-- Filtros para la tabla `vehiculo`
--
ALTER TABLE `vehiculo`
  ADD CONSTRAINT `vehiculo_ibfk_1` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
