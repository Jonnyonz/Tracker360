# Notas de los parches

Cambios de Tracker360, del más nuevo al más viejo. Cada entrada corresponde a un push a `main`.

## 1.19.0 — 2026-12-21

### Agregado
- **Verificación en dos pasos, optativa por usuario.** Viene apagada. Cada uno la activa desde la página nueva
  **Mi seguridad** (`/seguridad.html`: escudo al pie del menú del panel y botón en la Colectora). Se escanea un QR
  con una app de autenticación, se confirma un código y se reciben 8 códigos de recuperación de un solo uso.
  Activarla cierra las sesiones de los otros dispositivos. Desde ahí, después de la contraseña (o de Google) el
  ingreso pide el código de 6 números (`POST /api/auth/login/mfa`). Un mismo código no sirve dos veces.
- **El administrador puede quitarla** (Usuarios → Editar → "Quitar la verificación en dos pasos") para quien perdió
  el celular y los códigos. La lista de usuarios marca "2 PASOS" en quien la tiene.
- **Captcha después de 2 fallos.** Con dos claves o códigos errados en la cuenta (desde cualquier IP) o desde esa IP,
  el ingreso pide una prueba de trabajo (formato ALTCHA, sin servicios de terceros) que el navegador resuelve solo
  en menos de un segundo. Pedir el captcha no gasta intentos; el límite de 5 intentos y el bloqueo siguen igual. Un
  usuario inexistente se comporta igual que uno real.

### Cambiado
- jztech-core 0.3.0 (suma `segno` para el QR). Migración `0014_mfa_y_captcha` (columnas nuevas en `users`, se
  aplica sola al arrancar).

## 1.18.0 — 2026-11-19

### Agregado
- **Imagen Docker publicada.** Cada versión se publica sola en GitHub Container Registry
  (`ghcr.io/jonnyonz/tracker360:vX.Y.Z` y `:latest`) cuando se crea el tag: la arma GitHub Actions
  (`.github/workflows/imagen.yml`), que antes verifica que el tag coincida con la versión del código.
- **`install.sh` baja la imagen en vez de compilar.** Al instalar o actualizar con Docker baja la imagen de la
  versión instalada y deja `TRACKER360_IMAGE` en el `.env`. Actualizar ya no depende de Docker Hub ni de compilar
  en el servidor. Si no puede bajarla (todavía no está publicada, no hay conexión con `ghcr.io`, o el código no
  está parado en el tag de su versión), **compila en el servidor como antes**. `TRACKER360_BUILD=1` fuerza
  compilar. Al terminar dice cuál usó ("Imagen: ...").
- La instalación sin Docker (`install-native.sh`) no cambia. El sistema tampoco: esta versión solo cambia cómo se
  distribuye. Sin migración.

## 1.17.1 — 2026-11-16

### Cambiado
- **Política de Privacidad y Términos al día.** Estaban en la 1.3.0 y no nombraban lo que entró después. La
  política ahora dice: que cada pedido despachado guarda fecha, ola, patente, transportista y quién lo cargó cuando
  lo informa el Escáner Flex; que la Colectora lee los códigos con la cámara sin guardar imágenes; qué puede leer y
  cargar un sistema conectado por clave (canales, JZBill, expedición); que el ingreso con Google crea una solicitud
  de acceso y que la pantalla de ingreso carga el componente de Google aunque no se use; que el webhook de despacho
  lleva el nombre del cliente y la dirección; y que el registro de auditoría y las copias previas a cada
  actualización no se borran solos. Los términos suman JZBill y el Escáner Flex a las integraciones y la
  responsabilidad sobre las claves. Solo textos, sin cambios en el sistema.

## 1.17.0 — 2026-11-12

### Cambiado
- **Rediseño, fase 8** (`design_handoff_tracker360`): Colectora Móvil. Solo frontend, sin endpoints nuevos; la
  secuencia de escaneo (SKU, ubicación, cantidad) y lo que se envía al servidor no cambian.
  - **Cabecera oscura:** logo en el inicio y botón Volver en las demás pantallas (también con Esc; desde un
    escaneo vuelve a su lista), punto verde o rojo según haya red, y el usuario.
  - **Inicio:** tarjetas con la cantidad pendiente de cada tarea, pedidos urgentes y conteos asignados.
  - **Listas:** número, estado, tipo de envío (Flex con barra roja), urgencia y barra de avance del pedido.
  - **Escaneo:** visor de cámara con mira, indicador de los tres pasos, tarjeta con lo que hay que leer (SKU,
    ubicación, artículo y cuánto falta), botones − y + para la cantidad y hoja de ruta con todas las líneas (las
    completas tildadas y la actual resaltada).
  - **Recepción:** botón **Saltar** para el destino, que es opcional.
  - **Inventario:** lista de las lecturas recién registradas.
  - **Control puntual:** el resultado muestra Sistema, Físico y Diferencia.
  - **Avisos:** abajo, con un punto de color según el resultado. Aviso de **sin conexión** bajo la cabecera.
  - La colectora usa los colores y tipografías de la suite, en claro y oscuro.
  - No se muestran las unidades y líneas del turno: la API no las informa.

### Corregido
- Sin cámara disponible, al entrar por segunda vez a un escaneo la pantalla no arrancaba el paso 1.

## 1.16.0 — 2026-11-12

### Cambiado
- **Rediseño del panel, fase 7** (`design_handoff_tracker360`): Configuración. Solo frontend, sin endpoints nuevos.
  - **General por grupos:** cada grupo lleva el título y la descripción a la izquierda y una tarjeta con sus filas a
    la derecha: Empresa, Seguridad y Sesiones, Numeración, Operativa y Depósito, Módulos avanzados, Impresoras y
    Plantillas ZPL, Tiendas online, Canales de venta, Escáner Flex, Google, Actualizaciones, Eventos del sistema,
    API para desarrolladores y Webhooks.
  - **Interruptores:** las opciones de sí/no dejan de ser listas desplegables.
  - **Barra fija abajo:** **Descartar** (vuelve a lo guardado) y **Guardar configuración**.
  - **Usuarios:** aviso arriba cuando hay solicitudes de acceso por aprobar; el rol SUPERVISOR se ve en ámbar.
  - **Soporte:** muestra la versión instalada.
  - **Tiendas online:** la tienda activada y con conexión lleva la marca Conectada.

### Agregado
- **Empresa:** el nombre de la aplicación y el CUIT que encabezan la hoja A4 de la venta de mostrador ahora se
  editan desde Configuración (antes solo por base de datos).

### Corregido
- El estado de Google en Configuración decía siempre INACTIVO; ahora refleja si el ingreso con Google está activo.

## 1.15.0 — 2026-11-12

### Cambiado
- **Rediseño del panel, fase 6** (`design_handoff_tracker360`): Auditoría de Inventario. Solo frontend, sin endpoints nuevos.
  - **Sesiones de conteo en tarjetas:** cada una muestra el sector, la sucursal y la fecha, el estado (Abierta, En
    revisión, Cerrada), la modalidad (ciego, en caliente o en frío), el operador y la acción que corresponde
    (Escanear Físico o Revisar diferencias).
  - **Sesiones en revisión:** la tarjeta muestra cuántas diferencias tiene y el total de faltantes y sobrantes (lo
    mismo que se ve al abrir Revisar diferencias).
  - **Atajos en píldora:** Hoy (lo que se ve al entrar, como antes), Esta semana, Para revisar y Todas. Los filtros
    de siempre quedan detrás del botón **Filtros**.
  - No se muestran el número de sesión ni la barra de ubicaciones contadas: la API todavía no los informa.

## 1.14.0 — 2026-11-12

### Cambiado
- **Rediseño del panel, fase 5** (`design_handoff_tracker360`): Depósitos. Solo frontend, sin endpoints nuevos.
  - **Tres columnas en la misma pantalla:** sucursales (código, dirección, cantidad de sectores y de ubicaciones),
    sectores de la sucursal elegida (con su cola de impresión) y ubicaciones del sector elegido. Reemplaza a la lista
    de sucursales con la ventana "Sectores".
  - **Grilla de ubicaciones:** cada celda muestra el código y si está libre o qué artículo tiene (con "+N" si hay más
    de uno; al pasar el cursor se ve el detalle con cantidades). Conserva el buscador por código o detalle.
  - "+ Nuevo sector", "+ Nueva ubicación" e "Importar" quedan en la cabecera de su columna, con la sucursal o el
    sector elegido ya cargado. El supervisor solo consulta.
  - No se muestra el porcentaje de ocupación (la API no informa la capacidad de cada ubicación) ni el botón para
    imprimir etiquetas de ubicación (no hay impresión de ese tipo de etiqueta).

## 1.13.0 — 2026-11-12

