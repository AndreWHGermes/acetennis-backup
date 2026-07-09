/* ============================================================
   Тело в балансе — Logic
   SaaS-dashboard style, dark header, orange accent
   ============================================================ */

const API_BASE = '/booking/api/v1';
const LS_TOKEN  = 'fc_token';
const LS_PHONE  = 'fc_phone';
const LS_ROLE   = 'fc_role';
const LS_USER   = 'fc_user';
const LS_NAME   = 'fc_name';
const LS_OWNER  = 'fc_owner';

/* ──────────── Token / Headers ──────────── */

function getToken() {
    return localStorage.getItem(LS_TOKEN);
}

function apiHeaders() {
    const headers = { 'Content-Type': 'application/json' };
    const token = getToken();
    if (token) {
        headers['Authorization'] = 'Bearer ' + token;
    }
    return headers;
}

/* ──────────── Generic API caller ──────────── */

async function api(method, path, body) {
    const url = API_BASE + path;
    const options = { method, headers: apiHeaders() };
    if (body !== undefined && body !== null) {
        options.body = JSON.stringify(body);
    }
    const res = await fetch(url, options);
    const data = await res.json();
    if (data.success === false) {
        const errMsg = data.error?.message || data.error || 'Unknown API error';
        throw new Error(errMsg);
    }
    // Unwrap: return data.data if it exists, otherwise return data
    return data.hasOwnProperty('data') ? data.data : data;
}

function apiGet(path) {
    return api('GET', path);
}

function apiPost(path, body) {
    return api('POST', path, body);
}

/* ──────────── Auth helpers ──────────── */

function isLoggedIn() {
    return !!getToken();
}

function isAdmin() {
    return localStorage.getItem(LS_ROLE) === 'admin';
}

function isDirector() {
    return localStorage.getItem(LS_ROLE) === 'admin' && localStorage.getItem(LS_OWNER) === 'true';
}

function isClient() {
    return localStorage.getItem(LS_ROLE) === 'client';
}

function logout() {
    localStorage.removeItem(LS_TOKEN);
    localStorage.removeItem(LS_PHONE);
    localStorage.removeItem(LS_ROLE);
    localStorage.removeItem(LS_USER);
    localStorage.removeItem(LS_NAME);
    localStorage.removeItem(LS_OWNER);
    window.location.href = '/booking/';
}

function redirectToCabinet() {
    const role = localStorage.getItem(LS_ROLE);
    if (role === 'admin' || role === 'director') {
        window.location.href = '/booking/admin/dashboard.html';
    } else if (role === 'client') {
        window.location.href = '/booking/client/dashboard.html';
    } else {
        // Token exists but no role — stale token, clear it
        localStorage.removeItem(LS_TOKEN);
        localStorage.removeItem(LS_PHONE);
        localStorage.removeItem(LS_ROLE);
        localStorage.removeItem(LS_USER);
        localStorage.removeItem(LS_NAME);
        localStorage.removeItem(LS_OWNER);
        window.location.href = '/booking/';
    }
}

/* ──────────── UI helpers ──────────── */

function showToast(msg, type) {
    type = type || 'info';
    const container = document.getElementById('toast-container');
    if (!container) {
        const div = document.createElement('div');
        div.id = 'toast-container';
        div.className = 'toast-container';
        document.body.appendChild(div);
    }
    const toast = document.createElement('div');
    toast.className = 'toast toast--' + type;
    toast.textContent = msg;
    document.getElementById('toast-container').appendChild(toast);
    setTimeout(() => {
        toast.classList.add('toast--fade-out');
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/* ──────────── Modal helpers ──────────── */

function openModal(html) {
    // Remove existing modal if any
    closeModal();
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.id = 'modalOverlay';
    overlay.onclick = function(e) { if (e.target === overlay) closeModal(); };

    const content = document.createElement('div');
    content.className = 'modal-content';
    content.innerHTML = html;

    overlay.appendChild(content);
    document.body.appendChild(overlay);

    // Small delay for CSS transition
    requestAnimationFrame(function() {
        overlay.classList.add('active');
        content.classList.add('active');
    });
}

function closeModal() {
    const overlay = document.getElementById('modalOverlay');
    if (overlay) overlay.remove();
}

/* ──────────── Date / Time helpers ──────────── */

function formatDate(dateStr) {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    const dd = String(d.getDate()).padStart(2, '0');
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const yyyy = d.getFullYear();
    return dd + '.' + mm + '.' + yyyy;
}

function formatTime(time) {
    if (!time) return '';
    // time can be "HH:mm:ss" or "HH:mm"
    const parts = time.split(':');
    return parts[0] + ':' + parts[1];
}

function todayStr() {
    const d = new Date();
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const dd = String(d.getDate()).padStart(2, '0');
    return yyyy + '-' + mm + '-' + dd;
}

/* ──────────── Avatar helper ──────────── */

function avatarUrl(name) {
    if (!name) return '';
    const parts = name.trim().split(/\s+/);
    if (parts.length >= 2) {
        return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return name.substring(0, 2).toUpperCase();
}
