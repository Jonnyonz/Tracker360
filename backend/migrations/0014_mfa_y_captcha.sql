-- MFA opcional por usuario y captcha tras fallos (1.19.0). failed_logins cuenta claves y codigos
-- errados de la cuenta, desde cualquier IP: con 2 o mas el login pide captcha. No bloquea la cuenta.
ALTER TABLE users ADD COLUMN IF NOT EXISTS failed_logins INTEGER NOT NULL DEFAULT 0;
ALTER TABLE users ADD COLUMN IF NOT EXISTS mfa_secret TEXT DEFAULT NULL;
ALTER TABLE users ADD COLUMN IF NOT EXISTS mfa_last_step BIGINT DEFAULT NULL;
ALTER TABLE users ADD COLUMN IF NOT EXISTS mfa_recovery TEXT DEFAULT NULL;
