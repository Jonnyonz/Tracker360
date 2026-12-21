// Script de index.html (antes inline en la pagina; la CSP ya no permite scripts inline).
function toggleTheme() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', newTheme);
    localStorage.setItem('jztech-theme', newTheme);
}

// Retorno tras el login: solo se permite volver a la pantalla de autorizacion del agente.
function getSafeNext() {
    const next = new URLSearchParams(window.location.search).get('next') || '';
    return /^\/agent-auth\.html\?[A-Za-z0-9_\-=&%.+]*$/.test(next) ? next : null;
}

function redirectAfterLogin(role) {
    const next = getSafeNext();
    if (next) { window.location.href = next; return; }
    const userRole = (role || '').toUpperCase();
    if (userRole === 'PREPARADOR') {
        window.location.href = '/preparador.html';
    } else {
        window.location.href = '/admin.html';
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    const savedTheme = localStorage.getItem('jztech-theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);

    const loginContainer = document.getElementById('loginContainer');
    const setupContainer = document.getElementById('setupContainer');

    try {
        const statusResp = await fetch('/api/auth/setup/status');
        if (statusResp.ok) {
            const statusData = await statusResp.json();
            if (statusData.needs_setup) {
                loginContainer.style.display = 'none';
                setupContainer.style.display = 'block';

                const setupForm = document.getElementById('setupForm');
                const btnSetupSubmit = document.getElementById('btnSetupSubmit');
                const setupErrorBox = document.getElementById('setupErrorBox');

                setupForm.addEventListener('submit', async (e) => {
                    e.preventDefault();
                    setupErrorBox.style.display = 'none';

                    const password = document.getElementById('su-password').value;
                    const password2 = document.getElementById('su-password2').value;
                    if (password !== password2) {
                        setupErrorBox.textContent = 'Las contraseñas no coinciden.';
                        setupErrorBox.style.display = 'block';
                        return;
                    }

                    btnSetupSubmit.disabled = true;
                    btnSetupSubmit.textContent = 'Creando...';

                    try {
                        const resp = await fetch('/api/auth/setup/admin', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                token: document.getElementById('su-token').value.trim(),
                                username: document.getElementById('su-username').value.trim(),
                                full_name: document.getElementById('su-fullname').value.trim(),
                                password: password
                            })
                        });
                        const data = await resp.json();
                        if (!resp.ok) {
                            const msg = typeof data.detail === 'string' ? data.detail : 'No se pudo crear el administrador.';
                            throw new Error(msg);
                        }
                        window.location.href = '/admin.html';
                    } catch (err) {
                        setupErrorBox.textContent = err.message;
                        setupErrorBox.style.display = 'block';
                        btnSetupSubmit.disabled = false;
                        btnSetupSubmit.textContent = 'Crear Administrador';
                    }
                });
                return;
            }
        }
    } catch (err) {
        console.warn('No se pudo verificar el estado de configuración inicial:', err);
    }

    const loginForm = document.getElementById('loginForm');
    const btnSubmit = document.getElementById('btnSubmit');
    const errorBox = document.getElementById('errorBox');
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');

    const showError = (message) => {
        errorBox.textContent = message;
        errorBox.style.display = 'block';
        passwordInput.value = '';
        passwordInput.focus();
    };

    const hideError = () => {
        errorBox.style.display = 'none';
    };

    // --- Captcha y verificacion en dos pasos ---
    const mfaForm = document.getElementById('mfaForm');
    const mfaCodigo = document.getElementById('mfaCodigo');
    const btnMfa = document.getElementById('btnMfa');
    let mfaTicket = null;

    const textoError = (data, porDefecto) => {
        const d = data && data.detail;
        if (typeof d === 'string') return d;
        if (d && typeof d.msg === 'string') return d.msg;
        if (Array.isArray(d)) return d.map(item => item.msg || 'Dato inválido').join(', ');
        return porDefecto;
    };

    const postJSON = async (url, body) => {
        const resp = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
        let data = null;
        try { data = await resp.json(); } catch (e) { data = null; }
        return { ok: resp.ok, status: resp.status, data };
    };

    const pideCaptcha = (r) => r.status === 400 && r.data && r.data.detail && r.data.detail.captcha === true;

    const mostrarLogin = () => {
        mfaTicket = null;
        mfaForm.hidden = true;
        loginForm.hidden = false;
        document.getElementById('googleSection').classList.remove('oculto-mfa');
        btnSubmit.disabled = false;
        btnSubmit.textContent = 'Ingresar al Sistema';
        passwordInput.value = '';
        passwordInput.focus();
    };

    // Respuesta OK del login (clave o Google): o entra, o falta el codigo.
    const despuesDeLogin = (data) => {
        if (data && data.mfa) {
            mfaTicket = data.ticket;
            loginForm.hidden = true;
            document.getElementById('googleSection').classList.add('oculto-mfa');
            mfaForm.hidden = false;
            mfaCodigo.value = '';
            mfaCodigo.focus();
            return;
        }
        redirectAfterLogin(data.role);
    };

    document.getElementById('btnMfaVolver').addEventListener('click', () => { hideError(); mostrarLogin(); });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !mfaForm.hidden) { hideError(); mostrarLogin(); }
    });

    mfaForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideError();
        btnMfa.disabled = true;
        btnMfa.textContent = 'Verificando...';
        try {
            const r = await postJSON('/api/auth/login/mfa', { ticket: mfaTicket || '', codigo: mfaCodigo.value.trim() });
            if (r.ok) { redirectAfterLogin(r.data.role); return; }
            const reiniciar = r.data && r.data.detail && r.data.detail.reiniciar;
            errorBox.textContent = textoError(r.data, 'No se pudo verificar el código.');
            errorBox.style.display = 'block';
            if (reiniciar) { mostrarLogin(); return; }
            mfaCodigo.value = '';
            mfaCodigo.focus();
        } catch (err) {
            errorBox.textContent = 'No hay conexión con el servidor.';
            errorBox.style.display = 'block';
        }
        btnMfa.disabled = false;
        btnMfa.textContent = 'Verificar';
    });

    try {
        const confResp = await fetch('/api/auth/google/config');
        if (confResp.ok) {
            const googleConf = await confResp.json();
            if (googleConf.enabled && googleConf.client_id) {
                document.getElementById('googleSection').style.display = 'block';

                window.handleCredentialResponse = async (googleResponse) => {
                    hideError();
                    btnSubmit.disabled = true;
                    btnSubmit.textContent = 'Verificando con Google...';

                    try {
                        const r = await postJSON('/api/auth/google/verify', { id_token: googleResponse.credential });
                        if (!r.ok) throw new Error(textoError(r.data, 'Error al autenticar con Google.'));
                        despuesDeLogin(r.data);
                    } catch (err) {
                        showError(err.message);
                        btnSubmit.disabled = false;
                        btnSubmit.textContent = 'Ingresar al Sistema';
                    }
                };

                if (typeof google !== 'undefined') {
                    google.accounts.id.initialize({
                        client_id: googleConf.client_id,
                        callback: handleCredentialResponse
                    });
                    google.accounts.id.renderButton(
                        document.getElementById("googleBtn"),
                        { theme: "outline", size: "large", text: "signin_with", locale: "es", width: 300 }
                    );
                }
            }
        }
    } catch (err) {
        console.warn("No se pudo cargar la configuración SSO:", err);
    }

    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideError();

        btnSubmit.disabled = true;
        btnSubmit.textContent = 'Verificando...';

        const credentials = {
            username: (usernameInput.value || '').trim(),
            password: passwordInput.value
        };

        try {
            let r = await postJSON('/api/auth/login', credentials);
            // Tras varios fallos el servidor pide una prueba de trabajo: la resuelve el navegador solo.
            if (pideCaptcha(r)) {
                btnSubmit.textContent = 'Verificando que no sos un robot...';
                credentials.captcha = await jzCaptcha('/api/auth/captcha');
                btnSubmit.textContent = 'Verificando...';
                r = await postJSON('/api/auth/login', credentials);
            }
            if (!r.ok) {
                const porDefecto = (r.status === 401 || r.status === 403) ? 'Credenciales incorrectas o usuario inactivo.' : 'Error al iniciar sesión.';
                throw new Error(textoError(r.data, porDefecto));
            }
            if (r.data && r.data.mfa) {
                btnSubmit.disabled = false;
                btnSubmit.textContent = 'Ingresar al Sistema';
            }
            despuesDeLogin(r.data);

        } catch (error) {
            showError(error.message);
            btnSubmit.disabled = false;
            btnSubmit.textContent = 'Ingresar al Sistema';
        }
    });
});