### Cambiado
- **Rediseño del panel, fase 4** (`design_handoff_tracker360`): Artículos. Solo frontend, sin endpoints nuevos.
  - **Lista + ficha:** la búsqueda de siempre (mismos filtros, por páginas) llena la lista de la izquierda con SKU,
    descripción, stock y tipo; al elegir un artículo se ve su ficha a la derecha, sin abrir ventanas.
  - **Ficha del artículo:** SKU, tipo, descripción y categoría; stock total, cantidad de ubicaciones con stock y de
    ubicaciones asignadas; tabla de stock por ubicación (sucursal, sector, ubicación y cantidad); datos del artículo
    o, si es combo, sus componentes; y los movimientos de los últimos 30 días.
  - **Acciones en la ficha:** Editar, Imprimir etiqueta (abre la impresión con el SKU ya cargado) y Ver traza (abre
    Reportes, Traza de Artículos, con el SKU y el reporte generado). El supervisor solo ve Ver traza.
  - Pestañas **Todos, Simples, Combos y Sin stock** como atajos de los filtros Tipo y Stock, y campo **Orden** en la
    búsqueda (reemplaza a los títulos de columna que se tocaban para ordenar).
  - El botón "Stock" y su ventana de desglose se reemplazan por la tabla de la ficha.
  - No se muestran EAN, lote, condición, reservado ni cuarentena por artículo: la API todavía no los informa.

## 1.12.0 — 2026-11-12

### Cambiado
- **Rediseño del panel, fase 3** (`design_handoff_tracker360`): Compras y Recepción. Solo frontend, sin endpoints nuevos.
  - **Órdenes de compra, Remitos de entrada, Traspasos y Devoluciones pasan a bandeja lista + detalle**, como
    Pedidos: a la izquierda las pestañas por estado con su cantidad y la lista (número, fecha, proveedor o recorrido y
    estado); a la derecha el detalle del documento elegido, con sus datos, las líneas y las observaciones. Ya no se abre
    una ventana aparte para ver el detalle.
  - Columnas de las líneas según el documento: Pedido / Recibido / Pendiente en las órdenes, Remito / Controlado /
    Diferencia en los remitos (con el origen de cada línea, la ubicación y el lote) y Solicitado / Movido / Pendiente en
    los traspasos.
  - **Remitos con artículos en cuarentena:** el detalle muestra un aviso por cada artículo que llegó sin figurar en el
    remito, con **Aprobar ingreso** y **Rechazar**; al resolverlo se actualiza el detalle sin salir de la pantalla.
  - Sigue sin listarse nada hasta buscar. Atajos nuevos **De hoy** y **Últimos 30 días**; los filtros de siempre quedan
    detrás del botón **Filtros**.
  - En Inicio, "Ver" de un traspaso activo y "Revisar" de un remito con diferencias abren ese documento en su bandeja.
  - Las devoluciones muestran los datos de cabecera y las observaciones: el detalle de artículos por devolución no
    está disponible en la API todavía.
  - Las facturas de compra no cambian (se consultan en Reportes).

## 1.11.0 — 2026-11-11

### Cambiado
- **jztech-core 0.1.6 → 0.2.0.** El panel de administración toma el sistema visual común de la suite desde la
  librería: `admin.html` enlaza `/jz/suite.css` (tokens claro/oscuro, reset, enlaces, animaciones, `.badge`,
  `.btn-link`, `.btn-sm`, `.muted/.sec/.cap`) antes de `admin.css`, que pierde esas reglas duplicadas y conserva
  solo lo propio del panel. Mismos colores que antes; la hoja se sirve con caché inmutable por versión del core.
  La pantalla de login, la colectora móvil y los documentos no cambian.

## 1.10.0 — 2026-11-07 (publicada junto con la 1.11.0)

### Cambiado
- **Rediseño del panel, fase 2** (`design_handoff_tracker360`): Inicio y Pedidos. Solo frontend, sin endpoints nuevos.
  - **Inicio como tablero en vivo** (`js/inicio.js`): KPIs clicables (pedidos pendientes con urgentes y listos para
    empacar, unidades pickeadas hoy, ciclo carga → despacho, traspasos activos), pedidos pendientes con canal y barra de
    avance (los Flex primero), productividad de los últimos 7 días en barras, "Requiere tu atención" (Flex sin preparar,
    listos para empacar, remitos con diferencias, conteos para revisar), traspasos activos y eventos del sistema con
    OK/ERROR. Datos: `/api/admin/dashboard`, `/api/admin/documents`, `/api/admin/purchase-remitos?status=COMPLETED_DIFF`
    y `/api/inventory/sessions?status=REVIEW`.
  - **Pedidos como bandeja** (`js/pedidos.js`): atajos en píldora (Para empacar, De hoy, Urgentes) y botón Filtros que
    muestra los campos de siempre; bandejas Pendientes / En picking / Completos / Despachados / Full / Cancelados sobre el
    resultado de la búsqueda; lista con número, canal (FLEX, ML, JZBILL, MANUAL, FULL), cliente, "hace X" y avance; detalle
    con líneas (SKU, descripción, ubicación sugerida, pedido, pickeado, estado), participantes (creó, pickeó, empacó,
    despachó), observaciones y footer con Cancelar pedido, Hoja A4, Imprimir etiqueta y **Empacar y despachar** (solo con
    el picking completo). Sigue la regla de no listar nada hasta buscar. El supervisor ve todo sin acciones de cambio.
  - Desde Inicio y desde Ctrl+K un pedido se abre directamente en su bandeja.

## 1.9.0 — 2026-11-07

### Cambiado
- **Panel de administración con el sistema visual de JZTech Suite** (`design_handoff_tracker360`, fase 1: estructura
  y componentes). Solo frontend: no cambian endpoints, migraciones ni backend (salvo el número de versión).
  - Barra lateral oscura por grupos (Operación, Catálogo, Tiendas online, Análisis, Sistema) con contador de pedidos
    pendientes, desplegables con línea guía, interruptor de Modo Ayuda, acceso a la Colectora y pie con el usuario y
    su rol. En celular se abre con el botón de menú y se cierra tocando fuera o con la X.
  - Cabecera de cada módulo con rótulo del grupo (Inicio: "En vivo · fecha" y saludo por nombre) y acciones a la
    derecha; subpestañas en Compras y Recepción y en Reportes.
  - **Buscador Ctrl+K**: módulos, acciones (nuevo pedido, artículo, remito, orden, traspaso, ajuste, conteo, control
    puntual) y búsqueda rápida de un SKU o un pedido con las funciones de cada sección.
  - Formularios y detalles en **panel lateral derecho** en lugar de modales centrados (mismos `openModal` /
    `closeModal`), avisos en toast abajo al centro, panel de Modo Ayuda con cabecera azul.
  - Tarjetas, tablas, badges, botones, filtros y filas de Configuración con los tokens del handoff (claro y oscuro).
    Las variables CSS anteriores quedan como alias, así el JS que pinta con estilos en línea sigue igual.
  - Pendiente para las fases siguientes: Inicio como tablero en vivo, Pedidos y Compras como bandeja lista + detalle,
    ficha de Artículos, Depósitos en columnas, conteos en tarjetas, Configuración por grupos y la Colectora Móvil.

## 1.8.0 — 2026-10-31

### Agregado
- **Ajustes de stock** (menú *Ajustes de Stock*, pedido de Jonny): sumas y restas de stock por fuera de remitos y
  conteos. Al entrar no se lista nada: se busca con un campo por dato (número, desde, hasta, sucursal, sector,
  usuario creador, concepto, SKU). *Crear ajuste* pide sucursal, sección (sector), concepto y observación opcional,
  y los artículos se agregan uno por uno (SKU, Suma o Resta, cantidad; ubicación si el sector trabaja con
  ubicaciones; lote si los lotes están activados). *Continuar* muestra el resumen con los totales y ahí se
  confirma, se vuelve a editar o se descarta (Esc también descarta). Número correlativo `AJ-000001`; cada línea es
  un movimiento `AJUSTE` con ese número como referencia (Traza de artículos); auditoría `Ajuste de stock
  registrado`. Las restas no dejan stock negativo salvo *Permitir stock negativo*; las líneas repetidas se suman.
  El supervisor consulta y no crea. API: `GET/POST /api/admin/stock-adjustments`, `GET .../{número}`,
  `GET .../next-number` (admin), `GET .../reasons`. Migración 0013.
- Configuración, Numeración: **Conceptos de ajuste de stock** (uno por línea; por defecto Rotura, Vencimiento,
  Faltante, Sobrante, Error de carga, Consumo interno, Otro).

## 1.7.0 — 2026-10-30

### Agregado
- API de canales: un pedido con `shipping.type = "MOSTRADOR"` es una **venta de mostrador**: la mercadería ya se
  entregó (el facturador JZBill emitió el comprobante), así que descuenta el stock al crearse (mismo origen que el
  picking; respeta *Permitir stock negativo*) y queda **Despachado** sin picking ni empaque. No depende del ajuste de
  Configuración de la venta manual: lo declara el canal. Sin stock suficiente se rechaza con 400 "Stock
  insuficiente" y no se crea nada; el canal lo muestra como error. Su cancelación, total o parcial (la nota de
  crédito), devuelve el stock al lugar de donde salió aunque el pedido esté despachado; el resto sigue Despachado.
- Pedidos y Canales muestran el envío *Mostrador*.

## 1.6.0 — 2026-10-29

### Agregado
- **Venta de mostrador** (Configuración, *Pedido de venta manual como venta de mostrador*, desactivado por defecto).
  Activado, el pedido manual descuenta el stock al crearse (mismo origen que el picking: primero lo que vence
  antes; respeta *Permitir stock negativo*), queda **Despachado** sin pasar por picking ni empaque, y abre la hoja
  A4 para entregar con la mercadería. Las devoluciones se registran en Devoluciones. Los pedidos de los canales
  (Mercado Libre) siguen el circuito normal.
