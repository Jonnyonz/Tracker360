from fastapi import APIRouter, Depends, HTTPException, Response, Request
from pydantic import BaseModel
import asyncpg, json, urllib.request, urllib.parse, asyncio, secrets, os
from datetime import datetime, timezone
from typing import Optional
from jztech_core.setup_flow import verify_setup_token
from jztech_core import altcha, mfa, sessions as core_sessions
import logging, re

logger = logging.getLogger(__name__)

from backend.database import (
    get_db_connection, login_limit_key, login_attempts, reserve_login_attempt,
    reset_failed_login, verify_password, get_password_hash, log_action, needs_rehash,
    get_current_user, get_client_ip, start_session, end_session, _ConexionComoPool
)

router = APIRouter(prefix="/api/auth", tags=["Auth"])

SETUP_TOKEN = os.getenv("SETUP_TOKEN", "")

# Clave para firmar el captcha y el paso intermedio del MFA. Vive en memoria: corre un solo proceso
# (uvicorn sin --workers) y un reinicio solo invalida captchas y logins a medio hacer (5 min).
# ponytail: con varios procesos tiene que pasar a la base o a una variable de entorno compartida.
_CLAVE_FIRMA = secrets.token_hex(32)
EMISOR_MFA = "Tracker360"

class LoginRequest(BaseModel):
    username: str
    password: str
    captcha: Optional[str] = None

class MfaLoginRequest(BaseModel):
    ticket: str
    codigo: str

class MfaActivarRequest(BaseModel):
    secreto: str
    codigo: str

class MfaCodigoRequest(BaseModel):
    codigo: str

class GoogleVerifyRequest(BaseModel):
    id_token: str

class SetupAdminRequest(BaseModel):
    token: str
    username: str
    full_name: str
    password: str

@router.get("/setup/status")
async def setup_status(conn: asyncpg.Connection = Depends(get_db_connection)):
    count = await conn.fetchval("SELECT COUNT(*) FROM users")
    return {"needs_setup": (count or 0) == 0}

@router.post("/setup/admin")
async def setup_admin(data: SetupAdminRequest, request: Request, response: Response, conn: asyncpg.Connection = Depends(get_db_connection)):
    client_ip = get_client_ip(request)

    if not verify_setup_token(SETUP_TOKEN, data.token):
        raise HTTPException(status_code=403, detail="Token de instalación inválido.")

    count = await conn.fetchval("SELECT COUNT(*) FROM users")
    if (count or 0) > 0:
        raise HTTPException(status_code=403, detail="La configuración inicial ya fue completada.")

    username = data.username.strip().lower()
    full_name = data.full_name.strip()
    password = data.password
    if not username or not full_name:
        raise HTTPException(status_code=400, detail="Complete todos los campos.")
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="La contraseña debe tener al menos 8 caracteres.")

    hashed_pass = get_password_hash(password)
    # Dos altas simultaneas podian pasar el chequeo de arriba con la tabla vacia y crear dos
    # administradores. Con el lock, la segunda espera a que la primera termine y ve su usuario.
    async with conn.transaction():
        await conn.execute("SELECT pg_advisory_xact_lock(hashtext('tracker360_setup_admin'))")
        count = await conn.fetchval("SELECT COUNT(*) FROM users")
        if (count or 0) > 0:
            raise HTTPException(status_code=403, detail="La configuración inicial ya fue completada.")
        user = await conn.fetchrow(
            "INSERT INTO users (username, full_name, password_hash, role, is_active) VALUES ($1, $2, $3, 'ADMIN', TRUE) RETURNING id, username, role, token_version",
            username, full_name, hashed_pass
        )
        await log_action(conn, username, "SETUP_ADMIN_CREATED", "Usuario administrador inicial creado desde la pantalla de configuración", client_ip)

    await start_session(conn, response, user["id"])
    return {"message": "Exito", "role": user["role"]}

@router.get("/google/config")
async def get_google_config(conn: asyncpg.Connection = Depends(get_db_connection)):
    enabled = await conn.fetchval("SELECT value FROM system_settings WHERE key = 'enable_google_sso'") or "false"
    client_id = await conn.fetchval("SELECT value FROM system_settings WHERE key = 'google_client_id'") or ""
    return {"enabled": enabled.lower() == "true", "client_id": client_id}

GOOGLE_ISSUERS = {"accounts.google.com", "https://accounts.google.com"}

