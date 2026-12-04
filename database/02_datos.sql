-- =====================================================================
--  VERA ATELIER · Datos de ejemplo (importar DESPUÉS de 01_esquema.sql)
--  Contraseña de TODOS los usuarios de prueba: Vera2026!
-- =====================================================================
SET NAMES utf8mb4;
USE vera_atelier;

INSERT INTO usuarios (id_usuario,nombre,apellidos,correo,password_hash,telefono,tipo_usuario,fecha_registro) VALUES
(1,'Valeria','Ortiz Ramírez','admin@veraatelier.mx','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4771234501','Administrador',NOW() - INTERVAL 1416 HOUR),
(2,'Luis','Mendoza Torres','almacen@veraatelier.mx','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4771234502','Almacenista',NOW() - INTERVAL 1392 HOUR),
(3,'Daniela','Castro Ruiz','produccion@veraatelier.mx','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4771234503','Produccion',NOW() - INTERVAL 1368 HOUR),
(4,'Brian','Navarro López','ventas@veraatelier.mx','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4771234504','Ventas',NOW() - INTERVAL 1344 HOUR),
(5,'Sofía','Hernández Gil','atencion@veraatelier.mx','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4771234505','Atencion',NOW() - INTERVAL 1320 HOUR),
(6,'Camila','Rojas Pérez','camila@correo.com','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4779876501','Cliente',NOW() - INTERVAL 1296 HOUR),
(7,'Diego','Martínez Silva','diego@correo.com','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4779876502','Cliente',NOW() - INTERVAL 1272 HOUR),
(8,'Mariana','López Vega','mariana@correo.com','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4779876503','Cliente',NOW() - INTERVAL 1248 HOUR),
(9,'Andrés','Gómez Luna','andres@correo.com','pbkdf2:sha256:1000000$LTcPr7kFwFacwNrK$c11df6f959bcab8138a9ce6251114d63408065008e7a4a32c889cfc961a41797','4779876504','Cliente',NOW() - INTERVAL 1224 HOUR);

INSERT INTO clientes (id_cliente,id_usuario,nombre,apellidos,correo_electronico,telefono,direccion,ciudad,codigo_postal) VALUES
(1,6,'Camila','Rojas Pérez','camila@correo.com','4779876501','Blvd. Campestre 1520, Col. Jardines del Moral','León','37160'),
(2,7,'Diego','Martínez Silva','diego@correo.com','4779876502','Calle Madero 210, Zona Centro','León','37000'),
(3,8,'Mariana','López Vega','mariana@correo.com','4779876503','Av. Paseo de los Insurgentes 845, Col. Andrade','León','37370'),
(4,9,'Andrés','Gómez Luna','andres@correo.com','4779876504','Calle Hidalgo 1104, Col. San Juan de Dios','León','37004');

-- Qué módulos ve cada perfil (el Administrador puede cambiarlo desde Usuarios y permisos)
INSERT INTO permisos (tipo_usuario, modulo) VALUES
('Administrador','dashboard'),
('Administrador','usuarios'),
('Administrador','ventas'),
('Administrador','compras'),
('Administrador','materia_prima'),
('Administrador','movimientos'),
('Administrador','articulos'),
('Administrador','produccion'),
('Administrador','inventario_pt'),
('Administrador','pedidos'),
('Administrador','facturacion'),
('Administrador','soporte'),
('Almacenista','materia_prima'),
('Almacenista','movimientos'),
('Almacenista','compras'),
('Almacenista','articulos'),
('Produccion','produccion'),
('Produccion','materia_prima'),
('Produccion','inventario_pt'),
('Ventas','pedidos'),
('Ventas','ventas'),
('Ventas','inventario_pt'),
('Ventas','facturacion'),
('Atencion','soporte'),
('Atencion','pedidos'),
('Atencion','facturacion');

INSERT INTO proveedores (id_proveedor,nombre_empresa,contacto,telefono,correo,direccion,categoria_insumos,condiciones_pago) VALUES
(1,'Flores Eternas del Bajío','Rosa Elena Medina','4777120011','ventas@floreseternasbajio.mx','Blvd. Aeropuerto 2301, León','Rosas eternas','Crédito 15 días'),
(2,'Papelería y Empaques León','Jorge Salinas','4777120022','pedidos@empaquesleon.mx','Calle Juárez 418, Zona Centro, León','Papel coreano, listones, canastas','Contado'),
(3,'Manualidades Arcoíris','Patricia Ibarra','4777120033','contacto@arcoirismanualidades.mx','Av. López Mateos 1210, León','Limpiapipas, silicón y decoración','Contado'),
(4,'Juguetería El Trompo','Ricardo Fuentes','4777120044','mayoreo@eltrompo.mx','Calle 5 de Mayo 330, León','Peluches, globos y autos a escala','Crédito 7 días'),
(5,'Electrónica Luz del Bajío','Óscar Delgado','4777120055','ventas@luzbajio.mx','Blvd. Hilario Medina 905, León','Luces LED y bases','Contado');