- **Hoja A4 del pedido** (botón *Hoja A4* en Pedidos, admin y supervisor): emisor, cliente, dirección, origen,
  estado, fechas y líneas con SKU, descripción, cantidad y entregado. No es una factura y no lleva precios.
- Varias instalaciones en el mismo servidor: los contenedores se llaman según el proyecto de Docker Compose
  (`<carpeta>_api` y `<carpeta>_db`; la instalación existente, en la carpeta `tracker360`, no cambia).

## 1.5.1 — 2026-10-29

### Agregado
- Canales de venta: tienda **JZBill (facturador)** para la clave con la que JZBill importa el catálogo. No es una
  tienda online: no aparece en Configuración, Tiendas online, ni tiene módulo de publicaciones. La ventana de la
  clave explica dónde cargarla en JZBill.

## 1.5.0 — 2026-10-29

### Agregado
- API de canales: `GET /api/v1/channel/items`, el catálogo de artículos (SKU, descripción, categoría, activo y si es
  combo), de solo lectura, con la misma clave de canal y el mismo paginado que el stock (`?skus=A,B` o
  `?after=<último SKU>&limit=500`). Sirve para que otra aplicación, como el facturador JZBill, importe los artículos
  desde Tracker360 y no haya que cargarlos dos veces. Los precios no son de Tracker360.

## 1.4.0 — 2026-10-16

### Agregado
- **Despacho desde el Escáner Flex** (Configuración, tarjeta *Escáner Flex*, desactivado por defecto). Activado,
  **Empacar** imprime la etiqueta y el pedido queda **Empacado (esperando carga)**: pasa a **Despachado** recién
  cuando el Escáner Flex cierra la ola en la que se cargó (y ahí se avisa al canal, como siempre). Desactivado,
  Empacar sigue despachando en el mismo paso.
- Clave propia para el Escáner (`tex_...`, botón *Generar clave*; se muestra una sola vez y la anterior deja de
  valer). No sirve para la API de canales, ni la de un canal para esta.
- API para el Escáner: `GET /api/v1/expedicion/envios/{número de envío}` (pedido, etapa y si se puede cargar) y
  `POST /api/v1/expedicion/envios/{número de envío}/despacho` (ola, patente, transportista y quién cargó; repetirlo
  no cambia nada). Rechaza con el motivo un pedido sin empacar, cancelado o Full.
- Pedidos: estado **Esperando carga** con *Re-imprimir*, y filtro *Empacado (esperando carga)*. *Para empacar* ya no
  muestra los empacados.

### Cambiado
- Cancelar una parte de un pedido empacado que espera la carga lo vuelve a *Para empacar* (el paquete cambió).
- La etiqueta de un canal que llega con el pedido ya empacado se imprime en el momento (antes, solo si ya estaba
  despachado).
- Migración `0011_empaque_y_carga` (`documents.packed_at`, `documents.dispatch_ref` e índice por número de envío).

## 1.3.7 — 2026-10-15

Tag `v1.3.7`.

### Cambiado (dependencias alineadas en las cuatro apps)
- Mismas versiones en Tracker360, JZPass, JZTravell y JZ Middle: FastAPI 0.143.1 (Starlette 1.8.0), Uvicorn
  0.54.0, Pydantic 2.14.1, asyncpg 0.32.0, argon2-cffi 25.1.0, httpx 0.28.1, bcrypt 5.0.0 y `jztech-core` 0.1.6.
  Las dependencias indirectas se actualizaron a su última versión compatible. Todas tienen binarios para
  Python 3.11 a 3.13 (la instalación sin Docker sigue sin necesitar compilador).
- FastAPI agrega desde la 0.142 la dependencia `opentelemetry-api` (paquete oficial de OpenTelemetry).
- `jztech-core` 0.1.6: con bcrypt 5, una clave de más de 72 caracteres contra un hash bcrypt viejo ya no da error.
- Se sacan del lockfile `qrcode`, `Pillow` y `aiofiles`, que no usaba ningún archivo del sistema (la imagen
  queda más chica), y `argon2-cffi` como dependencia directa (llega por `jztech-core`).


### Arreglos
- `install.sh` (Docker) ya no levanta los contenedores con `--remove-orphans`. En un servidor compartido, Docker
  puede contar como "huérfanos" del proyecto contenedores de otras aplicaciones con la misma etiqueta de proyecto, y
  los borraba. El único servicio que se sacó del compose (el Caddy de las versiones anteriores, `tracker360_caddy`)
  se sigue borrando por su nombre.

## 1.3.6 — 2026-10-13

Tag `v1.3.6`.

### Agregado
- **Módulo Mercado Libre: aviso de stock 0.** Un cartel arriba del listado explica que, si un artículo queda sin
  disponible en Tracker, la conexión deja la publicación en 0 y Mercado Libre la pausa (se reactiva sola cuando
  vuelve a haber stock). Si hay publicaciones en esa situación, el cartel las cuenta y lleva al listado. Nueva
  situación **"Sin stock en Tracker: queda en 0"** (resumen, filtro y columna Situación): publicaciones que se
  sincronizan y cuyo SKU tiene 0 disponible para el canal (según sus sucursales y su modo de stock; el stock en
  cuarentena no cuenta). `GET /api/admin/sales-channels/{id}/listings` acepta `problem=SIN_STOCK` y devuelve
  `summary.sin_stock`. Instructivo actualizado.

### Arreglos
- Módulo Mercado Libre: con más de 500 publicaciones por página, las que pasaban de la 500 se mostraban sin el
  disponible de Tracker ("-").

## 1.3.5 — 2026-10-08

Tag `v1.3.5`.

### Arreglos
- **Panel: "Tiempo de Ciclo Promedio"** siempre mostraba 0 h y dejaba un error `[KPI Error] avg_cycle` en el log
  cada vez que se abría el panel (consultaba una columna `updated_at` que los pedidos no tienen). Ahora se guarda el
  momento del despacho (migración `0010`, columna `documents.dispatched_at`) y el KPI promedia carga → despacho de
  los pedidos despachados en los últimos 30 días. Los pedidos despachados antes de actualizar no cuentan.

## 1.3.4 — 2026-10-08

Tag `v1.3.4`: arreglos de la auditoría de seguridad del 2026-10-08 y lo que estaba sin versión del 2026-10-07/08.

### Seguridad
- **Canales de venta:** una cantidad no finita (dos líneas del mismo SKU que suman infinito, o `NaN` al cancelar)
  quedaba guardada, dejaba el picking caído para todos y el pedido sin poder cancelarse. Ahora se rechaza con 400 (también cantidades
  mayores a 1.000.000.000, cuyas sumas no entran en un float), y la migración `0009` impide guardar `NaN`, `Infinity`
  o valores fuera de rango en `document_lines` por cualquier camino. Si una base ya tiene
  filas así, hay que corregirlas a mano.
- **Devolución + cancelación:** cancelar un pedido que ya tenía una devolución reingresaba el mismo stock dos veces.
  Ahora se rechaza (409 "El pedido tiene devoluciones registradas").
- **Agente de impresión:** el token seguía andando después de cambiarle la clave o bajarle el rol a quien lo
  autorizó, y revivía si se creaba otro usuario con el mismo nombre. Ahora se revoca en esos casos y se valida el rol
  en cada uso.
- **Claves de entrada (`inbound_api_keys`):** el hash guardado servía como si fuera la clave. Ya no.
- **Etiquetas del canal:** se rechazan las que traen comandos de configuración de la impresora (reset, red, clave,
  cambio de prefijo, SGD de Zebra, etc.), también partidos con saltos de línea, y cualquier texto fuera de los bloques
  `^XA...^XZ`; si quedó guardada una así, se imprime la etiqueta de Tracker.
- **install.sh (Docker):** el `.env` (con la clave del superusuario de Postgres) y las copias de la base quedaban
  legibles para cualquier usuario del servidor. Ahora `.env` 600, `backups/` 700 y copias 600 (también corrige las
  instalaciones anteriores al volver a correrlo).
- **Instaladores:** la clave de la base ya no se pasa como argumento de `psql` (se veía en la lista de procesos y en el
  log de sudo): va por stdin o por el entorno del contenedor.
- `TRUSTED_PROXIES` sigue por defecto en `127.0.0.1/32,::1/128,172.16.0.0/12`. Si algún equipo que no sea el proxy
  llega directo al puerto de la API desde ese rango, poné en el `.env` solo la IP del proxy.

### Cambiado
- Canales de venta: botón **Rotar clave** también en la tarjeta de canales de Configuración y en el modal
  **Configuración** del canal (antes solo en "Ver canales").
- Las casillas de verificación del panel ya no ocupan todo el ancho: en el modal del canal "Todas las sucursales" y
  "Canal activo" quedan alineadas con su texto.

### Corregido
- Se quitó el aviso de arranque "SECRET_KEY no esta configurada... las sesiones se cierran en cada reinicio": era
  falso, las sesiones viven en la base desde la 1.1 y `SECRET_KEY` ya no se usa.

## Sin versión todavía (2026-10-07)

