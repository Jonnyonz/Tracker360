from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
import asyncpg, uuid

from backend.database import get_db_connection, require_admin, get_password_hash, log_action, invalidate_user_sessions

router = APIRouter(prefix="/api/admin/users", tags=["Users"])

ROLES_VALIDOS = ("ADMIN", "SUPERVISOR", "PREPARADOR")

def _validar_rol(role: str) -> str:
    rol = (role or "").strip().upper()
    if rol not in ROLES_VALIDOS: raise HTTPException(400, f"Rol inválido. Opciones: {', '.join(ROLES_VALIDOS)}.")
    return rol

class UserCreate(BaseModel):
    username: str
    full_name: str
    password: str
    role: str = "PREPARADOR"
    email: Optional[str] = None
    branch_id: Optional[str] = None
    sector_id: Optional[str] = None

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None
    email: Optional[str] = None
    branch_id: Optional[str] = None
    sector_id: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None
    quitar_mfa: Optional[bool] = None  # el admin saca la verificacion en dos pasos (celular perdido)

@router.get("")
async def list_users(admin: dict = Depends(require_admin), conn: asyncpg.Connection = Depends(get_db_connection)):
    return [dict(u) for u in await conn.fetch("""
        SELECT u.id::text as id, u.username, u.full_name, u.role, u.is_active, u.email, 
               u.branch_id, u.sector_id, u.created_at, (u.mfa_secret IS NOT NULL) AS mfa,
               b.name as branch_name, s.name as sector_name 
        FROM users u 
        LEFT JOIN branches b ON u.branch_id = b.id::text 
        LEFT JOIN sectors s ON u.sector_id = s.id::text 
        ORDER BY u.created_at DESC
    """)]

@router.post("")
async def create_or_update_user(data: UserCreate, admin: dict = Depends(require_admin), conn: asyncpg.Connection = Depends(get_db_connection)):
    # Solo crea: un alta con un usuario existente lo pisaba (clave y rol incluidos). Editar va por PUT.
    clean_username = data.username.strip().lower()
    rol = _validar_rol(data.role)
    creado = await conn.fetchval("""
        INSERT INTO users (username, full_name, password_hash, role, email, branch_id, sector_id, is_active)
        VALUES ($1, $2, $3, $4, $5, $6, $7, TRUE)
        ON CONFLICT (username) DO NOTHING RETURNING id
    """, clean_username, data.full_name.strip(), get_password_hash(data.password), rol, data.email.strip() if data.email else None, data.branch_id, data.sector_id)
    if not creado: raise HTTPException(409, "Ya existe un usuario con ese nombre. Para modificarlo, editalo.")

    await log_action(conn, admin.get("username", "admin"), "USER_CREATED", f"Creó el usuario nativo {clean_username}")
    return {"status": "success", "message": "Usuario nativo creado correctamente."}

@router.put("/{identifier}")
async def update_user(identifier: str, data: UserUpdate, admin: dict = Depends(require_admin), conn: asyncpg.Connection = Depends(get_db_connection)):
    clean_id = identifier.strip()
    user = None
    try:
        u_uuid = uuid.UUID(clean_id)
        user = await conn.fetchrow("SELECT id, username FROM users WHERE id = $1", u_uuid)
    except ValueError:
        user = await conn.fetchrow("SELECT id, username FROM users WHERE LOWER(username) = $1", clean_id.lower())

    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado.")

    updates = []
    params = []
    idx = 1

    if data.full_name is not None:
        updates.append(f"full_name = ${idx}")
        params.append(data.full_name.strip())
        idx += 1
    if data.role is not None:
        updates.append(f"role = ${idx}")
        params.append(_validar_rol(data.role))
        idx += 1
    if data.email is not None:
        updates.append(f"email = ${idx}")
        params.append(data.email.strip() if data.email else None)
        idx += 1
    if data.branch_id is not None:
        updates.append(f"branch_id = ${idx}")
        params.append(data.branch_id if data.branch_id else None)
        idx += 1
    if data.sector_id is not None:
        updates.append(f"sector_id = ${idx}")
        params.append(data.sector_id if data.sector_id else None)
        idx += 1
    if data.is_active is not None:
        updates.append(f"is_active = ${idx}")
        params.append(data.is_active)
        idx += 1
    if data.password and data.password.strip():
        updates.append(f"password_hash = ${idx}")
        params.append(get_password_hash(data.password.strip()))
        idx += 1

    if data.quitar_mfa:
        updates.append("mfa_secret = NULL, mfa_last_step = NULL, mfa_recovery = NULL")

    if updates:
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = ${idx}"
        params.append(user["id"])
        await conn.execute(query, *params)
        # Cambiar la clave, desactivar al usuario o bajarlo a PREPARADOR cierra sus sesiones y revoca los
        # agentes de impresion que autorizo.
        if (data.password and data.password.strip()) or data.is_active is False or data.quitar_mfa or \
                (data.role is not None and _validar_rol(data.role) == "PREPARADOR"):
            await invalidate_user_sessions(conn, user["id"])
        await log_action(conn, admin.get("username", "admin"), "USER_UPDATE", f"Actualizó usuario {user['username']}"
                         + (" (quitó la verificación en dos pasos)" if data.quitar_mfa else ""))

    return {"status": "success", "message": "Usuario actualizado correctamente."}

@router.delete("/{identifier}")
async def delete_user(identifier: str, admin: dict = Depends(require_admin), conn: asyncpg.Connection = Depends(get_db_connection)):
    clean_id = identifier.strip()
    user = None
    try:
        u_uuid = uuid.UUID(clean_id)
        user = await conn.fetchrow("SELECT id, username, email FROM users WHERE id = $1", u_uuid)
    except ValueError:
        user = await conn.fetchrow("SELECT id, username, email FROM users WHERE LOWER(username) = $1", clean_id.lower())

    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado.")

    await invalidate_user_sessions(conn, user["id"])
    await conn.execute("DELETE FROM users WHERE id = $1", user["id"])
    await log_action(conn, admin.get("username", "admin"), "USER_DELETED", f"Eliminó/Rechazó usuario {user['username']}")
    return {"status": "success", "message": "Usuario/Solicitud eliminada correctamente."}