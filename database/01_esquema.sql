-- =====================================================================
--  VERA ATELIER · Base de datos (MySQL 8 / MariaDB 10.4+)
--  Sitio web comercial + ERP (12 módulos, 5 perfiles internos y cliente)
--  Importar PRIMERO este archivo y DESPUÉS 02_datos.sql
-- =====================================================================
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;
DROP DATABASE IF EXISTS vera_atelier;
CREATE DATABASE vera_atelier CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE vera_atelier;
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- 1. Usuarios, permisos y clientes
-- ---------------------------------------------------------------------
CREATE TABLE usuarios (                       -- personal interno y clientes (una sola tabla de acceso)
  id_usuario      INT AUTO_INCREMENT PRIMARY KEY,
  nombre          VARCHAR(100) NOT NULL,
  apellidos       VARCHAR(100) NOT NULL,
  correo          VARCHAR(120) NOT NULL UNIQUE,
  password_hash   VARCHAR(255) NOT NULL,
  telefono        VARCHAR(20)  NULL,
  tipo_usuario    ENUM('Administrador','Almacenista','Produccion','Ventas','Atencion','Cliente') NOT NULL,
  estado          TINYINT(1)   NOT NULL DEFAULT 1,          -- 1 activo, 0 baja lógica
  fecha_registro  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE permisos (                       -- qué módulos del ERP ve cada perfil (editable por el Administrador)
  id_permiso    INT AUTO_INCREMENT PRIMARY KEY,
  tipo_usuario  ENUM('Administrador','Almacenista','Produccion','Ventas','Atencion') NOT NULL,
  modulo        VARCHAR(40) NOT NULL,
  UNIQUE KEY uq_permiso (tipo_usuario, modulo)
) ENGINE=InnoDB;

CREATE TABLE clientes (                       -- datos de compra del usuario tipo Cliente
  id_cliente          INT AUTO_INCREMENT PRIMARY KEY,
  id_usuario          INT NOT NULL UNIQUE,
  nombre              VARCHAR(100) NOT NULL,
  apellidos           VARCHAR(100) NOT NULL,
  correo_electronico  VARCHAR(120) NOT NULL,
  telefono            VARCHAR(20)  NULL,
  direccion           VARCHAR(255) NULL,
  ciudad              VARCHAR(100) NULL DEFAULT 'León',
  codigo_postal       VARCHAR(10)  NULL,
  CONSTRAINT fk_clientes_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 2. Catálogo, materia prima y recetas
-- ---------------------------------------------------------------------
CREATE TABLE productos (                      -- arreglos que se venden (un SKU por color)
  id_producto      INT AUTO_INCREMENT PRIMARY KEY,
  SKU              VARCHAR(50)  NOT NULL UNIQUE,
  nombre_producto  VARCHAR(120) NOT NULL,
  descripcion      TEXT NULL,
  categoria        VARCHAR(80)  NOT NULL,                     -- Ramos, Canastas, Lámparas
  color            VARCHAR(50)  NULL,
  precio           DECIMAL(10,2) NOT NULL,
  imagen           VARCHAR(255) NULL,                         -- ruta de la foto (public/productos/...)
  contenido        VARCHAR(255) NULL,                         -- "12 rosas eternas · papel coreano · moño"
  tiempo_elaboracion_horas INT NOT NULL DEFAULT 24,
  destacado        TINYINT(1) NOT NULL DEFAULT 0,
  estado           TINYINT(1) NOT NULL DEFAULT 1,
  fecha_registro   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT chk_producto_precio CHECK (precio > 0)
) ENGINE=InnoDB;

CREATE TABLE proveedores (
  id_proveedor       INT AUTO_INCREMENT PRIMARY KEY,
  nombre_empresa     VARCHAR(120) NOT NULL,
  contacto           VARCHAR(100) NULL,
  telefono           VARCHAR(30)  NULL,
  correo             VARCHAR(120) NULL,
  direccion          VARCHAR(255) NULL,
  categoria_insumos  VARCHAR(100) NULL,
  condiciones_pago   VARCHAR(100) NOT NULL DEFAULT 'Contado',
  notas              TEXT NULL,
  estado             TINYINT(1) NOT NULL DEFAULT 1,
  creado_en          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE materias_primas (                -- inventario ÚNICO de materia prima (MP)
  id_material         INT AUTO_INCREMENT PRIMARY KEY,
  nombre_material     VARCHAR(120) NOT NULL UNIQUE,
  categoria           VARCHAR(80)  NOT NULL,                  -- Flores, Decoración, Empaque, Iluminación...
  existencias         DECIMAL(10,2) NOT NULL DEFAULT 0,
  unidad              VARCHAR(30)  NOT NULL,                  -- pza, m, hoja, paquete
  precio_unitario     DECIMAL(10,2) NOT NULL DEFAULT 0,
  stock_minimo        DECIMAL(10,2) NOT NULL DEFAULT 0,
  id_proveedor        INT NULL,
  estado              TINYINT(1) NOT NULL DEFAULT 1,
  fecha_actualizacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_mp_proveedor FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT chk_mp_existencias CHECK (existencias >= 0)
) ENGINE=InnoDB;

CREATE TABLE recetas (                        -- "libro de recetas": cómo se arma cada producto
  id_receta            INT AUTO_INCREMENT PRIMARY KEY,
  id_producto          INT NOT NULL UNIQUE,
  instrucciones        TEXT NULL,
  fecha_actualizacion  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_recetas_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE receta_materiales (              -- materia prima que lleva UNA pieza del producto
  id_receta_material  INT AUTO_INCREMENT PRIMARY KEY,
  id_receta           INT NOT NULL,
  id_material         INT NOT NULL,
  cantidad            DECIMAL(10,2) NOT NULL,
  UNIQUE KEY uq_receta_material (id_receta, id_material),
  CONSTRAINT fk_rm_receta FOREIGN KEY (id_receta) REFERENCES recetas(id_receta)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_rm_material FOREIGN KEY (id_material) REFERENCES materias_primas(id_material)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT chk_rm_cantidad CHECK (cantidad > 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 3. Compras a proveedores
-- ---------------------------------------------------------------------
CREATE TABLE ordenes_compra (
  id_orden                INT AUTO_INCREMENT PRIMARY KEY,
  folio                   VARCHAR(30) NOT NULL UNIQUE,        -- OC-0001
  id_proveedor            INT NOT NULL,
  id_usuario              INT NULL,                           -- quién la registró
  fecha_emision           DATE NOT NULL,
  fecha_entrega_estimada  DATE NULL,
  fecha_recepcion         DATETIME NULL,
  estado                  ENUM('Enviada','Recibida','Cancelada') NOT NULL DEFAULT 'Enviada',
  total                   DECIMAL(10,2) NOT NULL DEFAULT 0,
  observaciones           TEXT NULL,
  creado_en               DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_oc_proveedor FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_oc_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE detalle_orden_compra (
  id_detalle       INT AUTO_INCREMENT PRIMARY KEY,
  id_orden         INT NOT NULL,
  id_material      INT NOT NULL,
  cantidad         DECIMAL(10,2) NOT NULL,
  precio_unitario  DECIMAL(10,2) NOT NULL,
  subtotal         DECIMAL(10,2) NOT NULL,
  CONSTRAINT fk_doc_orden FOREIGN KEY (id_orden) REFERENCES ordenes_compra(id_orden)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_doc_material FOREIGN KEY (id_material) REFERENCES materias_primas(id_material)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT chk_doc_cantidad CHECK (cantidad > 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. Carrito, pedidos y producción
-- ---------------------------------------------------------------------
CREATE TABLE carrito (                        -- carrito centralizado (vive en la BD, no en el navegador)
  id_carrito       INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente       INT NOT NULL,
  id_producto      INT NOT NULL,
  cantidad         INT NOT NULL DEFAULT 1,
  dedicatoria      VARCHAR(200) NULL,
  fecha_agregado   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_carrito (id_cliente, id_producto),
  CONSTRAINT fk_carrito_cliente FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_carrito_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT chk_carrito_cantidad CHECK (cantidad BETWEEN 1 AND 20)
) ENGINE=InnoDB;

CREATE TABLE pedidos (
  id_pedido          INT AUTO_INCREMENT PRIMARY KEY,
  numero_pedido      VARCHAR(30) NOT NULL UNIQUE,              -- VA-0001
  id_cliente         INT NOT NULL,
  fecha_pedido       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  fecha_entrega      DATE NULL,                                -- fecha en que lo quiere el cliente
  metodo_entrega     ENUM('Recoger en taller','Envío local') NOT NULL DEFAULT 'Recoger en taller',
  direccion_entrega  VARCHAR(255) NULL,
  subtotal           DECIMAL(10,2) NOT NULL DEFAULT 0,
  costo_envio        DECIMAL(10,2) NOT NULL DEFAULT 0,
  total              DECIMAL(10,2) NOT NULL DEFAULT 0,
  estado_pedido      ENUM('Pendiente','En producción','Terminado','Entregado','Cancelado') NOT NULL DEFAULT 'Pendiente',
  observaciones      TEXT NULL,
  CONSTRAINT fk_pedidos_cliente FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT chk_pedido_total CHECK (total >= 0)
) ENGINE=InnoDB;

CREATE TABLE pedido_detalles (
  id_detalle_pedido  INT AUTO_INCREMENT PRIMARY KEY,
  id_pedido          INT NOT NULL,
  id_producto        INT NOT NULL,
  SKU                VARCHAR(50)  NOT NULL,                    -- copia al momento de la compra
  nombre_producto    VARCHAR(120) NOT NULL,
  color              VARCHAR(50)  NULL,
  dedicatoria        VARCHAR(200) NULL,
  cantidad           INT NOT NULL,
  precio_unitario    DECIMAL(10,2) NOT NULL,
  subtotal           DECIMAL(10,2) NOT NULL,
  CONSTRAINT fk_detalle_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_detalle_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT chk_detalle_cantidad CHECK (cantidad > 0)
) ENGINE=InnoDB;

CREATE TABLE produccion (                     -- una orden de producción por renglón del pedido
  id_produccion                 INT AUTO_INCREMENT PRIMARY KEY,
  id_pedido                     INT NOT NULL,
  id_detalle_pedido             INT NOT NULL UNIQUE,
  cantidad                      INT NOT NULL,
  materia_prima_surtida         TINYINT(1) NOT NULL DEFAULT 0,   -- traspaso de MP a producción hecho
  departamento_actual           ENUM('Corte','Moldeado','Ensamblado','Montaje','Empacado') NOT NULL DEFAULT 'Corte',
  estado                        ENUM('Pendiente','En proceso','Terminado','Cancelado') NOT NULL DEFAULT 'Pendiente',
  producto_terminado_ingresado  TINYINT(1) NOT NULL DEFAULT 0,   -- ya entró al inventario PT
  id_usuario                    INT NULL,                        -- último que la movió
  fecha_inicio                  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  fecha_fin                     DATETIME NULL,
  observaciones                 TEXT NULL,
  CONSTRAINT fk_produccion_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_produccion_detalle FOREIGN KEY (id_detalle_pedido) REFERENCES pedido_detalles(id_detalle_pedido)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_produccion_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE movimientos_mp (                 -- Control de entradas y salidas de materia prima (Kardex)
  id_movimiento          INT AUTO_INCREMENT PRIMARY KEY,
  id_material            INT NOT NULL,
  tipo                   ENUM('Entrada','Salida') NOT NULL,
  motivo                 ENUM('Inventario inicial','Compra','Traspaso a producción','Devolución','Merma','Ajuste') NOT NULL,
  cantidad               DECIMAL(10,2) NOT NULL,              -- siempre positiva; el tipo dice si suma o resta
  existencia_resultante  DECIMAL(10,2) NOT NULL,
  id_usuario             INT NULL,
  id_orden               INT NULL,
  id_produccion          INT NULL,
  observaciones          VARCHAR(255) NULL,
  fecha                  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_mov_material FOREIGN KEY (id_material) REFERENCES materias_primas(id_material)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_mov_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_mov_orden FOREIGN KEY (id_orden) REFERENCES ordenes_compra(id_orden)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_mov_produccion FOREIGN KEY (id_produccion) REFERENCES produccion(id_produccion)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT chk_mov_cantidad CHECK (cantidad > 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 5. Producto terminado, ventas y facturación
-- ---------------------------------------------------------------------
CREATE TABLE inventario_pt (                  -- inventario ÚNICO de producto terminado (PT)
  id_inventario_pt  INT AUTO_INCREMENT PRIMARY KEY,
  id_producto       INT NOT NULL UNIQUE,
  existencias       INT NOT NULL DEFAULT 0,
  stock_minimo      INT NOT NULL DEFAULT 0,
  fecha_actualizacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_inv_pt_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT chk_pt_existencias CHECK (existencias >= 0)
) ENGINE=InnoDB;

CREATE TABLE movimientos_pt (                 -- entradas desde producción y salidas por venta
  id_movimiento          INT AUTO_INCREMENT PRIMARY KEY,
  id_producto            INT NOT NULL,
  tipo                   ENUM('Entrada','Salida') NOT NULL,
  motivo                 ENUM('Producción terminada','Venta','Ajuste','Merma') NOT NULL,
  cantidad               INT NOT NULL,
  existencia_resultante  INT NOT NULL,
  id_usuario             INT NULL,
  id_produccion          INT NULL,
  id_pedido              INT NULL,
  fecha                  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_mpt_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_mpt_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_mpt_produccion FOREIGN KEY (id_produccion) REFERENCES produccion(id_produccion)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_mpt_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT chk_mpt_cantidad CHECK (cantidad > 0)
) ENGINE=InnoDB;

CREATE TABLE ventas (                         -- se registra al entregar el pedido
  id_venta      INT AUTO_INCREMENT PRIMARY KEY,
  id_pedido     INT NOT NULL UNIQUE,
  id_usuario    INT NULL,                                     -- vendedor que entregó
  fecha_venta   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  total_venta   DECIMAL(10,2) NOT NULL,
  metodo_pago   ENUM('Efectivo','Tarjeta','Transferencia') NOT NULL,
  estado_pago   ENUM('Pagada','Pendiente','Cancelada') NOT NULL DEFAULT 'Pagada',
  CONSTRAINT fk_ventas_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_ventas_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE facturas (                       -- comprobante de una venta (los precios ya incluyen IVA)
  id_factura      INT AUTO_INCREMENT PRIMARY KEY,
  folio           VARCHAR(30) NOT NULL UNIQUE,                -- FAC-0001
  id_venta        INT NOT NULL UNIQUE,
  rfc             VARCHAR(13) NOT NULL,
  razon_social    VARCHAR(150) NOT NULL,
  codigo_postal   VARCHAR(10)  NOT NULL,
  uso_cfdi        VARCHAR(5)   NOT NULL DEFAULT 'G03',         -- G03 gastos en general
  correo_envio    VARCHAR(120) NULL,
  subtotal        DECIMAL(10,2) NOT NULL,
  impuestos       DECIMAL(10,2) NOT NULL,
  total           DECIMAL(10,2) NOT NULL,
  estado_factura  ENUM('Emitida','Cancelada') NOT NULL DEFAULT 'Emitida',
  id_usuario      INT NULL,
  fecha_emision   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_factura_venta FOREIGN KEY (id_venta) REFERENCES ventas(id_venta)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_factura_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 6. Soporte / atención al cliente
-- ---------------------------------------------------------------------
CREATE TABLE tickets_soporte (                -- dudas del sitio web y del portal del cliente
  id_ticket          INT AUTO_INCREMENT PRIMARY KEY,
  folio              VARCHAR(20) NOT NULL UNIQUE,              -- SOP-0001
  id_cliente         INT NULL,                                 -- NULL si escribió sin cuenta
  nombre             VARCHAR(120) NOT NULL,
  correo             VARCHAR(150) NOT NULL,
  id_pedido          INT NULL,
  asunto             ENUM('Pedido','Personalización','Entrega','Facturación','Otro') NOT NULL DEFAULT 'Otro',
  mensaje            TEXT NOT NULL,
  estado             ENUM('Abierto','En atención','Resuelto') NOT NULL DEFAULT 'Abierto',
  respuesta          TEXT NULL,
  id_usuario_atiende INT NULL,
  fecha_creacion     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  fecha_respuesta    DATETIME NULL,
  CONSTRAINT fk_ticket_cliente FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_ticket_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_ticket_usuario FOREIGN KEY (id_usuario_atiende) REFERENCES usuarios(id_usuario)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 7. Vistas para consultas frecuentes
-- ---------------------------------------------------------------------
CREATE VIEW vw_catalogo AS                     -- sitio web: producto + existencias de PT
SELECT p.id_producto, p.SKU, p.nombre_producto, p.descripcion, p.categoria, p.color, p.precio,
       p.imagen, p.contenido, p.tiempo_elaboracion_horas, p.destacado,
       COALESCE(i.existencias, 0) AS existencias_pt
FROM productos p
LEFT JOIN inventario_pt i ON i.id_producto = p.id_producto
WHERE p.estado = 1;

CREATE VIEW vw_mp_alertas AS                   -- materia prima en o bajo el mínimo
SELECT m.id_material, m.nombre_material, m.categoria, m.unidad, m.existencias, m.stock_minimo,
       pr.nombre_empresa AS proveedor
FROM materias_primas m
LEFT JOIN proveedores pr ON pr.id_proveedor = m.id_proveedor
WHERE m.estado = 1 AND m.existencias <= m.stock_minimo;

CREATE VIEW vw_ventas_diarias AS               -- dashboard: ventas por día
SELECT DATE(v.fecha_venta) AS fecha, COUNT(*) AS ventas, SUM(v.total_venta) AS total
FROM ventas v
WHERE v.estado_pago <> 'Cancelada'
GROUP BY DATE(v.fecha_venta);