### Documentación
- README al día con la seguridad actual: sesiones guardadas en la base (ya no JWT), protección CSRF con
  `X-CSRF-Token`, tiempo de sesión configurable, límite de login por IP y usuario, versiones del stack, y
  `SECRET_KEY` marcada como ya no usada. Limitaciones actualizadas: Mercado Libre funciona por el middleware y la
  API de canales; faltan la carga de facturas de compra y la administración de webhooks desde el panel.

## 1.3.3 — 2026-10-07

Tag `v1.3.3`, publicado en GitHub Releases: menú lateral más corto.

### Cambiado
- **Configuración** pasa a ser un desplegable con **General**, **Usuarios**, **Soporte** e **Instructivo** (antes eran
  tres botones sueltos del menú y el Instructivo estaba abajo). El supervisor sigue viendo solo Soporte e
  Instructivo.
- Abrir un desplegable del menú (Compras y Recepción, Reportes, Configuración) cierra los demás.
- Con el menú angosto, las opciones de un desplegable abierto no ocupan lugar: el menú entra en la pantalla sin barra
  de desplazamiento. La barra de desplazamiento del menú ya no se muestra (en pantallas muy bajas se desplaza igual
  con la rueda o el dedo).

## 1.3.2 — 2026-10-07

Tag `v1.3.2`, publicado en GitHub Releases: arreglos de instalación y arranque que aparecieron al actualizar un
servidor real.

### Arreglado
- La API ya no queda "muerta" si al arrancar no puede entrar a la base (base todavía levantando, contraseña que no
  coincide): responde 503 mientras tanto y **sigue reintentando cada 5 segundos**; al conectar prepara el esquema
  como en un arranque normal. Antes quedaba en 503 hasta reiniciar el contenedor. El log dice la causa (por
  ejemplo, que `POSTGRES_PASSWORD` del `.env` no es la que tiene la base).
- `install.sh`: si la API no entra porque la contraseña de la base no coincide con el `.env` (un `.env` rehecho o
  tocado por un instalador viejo), la pone en la base igual que en el `.env` y espera a que la API responda. Los
  datos no se tocan.
- `install.sh`: si hay archivos del programa modificados a mano (por ejemplo un `install.sh` viejo copiado encima),
  dice cuáles y el comando para volver a la versión publicada, en vez de un error genérico. Si se corre una copia del
  instalador guardada en otra carpeta, sigue con el `install.sh` de la instalación (una copia vieja no actualiza).
- `install.sh`: el resumen final muestra la versión instalada y, si la API no responde, ya no dice "se instaló e
  inició correctamente".

## 1.3.1 — 2026-10-07

Tag `v1.3.1`, publicado en GitHub Releases: documentación pública de la API de canales.

### Agregado
- Documentación **pública** de la API de canales de venta (`/api/v1/channel/*`), para pasarle a quien integra una
  tienda o un sistema propio: Swagger en `/api/v1/docs`, ReDoc en `/api/v1/redoc` y el esquema OpenAPI en
  `/api/v1/openapi.json`. No pide usuario y no muestra datos ni el resto de la API; para usar la API sigue haciendo
  falta la clave del canal (botón "Authorize"). Explica autenticación, modos de stock e idempotencia de pedidos.
- Configuración, API para desarrolladores: botón **API de canales (pública)**. Instructivo: sección para
  desarrolladores en Canales de venta.

### Arreglado
- `install.sh`: si se corría desde la carpeta de arriba de la instalación (por ejemplo con el clon en
  `tracker360/tracker360`), intentaba clonar de nuevo y fallaba con "la carpeta tracker360 ya existe y no está
  vacía", sin actualizar. Ahora encuentra la instalación (`tracker360/` o `tracker360/tracker360/`) y la actualiza; si
  la carpeta tiene otra cosa, explica desde dónde correrlo y cómo encontrar la instalación, sin tocar nada.

## 1.3.0 — 2026-10-07

Tag `v1.3.0`, publicado en GitHub Releases: arreglos previos a la venta, importación desde Excel y
instaladores sin Caddy.

### Agregado
- Importar artículos acepta **Excel nativo (.xlsx)**, **texto separado por tabulaciones (.txt/.tsv)** y CSV con
  `;` o `,` (el Excel argentino guarda con `;`), en UTF-8 o en la codificación de Windows (no se pierden las
  tildes). Los encabezados se reconocen con o sin tildes y mayúsculas. Lo mismo para importar ubicaciones y
  asignar artículos a ubicaciones. El `.xls` viejo (Excel 97-2003) da un mensaje para guardarlo como `.xlsx`.
  Lectura sin dependencias nuevas y con límites (10 MB, 50.000 filas, ZIP inflado).
- La importación informa cuántos artículos son nuevos, cuántos se actualizaron y qué filas no se cargaron. Un
  artículo actualizado sin medidas o peso conserva los que tenía. Admite largo_cm, ancho_cm, alto_cm y peso_kg
  (con coma decimal).
- **+ Nuevo artículo** en Artículos (alta de a uno, con validación de SKU repetido) y **Descargar plantilla**
  en la importación.
- Cancelación parcial desde el canal: `POST /api/v1/channel/orders/{ref}/cancel` acepta
  `{"lines":[{"sku","quantity"}]}`; sin cuerpo sigue siendo total.

### Arreglado
- Preparador (celular): los campos de escaneo procesan al apretar Enter (el lector lo manda al final), no con
  cada carácter; en la recepción ciega se controla solo el SKU y si no está en el remito avisa y sigue.
- Picking: dos preparadores no pueden sacar el mismo stock a la vez (bloqueo de la fila); se elige la ubicación
  que tiene stock del artículo; los pedidos **Full** no se pueden pickear.
- Movimientos internos: el stock de origen se bloquea antes de controlarlo (no queda negativo).
- Pedido manual: rechaza SKU que no existen y pedidos sin artículos, junta las líneas del mismo SKU y guarda la
  dirección de entrega elegida (o la principal del cliente).
- Recepción: la ubicación se busca en el sector del remito.
- Ubicaciones: no se puede repetir un código en el mismo sector (alta e importación las saltea y lo informa).
- Canales nuevos: modo de stock por defecto "disponible menos comprometido" (los de Mercado Libre existentes
  pasan a ese modo), para no vender dos veces lo que ya está pedido.
- La versión sale de un solo lugar (`backend/__init__.py`).

### Panel
- Configuración: la tarjeta **API para desarrolladores** tiene la clave de la API y los enlaces a la
  documentación de los endpoints (Swagger y ReDoc, solo para el administrador).
- Páginas legales: se agrega el domicilio del prestador (General Urquiza 1240, CABA).
- Se sacó lo que no funcionaba: Swagger/ReDoc y webhooks de la tarjeta de API (queda "Clave de la API"),
  Facturas del menú de Compras, la carga masiva del pedido manual y las opciones de Configuración que el sistema
  no usaba (prefijos de traspaso y pedido, nombre, CUIT, modalidad de conteo, etc.). "Prefijo para
  Devoluciones" ahora sí se guarda. La tarjeta de reabastecimiento aparece solo si está activado.
- Pedido manual: la lupa busca clientes por CUIT o nombre y carga sus direcciones (la principal primero).
- Depósitos: **Importar ubicaciones** (general y dentro de cada sector); "Asignar artículos a ubicaciones".
- Estados de pedidos, remitos, traspasos y conteos, y acciones de auditoría, en castellano en todo el panel y la
  colectora.
- Mensajes de error claros (datos inválidos, servidor que no responde, sin red); en la colectora el error no se
  repite dos veces.
- Tiendas sin conector todavía (Tiendanube, WooCommerce, Shopify, PrestaShop, Empretienda): "Próximamente".
- Accesibilidad: se puede hacer zoom en el celular, Esc cierra los modales, el botón del menú tiene etiqueta.
- Instructivo: alta de artículos, importación (formatos, columnas, plantilla), ubicaciones por sector y escaneo
  con Enter.

### Rendimiento
- Migración 0008: índices para picking, stock, movimientos y pedidos abiertos (índice parcial), que mantienen
  rápidas las pantallas con muchos pedidos históricos.

### Cambiado (instaladores sin Caddy)
- `install.sh` (Docker) e `install-native.sh` ya no levantan ni instalan Caddy: instalan Tracker360 y lo dejan
  escuchando por http en su puerto (8001) de todas las interfaces (`TRACKER360_BIND` lo cambia). El HTTPS lo pone
  el proxy del servidor. Al terminar muestran dónde quedó escuchando, la dirección pública (`TRACKER360_DOMAIN`,
  que queda en `ALLOWED_ORIGINS`) y el token inicial. `TRACKER360_PROXY_IP=<IP>` suma a `TRUSTED_PROXIES` la IP de
  un proxy que esté en otro equipo. Se saca el servicio `caddy` y su perfil `https` del compose, y los modos
  `TRACKER360_HTTPS=si|no|proxy` (se ignoran con un aviso).
- Instalaciones existentes: al volver a correr el instalador con Docker se saca el contenedor `tracker360_caddy`,
  la carpeta `caddy/` y las claves que ya no se usan del `.env`, y la API pasa a escuchar en todas las interfaces;
  los volúmenes de certificados de Caddy no se borran solos (el instalador muestra el comando). Sin Docker, un
  Caddy configurado por una versión anterior no se desinstala (puede usarlo otra app): el instalador avisa cómo
  sacarlo.