-- Existencias finales = suma de los movimientos (tabla movimientos_mp)
INSERT INTO materias_primas (id_material,nombre_material,categoria,existencias,unidad,precio_unitario,stock_minimo,id_proveedor) VALUES
(1,'Rosa eterna roja','Flores',202.00,'pza',9.50,60,1),
(2,'Rosa eterna rosa pastel','Flores',188.00,'pza',9.50,60,1),
(3,'Rosa eterna azul','Flores',84.00,'pza',10.00,30,1),
(4,'Rosa eterna crema','Flores',50.00,'pza',9.50,30,1),
(5,'Papel coreano','Empaque',85.00,'hoja',4.00,40,2),
(6,'Listón satinado','Decoración',78.50,'m',3.50,30,2),
(7,'Moño grande','Decoración',21.00,'pza',12.00,10,3),
(8,'Peluche mediano','Decoración',5.00,'pza',85.00,5,4),
(9,'Globo metálico de corazón','Decoración',23.00,'pza',18.00,8,4),
(10,'Canasta decorativa','Empaque',8.00,'pza',35.00,5,2),
(11,'Auto Hot Wheels','Coleccionables',50.00,'pza',32.00,15,4),
(12,'Limpiapipas morado','Limpiapipas',380.00,'pza',1.20,100,3),
(13,'Limpiapipas rosa','Limpiapipas',226.00,'pza',1.20,100,3),
(14,'Limpiapipas blanco','Limpiapipas',132.00,'pza',1.20,60,3),
(15,'Limpiapipas verde','Limpiapipas',360.00,'pza',1.20,80,3),
(16,'Limpiapipas amarillo','Limpiapipas',264.00,'pza',1.20,60,3),
(17,'Luz LED con pila','Iluminación',5.00,'pza',22.00,6,5),
(18,'Base para lámpara','Iluminación',5.00,'pza',30.00,5,5),
(19,'Silicón en barra','Insumos',113.00,'pza',2.50,20,3),
(20,'Tarjeta de dedicatoria','Empaque',47.00,'pza',3.00,20,2),
(21,'Mariposa decorativa dorada','Decoración',50.00,'pza',4.00,20,3);

INSERT INTO productos (id_producto,SKU,nombre_producto,descripcion,categoria,color,precio,imagen,contenido,tiempo_elaboracion_horas,destacado) VALUES
(1,'VA-RB-ROJ','Ramo básico de 12 rosas','Doce rosas eternas rojas envueltas en papel coreano con mariposas doradas. El clásico que nunca falla.','Ramos','Rojo pasión',350.00,'productos/ramo-rosas.jpg','12 rosas eternas · papel coreano · listón · 2 mariposas · tarjeta',24,1),
(2,'VA-RB-ROS','Ramo básico de 12 rosas','Doce rosas eternas en rosa pastel, envueltas a mano con papel coreano y listón satinado.','Ramos','Rosa pastel',350.00,'productos/ramo-rosas.jpg','12 rosas eternas · papel coreano · listón · 2 mariposas · tarjeta',24,0),
(3,'VA-HW-AZL','Ramo Hot Wheels','Ocho rosas eternas azules con cinco autos Hot Wheels de colección: el regalo para quien ama los autos.','Ramos','Azul',400.00,'productos/hotweels.jpg','8 rosas eternas · 5 autos Hot Wheels · papel coreano · moño',36,1),
(4,'VA-CP-CRE','Canasta con peluche','Canasta con cinco rosas eternas, peluche mediano, globo de corazón y moño grande.','Canastas','Crema y rojo',380.00,'productos/canasta.jpg','5 rosas eternas · peluche mediano · globo de corazón · moño grande',36,1),
(5,'VA-TL-MOR','Ramo de 9 tulipanes de limpiapipas','Nueve tulipanes tejidos a mano con limpiapipas, de un color o combinando máximo dos.','Ramos','Morado',220.00,'productos/tulipanes.jpg','9 tulipanes de limpiapipas · papel coreano · listón',48,1),
(6,'VA-TL-RYB','Ramo de 9 tulipanes de limpiapipas','Nueve tulipanes de limpiapipas combinando rosa y blanco, hechos a mano.','Ramos','Rosa y blanco',220.00,'productos/tulipanes.jpg','9 tulipanes de limpiapipas · papel coreano · listón',48,0),
(7,'VA-FL-AMO','Flor lámpara Rapunzel','Flor amarilla de limpiapipas inspirada en Rapunzel, con detalles morados y luz LED: es lámpara de buró.','Lámparas','Amarillo con morado',280.00,'productos/rapunzel.jpg','Flor de limpiapipas · luz LED con pila · base decorativa',48,1),
(8,'VA-FL-AMR','Flor lámpara Rapunzel','La flor de Rapunzel en amarillo con detalles rosa y luz LED cálida.','Lámparas','Amarillo con rosa',280.00,'productos/rapunzel.jpg','Flor de limpiapipas · luz LED con pila · base decorativa',48,0);

