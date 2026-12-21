# Tracker360 WMS

Sistema de gestión de depósitos (WMS) liviano: sucursales, sectores y ubicaciones, maestro de
artículos, stock con kardex, recepción de mercadería, armado y despacho de pedidos (picking y
packing) con etiquetas ZPL, traspasos internos, conteos cíclicos y devoluciones. Incluye una
vista móvil para operarios con lectura de códigos por cámara y un agente de impresión para
Windows. Parte de **JZTech Suite**. Software libre, pensado para correr en una PC de oficina
común.

- [Funcionalidades](#funcionalidades)
- [Detalle técnico](#detalle-técnico)
- [Instalación rápida con Docker](#instalación-rápida-con-docker)
- [Instalación en el servidor (sin Docker)](#instalación-en-el-servidor-sin-docker)
- [Acceso desde la red (HTTPS)](#acceso-desde-la-red-https)
- [Configuración](#configuración)
- [Agente de impresión](#agente-de-impresión)
- [Operación](#operación)
- [Estado y limitaciones conocidas](#estado-y-limitaciones-conocidas)
- [Contribuir y licencia](#contribuir-y-licencia)

---

## Funcionalidades

| Rol | Pantalla | Qué puede hacer |
|---|---|---|
| `ADMIN` | `/admin` (panel) | Todo: usuarios, sucursales/sectores/ubicaciones, artículos (combos, ubicaciones fijas, importación CSV), stock y kardex, pedidos de venta, traspasos, conteos, reportes, configuración, agentes de impresión, logs de webhooks. |
| `PREPARADOR` | `/mobile` (colectora o celular) | Recepción de remitos, picking y packing de pedidos, traspasos, conteos asignados. Lectura de códigos con la cámara (QR, Code 128, EAN-13, Code 39, DataMatrix). |
| `SUPERVISOR` | `/admin` (consulta) | Consulta todo lo operativo sin modificarlo: dashboard, artículos, stock y traza, reportes, depósitos, clientes y proveedores, compras, traspasos. Controla los pedidos: estado, avance y quiénes participaron (quién pickeó y cuántas unidades, quién lo creó y lo despachó). También opera conteos y autoriza agentes de impresión. No ve usuarios, configuración ni logs, y no crea, edita ni cancela nada (sí puede agregar observaciones a los documentos). |

Flujos principales:

- **Compras:** órdenes de compra a un proveedor con sucursal de recepción (su dirección es la
  de entrega), número correlativo (`OC-000001`) y seguimiento de lo pendiente por línea.
- **Remito de compra:** se elige el proveedor, se carga la cabecera y los artículos en dos
  secciones: *Artículos* (sueltos) y *Órdenes de compra* (las pendientes de ese proveedor). Un
  remito puede tomar varias OC y una OC puede recibirse en partes; contra una OC el tope es lo
  pendiente (lo que llega de más se carga como suelto). Registrar el remito lo cierra y descuenta
  lo pendiente de cada OC. Con la opción *Trabaja con segundo control de stock en remitos* en
  "No" (por defecto) la mercadería suma al stock al registrar; en "Sí", el remito queda pendiente
  y el stock entra cuando el depósito lo controla con el celular.
- **Control de remitos en el depósito (segundo control):** ciego (el operario no ve cuánto dice el
  remito, solo escanea lo que llegó). Lo que sobra se agrega como suelto con aviso y observación;
  lo que no figura en el remito entra en *cuarentena* (en el depósito pero no disponible) hasta que
  un ADMIN o SUPERVISOR lo apruebe o lo rechace. Al finalizar, el remito queda *Controlado* o
  *Controlado con diferencias*, con los faltantes y sobrantes como observación. El picking y los
  traspasos solo usan stock `OPERATIVO`.
- **Reporte de diferencias de recepción:** faltantes, sobrantes y no esperados por proveedor y
  período, con resumen por proveedor para los reclamos y exportación a CSV.
- **Recepción:** escaneo de un remito de proveedor contra lo esperado; el stock entra a la
  ubicación sugerida (putaway).
- **Salida:** pedido de venta → picking (por pedido u olas) → packing → despacho. Al despachar
  se imprime la etiqueta y se avisa por webhook.
- **Cancelación (solo admin):** total o parcial, antes del despacho. Lo ya pickeado de la parte
  cancelada vuelve al stock exactamente como estaba antes de prepararlo (misma ubicación, lote,
  condición y números de serie), con el movimiento `Retroceso de PDV ID:<pedido>` en la traza.
- **Interno:** traspasos entre sectores (ODT) con sugerencias de reposición; conteos cíclicos
  por sector con revisión y ajuste; control puntual de stock.
- **Ajustes de stock:** sumas y restas con concepto (rotura, vencimiento, faltante, sobrante...;
  lista configurable) por sucursal y sector, artículo por artículo, con resumen antes de
  confirmar. Número `AJ-000001`, movimientos `AJUSTE` en la traza; las restas respetan
  *Permitir stock negativo*. Historial con filtros (número, fechas, sucursal, sector, usuario,
  concepto, SKU).
- **Observaciones:** cada pedido, traspaso, remito, orden de compra y devolución lleva sus
  observaciones, visibles dentro del documento. Las escribe quien puede ver el documento o el
  propio sistema (marcadas como "Sistema"); no se editan ni se borran.
- **Integración:** webhooks salientes de stock y despacho (`OUTBOUND_STOCK`,
  `OUTBOUND_DESPACHO`), con historial y reintento. Operaciones con clave de idempotencia
  (`X-Idempotency-Key`) donde importa no duplicar.

La documentación interactiva de la API queda en `/docs` (Swagger) y `/redoc`, con sesión de
administrador.

---

## Detalle técnico

### Stack

| Componente | Versión |
|---|---|
| Python | 3.11 (imagen `python:3.11-slim`) |
| FastAPI / Uvicorn | 0.143.1 / 0.54.0 |
| asyncpg | 0.32.0 (SQL directo, sin ORM) |
| Hash de claves | argon2-cffi 25.1.0 (Argon2id, por jztech-core 0.3.0) |
| Sesiones, CSRF, cabeceras, migraciones, sistema visual (`/jz/suite.css`) | jztech-core 0.3.0 (librería común de JZ Tech) |
| Verificación en dos pasos (TOTP, QR con segno 1.6.6) y captcha por prueba de trabajo | jztech-core 0.3.0 (`mfa`, `altcha`) |
| PostgreSQL | 15 (imagen `postgres:15-alpine`) |

### Estructura

```
Tracker360/
├── backend/
│   ├── main.py              # App: middlewares, rutas de vistas por rol, estáticos
│   ├── database.py          # Seguridad, pool, sesiones, movimientos de stock, webhooks
│   ├── migrations/          # Esquema versionado: NNNN_descripcion.sql
│   ├── routers/             # auth, users, entities, items, warehouse, settings, printing,
│   │                        # inbound, outbound, internal, inventory, dashboard, reports,
│   │                        # rfid, updater, notes
│   ├── requirements.txt
│   └── Dockerfile           # se construye desde la raíz del repo
├── frontend/                # index.html (login/setup), admin.html, preparador.html,
│                            # agent-auth.html, js/, css/ (sin build, lo sirve la API).
│                            # El panel usa el sistema visual de JZTech Suite (css/admin.css,
│                            # tokens --bg/--sf/--ac...; barra lateral por grupos, Ctrl+K,
│                            # paneles laterales; Inicio como tablero en js/inicio.js y Pedidos
│                            # como bandeja lista + detalle en js/pedidos.js), ver
│                            # design_handoff_tracker360 en la suite.
├── agent/                   # Agente de impresión para Windows (código fuente)
├── docker-compose.yml
├── install.sh
└── .env.example
```

### Modelo de datos

El esquema se crea y actualiza solo al arrancar con migraciones versionadas
(`backend/migrations/NNNN_descripcion.sql`, aplicadas por `jztech_core.migrations`): cada archivo
corre una sola vez, en su propia transacción, y queda anotado en `schema_version`. Si una falla, la
API no arranca y el error queda en el log. Un cambio de esquema nuevo va en un archivo nuevo con el
número siguiente; los que ya están aplicados no se editan. Al arrancar también se crean la sucursal
`SUC-01` y una clave API inicial si no existen. Grupos de tablas:

| Área | Tablas |
|---|---|
| Usuarios y seguridad | `users`, `auth_rate_limits`, `audit_logs`, `api_idempotency_keys`, `inbound_api_keys` |
| Depósito | `branches`, `sectors` (cada uno con su cola de impresión), `locations` |
| Artículos | `items`, `item_combos`, `item_locations`, `item_serials`, `rfid_tags` |
| Stock | `stock_inventory` (por sucursal/sector/ubicación/SKU/lote/condición), `stock_movements` (kardex) |
| Salida | `documents`, `document_lines` |
| Compras | `purchase_orders`, `purchase_remitos`, `purchase_invoices` y sus líneas y vínculos |
| Interno | `transfer_orders`, `transfer_order_lines`, `inventory_sessions`, `inventory_snapshots`, `inventory_counts` |
| Devoluciones | `customer_returns`, `customer_return_lines` |
| Integración e impresión | `system_settings`, `integration_channels`, `webhook_logs`, `print_jobs`, `print_agent_auth_codes`, `print_agent_tokens` |
| Observaciones | `document_notes` (tipo y id del documento; solo se agregan) |
| Otros | `entities`, `entity_addresses` (clientes y proveedores) |

### Seguridad

- **Sesión:** token al azar en la cookie `session_token` (`HttpOnly` + `Secure` + `SameSite=Strict`); en
  la base solo queda su hash. Dura lo que diga **Tiempo de sesión** en Configuración (entre 5 minutos y 7
  días; 240 minutos si no se configura) y sigue valiendo después de reiniciar el servidor. El logout la
  borra; el cambio de clave, la desactivación o el borrado del usuario cierran todas sus sesiones.
- **CSRF:** toda escritura (POST, PUT, PATCH, DELETE) con sesión necesita el encabezado `X-CSRF-Token`
  igual a la cookie `csrf_token`, que es un HMAC de la propia sesión: otro sitio no puede leerlo ni
  calcularlo. El panel lo manda solo.
- **Claves con Argon2id.** Las claves de los usuarios, las claves API y los tokens del agente se guardan
  hasheados.
- **HTTPS obligatorio** fuera de la red local: la app rechaza (403) toda conexión que no sea
  HTTPS salvo desde IPs privadas o loopback. `X-Forwarded-For`/`X-Forwarded-Proto` solo se
  aceptan de los proxies listados en `TRUSTED_PROXIES`.
- **Fuerza bruta:** límite de intentos de login por IP y usuario (configurable: 5 intentos, 15 minutos).
- **Cabeceras:** CSP, `X-Frame-Options: DENY`, `X-Content-Type-Options`, HSTS,
  `Referrer-Policy`.
- **Webhooks con protección anti-SSRF:** no pueden apuntar a direcciones internas (se valida
  también en cada redirección) salvo `WEBHOOK_ALLOW_PRIVATE=true`.
- **Configuración inicial con token:** el primer administrador solo se crea con el
  `SETUP_TOKEN`, y una sola vez.
- **Google SSO opcional** (Google Identity Services): se verifica el token contra Google
  (audiencia, emisor, vencimiento, email verificado y dominio permitido). Una cuenta nueva entra
  inactiva hasta que un admin la aprueba.
- **Contenedor endurecido:** usuario no root, filesystem de solo lectura, `no-new-privileges`
  y límites de memoria.

---

## Instalación rápida con Docker

Requisitos: Linux con Docker y el plugin `docker compose`, `git` y `openssl`.

### Opción A: instalador

```bash
git clone https://github.com/Jonnyonz/Tracker360.git
cd Tracker360
./install.sh
```

(También funciona sin clonar antes: `curl -fsSL https://raw.githubusercontent.com/Jonnyonz/Tracker360/main/install.sh | bash`
clona el repo en `./tracker360`.)

El instalador genera el `.env` con clave de base, `SECRET_KEY` y `SETUP_TOKEN` aleatorios,
pregunta el dominio público (o se pasa con `TRACKER360_DOMAIN=wms.suempresa.com ./install.sh`), levanta los
contenedores y deja la API escuchando por http en el puerto 8001 (`API_PORT`) de todas las interfaces
(`TRACKER360_BIND` lo cambia). Al terminar muestra dónde quedó escuchando, la dirección pública y el
`SETUP_TOKEN`. No instala ningún proxy: el HTTPS lo pone el proxy del servidor, que recibe el dominio y lo reenvía
a ese puerto (ver [Acceso desde la red](#acceso-desde-la-red-https)). Si el proxy está en otro equipo,
`TRACKER360_PROXY_IP=<su IP>` lo suma a `TRUSTED_PROXIES`. Las corridas siguientes recuerdan todo esto.

Las instalaciones anteriores con Caddy propio (`tracker360_caddy`) se pasan solas a este esquema al volver a
correr el instalador: se saca el contenedor y las claves que ya no se usan del `.env`.

Para **actualizar** se vuelve a correr (`sudo ./install.sh` en la carpeta de la instalación, o el mismo
`curl ... | bash` desde la carpeta donde se instaló): trae la última versión publicada (`git pull --ff-only`;
con cambios locales o sin conexión se detiene sin tocar nada), guarda una copia de la base en `backups/`,
baja la imagen de esa versión (o la compila, ver abajo) y la API aplica sola las migraciones. Si ya hay un `.env`,
lo respeta.

**Imagen publicada.** Desde la 1.18.0 cada versión se publica como imagen en GitHub Container Registry
(`ghcr.io/jonnyonz/tracker360:vX.Y.Z`; la arma GitHub al crear el tag). `install.sh` baja la de la versión
instalada en vez de compilar en el servidor, y deja `TRACKER360_IMAGE` en el `.env`. Si no puede bajarla (todavía
no está publicada, no hay conexión con `ghcr.io`, o el código no está parado en el tag de su versión), compila en
el servidor como antes. `TRACKER360_BUILD=1` fuerza compilar. Al terminar dice cuál de las dos usó.
Las instalaciones anteriores a octubre de 2026 tienen un instalador que no actualizaba: la primera vez hay que
usar el `curl ... | bash` (o hacer `git pull` a mano en la carpeta). Si no hay `.env`
pero sí quedó la base de una instalación anterior, **se detiene sin borrar nada** y explica las
opciones: restaurar el `.env` anterior, o empezar de cero borrando esos datos con
`TRACKER360_RESET_DB=1 ./install.sh`.

### Opción B: a mano

```bash
git clone https://github.com/Jonnyonz/Tracker360.git
cd Tracker360
cp .env.example .env
# Completar en .env: POSTGRES_PASSWORD (openssl rand -hex 16), SECRET_KEY (openssl rand -hex 32),
# SETUP_TOKEN (openssl rand -hex 24) y ALLOWED_ORIGINS con la URL con la que se va a entrar.
docker compose up -d --build
```

### Primer ingreso

1. Abrir la dirección que muestra el instalador (`https://...`), o `http://localhost:8001` en el propio servidor.
2. La pantalla detecta que no hay usuarios y pide el `SETUP_TOKEN`.
3. Crear el administrador (clave de al menos 8 caracteres). El token deja de servir después.
4. En el panel: cargar sucursales, sectores, ubicaciones, artículos (se pueden importar por
   CSV) y usuarios.

---

## Instalación en el servidor (sin Docker)

Para servidores sin Docker: Debian 12/13 o Ubuntu 24.04. El instalador deja Tracker360 como servicio del
sistema, con PostgreSQL del servidor, escuchando por http en el puerto 8001 de todas las interfaces.

```bash
git clone https://github.com/Jonnyonz/Tracker360.git
cd Tracker360
sudo TRACKER360_DOMAIN=wms.suempresa.com ./install-native.sh
```

Al terminar muestra dónde quedó escuchando, la dirección pública y el `SETUP_TOKEN` para crear el
administrador.

Queda así: código y su venv en `/opt/tracker360/releases/<versión>` (la versión es el commit), enlace
`/opt/tracker360/current` a la que está en uso, configuración en `/etc/tracker360/tracker360.env`
(`root:tracker360`, 0640), servicio `tracker360` (uvicorn en `0.0.0.0:8001`, usuario de sistema sin login,
código de solo lectura) y base `tracker360_db` con su propio rol. Las dependencias se instalan sin compilador,
verificando los hashes. Se puede volver a correr: no pisa los secretos ni lo agregado a mano al `.env`.
Opciones: `TRACKER360_DOMAIN`, `TRACKER360_PORT`, `TRACKER360_BIND`, `TRACKER360_PROXY_IP` y
`TRACKER360_REPO_URL`. Un Caddy que haya configurado una versión anterior del instalador no se desinstala solo:
el instalador avisa cómo sacarlo.
Es independiente de la instalación con Docker: no se pueden usar las dos en el mismo puerto.

**Actualizar:**

```bash
sudo tracker360-actualizar            # trae la ultima version, respalda la base y cambia
sudo tracker360-actualizar --buscar   # solo dice si hay una version nueva
sudo tracker360-actualizar --volver   # vuelve a la version anterior (y a la base de antes, si cambio)
```

Arma la versión nueva aparte (si algo falla ahí, no se cambia nada), respalda la base en
`/var/backups/tracker360/`, cambia y verifica que responda. Si la versión nueva no responde, vuelve sola a la
anterior y, si el esquema de la base cambió, la restaura como estaba.

### Para desarrollo (a mano)

La app se ejecuta desde la **raíz** del repo (`backend.main:app`).

```bash
sudo apt install -y python3 python3-venv postgresql git openssl

# Base de datos (reemplazar CLAVE: openssl rand -hex 16). El esquema lo crea la app sola.
sudo -u postgres psql -c "CREATE USER tracker_admin WITH PASSWORD 'CLAVE';"
sudo -u postgres psql -c "CREATE DATABASE tracker360_db OWNER tracker_admin;"

git clone https://github.com/Jonnyonz/Tracker360.git
cd Tracker360
python3 -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements.txt

# La app no lee el .env sola: exportar las variables (o usar un EnvironmentFile de systemd)
export POSTGRES_HOST=127.0.0.1 POSTGRES_USER=tracker_admin POSTGRES_PASSWORD='CLAVE' POSTGRES_DB=tracker360_db
export SECRET_KEY=$(openssl rand -hex 32)
export SETUP_TOKEN=$(openssl rand -hex 24); echo "SETUP_TOKEN: $SETUP_TOKEN"

uvicorn backend.main:app --host 127.0.0.1 --port 8001 --no-proxy-headers
```

Las sesiones se guardan en la base: reiniciar el servidor no las cierra.

---

## Acceso desde la red (HTTPS)

Desde otras PCs, colectoras o celulares hace falta HTTPS: la cookie de sesión es `Secure`
(por `http://` el navegador la descarta fuera de `localhost`), la cámara del celular solo se
habilita en sitios seguros, y la app rechaza conexiones sin HTTPS que no vengan de la red local.
Los instaladores dejan la API escuchando por http en su puerto (8001); el HTTPS lo pone el proxy del servidor,
que recibe el dominio (`https://wms.suempresa.com`) y lo reenvía a `http://<IP del servidor>:8001`. El dominio
queda en `ALLOWED_ORIGINS`.

---

## Configuración

### Variables de entorno (`.env`)

**Obligatorias**

| Variable | Default | Para qué sirve |
|---|---|---|
| `POSTGRES_USER` / `POSTGRES_DB` | `tracker_admin` / `tracker360_db` | Usuario y nombre de la base. |
| `POSTGRES_PASSWORD` | — | Clave de la base (`openssl rand -hex 16`). Postgres la toma solo al crear el volumen. |
| `SECRET_KEY` | aleatoria por arranque | Ya no se usa (las sesiones viven en la base desde la 1.1). Los instaladores la siguen generando; se puede dejar como está. |
| `SETUP_TOKEN` | vacío | Crea el primer admin, una sola vez (`openssl rand -hex 24`). Vacío = no se puede crear. |

**Red y dominio**

| Variable | Default | Para qué sirve |
|---|---|---|
| `ALLOWED_ORIGINS` | vacío | Orígenes permitidos por CORS, separados por coma. Vacío = solo el mismo origen. |
| `TRUSTED_PROXIES` | `127.0.0.1/32,::1/128,172.16.0.0/12` | Proxies de confianza: solo de ellos se aceptan `X-Forwarded-For` / `X-Forwarded-Proto`. |
| `API_BIND` / `API_PORT` | `0.0.0.0` / `8001` | Dónde publica Docker la API. Con proxy: `API_BIND=127.0.0.1`. |
| `DB_PORT` | `5433` | Puerto de Postgres, solo en `127.0.0.1`, para mantenimiento. |

**Recursos**

| Variable | Default | Para qué sirve |
|---|---|---|
| `API_MEM_LIMIT` / `DB_MEM_LIMIT` | `384m` / `512m` | Límite de memoria de cada contenedor. |
| `DB_POOL_MAX` | `20` | Conexiones máximas a la base. Bajar en equipos con poca RAM. |
| `POSTGRES_HOST` / `POSTGRES_PORT` | `db` / `5432` | Postgres visto desde la API (en instalación local: `127.0.0.1`). |
| `TZ` | `America/Argentina/Buenos_Aires` | Zona horaria de los contenedores. |

**Integraciones**

| Variable | Default | Para qué sirve |
|---|---|---|
| `UPDATER_GITHUB_REPO` | `Jonnyonz/Tracker360` | Repo donde el panel busca versiones nuevas y desde donde se descarga el agente. |
| `AGENT_DOWNLOAD_URL` | Releases de ese repo | URL directa del `.exe` del agente, si se publica en otro lado. |
| `WEBHOOK_ALLOW_PRIVATE` | `false` | `true` solo si un webhook tiene que postear a un servicio de la red interna. |

### Configuración desde el panel

En **Configuración** del panel se editan los parámetros guardados en `system_settings`, entre
ellos: nombre de la aplicación y CUIT de la empresa, intentos de login y minutos de bloqueo,
plantillas ZPL y tamaños de etiqueta (artículo, ubicación y pedido), cola de impresión por
defecto, prefijos y numeración de documentos, opciones de operación (picking por olas,
estación de packing, sugerencias de ubicación y reposición, números de serie) y Google SSO
(Client ID y dominio permitido). Cada sector tiene además su propia cola de impresión.

---

## Agente de impresión

Programa para la PC de Windows que tiene la impresora de etiquetas (Zebra u otra compatible
con ZPL):

1. Descargarlo desde el panel (o desde `/api/download-agent`, que redirige a la última
   versión en GitHub Releases).
2. Al abrirlo pide la URL del servidor, la cola (sector) y la impresora (las detecta solo).
3. Se autoriza con el login del navegador (flujo PKCE: se abre la pantalla de consentimiento
   y un admin o supervisor aprueba) o con una clave API.
4. Queda consultando los trabajos de su cola cada 3 segundos y los imprime en RAW.

Los agentes autorizados se ven y se revocan desde el panel. El código fuente está en `agent/`
(`compilar.bat` genera el `.exe` con PyInstaller). Si en Windows se define
`TRACKER360_SERVER_URL`, el agente la propone como URL del servidor.

---

## Operación

```bash
docker compose ps
docker compose logs -f api

# Actualizar: copia de la base, ultima version y reconstruccion (el esquema se actualiza solo al arrancar)
sudo ./install.sh

# Backup y restauración
docker compose exec -T db pg_dump -U tracker_admin tracker360_db > backup_$(date +%F).sql
docker compose exec -T db psql -U tracker_admin -d tracker360_db < backup_AAAA-MM-DD.sql

docker compose down        # detener (los datos quedan en el volumen tracker360_pgdata)
```

El panel avisa si hay una versión nueva publicada (Configuración → Actualizaciones), pero la
actualización se hace a mano en el servidor.

---


## Estado y limitaciones conocidas

Para no prometer lo que no está:

- **Tiendas online:** Mercado Libre funciona a través del middleware JZMiddle y la API de canales de venta
  (`/api/v1/channel/*`, documentada en `/api/v1/docs`). Tiendanube, WooCommerce, Shopify, PrestaShop y
  Empretienda figuran como "Próximamente": su conector está en desarrollo.
- Los webhooks salientes todavía no se administran desde el panel: se ve su registro de envíos, pero los
  destinos se cargan en la base.
- La carga de **facturas de compra** no está implementada (el reporte de facturas sí).
- Los pickeos por ola hechos antes de esta versión quedaron sin número de pedido: no aparecen
  en los participantes y no se pueden revertir automáticamente al cancelar (la cancelación lo
  avisa y hay que devolverlos con un ajuste de stock).

---

## Cambios

Lo que cambia en cada actualización está en `CHANGELOG.md`.

---

## Contribuir y licencia

Las contribuciones son bienvenidas: ver `CONTRIBUTING.md`. Cada commit tiene que llevar `Signed-off-by`
(`git commit -s`, Developer Certificate of Origin), ser un único cambio y estar
probado. Sin emojis en la interfaz: íconos solo en SVG.

Licencia: **AGPLv3** (GNU Affero General Public License v3). Ver `LICENSE`. Si ofrecés una versión modificada como servicio en red, tenés que publicar su código fuente.