## 1.2.0 — 2026-10-06

Tag `v1.2.0`, publicado en GitHub Releases: tiendas online.

### Agregado (tiendas online)
- Configuración tiene la tarjeta **Tiendas online**, con un interruptor "Trabaja con ..." por tienda: Mercado
  Libre, Tiendanube, WooCommerce, Shopify, PrestaShop y Empretienda. Vienen desactivadas y no aparecen en el
  menú; al activar una, su módulo se suma al menú lateral con su logo. Se guarda al tocar el interruptor y queda
  en la auditoría (`ONLINE_STORE_ENABLED` / `ONLINE_STORE_DISABLED`). Solo el administrador las cambia.
- Al activar una tienda que todavía no tiene conexión, un aviso explica que la instala JZ Tech Solutions, con
  el correo (asunto ya cargado) y la web. El módulo de esa tienda muestra lo mismo hasta que tenga un canal.
- Cada canal de venta es de una tienda (campo **Tienda** al crearlo o editarlo; `platform` en la API, por
  defecto Mercado Libre, así el middleware y los scripts de antes siguen igual). El módulo de cada tienda
  muestra solo sus canales; lo propio de Mercado Libre (MLA, Full) se ve solo en el suyo. Los canales
  muestran el logo de su tienda en Configuración.
- API: `GET /api/online-stores` (cualquier usuario: arma el menú; el módulo sigue siendo solo del admin) y
  `PUT /api/admin/online-stores/{tienda}` con `{"enabled": true|false}`.

### Cambiado
- El módulo fijo "Mercado Libre" del menú pasa a ser el de la tienda activada. Al actualizar, una instalación
  que ya tenía canales queda con Mercado Libre activada (migración 0007), así el módulo no desaparece; las demás
  tiendas arrancan desactivadas.

## 1.1.0 — 2026-10-06

Tag `v1.1.0`, publicado en GitHub Releases. Junta los cambios posteriores a 1.0.0.

### Agregado (HTTPS en la instalación con Docker)
- `install.sh` configura HTTPS: levanta un contenedor de Caddy (`tracker360_caddy`, perfil `https` del compose)
  delante de la API. Con dominio saca el certificado solo; sin dominio usa la IP del servidor con la CA local de
  Caddy y deja el certificado raíz en `caddy/ca-local.crt`. Si el 443 ya está en uso, queda en el primero libre
  entre 8443, 9443 y 10443 (si están todos ocupados, no toca nada y lo avisa). Así se
  puede ingresar desde otras PCs, colectoras y celulares también con Docker (antes, sin dominio, quedaba por
  http y la sesión no se guardaba). Al terminar muestra un aviso con la dirección y qué hacer con el
  certificado. Las instalaciones existentes lo reciben al volver a correr el instalador. Para no usarlo:
  `TRACKER360_HTTPS=no ./install.sh`.
- Al actualizar, `install.sh` sigue con la versión recién bajada de sí mismo (antes terminaba con la anterior y
  los cambios del instalador recién se aplicaban en la corrida siguiente). Por eso, en instalaciones de antes de
  este cambio, la primera corrida actualiza y hace falta una segunda para que quede el HTTPS.
- Si HTTPS no se puede configurar (todos los puertos ocupados o sin IP), ya no queda guardado como desactivado:
  la próxima corrida lo vuelve a intentar. Solo `TRACKER360_HTTPS=no` lo desactiva de forma permanente.

### Cambiado (páginas legales)
- Términos y política de privacidad identifican al prestador: JZ Tech Solutions es el nombre de fantasía
  (JZTech-Solutions) de Jonaiker Jimenez, CUIT 20-95803618-4, Responsable Monotributo.
- Política de privacidad revisada según la Ley 25.326 de Protección de los Datos Personales: quién es el
  responsable de los datos (la organización) y el papel de JZ Tech Solutions como prestador de servicios de
  tratamiento (art. 25), base del tratamiento, datos sensibles, transferencias internacionales (Google,
  webhooks), plazos para ejercer los derechos (acceso en 10 días corridos, rectificación o supresión en 5 días
  hábiles), la leyenda obligatoria de la Agencia de Acceso a la Información Pública y lo que le corresponde a la
  organización (informar e inscribir sus bases de datos).
- Términos y condiciones: ley aplicable y jurisdicción argentinas, propiedad intelectual (Ley 11.723), aclaración
  de que los documentos de Tracker360 no reemplazan a los comprobantes fiscales de ARCA, y la limitación de
  responsabilidad ajustada al Código Civil y Comercial (art. 1743) y a la Ley 24.240 de Defensa del Consumidor.

### Corregido
- Alta manual de pedidos: con un CUIT que no corresponde a un cliente activo da el error "Cliente no encontrado"
  (antes creaba el pedido sin cliente y sin avisar). Un CUIT de solo proveedor o de un cliente dado de baja
  tampoco sirve. El rechazo no gasta un número de pedido, y el CUIT se reconoce aunque se pegue con espacios.

## 1.0.0 — 2026-10-05

Primer release estable (tag `v1.0.0`, publicado en GitHub Releases). No cambia código: marca como versión
1.0.0 todo lo que está abajo. Verificado con la suite de tests de la Fase 1 (485 en verde) y el instalador
nativo en Debian 12/13 y Ubuntu 24.04. Desde acá, cada release se numera (1.x).

## 2026-10-05

### Agregado (instalación sin Docker)
- Instalador para servidores sin Docker: `sudo ./install-native.sh` (Debian 12/13, Ubuntu 24.04). Deja Tracker360
  como servicio del sistema (`tracker360`, usuario propio sin login, código de solo lectura), con su base y rol
  en el PostgreSQL del servidor y Caddy con HTTPS delante: con `TRACKER360_DOMAIN` saca el certificado solo; sin
  dominio usa la IP del servidor con la CA local de Caddy. Así se puede ingresar desde otras PCs (antes, sin
  dominio, la instalación quedaba por http y la sesión no se guardaba). Instala las dependencias sin compilar,
  verificando los hashes, y se puede volver a correr sin pisar secretos ni configuración agregada a mano.
- Actualizador `sudo tracker360-actualizar` (`--buscar`, `--volver`): arma la versión nueva aparte, respalda la
  base, cambia y verifica que responda; si no responde, vuelve solo a la versión anterior y, si el esquema cambió,
  restaura la base como estaba.
- `.gitattributes`: los scripts de Linux siempre con finales de línea LF.

### Cambiado (dependencias)
- Versiones de las dependencias alineadas con JZ Middle ML-Tracker y JZPass: FastAPI 0.141.1 (Starlette 1.7),
  uvicorn 0.54, pydantic 2.13.5, asyncpg 0.31, Pillow 12.3 y python-multipart 0.0.32. Las anteriores no tenían
  paquetes binarios para Python 3.13 (el de Debian 13), así que no se podían instalar sin compilar fuera de
  Docker. Sin cambios para el usuario; la imagen de Docker sigue en Python 3.11.

## 2026-10-03

### Arreglado (ubicaciones)
- Crear una ubicación sin descripción (desde Depósitos, dejando el campo vacío) daba "Error interno del
  servidor": la descripción es opcional y el panel la manda vacía. Encontrado al configurar una instalación
  nueva en la VM de pruebas.

### Arreglado (instalador y actualización)
- Volver a correr `install.sh` para actualizar no actualizaba: reconstruía la misma versión que ya estaba
  instalada. Ahora trae la última versión publicada (`git pull --ff-only`; con cambios locales o sin conexión
  se detiene sin tocar nada), guarda antes una copia de la base en `backups/` y recién ahí reconstruye.
  `TRACKER360_NO_UPDATE=1` reconstruye sin actualizar.
- Corrido desde la carpeta donde se instaló con `curl ... | bash`, intentaba clonar otra vez y fallaba
  porque `tracker360/` ya existía: ahora actualiza esa instalación.
- `install.sh` no tenía permiso de ejecución en el repositorio: `./install.sh` (como dice el README) daba
  "Permiso denegado".
- Con `curl ... | bash`, la copia de la base (`docker compose exec`) leía la entrada estándar y se comía el
  resto del instalador, que terminaba sin reconstruir; ahora la copia no lee la entrada.
- Instalaciones anteriores: la primera vez hay que actualizar con el `curl ... | bash` o con `git pull` a mano,
  porque su instalador es el viejo.

### Agregado (devoluciones)
- Pantalla de alta de devoluciones (Compras y Recepción → Devoluciones → "+ Nueva devolución"; antes el
  formulario no funcionaba). Se busca el pedido por número, venta del canal, cliente o comprador (solo los
  completos o despachados, también los de Mercado Libre), se elige la sucursal y el sector donde entra la
  mercadería y se carga cuánto vuelve de cada artículo y en qué estado: operativo (vuelve a la venta) o
  cuarentena (apartado para revisar). Muestra lo preparado y lo ya devuelto y no deja pasarse; al guardar
  aparece en el historial.