def verify_google_token_sync(id_token: str) -> dict:
    url = "https://oauth2.googleapis.com/tokeninfo?" + urllib.parse.urlencode({"id_token": id_token})
    req = urllib.request.Request(url, headers={'User-Agent': 'Tracker360'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        logger.warning(f"Error verificando token de Google: {e!r}")
    return {}

def validate_google_claims(data: dict, client_id: str) -> Optional[str]:
    """Devuelve el motivo del rechazo, o None si el token es valido para esta instalacion."""
    if not data or "email" not in data:
        return "token invalido"
    if not client_id or not secrets.compare_digest(str(data.get("aud", "")), client_id):
        return "aud no coincide con google_client_id"
    if data.get("iss") not in GOOGLE_ISSUERS:
        return "emisor no es Google"
    try:
        if int(data.get("exp", 0)) <= int(datetime.now(timezone.utc).timestamp()):
            return "token expirado"
    except (TypeError, ValueError):
        return "exp invalido"
    if str(data.get("email_verified", "")).lower() != "true":
        return "email no verificado"
    return None

@router.get("/captcha")
async def captcha():
    """Desafio de prueba de trabajo (formato ALTCHA). Lo resuelve solo el navegador, sin terceros."""
    return altcha.create_challenge(_CLAVE_FIRMA)

async def _sumar_fallo(conn: asyncpg.Connection, user_id) -> None:
    await conn.execute("UPDATE users SET failed_logins = failed_logins + 1 WHERE id = $1", user_id)

async def _entrar(conn, response, user, limit_key: str, client_ip: str, accion: str, detalle: str) -> dict:
    await reset_failed_login(limit_key, conn)
    await conn.execute("UPDATE users SET failed_logins = 0 WHERE id = $1", user["id"])
    await start_session(conn, response, user["id"])
    await log_action(conn, user["username"], accion, detalle, client_ip)
    return {"message": "Exito", "role": user["role"]}

def _pedir_codigo(user) -> dict:
    """La clave (o Google) ya dio bien y la cuenta tiene MFA: falta el codigo, sin sesion todavia."""
    return {"mfa": True, "ticket": mfa.make_ticket(_CLAVE_FIRMA, str(user["id"]))}

@router.post("/login")
async def login(request: Request, response: Response, credentials: LoginRequest, conn: asyncpg.Connection = Depends(get_db_connection)):
    client_ip = get_client_ip(request)

    user = await conn.fetchrow("SELECT id, username, password_hash, role, is_active, token_version, failed_logins, mfa_secret FROM users WHERE LOWER(username) = $1 OR LOWER(email) = $1", credentials.username.strip().lower())
    # Mismo contador para el usuario y su email; un usuario inexistente se cuenta por lo escrito.
    limit_key = login_limit_key(client_ip, str(user["id"]) if user else credentials.username.strip().lower())

    # Captcha desde el segundo fallo: de la cuenta (desde cualquier IP) o de este IP + lo escrito. Lo
    # segundo hace que un usuario inexistente se comporte igual que uno real (no revela cuales existen).
    # Se pide antes de contar el intento: pedir el captcha no le resta intentos a la persona.
    pide_captcha = await login_attempts(limit_key, conn) >= altcha.UMBRAL_FALLOS or \
        (user is not None and user["failed_logins"] >= altcha.UMBRAL_FALLOS)
    if pide_captcha and not altcha.verify_solution(_CLAVE_FIRMA, credentials.captcha):
        raise HTTPException(status_code=400, detail={"msg": "Verificación requerida.", "captcha": True})
    await reserve_login_attempt(limit_key, conn)

    if not user or not user["is_active"] or not verify_password(credentials.password, user["password_hash"]):
        username_attempt = credentials.username.strip().lower() if credentials.username else "UNKNOWN"
        if user:
            await _sumar_fallo(conn, user["id"])
        await log_action(conn, username_attempt, "LOGIN_FAILED", "Intento de acceso fallido", client_ip)
        raise HTTPException(status_code=401, detail="Credenciales incorrectas o cuenta no aprobada.")

    if needs_rehash(user["password_hash"]):
        await conn.execute("UPDATE users SET password_hash = $1 WHERE id = $2", get_password_hash(credentials.password), user["id"])
    if user["mfa_secret"]:
        return _pedir_codigo(user)
    return await _entrar(conn, response, user, limit_key, client_ip, "LOGIN_SUCCESS", "Inicio de sesion")

def _verificar_codigo(user, codigo: str):
    """('totp', paso) o ('recuperacion', hashes restantes) si el codigo vale; None si no."""
    paso = mfa.verify_totp(user["mfa_secret"], codigo, user["mfa_last_step"])
    if paso is not None:
        return "totp", paso
    restantes = mfa.use_recovery_code(codigo, mfa.load_recovery(user["mfa_recovery"]))
    if restantes is not None:
        return "recuperacion", restantes
    return None

async def _consumir_codigo(conn, user, codigo: str) -> Optional[str]:
    """Valida el codigo y lo gasta en una sola sentencia condicional: el mismo codigo en dos pedidos
    simultaneos entra una sola vez. Devuelve 'totp' o 'recuperacion', o None si no vale."""
    r = _verificar_codigo(user, codigo)
    if not r:
        return None
    if r[0] == "totp":
        ok = await conn.fetchval("UPDATE users SET mfa_last_step = $2 WHERE id = $1 AND (mfa_last_step IS NULL OR mfa_last_step < $2) RETURNING 1", user["id"], r[1])
    else:
        ok = await conn.fetchval("UPDATE users SET mfa_recovery = $2 WHERE id = $1 AND mfa_recovery = $3 RETURNING 1", user["id"], mfa.dump_recovery(r[1]), user["mfa_recovery"])
    return r[0] if ok else None

_VENCIDO = {"msg": "El ingreso venció. Volvé a escribir tu usuario y contraseña.", "reiniciar": True}

@router.post("/login/mfa")
async def login_mfa(request: Request, response: Response, body: MfaLoginRequest, conn: asyncpg.Connection = Depends(get_db_connection)):
    client_ip = get_client_ip(request)
    user_id = mfa.read_ticket(_CLAVE_FIRMA, body.ticket)
    if not user_id:
        raise HTTPException(status_code=400, detail=_VENCIDO)
    user = await conn.fetchrow("SELECT id, username, role, is_active, mfa_secret, mfa_last_step, mfa_recovery FROM users WHERE id = $1::uuid", user_id)
    if not user or not user["is_active"] or not user["mfa_secret"]:
        raise HTTPException(status_code=400, detail=_VENCIDO)
    limit_key = login_limit_key(client_ip, user_id)
    await reserve_login_attempt(limit_key, conn)

    tipo = await _consumir_codigo(conn, user, body.codigo)
    if not tipo:
        await _sumar_fallo(conn, user["id"])
        await log_action(conn, user["username"], "LOGIN_MFA_FAILED", "Codigo de verificacion incorrecto", client_ip)
        raise HTTPException(status_code=401, detail="Código incorrecto.")
    detalle = "Inicio de sesion con codigo de recuperacion" if tipo == "recuperacion" else "Inicio de sesion con verificacion en dos pasos"
    return await _entrar(conn, response, user, limit_key, client_ip, "LOGIN_SUCCESS", detalle)

@router.post("/google/verify")
async def verify_google_login(request: Request, response: Response, body: GoogleVerifyRequest, conn: asyncpg.Connection = Depends(get_db_connection)):
    client_ip = get_client_ip(request)

    enabled = await conn.fetchval("SELECT value FROM system_settings WHERE key = 'enable_google_sso'") or "false"
    if enabled.lower() != "true":
        raise HTTPException(status_code=400, detail="El inicio de sesion con Google no esta habilitado.")

    client_id = (await conn.fetchval("SELECT value FROM system_settings WHERE key = 'google_client_id'") or "").strip()
    google_data = await asyncio.to_thread(verify_google_token_sync, body.id_token)
    reject_reason = validate_google_claims(google_data, client_id)
    if reject_reason:
        await log_action(conn, str(google_data.get("email", "UNKNOWN"))[:50], "GOOGLE_LOGIN_REJECTED", f"Token de Google rechazado: {reject_reason}", client_ip)
        raise HTTPException(status_code=401, detail="Token de Google invalido o expirado.")

    email = google_data.get("email", "").strip().lower()
    full_name = google_data.get("name", email).strip()

    allowed_domain = await conn.fetchval("SELECT value FROM system_settings WHERE key = 'google_allowed_domain'") or ""
    if allowed_domain and allowed_domain.strip():
        req_domain = allowed_domain.strip().lower()
        if not email.endswith(f"@{req_domain}"):
            await log_action(conn, email, "GOOGLE_LOGIN_BLOCKED", f"Dominio no autorizado: {email}", client_ip)
            raise HTTPException(status_code=403, detail=f"Solo se permiten correos del dominio @{req_domain}.")

    user = await conn.fetchrow("SELECT id, username, email, role, is_active, token_version, mfa_secret FROM users WHERE LOWER(email) = $1 OR LOWER(username) = $1", email)

    # Mismo mensaje para cuenta nueva y cuenta ya pendiente: no revela si el email ya existe
    # (evita enumeracion de cuentas por parte de alguien del dominio permitido).
    PENDING_MSG = "Tu solicitud de acceso quedó registrada. Un administrador debe aprobarla antes de que puedas ingresar."

    if not user:
        random_pass = secrets.token_urlsafe(24)
        hashed_pass = get_password_hash(random_pass)

        await conn.execute("""
            INSERT INTO users (username, email, full_name, password_hash, role, is_active)
            VALUES ($1, $2, $3, $4, 'PREPARADOR', FALSE)
            ON CONFLICT (username) DO NOTHING
        """, email, email, full_name, hashed_pass)

        await log_action(conn, email, "USER_REGISTERED_GOOGLE_PENDING", f"Solicitud de acceso registrada via Google para {full_name}", client_ip)
        raise HTTPException(status_code=403, detail=PENDING_MSG)

    if not user["is_active"]:
        await log_action(conn, user["username"], "GOOGLE_LOGIN_PENDING", "Intento de ingreso con cuenta pendiente de aprobacion", client_ip)
        raise HTTPException(status_code=403, detail=PENDING_MSG)

    if user["mfa_secret"]:
        return _pedir_codigo(user)
    return await _entrar(conn, response, user, login_limit_key(client_ip, str(user["id"])), client_ip,
                         "GOOGLE_LOGIN_SUCCESS", "Inicio de sesion via Google SSO")

@router.get("/me")
async def me(user: dict = Depends(get_current_user)):
    return {"username": user["username"], "role": user["role"]}

@router.post("/logout")
async def logout(request: Request, response: Response, conn: asyncpg.Connection = Depends(get_db_connection)):
    # Cierra la sesion de este dispositivo; las de otros dispositivos siguen abiertas.
    await end_session(conn, request, response)
    return {"message": "Exito"}

# === VERIFICACION EN DOS PASOS (cada usuario la activa si quiere; viene apagada) ===
_SECRETO_RE = re.compile(r"^[A-Z2-7]{32}$")

async def _fila_mfa(conn, user_id):
    return await conn.fetchrow("SELECT id, username, mfa_secret, mfa_last_step, mfa_recovery FROM users WHERE id = $1", user_id)

@router.get("/mfa")
async def mfa_estado(user: dict = Depends(get_current_user), conn: asyncpg.Connection = Depends(get_db_connection)):
    fila = await _fila_mfa(conn, user["id"])
    return {"activo": bool(fila["mfa_secret"]), "codigos_restantes": len(mfa.load_recovery(fila["mfa_recovery"]))}

@router.post("/mfa/iniciar")
async def mfa_iniciar(user: dict = Depends(get_current_user)):
    """Secreto nuevo + QR. No se guarda hasta que el usuario confirma un codigo en /mfa/activar."""
    secreto = mfa.new_secret()
    uri = mfa.otpauth_uri(secreto, user["username"], EMISOR_MFA)
    return {"secreto": secreto, "qr": mfa.qr_svg(uri), "uri": uri}

@router.post("/mfa/activar")
async def mfa_activar(request: Request, response: Response, body: MfaActivarRequest, user: dict = Depends(get_current_user), conn: asyncpg.Connection = Depends(get_db_connection)):
    # Sin pedir la clave: quien entra con Google no la conoce. El codigo prueba que el celular quedo bien.
    secreto = body.secreto.strip().upper()
    if not _SECRETO_RE.match(secreto):
        raise HTTPException(status_code=400, detail="Clave de la app inválida. Empezá de nuevo.")
    paso = mfa.verify_totp(secreto, body.codigo)
    if paso is None:
        raise HTTPException(status_code=400, detail="El código no coincide. Revisá la hora del celular y probá con el código nuevo.")
    codigos, hashes = mfa.new_recovery_codes()
    hecho = await conn.fetchval("UPDATE users SET mfa_secret = $2, mfa_last_step = $3, mfa_recovery = $4 WHERE id = $1 AND mfa_secret IS NULL RETURNING 1",
                                user["id"], secreto, paso, mfa.dump_recovery(hashes))
    if not hecho:
        raise HTTPException(status_code=409, detail="La verificación en dos pasos ya está activa.")
    # Las sesiones abiertas en otros dispositivos se cierran; esta sigue con una sesion nueva.
    await core_sessions.revoke_all_sessions_for_user(_ConexionComoPool(conn), str(user["id"]))
    await start_session(conn, response, user["id"])
    await log_action(conn, user["username"], "MFA_ENABLED", "Activo la verificacion en dos pasos", get_client_ip(request))
    return {"codigos": codigos}

@router.post("/mfa/desactivar")
async def mfa_desactivar(request: Request, body: MfaCodigoRequest, user: dict = Depends(get_current_user), conn: asyncpg.Connection = Depends(get_db_connection)):
    fila = await _fila_mfa(conn, user["id"])
    if not fila["mfa_secret"]:
        return {"activo": False}
    if not await _consumir_codigo(conn, fila, body.codigo):
        raise HTTPException(status_code=400, detail="Código incorrecto.")
    await conn.execute("UPDATE users SET mfa_secret = NULL, mfa_last_step = NULL, mfa_recovery = NULL WHERE id = $1", user["id"])
    await log_action(conn, user["username"], "MFA_DISABLED", "Desactivo la verificacion en dos pasos", get_client_ip(request))
    return {"activo": False}
