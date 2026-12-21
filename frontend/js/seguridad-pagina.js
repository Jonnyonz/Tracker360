// Mi seguridad (seguridad.html): cada usuario activa o apaga su verificacion en dos pasos.
'use strict';

const $ = (id) => document.getElementById(id);
let volverA = '/';
let secretoNuevo = null;

// fetchAPI (api.js) avisa los errores con showToast: aca van al mensaje de la pagina.
function showToast(texto, tipo) { mensaje(texto, tipo === 'success' ? 'ok' : 'error'); }

function mensaje(texto, clase) {
    const m = $('seg-msg');
    m.textContent = texto || '';
    m.className = 'seg-msg ' + (clase || '');
    m.hidden = !texto;
}

function mostrar(caja) {
    ['seg-apagada', 'seg-alta', 'seg-codigos-caja', 'seg-activa'].forEach(id => { $(id).hidden = id !== caja; });
}

async function cargar() {
    const me = await fetchAPI('/api/auth/me');
    volverA = (me.role || '').toUpperCase() === 'PREPARADOR' ? '/preparador.html' : '/admin.html';
    $('seg-volver').href = volverA;
    $('seg-volver-marca').href = volverA;
    $('seg-usuario').textContent = 'Usuario: ' + me.username;
    const estado = await fetchAPI('/api/auth/mfa');
    if (estado.activo) {
        const n = estado.codigos_restantes;
        $('seg-restantes').textContent = n === 1 ? '(te queda 1 código de recuperación)' : `(te quedan ${n} códigos de recuperación)`;
        $('seg-codigo-baja').value = '';
        mostrar('seg-activa');
    } else {
        mostrar('seg-apagada');
    }
}

async function empezar() {
    mensaje('');
    const r = await fetchAPI('/api/auth/mfa/iniciar', { method: 'POST' });
    secretoNuevo = r.secreto;
    $('seg-qr').innerHTML = r.qr;   // SVG que arma el servidor (segno), sin datos del usuario salvo el propio nombre
    $('seg-abrir').href = r.uri;
    $('seg-clave').textContent = r.secreto.match(/.{1,4}/g).join(' ');
    $('seg-codigo-alta').value = '';
    mostrar('seg-alta');
    $('seg-codigo-alta').focus();
}

async function confirmar() {
    const boton = $('seg-confirmar');
    boton.disabled = true;
    try {
        const r = await fetchAPI('/api/auth/mfa/activar', { method: 'POST', body: { secreto: secretoNuevo, codigo: $('seg-codigo-alta').value.trim() } });
        secretoNuevo = null;
        $('seg-codigos').replaceChildren(...r.codigos.map(c => { const li = document.createElement('li'); li.textContent = c; return li; }));
        mensaje('');
        mostrar('seg-codigos-caja');
    } catch (e) { /* el mensaje ya lo puso fetchAPI */ }
    boton.disabled = false;
}

async function desactivar() {
    const boton = $('seg-desactivar');
    boton.disabled = true;
    try {
        await fetchAPI('/api/auth/mfa/desactivar', { method: 'POST', body: { codigo: $('seg-codigo-baja').value.trim() } });
        mensaje('Verificación en dos pasos desactivada.', 'ok');
        await cargar();
    } catch (e) { /* el mensaje ya lo puso fetchAPI */ }
    boton.disabled = false;
}

document.addEventListener('DOMContentLoaded', () => {
    $('seg-empezar').addEventListener('click', () => empezar().catch(() => {}));
    $('seg-confirmar').addEventListener('click', confirmar);
    $('seg-cancelar').addEventListener('click', () => { secretoNuevo = null; mensaje(''); mostrar('seg-apagada'); });
    $('seg-guardados').addEventListener('click', () => { mensaje('Verificación en dos pasos activada.', 'ok'); cargar().catch(() => {}); });
    $('seg-desactivar').addEventListener('click', desactivar);
    $('seg-codigo-alta').addEventListener('keydown', (e) => { if (e.key === 'Enter') confirmar(); });
    $('seg-codigo-baja').addEventListener('keydown', (e) => { if (e.key === 'Enter') desactivar(); });
    // Esc vuelve a la pantalla anterior (salvo con los codigos de recuperacion a la vista, que no se repiten).
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && $('seg-codigos-caja').hidden) window.location.href = volverA;
    });
    cargar().catch(() => {});
});