### Arreglado (devoluciones)
- El alta de devoluciones no controlaba nada del pedido: se podía devolver un pedido sin preparar, un artículo
  que no estaba en el pedido o más unidades de las preparadas (también devolviendo el mismo pedido varias
  veces). Cada devolución suma stock, así que eso inflaba el inventario. Ahora solo se devuelven pedidos
  completos o despachados, solo sus artículos y como mucho lo preparado menos lo ya devuelto (dos devoluciones
  simultáneas del mismo pedido no pueden pasarse del total).
- El cliente de la devolución se toma del pedido. Antes era obligatorio y no se controlaba: se podía cargar un
  cliente que no era el del pedido, y los pedidos de canales de venta (Mercado Libre, sin cliente cargado) no se
  podían devolver. API: en `POST /api/admin/returns` el `customer_id` pasa a ser opcional; si viene, tiene que
  ser el del pedido. Ruta nueva `GET /api/admin/returns/orders?q=` (pedidos que se pueden devolver, por número,
  venta, cliente o comprador) y el detalle del pedido suma `returned` (lo ya devuelto por SKU).

### Agregado
- Instructivo completo (`/instructivo.html`): guía de todo el sistema, de los primeros pasos a Mercado Libre paso
  a paso, con índice, problemas frecuentes, glosario, modo oscuro y versión para imprimir.

- Sección Soporte en el panel (para administradores y supervisores): contacto de JZ Tech Solutions, qué incluir
  al reportar un problema y acceso al instructivo, al modo ayuda y a las condiciones de uso. Acceso al
  instructivo en el menú lateral y enlaces a instructivo, privacidad, términos y soporte en la pantalla de ingreso.

### Arreglado
- Artículos: los botones Anterior/Siguiente y el orden por columna no hacían nada (las funciones no
  existían). Ahora paginan y ordenan por SKU, descripción o stock. `GET /api/admin/items` con `page=0` daba
  error 500 y `limit` no tenía tope: ahora page empieza en 1 y limit va de 1 a 200.
- Seguridad, colectora: "Cerrar sesión" no cerraba la sesión (borraba una cookie vieja de antes de las
  sesiones del servidor y recargaba la misma pantalla con la sesión abierta). Ahora la cierra en el servidor y
  vuelve a la pantalla de ingreso, igual que el panel.
- Colectora: el botón "Modo Escritorio" para volver al panel no aparecía nunca. Ahora se ve para
  administradores y supervisores (el preparador no tiene panel, así que no lo ve).
- En el instructivo, el índice ahora marca el Glosario (la última sección) al llegar al final de la página.
- El modo ayuda no se veía: le faltaban los estilos, así que la explicación aparecía fuera de la pantalla y no
  se marcaba qué tenía ayuda. Ahora marca los elementos con ayuda, muestra la explicación junto al elemento y
  suma un recuadro "Ayuda de esta pantalla" con los pasos principales y un enlace a esa parte del
  instructivo. Funciona tocando en pantallas táctiles y se cierra con Esc.

### Cambiado
- Mercado Libre: la búsqueda de publicaciones tiene un campo por dato (publicación MLA, SKU, título, cuenta,
  estado en ML y situación) en lugar de un solo buscador; se pueden combinar y alcanza con una parte. API:
  `GET /api/admin/sales-channels/{id}/listings` acepta `sku`, `listing`, `title`, `account` y `status`
  (opcionales); `q` y `problem` siguen igual.
- Auditoría de Inventario: al entrar muestra solo las sesiones de conteo de hoy. Para ver otras se busca por
  fechas, sucursal, sector, estado (abierta, en revisión, cerrada), modalidad (HOT o COLD) y operador; el
  botón "Hoy" vuelve a las del día. API: `GET /api/inventory/sessions` acepta esos filtros (opcionales) y
  `limit`; sin filtros devuelve todas, como antes (las usa la colectora).
- Pedidos: la pantalla ya no lista los últimos 100 al entrar. Se busca con los atajos "Para empacar", "De hoy"
  y "Urgentes", o por número de pedido o de venta del canal, cliente o comprador, SKU, estado, canal, cuenta,
  tipo de envío, urgente y fechas. Cada pedido muestra la fecha, URGENTE y, si vino de un canal, el canal, la
  venta y el tipo de envío; los estados se ven en castellano. API: `GET /api/admin/documents` acepta esos
  filtros (opcionales) y `limit`, y suma `created_at`, `external_ref`, `external_account`, `shipping_type`,
  `urgent` y `channel_code`; sin filtros responde igual que antes.
- Compras y Recepción: en el menú se despliega como Reportes, con un módulo por tipo (Órdenes de Compra,
  Remitos de Entrada, Facturas, Traspasos y Devoluciones). Cada historial no lista nada hasta buscar y tiene
  sus propios filtros (número, proveedor o cliente, sucursal o sector, OC, estado y fechas); el botón "Nuevo"
  del encabezado abre el formulario de alta (el supervisor no lo ve). Facturas y Devoluciones por ahora solo
  se consultan: su carga desde el panel sigue en preparación. Los atajos del tablero y "Crear ODT" de
  reabastecimiento abren el módulo correspondiente. API: los historiales (`purchase-orders`,
  `purchase-remitos`, `purchase-invoices`, `transfer-orders`, `returns`) aceptan filtros opcionales por campo
  y fechas (`date_from`, `date_to`); `search` sigue igual y `limit` va de 1 a 500.
- Artículos: la pantalla ya no lista todo al entrar. Se busca por SKU, descripción, categoría, ubicación
  asignada, tipo (simple o combo) y stock (con stock, sin stock o negativo); con los campos vacíos, Buscar
  muestra el catálogo por páginas de 25. API: `GET /api/admin/items` acepta `category`, `location`, `combo`
  (SI/NO) y `stock` (CON/SIN/NEGATIVO), todos opcionales.
- Depósitos: la pantalla lista solo las sucursales, con cuántos sectores y ubicaciones tiene cada una. Cada
  sucursal tiene "Configuración" (editar sus datos; solo administrador) y "Sectores", que muestra sus sectores
  y, en cada uno, sus ubicaciones con un buscador. Desde ahí se crean sectores y ubicaciones con la sucursal o
  el sector ya elegidos. Antes se veían juntas las tablas completas de sectores y ubicaciones.
- Clientes y Proveedores: la pantalla ya no lista todo al entrar. Se busca por CUIT/CUIL (con o sin guiones,
  también una parte), razón social, rol y dirección (calle, localidad, código postal o etiqueta); con los campos
  vacíos, Buscar muestra los primeros 200. Al crear o editar se repite la última búsqueda. API:
  `GET /api/admin/entities` acepta los filtros opcionales `tax_id`, `name`, `role`, `address` y `limit`; sin
  filtros responde igual que antes (lo usan los selectores de otras pantallas).
- Configuración: tarjeta nueva "Eventos del sistema" con los últimos 6 registros de la auditoría, marcados
  APROBADO o ERROR (ingresos fallidos, accesos no autorizados, claves de canal inválidas, alertas), y acceso a
  la auditoría completa. En Auditoría General esas acciones se ven en rojo. API: `GET /api/admin/logs` acepta
  `limit` (por defecto 100, máximo 500) y cada registro trae `result` (`OK` o `ERROR`).
- Configuración, Canales de venta: la tarjeta ya no lista todos los canales. Muestra los cuatro más activos
  (más pedidos en los últimos 7 días) y el botón "Ver canales" abre la lista completa. Cada canal tiene los
  botones "Configuración" y "Eventos"; Eventos muestra sus últimos pedidos (venta, cuenta, tipo de envío y
  estado) y los avisos de stock y de estado que Tracker le dejó. API: la lista de canales suma `orders_7d` y
  hay una ruta nueva, `GET /api/admin/sales-channels/{id}/events` (solo administrador).
- El acceso a Mercado Libre del menú lateral usa el isotipo de Mercado Libre (el oficial, en sus colores).
- Política de privacidad y términos actualizados y con el mismo estilo del panel (tema claro y oscuro). Ahora
  describen cómo funciona hoy el sistema: sesiones del lado del servidor (ya no JWT), protección CSRF, datos
  que llegan de los canales de venta (comprador y envío de Mercado Libre), cuánto se guarda cada cosa y el
  contacto de soporte. Los términos indican la licencia correcta, GNU AGPLv3 (decían GPLv3).

## 2026-10-02

### Agregado
- Canales de venta desde el panel (Configuración, Canales de venta): alta, edición (nombre, stock que se
  informa y sucursales), activar o desactivar y rotar la clave. La clave se muestra una sola vez, con un
  botón para copiarla y la explicación de dónde cargarla en el middleware de Mercado Libre.
- Módulo Mercado Libre en el panel: las publicaciones que informa el canal (cuenta, SKU, estado y stock en
  Mercado Libre) junto con el disponible que Tracker les manda, con un resumen de las que se sincronizan
  y de las que no (sin SKU, SKU que no está en Tracker, Full o con error), filtros y búsqueda.
- Pedidos urgentes: un canal de venta puede marcar un pedido como urgente (por ejemplo las ventas Flex de
  Mercado Libre, que se entregan en el día). Los urgentes salen primero en la lista de preparación y en
  las olas de picking, y en la pantalla del preparador se ven con la marca URGENTE.