INSERT INTO recetas (id_receta,id_producto,instrucciones) VALUES
(1,1,'1. Corte: cortar papel coreano y listón a medida.
2. Moldeado: abrir pétalos y dar forma a las flores.
3. Ensamblado: armar el ramo en espiral y fijar con silicón.
4. Montaje: envolver en papel coreano y colocar decoración.
5. Empacado: listón, tarjeta de dedicatoria y bolsa protectora.'),
(2,2,'1. Corte: cortar papel coreano y listón a medida.
2. Moldeado: abrir pétalos y dar forma a las flores.
3. Ensamblado: armar el ramo en espiral y fijar con silicón.
4. Montaje: envolver en papel coreano y colocar decoración.
5. Empacado: listón, tarjeta de dedicatoria y bolsa protectora.'),
(3,3,'1. Corte: cortar papel coreano y listón a medida.
2. Moldeado: abrir pétalos y dar forma a las flores.
3. Ensamblado: armar el ramo en espiral y fijar con silicón.
4. Montaje: envolver en papel coreano y colocar decoración.
5. Empacado: listón, tarjeta de dedicatoria y bolsa protectora.'),
(4,4,'1. Corte: preparar listones y relleno de la canasta.
2. Moldeado: dar forma a las rosas y al moño.
3. Ensamblado: acomodar rosas y peluche en la canasta.
4. Montaje: inflar y fijar el globo, colocar el moño.
5. Empacado: celofán, tarjeta y revisión final.'),
(5,5,'1. Corte: cortar papel coreano y listón a medida.
2. Moldeado: abrir pétalos y dar forma a las flores.
3. Ensamblado: armar el ramo en espiral y fijar con silicón.
4. Montaje: envolver en papel coreano y colocar decoración.
5. Empacado: listón, tarjeta de dedicatoria y bolsa protectora.'),
(6,6,'1. Corte: cortar papel coreano y listón a medida.
2. Moldeado: abrir pétalos y dar forma a las flores.
3. Ensamblado: armar el ramo en espiral y fijar con silicón.
4. Montaje: envolver en papel coreano y colocar decoración.
5. Empacado: listón, tarjeta de dedicatoria y bolsa protectora.'),
(7,7,'1. Corte: cortar limpiapipas por color.
2. Moldeado: tejer pétalos y hojas.
3. Ensamblado: armar la flor sobre el tallo con la luz LED.
4. Montaje: fijar a la base y probar la luz.
5. Empacado: caja protectora con pila de repuesto.'),
(8,8,'1. Corte: cortar limpiapipas por color.
2. Moldeado: tejer pétalos y hojas.
3. Ensamblado: armar la flor sobre el tallo con la luz LED.
4. Montaje: fijar a la base y probar la luz.
5. Empacado: caja protectora con pila de repuesto.');

INSERT INTO receta_materiales (id_receta,id_material,cantidad) VALUES
(1,1,12),
(1,5,3),
(1,6,1.5),
(1,21,2),
(1,19,1),
(1,20,1),
(2,2,12),
(2,5,3),
(2,6,1.5),
(2,21,2),
(2,19,1),
(2,20,1),
(3,3,8),
(3,11,5),
(3,5,4),
(3,7,1),
(3,19,1),
(3,20,1),
(4,4,5),
(4,8,1),
(4,9,1),
(4,7,1),
(4,10,1),
(4,19,1),
(4,20,1),
(5,12,36),
(5,15,18),
(5,5,2),
(5,6,1),
(5,20,1),
(6,13,18),
(6,14,18),
(6,15,18),
(6,5,2),
(6,6,1),
(6,20,1),
(7,16,12),
(7,12,6),
(7,15,6),
(7,17,1),
(7,18,1),
(7,19,1),
(8,16,12),
(8,13,6),
(8,15,6),
(8,17,1),
(8,18,1),
(8,19,1);

INSERT INTO ordenes_compra (id_orden,folio,id_proveedor,id_usuario,fecha_emision,fecha_entrega_estimada,fecha_recepcion,estado,total,observaciones) VALUES
(1,'OC-0001',1,2,DATE(NOW() - INTERVAL 528 HOUR),DATE(NOW() - INTERVAL 456 HOUR),NOW() - INTERVAL 480 HOUR,'Recibida',2110.00,'Pedido de resurtido'),
(2,'OC-0002',3,2,DATE(NOW() - INTERVAL 360 HOUR),DATE(NOW() - INTERVAL 288 HOUR),NOW() - INTERVAL 312 HOUR,'Recibida',640.00,'Pedido de resurtido'),
(3,'OC-0003',4,2,DATE(NOW() - INTERVAL 216 HOUR),DATE(NOW() - INTERVAL 144 HOUR),NOW() - INTERVAL 168 HOUR,'Recibida',990.00,'Pedido de resurtido'),
(4,'OC-0004',5,2,DATE(NOW() - INTERVAL 48 HOUR),DATE(NOW() - INTERVAL -24 HOUR),NULL,'Enviada',564.00,'Pendiente de entrega');

INSERT INTO detalle_orden_compra (id_orden,id_material,cantidad,precio_unitario,subtotal) VALUES
(1,1,100,9.50,950.00),
(1,2,80,9.50,760.00),
(1,3,40,10.00,400.00),
(2,12,200,1.20,240.00),
(2,15,150,1.20,180.00),
(2,16,100,1.20,120.00),
(2,19,40,2.50,100.00),
(3,11,20,32.00,640.00),
(3,8,2,85.00,170.00),
(3,9,10,18.00,180.00),
(4,17,12,22.00,264.00),
(4,18,10,30.00,300.00);

INSERT INTO pedidos (id_pedido,numero_pedido,id_cliente,fecha_pedido,fecha_entrega,metodo_entrega,direccion_entrega,subtotal,costo_envio,total,estado_pedido,observaciones) VALUES
(1,'VA-0001',1,NOW() - INTERVAL 480 HOUR,DATE(NOW() - INTERVAL 408 HOUR),'Recoger en taller',NULL,350.00,0.00,350.00,'Entregado',NULL),
(2,'VA-0002',2,NOW() - INTERVAL 432 HOUR,DATE(NOW() - INTERVAL 360 HOUR),'Envío local','Calle Madero 210, Zona Centro',400.00,60.00,460.00,'Entregado',NULL),
(3,'VA-0003',3,NOW() - INTERVAL 384 HOUR,DATE(NOW() - INTERVAL 312 HOUR),'Recoger en taller',NULL,440.00,0.00,440.00,'Entregado',NULL),
(4,'VA-0004',4,NOW() - INTERVAL 336 HOUR,DATE(NOW() - INTERVAL 264 HOUR),'Envío local','Calle Hidalgo 1104, Col. San Juan de Dios',380.00,60.00,440.00,'Entregado',NULL),
(5,'VA-0005',1,NOW() - INTERVAL 288 HOUR,DATE(NOW() - INTERVAL 216 HOUR),'Recoger en taller',NULL,630.00,0.00,630.00,'Entregado',NULL),
(6,'VA-0006',2,NOW() - INTERVAL 240 HOUR,DATE(NOW() - INTERVAL 168 HOUR),'Envío local','Calle Madero 210, Zona Centro',700.00,60.00,760.00,'Entregado',NULL),
(7,'VA-0007',3,NOW() - INTERVAL 192 HOUR,DATE(NOW() - INTERVAL 120 HOUR),'Recoger en taller',NULL,220.00,0.00,220.00,'Entregado',NULL),
(8,'VA-0008',4,NOW() - INTERVAL 144 HOUR,DATE(NOW() - INTERVAL 72 HOUR),'Recoger en taller',NULL,400.00,0.00,400.00,'Terminado',NULL),
(9,'VA-0009',1,NOW() - INTERVAL 120 HOUR,DATE(NOW() - INTERVAL 48 HOUR),'Envío local','Blvd. Campestre 1520, Col. Jardines del Moral',280.00,60.00,340.00,'Terminado',NULL),
(10,'VA-0010',2,NOW() - INTERVAL 96 HOUR,DATE(NOW() - INTERVAL 24 HOUR),'Recoger en taller',NULL,380.00,0.00,380.00,'En producción',NULL),
(11,'VA-0011',3,NOW() - INTERVAL 72 HOUR,DATE(NOW() - INTERVAL 0 HOUR),'Envío local','Av. Paseo de los Insurgentes 845, Col. Andrade',570.00,60.00,630.00,'En producción',NULL),
(12,'VA-0012',4,NOW() - INTERVAL 40 HOUR,DATE(NOW() - INTERVAL -32 HOUR),'Recoger en taller',NULL,280.00,0.00,280.00,'En producción',NULL),
(13,'VA-0013',1,NOW() - INTERVAL 20 HOUR,DATE(NOW() - INTERVAL -52 HOUR),'Recoger en taller',NULL,700.00,0.00,700.00,'Pendiente',NULL),
(14,'VA-0014',2,NOW() - INTERVAL 6 HOUR,DATE(NOW() - INTERVAL -66 HOUR),'Envío local','Calle Madero 210, Zona Centro',400.00,60.00,460.00,'Pendiente',NULL),
(15,'VA-0015',3,NOW() - INTERVAL 168 HOUR,DATE(NOW() - INTERVAL 96 HOUR),'Recoger en taller',NULL,220.00,0.00,220.00,'Cancelado','Cancelado por el cliente antes de iniciar producción');

INSERT INTO pedido_detalles (id_detalle_pedido,id_pedido,id_producto,SKU,nombre_producto,color,dedicatoria,cantidad,precio_unitario,subtotal) VALUES
(1,1,1,'VA-RB-ROJ','Ramo básico de 12 rosas','Rojo pasión','Feliz aniversario, mi amor',1,350.00,350.00),
(2,2,3,'VA-HW-AZL','Ramo Hot Wheels','Azul','Para el mejor coleccionista',1,400.00,400.00),
(3,3,5,'VA-TL-MOR','Ramo de 9 tulipanes de limpiapipas','Morado',NULL,2,220.00,440.00),
(4,4,4,'VA-CP-CRE','Canasta con peluche','Crema y rojo','Te quiero mucho, mamá',1,380.00,380.00),
(5,5,7,'VA-FL-AMO','Flor lámpara Rapunzel','Amarillo con morado',NULL,1,280.00,280.00),
(6,5,2,'VA-RB-ROS','Ramo básico de 12 rosas','Rosa pastel','Para Lucía',1,350.00,350.00),
(7,6,1,'VA-RB-ROJ','Ramo básico de 12 rosas','Rojo pasión',NULL,2,350.00,700.00),
(8,7,6,'VA-TL-RYB','Ramo de 9 tulipanes de limpiapipas','Rosa y blanco','Feliz graduación',1,220.00,220.00),
(9,8,3,'VA-HW-AZL','Ramo Hot Wheels','Azul',NULL,1,400.00,400.00),
(10,9,8,'VA-FL-AMR','Flor lámpara Rapunzel','Amarillo con rosa','Para que siempre brilles',1,280.00,280.00),
(11,10,4,'VA-CP-CRE','Canasta con peluche','Crema y rojo','Feliz cumpleaños',1,380.00,380.00),
(12,11,1,'VA-RB-ROJ','Ramo básico de 12 rosas','Rojo pasión',NULL,1,350.00,350.00),
(13,11,5,'VA-TL-MOR','Ramo de 9 tulipanes de limpiapipas','Morado',NULL,1,220.00,220.00),
(14,12,7,'VA-FL-AMO','Flor lámpara Rapunzel','Amarillo con morado',NULL,1,280.00,280.00),
(15,13,2,'VA-RB-ROS','Ramo básico de 12 rosas','Rosa pastel','Con cariño',2,350.00,700.00),
(16,14,3,'VA-HW-AZL','Ramo Hot Wheels','Azul',NULL,1,400.00,400.00),
(17,15,5,'VA-TL-MOR','Ramo de 9 tulipanes de limpiapipas','Morado',NULL,1,220.00,220.00);

INSERT INTO produccion (id_produccion,id_pedido,id_detalle_pedido,cantidad,materia_prima_surtida,departamento_actual,estado,producto_terminado_ingresado,id_usuario,fecha_inicio,fecha_fin) VALUES
(1,1,1,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 479 HOUR,NOW() - INTERVAL 450 HOUR),
(2,2,2,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 431 HOUR,NOW() - INTERVAL 402 HOUR),
(3,3,3,2,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 383 HOUR,NOW() - INTERVAL 354 HOUR),
(4,4,4,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 335 HOUR,NOW() - INTERVAL 306 HOUR),
(5,5,5,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 287 HOUR,NOW() - INTERVAL 258 HOUR),
(6,5,6,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 287 HOUR,NOW() - INTERVAL 258 HOUR),
(7,6,7,2,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 239 HOUR,NOW() - INTERVAL 210 HOUR),
(8,7,8,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 191 HOUR,NOW() - INTERVAL 162 HOUR),
(9,8,9,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 143 HOUR,NOW() - INTERVAL 114 HOUR),
(10,9,10,1,1,'Empacado','Terminado',1,3,NOW() - INTERVAL 119 HOUR,NOW() - INTERVAL 90 HOUR),
(11,10,11,1,1,'Empacado','En proceso',0,3,NOW() - INTERVAL 95 HOUR,NULL),
(12,11,12,1,1,'Ensamblado','En proceso',0,3,NOW() - INTERVAL 71 HOUR,NULL),
(13,11,13,1,1,'Ensamblado','En proceso',0,3,NOW() - INTERVAL 71 HOUR,NULL),
(14,12,14,1,1,'Corte','En proceso',0,3,NOW() - INTERVAL 39 HOUR,NULL),
(15,13,15,2,0,'Corte','Pendiente',0,3,NOW() - INTERVAL 19 HOUR,NULL),
(16,14,16,1,0,'Corte','Pendiente',0,3,NOW() - INTERVAL 5 HOUR,NULL),
(17,15,17,1,0,'Corte','Cancelado',0,3,NOW() - INTERVAL 167 HOUR,NOW() - INTERVAL 166 HOUR);

INSERT INTO ventas (id_venta,id_pedido,id_usuario,fecha_venta,total_venta,metodo_pago,estado_pago) VALUES
(1,1,4,NOW() - INTERVAL 440 HOUR,350.00,'Tarjeta','Pagada'),
(2,2,4,NOW() - INTERVAL 392 HOUR,460.00,'Transferencia','Pagada'),
(3,3,4,NOW() - INTERVAL 344 HOUR,440.00,'Efectivo','Pagada'),
(4,4,4,NOW() - INTERVAL 296 HOUR,440.00,'Tarjeta','Pagada'),
(5,5,4,NOW() - INTERVAL 248 HOUR,630.00,'Tarjeta','Pagada'),
(6,6,4,NOW() - INTERVAL 200 HOUR,760.00,'Efectivo','Pagada'),
(7,7,4,NOW() - INTERVAL 152 HOUR,220.00,'Transferencia','Pagada');

INSERT INTO facturas (id_factura,folio,id_venta,rfc,razon_social,codigo_postal,uso_cfdi,correo_envio,subtotal,impuestos,total,estado_factura,id_usuario,fecha_emision) VALUES
(1,'FAC-0001',1,'ROPC980312AB1','CAMILA ROJAS PEREZ','37160','G03','camila@correo.com',301.72,48.28,350.00,'Emitida',4,NOW() - INTERVAL 437 HOUR),
(2,'FAC-0002',2,'MASD950707H21','DIEGO MARTINEZ SILVA','37000','G03','diego@correo.com',396.55,63.45,460.00,'Emitida',4,NOW() - INTERVAL 389 HOUR),
(3,'FAC-0003',4,'GOLA900101K33','ANDRES GOMEZ LUNA','37004','G03','andres@correo.com',379.31,60.69,440.00,'Emitida',4,NOW() - INTERVAL 293 HOUR);

INSERT INTO movimientos_mp (id_material,tipo,motivo,cantidad,existencia_resultante,id_usuario,id_orden,id_produccion,observaciones,fecha) VALUES
(1,'Entrada','Inventario inicial',150.00,150.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(2,'Entrada','Inventario inicial',120.00,120.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(3,'Entrada','Inventario inicial',60.00,60.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(4,'Entrada','Inventario inicial',60.00,60.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(5,'Entrada','Inventario inicial',120.00,120.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(6,'Entrada','Inventario inicial',90.00,90.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(7,'Entrada','Inventario inicial',25.00,25.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(8,'Entrada','Inventario inicial',5.00,5.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(9,'Entrada','Inventario inicial',15.00,15.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(10,'Entrada','Inventario inicial',10.00,10.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(11,'Entrada','Inventario inicial',40.00,40.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(12,'Entrada','Inventario inicial',300.00,300.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(13,'Entrada','Inventario inicial',250.00,250.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(14,'Entrada','Inventario inicial',150.00,150.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(15,'Entrada','Inventario inicial',300.00,300.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(16,'Entrada','Inventario inicial',200.00,200.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(17,'Entrada','Inventario inicial',8.00,8.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(18,'Entrada','Inventario inicial',8.00,8.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(19,'Entrada','Inventario inicial',80.00,80.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(20,'Entrada','Inventario inicial',60.00,60.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(21,'Entrada','Inventario inicial',60.00,60.00,2,NULL,NULL,'Conteo físico de arranque',NOW() - INTERVAL 840 HOUR),
(1,'Entrada','Compra',100.00,250.00,2,1,NULL,'OC-0001',NOW() - INTERVAL 480 HOUR),
(2,'Entrada','Compra',80.00,200.00,2,1,NULL,'OC-0001',NOW() - INTERVAL 480 HOUR),
(3,'Entrada','Compra',40.00,100.00,2,1,NULL,'OC-0001',NOW() - INTERVAL 480 HOUR),
(1,'Salida','Traspaso a producción',12.00,238.00,3,NULL,1,'Pedido VA-0001',NOW() - INTERVAL 478 HOUR),
(5,'Salida','Traspaso a producción',3.00,117.00,3,NULL,1,'Pedido VA-0001',NOW() - INTERVAL 478 HOUR),
(6,'Salida','Traspaso a producción',1.50,88.50,3,NULL,1,'Pedido VA-0001',NOW() - INTERVAL 478 HOUR),
(21,'Salida','Traspaso a producción',2.00,58.00,3,NULL,1,'Pedido VA-0001',NOW() - INTERVAL 478 HOUR),
(19,'Salida','Traspaso a producción',1.00,79.00,3,NULL,1,'Pedido VA-0001',NOW() - INTERVAL 478 HOUR),
(20,'Salida','Traspaso a producción',1.00,59.00,3,NULL,1,'Pedido VA-0001',NOW() - INTERVAL 478 HOUR),
(3,'Salida','Traspaso a producción',8.00,92.00,3,NULL,2,'Pedido VA-0002',NOW() - INTERVAL 430 HOUR),
(11,'Salida','Traspaso a producción',5.00,35.00,3,NULL,2,'Pedido VA-0002',NOW() - INTERVAL 430 HOUR),
(5,'Salida','Traspaso a producción',4.00,113.00,3,NULL,2,'Pedido VA-0002',NOW() - INTERVAL 430 HOUR),
(7,'Salida','Traspaso a producción',1.00,24.00,3,NULL,2,'Pedido VA-0002',NOW() - INTERVAL 430 HOUR),
(19,'Salida','Traspaso a producción',1.00,78.00,3,NULL,2,'Pedido VA-0002',NOW() - INTERVAL 430 HOUR),
(20,'Salida','Traspaso a producción',1.00,58.00,3,NULL,2,'Pedido VA-0002',NOW() - INTERVAL 430 HOUR),
(12,'Salida','Traspaso a producción',72.00,228.00,3,NULL,3,'Pedido VA-0003',NOW() - INTERVAL 382 HOUR),
(15,'Salida','Traspaso a producción',36.00,264.00,3,NULL,3,'Pedido VA-0003',NOW() - INTERVAL 382 HOUR),
(5,'Salida','Traspaso a producción',4.00,109.00,3,NULL,3,'Pedido VA-0003',NOW() - INTERVAL 382 HOUR),
(6,'Salida','Traspaso a producción',2.00,86.50,3,NULL,3,'Pedido VA-0003',NOW() - INTERVAL 382 HOUR),
(20,'Salida','Traspaso a producción',2.00,56.00,3,NULL,3,'Pedido VA-0003',NOW() - INTERVAL 382 HOUR),
(4,'Salida','Traspaso a producción',5.00,55.00,3,NULL,4,'Pedido VA-0004',NOW() - INTERVAL 334 HOUR),
(8,'Salida','Traspaso a producción',1.00,4.00,3,NULL,4,'Pedido VA-0004',NOW() - INTERVAL 334 HOUR),
(9,'Salida','Traspaso a producción',1.00,14.00,3,NULL,4,'Pedido VA-0004',NOW() - INTERVAL 334 HOUR),
(7,'Salida','Traspaso a producción',1.00,23.00,3,NULL,4,'Pedido VA-0004',NOW() - INTERVAL 334 HOUR),
(10,'Salida','Traspaso a producción',1.00,9.00,3,NULL,4,'Pedido VA-0004',NOW() - INTERVAL 334 HOUR),
(19,'Salida','Traspaso a producción',1.00,77.00,3,NULL,4,'Pedido VA-0004',NOW() - INTERVAL 334 HOUR),
(20,'Salida','Traspaso a producción',1.00,55.00,3,NULL,4,'Pedido VA-0004',NOW() - INTERVAL 334 HOUR),
(12,'Entrada','Compra',200.00,428.00,2,2,NULL,'OC-0002',NOW() - INTERVAL 312 HOUR),
(15,'Entrada','Compra',150.00,414.00,2,2,NULL,'OC-0002',NOW() - INTERVAL 312 HOUR),
(16,'Entrada','Compra',100.00,300.00,2,2,NULL,'OC-0002',NOW() - INTERVAL 312 HOUR),
(19,'Entrada','Compra',40.00,117.00,2,2,NULL,'OC-0002',NOW() - INTERVAL 312 HOUR),
(16,'Salida','Traspaso a producción',12.00,288.00,3,NULL,5,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(12,'Salida','Traspaso a producción',6.00,422.00,3,NULL,5,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(15,'Salida','Traspaso a producción',6.00,408.00,3,NULL,5,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(17,'Salida','Traspaso a producción',1.00,7.00,3,NULL,5,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(18,'Salida','Traspaso a producción',1.00,7.00,3,NULL,5,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(19,'Salida','Traspaso a producción',1.00,116.00,3,NULL,5,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(2,'Salida','Traspaso a producción',12.00,188.00,3,NULL,6,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(5,'Salida','Traspaso a producción',3.00,106.00,3,NULL,6,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(6,'Salida','Traspaso a producción',1.50,85.00,3,NULL,6,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(21,'Salida','Traspaso a producción',2.00,56.00,3,NULL,6,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(19,'Salida','Traspaso a producción',1.00,115.00,3,NULL,6,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(20,'Salida','Traspaso a producción',1.00,54.00,3,NULL,6,'Pedido VA-0005',NOW() - INTERVAL 286 HOUR),
(5,'Salida','Merma',4.00,102.00,2,NULL,NULL,'Hojas dañadas por humedad',NOW() - INTERVAL 264 HOUR),
(1,'Salida','Traspaso a producción',24.00,214.00,3,NULL,7,'Pedido VA-0006',NOW() - INTERVAL 238 HOUR),
(5,'Salida','Traspaso a producción',6.00,96.00,3,NULL,7,'Pedido VA-0006',NOW() - INTERVAL 238 HOUR),
(6,'Salida','Traspaso a producción',3.00,82.00,3,NULL,7,'Pedido VA-0006',NOW() - INTERVAL 238 HOUR),
(21,'Salida','Traspaso a producción',4.00,52.00,3,NULL,7,'Pedido VA-0006',NOW() - INTERVAL 238 HOUR),
(19,'Salida','Traspaso a producción',2.00,113.00,3,NULL,7,'Pedido VA-0006',NOW() - INTERVAL 238 HOUR),
(20,'Salida','Traspaso a producción',2.00,52.00,3,NULL,7,'Pedido VA-0006',NOW() - INTERVAL 238 HOUR),
(13,'Salida','Traspaso a producción',18.00,232.00,3,NULL,8,'Pedido VA-0007',NOW() - INTERVAL 190 HOUR),
(14,'Salida','Traspaso a producción',18.00,132.00,3,NULL,8,'Pedido VA-0007',NOW() - INTERVAL 190 HOUR),
(15,'Salida','Traspaso a producción',18.00,390.00,3,NULL,8,'Pedido VA-0007',NOW() - INTERVAL 190 HOUR),
(5,'Salida','Traspaso a producción',2.00,94.00,3,NULL,8,'Pedido VA-0007',NOW() - INTERVAL 190 HOUR),
(6,'Salida','Traspaso a producción',1.00,81.00,3,NULL,8,'Pedido VA-0007',NOW() - INTERVAL 190 HOUR),
(20,'Salida','Traspaso a producción',1.00,51.00,3,NULL,8,'Pedido VA-0007',NOW() - INTERVAL 190 HOUR),
(11,'Entrada','Compra',20.00,55.00,2,3,NULL,'OC-0003',NOW() - INTERVAL 168 HOUR),
(8,'Entrada','Compra',2.00,6.00,2,3,NULL,'OC-0003',NOW() - INTERVAL 168 HOUR),
(9,'Entrada','Compra',10.00,24.00,2,3,NULL,'OC-0003',NOW() - INTERVAL 168 HOUR),
(3,'Salida','Traspaso a producción',8.00,84.00,3,NULL,9,'Pedido VA-0008',NOW() - INTERVAL 142 HOUR),
(11,'Salida','Traspaso a producción',5.00,50.00,3,NULL,9,'Pedido VA-0008',NOW() - INTERVAL 142 HOUR),
(5,'Salida','Traspaso a producción',4.00,90.00,3,NULL,9,'Pedido VA-0008',NOW() - INTERVAL 142 HOUR),
(7,'Salida','Traspaso a producción',1.00,22.00,3,NULL,9,'Pedido VA-0008',NOW() - INTERVAL 142 HOUR),
(19,'Salida','Traspaso a producción',1.00,112.00,3,NULL,9,'Pedido VA-0008',NOW() - INTERVAL 142 HOUR),
(20,'Salida','Traspaso a producción',1.00,50.00,3,NULL,9,'Pedido VA-0008',NOW() - INTERVAL 142 HOUR),
(16,'Salida','Traspaso a producción',12.00,276.00,3,NULL,10,'Pedido VA-0009',NOW() - INTERVAL 118 HOUR),
(13,'Salida','Traspaso a producción',6.00,226.00,3,NULL,10,'Pedido VA-0009',NOW() - INTERVAL 118 HOUR),
(15,'Salida','Traspaso a producción',6.00,384.00,3,NULL,10,'Pedido VA-0009',NOW() - INTERVAL 118 HOUR),
(17,'Salida','Traspaso a producción',1.00,6.00,3,NULL,10,'Pedido VA-0009',NOW() - INTERVAL 118 HOUR),
(18,'Salida','Traspaso a producción',1.00,6.00,3,NULL,10,'Pedido VA-0009',NOW() - INTERVAL 118 HOUR),
(19,'Salida','Traspaso a producción',1.00,111.00,3,NULL,10,'Pedido VA-0009',NOW() - INTERVAL 118 HOUR),
(4,'Salida','Traspaso a producción',5.00,50.00,3,NULL,11,'Pedido VA-0010',NOW() - INTERVAL 94 HOUR),
(8,'Salida','Traspaso a producción',1.00,5.00,3,NULL,11,'Pedido VA-0010',NOW() - INTERVAL 94 HOUR),
(9,'Salida','Traspaso a producción',1.00,23.00,3,NULL,11,'Pedido VA-0010',NOW() - INTERVAL 94 HOUR),
(7,'Salida','Traspaso a producción',1.00,21.00,3,NULL,11,'Pedido VA-0010',NOW() - INTERVAL 94 HOUR),
(10,'Salida','Traspaso a producción',1.00,8.00,3,NULL,11,'Pedido VA-0010',NOW() - INTERVAL 94 HOUR),
(19,'Salida','Traspaso a producción',1.00,110.00,3,NULL,11,'Pedido VA-0010',NOW() - INTERVAL 94 HOUR),
(20,'Salida','Traspaso a producción',1.00,49.00,3,NULL,11,'Pedido VA-0010',NOW() - INTERVAL 94 HOUR),
(19,'Entrada','Ajuste',5.00,115.00,2,NULL,NULL,'Ajuste por conteo físico',NOW() - INTERVAL 72 HOUR),
(1,'Salida','Traspaso a producción',12.00,202.00,3,NULL,12,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(5,'Salida','Traspaso a producción',3.00,87.00,3,NULL,12,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(6,'Salida','Traspaso a producción',1.50,79.50,3,NULL,12,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(21,'Salida','Traspaso a producción',2.00,50.00,3,NULL,12,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(19,'Salida','Traspaso a producción',1.00,114.00,3,NULL,12,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(20,'Salida','Traspaso a producción',1.00,48.00,3,NULL,12,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(12,'Salida','Traspaso a producción',36.00,386.00,3,NULL,13,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(15,'Salida','Traspaso a producción',18.00,366.00,3,NULL,13,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(5,'Salida','Traspaso a producción',2.00,85.00,3,NULL,13,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(6,'Salida','Traspaso a producción',1.00,78.50,3,NULL,13,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(20,'Salida','Traspaso a producción',1.00,47.00,3,NULL,13,'Pedido VA-0011',NOW() - INTERVAL 70 HOUR),
(16,'Salida','Traspaso a producción',12.00,264.00,3,NULL,14,'Pedido VA-0012',NOW() - INTERVAL 38 HOUR),
(12,'Salida','Traspaso a producción',6.00,380.00,3,NULL,14,'Pedido VA-0012',NOW() - INTERVAL 38 HOUR),
(15,'Salida','Traspaso a producción',6.00,360.00,3,NULL,14,'Pedido VA-0012',NOW() - INTERVAL 38 HOUR),
(17,'Salida','Traspaso a producción',1.00,5.00,3,NULL,14,'Pedido VA-0012',NOW() - INTERVAL 38 HOUR),
(18,'Salida','Traspaso a producción',1.00,5.00,3,NULL,14,'Pedido VA-0012',NOW() - INTERVAL 38 HOUR),
(19,'Salida','Traspaso a producción',1.00,113.00,3,NULL,14,'Pedido VA-0012',NOW() - INTERVAL 38 HOUR);

INSERT INTO inventario_pt (id_producto,existencias,stock_minimo) VALUES
(1,2,1),
(2,0,0),
(3,1,1),
(4,0,1),
(5,3,1),
(6,0,0),
(7,1,1),
(8,1,0);

INSERT INTO movimientos_pt (id_producto,tipo,motivo,cantidad,existencia_resultante,id_usuario,id_produccion,id_pedido,fecha) VALUES
(1,'Entrada','Ajuste',2,2,3,NULL,NULL,NOW() - INTERVAL 720 HOUR),
(5,'Entrada','Ajuste',3,3,3,NULL,NULL,NOW() - INTERVAL 720 HOUR),
(7,'Entrada','Ajuste',1,1,3,NULL,NULL,NOW() - INTERVAL 720 HOUR),
(1,'Entrada','Producción terminada',1,3,3,1,1,NOW() - INTERVAL 450 HOUR),
(1,'Salida','Venta',1,2,4,NULL,1,NOW() - INTERVAL 440 HOUR),
(3,'Entrada','Producción terminada',1,1,3,2,2,NOW() - INTERVAL 402 HOUR),
(3,'Salida','Venta',1,0,4,NULL,2,NOW() - INTERVAL 392 HOUR),
(5,'Entrada','Producción terminada',2,5,3,3,3,NOW() - INTERVAL 354 HOUR),
(5,'Salida','Venta',2,3,4,NULL,3,NOW() - INTERVAL 344 HOUR),
(4,'Entrada','Producción terminada',1,1,3,4,4,NOW() - INTERVAL 306 HOUR),
(4,'Salida','Venta',1,0,4,NULL,4,NOW() - INTERVAL 296 HOUR),
(7,'Entrada','Producción terminada',1,2,3,5,5,NOW() - INTERVAL 258 HOUR),
(2,'Entrada','Producción terminada',1,1,3,6,5,NOW() - INTERVAL 258 HOUR),
(7,'Salida','Venta',1,1,4,NULL,5,NOW() - INTERVAL 248 HOUR),
(2,'Salida','Venta',1,0,4,NULL,5,NOW() - INTERVAL 248 HOUR),
(1,'Entrada','Producción terminada',2,4,3,7,6,NOW() - INTERVAL 210 HOUR),
(1,'Salida','Venta',2,2,4,NULL,6,NOW() - INTERVAL 200 HOUR),
(6,'Entrada','Producción terminada',1,1,3,8,7,NOW() - INTERVAL 162 HOUR),
(6,'Salida','Venta',1,0,4,NULL,7,NOW() - INTERVAL 152 HOUR),
(3,'Entrada','Producción terminada',1,1,3,9,8,NOW() - INTERVAL 114 HOUR),
(8,'Entrada','Producción terminada',1,1,3,10,9,NOW() - INTERVAL 90 HOUR);

INSERT INTO carrito (id_cliente,id_producto,cantidad,dedicatoria) VALUES (4,5,1,'Para mi hermana'),(4,7,1,NULL);

INSERT INTO tickets_soporte (folio,id_cliente,nombre,correo,id_pedido,asunto,mensaje,estado,respuesta,id_usuario_atiende,fecha_creacion,fecha_respuesta) VALUES
('SOP-0001',2,'Diego Martínez','diego@correo.com',2,'Entrega','¿Me pueden entregar el ramo después de las 6 pm?','Resuelto','¡Claro! Lo programamos entre 6 y 8 pm. Gracias por tu compra.',5,NOW() - INTERVAL 432 HOUR,NOW() - INTERVAL 429 HOUR),
('SOP-0002',NULL,'Laura Pérez','laura.perez@correo.com',NULL,'Personalización','¿Pueden hacer el ramo de tulipanes en verde y amarillo?','Abierto',NULL,NULL,NOW() - INTERVAL 10 HOUR,NULL),
('SOP-0003',3,'Mariana López','mariana@correo.com',11,'Pedido','Quisiera cambiar la dedicatoria de mi pedido.','En atención','Ya lo pasamos a producción para cambiar la tarjeta.',5,NOW() - INTERVAL 30 HOUR,NOW() - INTERVAL 26 HOUR);