### Cambiado
- Las ventas Full de un canal (las que salen del depósito del marketplace, como Mercado Libre Full) ahora
  se registran en Tracker con el estado FULL, en vez de rechazarse. Se ven en la lista de pedidos y en
  los reportes del canal, pero no descuentan ni comprometen stock y no entran al picking, al empaque ni a
  devoluciones. El canal las puede cancelar; una cancelación parcial no las manda al picking.

## 2026-10-01

### Agregado
- Canales de venta: Tracker puede conectarse con sistemas externos de venta (el primero va a ser
  Mercado Libre). El administrador da de alta el canal, que recibe su propia clave de acceso, y elige
  cómo se informa el stock: el disponible, o el disponible menos lo ya comprometido en pedidos, y de
  qué sucursales. (`f846161`)
- Los canales de venta pueden cargar pedidos en Tracker: llegan con el número de la venta del canal,
  la cuenta y el envío, se preparan como cualquier pedido y el canal los puede cancelar. Si el mismo
  pedido llega dos veces se registra una sola. En las listas se ve el nombre del comprador. (`3e57033`)
- Los canales de venta pueden consultar el stock disponible de cada artículo según su configuración
  (con o sin lo comprometido en pedidos abiertos, y de las sucursales elegidas). (`ea87670`)
- Los canales de venta reciben los cambios: cuándo cambia el stock de un artículo y cuándo uno de
  sus pedidos se empieza a preparar, queda listo, se despacha o se cancela. (`77caba8`)
- Si el canal de venta manda su etiqueta de envío (por ejemplo la de Mercado Libre), al empacar se
  imprime esa en lugar de la de Tracker. (`beeb3cd`)

### Seguridad
- El navegador ya no ejecuta código JavaScript escrito dentro de las páginas, solo el de los archivos
  del sistema: si alguien lograra meter código en un dato (un nombre, una descripción), no se ejecuta.
  Para el usuario no cambia nada. (`a219a83`, `2b37925`, `0292ea2`)
- Las etiquetas de artículo ya no se pueden romper con caracteres especiales en el código o la
  descripción del artículo (pasaba lo mismo que se había corregido en las etiquetas de pedido). (`eea5cf4`)
- El bloqueo por claves mal ingresadas ahora es por usuario: si alguien se equivoca varias veces,
  se bloquea solo esa cuenta en esa conexión y no el resto del depósito. Tampoco se puede esquivar el
  bloqueo entrando con otra cuenta ni mandando muchos intentos a la vez. (`42c252a`)
- Protección contra CSRF: otra página abierta en el navegador ya no puede hacer operaciones en
  Tracker360 usando tu sesión. Para el usuario no cambia nada. (`5263861`)
- Las sesiones ahora se guardan en el servidor y se pueden cerrar de verdad. "Cerrar sesión" cierra
  solo el dispositivo donde se usa (antes cerraba todos). Cambiar la clave de un usuario,
  desactivarlo o borrarlo cierra todas sus sesiones al instante. Al actualizar, todos los usuarios
  tienen que volver a iniciar sesión una vez. (`b1a4bd9`)

### Corregido
- Empacar y despachar un pedido daba "Error interno del servidor" (desde el 2 de septiembre). (`d11048e`)
- Los avisos a otros sistemas (webhooks de stock y de despacho) salen recién cuando el cambio quedó
  guardado, y si el otro sistema no responde se reintentan solos durante una hora y media. Antes
  podían avisar un cambio que todavía no estaba guardado, o perderse si fallaban. (`ad01c51`)
- Número de pedidos, traspasos, órdenes de compra y devoluciones: si dos personas cargan un documento
  a la vez con el mismo número sugerido, el primero que lo guarda se queda con ese número y el otro
  recibe el siguiente, con un aviso que dice cuál le tocó (antes uno de los dos recibía un error).
  (`6084d38`)
- La impresión de etiquetas de artículo desde la integración (`/api/admin/print-jobs`) usa la
  plantilla de Configuración aunque nunca se haya guardado la Configuración. (`1d0ff7b`)
- El ajuste "duración de la sesión" de Configuración ahora se respeta (antes la sesión duraba
  siempre 4 horas). Vale para las sesiones que se abran después de cambiarlo, entre 5 minutos y 7
  días. (`5cce370`)
- La configuración inicial ya no puede crear dos administradores si se envía el formulario dos
  veces al mismo tiempo: la segunda alta espera y se rechaza. (`dd67505`)

### Cambiado
- Los números de pedidos, órdenes de compra, traspasos y devoluciones los asigna el sistema, en
  orden correlativo, y ya no se pueden escribir a mano. Los de facturas y remitos de compra se siguen
  cargando como hasta ahora. Para integraciones: el campo del número se sigue aceptando pero se
  ignora; la respuesta trae el número asignado. (`3afb6b8`)
- Si un reporte o el kardex fallan por un problema interno, ahora queda registrado con todo el
  detalle para poder revisarlo, y la pantalla muestra "Error interno del servidor". (`1f4f652`)
- Limpieza interna del código (los módulos se importan de una sola forma y las consultas a la
  base reciben todos los valores como parámetros). No cambia nada del
  funcionamiento. (`592d1a3`, `81eb8af`, `ceb40d9`, `250cf33`, `b12f5aa`, `7e0cfe9`)
- La estructura de la base de datos ahora se actualiza con migraciones numeradas: cada cambio se
  aplica una sola vez y queda registrado. Si una actualización de la base falla, el sistema no
  arranca a medias y el error queda en el registro. Las instalaciones existentes se actualizan
  solas al reiniciar, sin perder datos. (`cfe7ea3`, `a7185d3`)
- Una dependencia menos (PyJWT), que ya no se usa. (`09f2d2f`)
- Los avisos y errores internos del servidor (conexión a la base, webhooks, reportes, indicadores)
  quedan en el registro del servidor con su nivel de gravedad y el detalle completo, en el mismo
  formato que el resto. No cambia nada de lo que ve el usuario. (`d4b3b23`)

## 2026-09-30

### Agregado
- **Observaciones en los documentos.** Pedidos y traspasos muestran sus observaciones dentro del
  propio documento (botón "Detalle"), con fecha y autor. Cualquiera que pueda ver el documento
  puede agregar una, incluido el supervisor. Las observaciones no se editan ni se borran, para
  que queden como registro. Las que genere el sistema aparecen marcadas como "Sistema". Remitos
  y órdenes de compra las van a tener cuando se habilite su pantalla. (`d769b71`, `f5d1fe9`)

- **Órdenes de compra.** Ya se pueden emitir desde "Compras y Recepción" (antes el formulario
  no guardaba nada): proveedor, sucursal de recepción con su dirección, número automático y
  artículos. El historial muestra el estado y el botón "Detalle" abre la orden con lo pedido, lo
  recibido y lo pendiente de cada artículo, más sus observaciones. El supervisor puede
  consultarlas pero no emitirlas. (`9d66025`, `5ae20ac`)
- **Dirección de las sucursales.** En "Depósitos" cada sucursal tiene calle, número, localidad y
  código postal, y se puede editar. Es la dirección de entrega de las órdenes de compra. (`7c71d4b`)

- **Remitos de compra.** Ya se pueden registrar desde "Compras y Recepción" (antes el formulario
  no guardaba nada). Primero se elige el proveedor y aparecen sus órdenes de compra pendientes;
  en cada una se indica cuánto llegó. Contra una orden no se puede recibir más de lo pendiente: lo
  que llegó de más se carga en la sección "Artículos", junto con lo que llegó sin orden. Un
  remito puede tomar varias órdenes y una orden puede recibirse en varios remitos. Al registrar,
  cada orden pasa a "Parcial" o "Completada". El stock entra, como hasta ahora, cuando el depósito
  controla el remito con el celular. El historial tiene "Detalle" con el origen de cada artículo y
  las observaciones. (`5b11cd3`, `f9a1840`)

- **Reporte "Diferencias de Recepción" (Reportes).** Muestra, por proveedor y período, lo que faltó
  y lo que sobró en los remitos ya controlados y los artículos que llegaron sin figurar en el
  remito (con su estado: en cuarentena, aprobado o rechazado). Arriba, un resumen por proveedor
  para los reclamos; cada fila abre su remito. Se puede exportar a CSV. (`f2f01bb`, `c5e5967`)
- **Control ciego de remitos en el celular (con segundo control).** El depósito ya no ve cuánto
  dice el remito: escanea lo que llegó y ve lo que lleva contado. Si llega más, el excedente se
  agrega como artículo suelto, con aviso al operario y una observación en el remito. Si llega un
  artículo que no figura en el remito, se registra como "no esperado" y queda en cuarentena: está
  en el depósito pero no se puede vender, preparar ni transferir hasta que un administrador o
  supervisor lo apruebe (pasa a disponible y se suma al remito) o lo rechace (sale del stock para
  devolverlo). El control termina con "Finalizar control" y el remito queda "Ingresado" o
  "Controlado con diferencias", con los faltantes y sobrantes anotados en sus observaciones.
  (`3d5b904`, `2e1731e`, `8a2ada3`)
- **Opción "Trabaja con segundo control de stock en remitos" (Configuración).** En "No" (por
  defecto), al registrar un remito la mercadería suma al stock en ese momento y el remito queda
  "Ingresado". En "Sí", el remito queda "Pendiente de control" y el stock entra cuando el depósito
  lo escanea con el celular. Cada remito sigue el modo que había al registrarlo. (`f1c5173`)
- **Trabaja con lotes (Sí/No).** El ajuste de Configuración (ahora "Trabaja con lotes y
  vencimientos") existía pero no hacía nada. Ahora, si está en "No", ningún formulario pide lote;
  si está en "Sí", todos lo piden, en el panel y en el celular. (`72fecdb`)

### Cambiado
- Tracker360 empieza a usar la librería común de JZTech (`jztech-core`), la misma que JZTravell y
  JZPass: por ahora, el cálculo de la IP real del cliente. Las dependencias quedan fijadas con
  verificación de integridad. No cambia nada del funcionamiento. (`e69f142`, `6477d2f`)
- Las contraseñas se guardan con el esquema común de `jztech-core` (Argon2id con los parámetros
  recomendados). Las actuales siguen funcionando y se actualizan solas en el próximo ingreso;
  nadie tiene que cambiar su clave. (`95da518`)
- Los errores inesperados del servidor quedan registrados con todo su detalle y la pantalla muestra
  un aviso claro ("Error interno del servidor") en vez de fallar sin mensaje. (`6d9c8ab`)
- Las cabeceras de seguridad comunes también salen de `jztech-core`; el navegador ahora solo
  permite usar la cámara (para escanear) y bloquea ubicación y micrófono, que no se usan. (`3ac3c46`)
- Los tests automáticos ya no forman parte del repositorio: se mantienen aparte, fuera del
  código del sistema. No cambia nada del funcionamiento.
- **El número de remito es único por proveedor.** Dos proveedores pueden usar el mismo número
  sin chocar; un mismo proveedor no puede repetirlo. (`1187f4b`)
- En la lista de pedidos, el botón "Participantes" ahora se llama "Detalle" y abre el pedido
  con su avance, sus participantes y sus observaciones. (`f5d1fe9`)

### Corregido
- **Seguridad: la autorización del agente de impresión vence si no se usa en 90 días** (cada uso
  la renueva, así que un agente en uso no la pierde; uno abandonado tiene que volver a
  autorizarse desde el navegador). Además, el agente solo puede confirmar trabajos que siguen
  pendientes. (`cd1adea`)
- **Reportes y traza de artículos: un filtro inválido ya no devuelve todos los datos**; se avisa
  del error. (`e689514`)
- **Los avisos del panel vuelven a verse con su color** (verde, rojo o amarillo según el caso) y con
  la X para cerrarlos. (`f484f1f`)
- **Etiquetas de pedido: ya salen con el número y el destino.** Antes quedaban con el texto
  "{{ORDER_NUM}}" porque no se reemplazaba; además, un nombre de cliente ya no puede alterar la
  etiqueta. (`16c51c4`)
- **Integraciones: el stock informado como disponible ya no incluye la mercadería en
  cuarentena.** (`9789701`)
- **Un identificador mal formado ahora devuelve un error claro** en vez de un error interno del
  servidor. (`e826cf9`)
- **Conteo "en caliente": ya no descuenta dos veces lo que se vendió mientras se contaba.** La
  diferencia ahora tiene en cuenta los movimientos del local abierto entre la foto y el momento en
  que se contó cada artículo, y la pantalla de revisión muestra exactamente lo que se va a
  aplicar. El conteo "en frío" sigue ajustando el stock a lo contado, y lo que no se contó queda
  como está. (`a2866c1`)
- **Conteos: la mercadería en cuarentena ya no altera el ajuste** del stock disponible. (`f625858`)
- **Picking: el stock se descuenta de donde realmente está.** Una ubicación mal escaneada ya no
  descuenta de otra sucursal (se rechaza), no se puede pickear un artículo sin stock salvo que la
  empresa permita stock negativo, y cada pickeo queda registrado en el stock. Con lotes, sale del
  lote que vence primero. Vale para el picking por pedido y por olas. (`7246ad3`)
- **Seguridad: dar de alta un usuario con un nombre existente ya no lo pisa.** Antes le cambiaba
  la contraseña y el rol (por ejemplo, a administrador); ahora avisa que ya existe. El rol tiene
  que ser administrador, supervisor o preparador. (`c4155ec`)
- **Seguridad: la documentación de la API (`/docs`, `/redoc`) ya no es pública**: pide sesión de
  administrador. (`ea7530c`)
- **Seguridad: los errores de los webhooks ya no muestran datos internos** (direcciones o
  puertos del servidor); se ve un mensaje general y el detalle queda en el registro. (`a6fddd4`)
- **Impresión de etiquetas: máximo 5000 por pedido de impresión**, para que un pedido no pueda
  encolar millones de trabajos. (`c25bea5`)
- **Seguridad: el selector de operario del conteo escapa el nombre de usuario.** (`19252ee`)
- **Reportes: los datos de los filtros ya no se piden dos veces** al entrar a un reporte. (`81d0e1c`)
- **Artículos: un SKU con símbolos (`&`, `<`, `'`) ya abre su stock y su edición.** (`1142141`)
- **Picking por ola: ya no se puede pickear un pedido cancelado o despachado** que llegue en la
  ola; el escaneo se rechaza nombrando esos pedidos. (`48655d1`)
- **Traspasos: se respeta el lote y la ubicación de destino de cada línea.** Antes el stock salía
  y entraba sin lote, y el destino se buscaba en cualquier sucursal; ahora, sin indicar destino se
  usa el de la línea, y una ubicación de otro sector se rechaza. (`8cb8b3d`)
- **Devoluciones: una sucursal o sector inválidos ya no mandan la mercadería al primer depósito**:
  se rechazan, y el sector tiene que pertenecer a la sucursal. (`10eabd6`)
- **Arranque del servidor más seguro:** ya no borra y vuelve a crear en cada inicio las
  relaciones de los pedidos con sus clientes (si fallaba, quedaban borradas). (`c984e07`)
- **Seguridad: el selector de sectores de la impresión masiva ya no permite inyectar código**
  con un nombre o código de cola de impresión malicioso. (`41952d3`)
- **Pantallas del panel alineadas en computadora.** Las tarjetas se veían descuadradas: en
  Depósitos y en Compras quedaban todas en la columna izquierda con la derecha vacía, y en Inicio
  y Configuración las columnas terminaban a alturas distintas. Ahora se ordenan en filas
  alineadas que ocupan todo el ancho (probado a 1366 y 1920 px), y una tabla ancha se desplaza
  dentro de su tarjeta en vez de salirse. (`138139d`)
- **Seguridad: las exportaciones a CSV ya no pueden ejecutar fórmulas en Excel.** Un nombre de
  proveedor o artículo que empezara con "=", "+", "-" o "@" (por ejemplo, un enlace malicioso) se
  ejecutaba al abrir el archivo; ahora se exporta como texto. Vale para todos los reportes. De
  paso, las cantidades en 0 ya no salen vacías. (`5558a30`)
- **El stock en cuarentena ya no se puede preparar ni transferir**, ni aparece como ubicación
  sugerida en el picking o la reposición. (`a8bc359`)
- **Acentos rotos en el celular y en partes del panel** (por ejemplo "Permiso de c?mara"): algunos
  archivos estaban guardados en otra codificación. (`d6661e4`)
- **Recepción: si un artículo figura en varias líneas del remito, el escaneo reparte entre ellas**
  (primero las que tienen pendiente) y respeta el lote y la ubicación de cada línea. (`d8e0939`)
- **Formularios con varios artículos: agregar una fila ya no borra lo que se había escrito en las
  anteriores.** Pasaba en traspasos, pedidos manuales, órdenes de compra, remitos y facturas.
  (`bcdfbf9`)
- **Traspasos: ya no se puede transferir más de lo que dice la orden.** El escaneo se rechaza con
  el aviso "Solo faltan N", igual que en el picking. (`c2807e2`)
- **Traspasos: ya no se puede sacar del origen más stock del que hay.** Antes, con 2 unidades en
  la ubicación de origen se podían transferir 5 y el origen quedaba en -3. Ahora se rechaza
  mostrando lo disponible, salvo que esté activada la opción de permitir stock negativo. (`60b6b7c`)
- **Picking: ya no se puede recolectar más de lo que pide el pedido.** Antes, si faltaban 2
  unidades y se escaneaban 50, el sistema las aceptaba: la línea quedaba en 58 de 10 y se
  descontaban 50 del stock. Ahora el escaneo se rechaza con el aviso "Solo faltan N" y no se
  toca ni el pedido ni el stock. Vale para el picking por pedido y por olas. (`2385e63`)
- **Picking: se rechazan las cantidades en cero, negativas o inválidas.** Una cantidad negativa
  restaba de lo recolectado y sumaba stock que no existía. (`2385e63`)
- **Recepción, traspasos, pedidos, conteos y devoluciones: se rechazan las cantidades negativas o
  inválidas.** Antes se aceptaban y desordenaban el stock: un traspaso con una cantidad inválida
  podía dejar el stock de un artículo ilegible y el traspaso como terminado; uno con cantidad
  negativa devolvía mercadería al origen; un conteo podía guardar -1 y el ajuste lo aplicaba al
  stock; se podían crear pedidos con cantidades negativas. En conteos contar 0 sigue siendo
  válido, y en devoluciones un artículo en 0 se sigue tomando como "no devuelto". (`9399036`)
