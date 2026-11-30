#!/usr/bin/env python3
"""
Lab-RATS Security Patch Applicator
===================================
Applies patches 01, 01b, 02, 03, 04, 05 to the codebase.
Run from project root: python3 apply_patches.py [--dry-run] [--patch 01,04,05]

Each patch is idempotent — re-running skips already-applied changes.
"""
import argparse
import re
import sys
import os
import shutil
from pathlib import Path
from datetime import datetime

# ─── Config ───────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent / "RED_LAB_PROJECT"
BACKUP_DIR = Path(__file__).resolve().parent / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

C2_SERVER   = PROJECT_ROOT / "c2-server" / "server.js"
AUTH_MW     = PROJECT_ROOT / "c2-server" / "middleware" / "auth.js"
AUTH_ROUTES = PROJECT_ROOT / "c2-server" / "routes" / "auth.js"
AUTH_CTRL   = PROJECT_ROOT / "app" / "src" / "main" / "java" / "com" / "labs" / "labrats" / "router" / "AuthController.java"
FIREBASE    = PROJECT_ROOT / "app" / "src" / "main" / "java" / "com" / "labs" / "labrats" / "FirebaseConfig.java"
C2_UPLOADER = PROJECT_ROOT / "app" / "src" / "main" / "java" / "com" / "labs" / "labrats" / "C2_Uploader.java"
BUILD_GRADLE = PROJECT_ROOT / "app" / "build.gradle"

# ─── Helpers ──────────────────────────────────────────────────────────────────
class PatchResult:
    def __init__(self):
        self.applied = []
        self.skipped = []
        self.failed = []

    def summary(self):
        total = len(self.applied) + len(self.skipped) + len(self.failed)
        lines = [f"\n{'='*60}"]
        lines.append(f"  PATCH SUMMARY: {len(self.applied)} applied, {len(self.skipped)} skipped (already done), {len(self.failed)} FAILED")
        lines.append(f"{'='*60}")
        if self.applied:
            lines.append("\n  ✅ Applied:")
            for a in self.applied:
                lines.append(f"     • {a}")
        if self.skipped:
            lines.append("\n  ⏭  Skipped (already applied):")
            for s in self.skipped:
                lines.append(f"     • {s}")
        if self.failed:
            lines.append("\n  ❌ FAILED:")
            for f in self.failed:
                lines.append(f"     • {f}")
        return "\n".join(lines)

result = PatchResult()
DRY_RUN = False

def read_file(path):
    return path.read_text(encoding="utf-8")

def write_file(path, content):
    if DRY_RUN:
        return
    path.write_text(content, encoding="utf-8")

def backup(path):
    if DRY_RUN:
        return
    if path.exists():
        rel = path.relative_to(PROJECT_ROOT)
        dest = BACKUP_DIR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

def replace_once(text, old, new, label):
    """Replace exactly one occurrence. Returns (new_text, success)."""
    count = text.count(old)
    if count == 0:
        if new in text:
            result.skipped.append(label)
            return text, False
        result.failed.append(f"{label} — anchor not found")
        return text, False
    if count > 1:
        result.failed.append(f"{label} — {count} matches (expected 1)")
        return text, False
    result.applied.append(label)
    return text.replace(old, new, 1), True

def insert_after(text, anchor, insertion, label):
    """Insert text after anchor. Idempotent."""
    if insertion.strip() in text:
        result.skipped.append(label)
        return text
    idx = text.find(anchor)
    if idx == -1:
        result.failed.append(f"{label} — anchor not found")
        return text
    pos = idx + len(anchor)
    result.applied.append(label)
    return text[:pos] + insertion + text[pos:]

def insert_before(text, anchor, insertion, label):
    """Insert text before anchor. Idempotent."""
    if insertion.strip() in text:
        result.skipped.append(label)
        return text
    idx = text.find(anchor)
    if idx == -1:
        result.failed.append(f"{label} — anchor not found")
        return text
    result.applied.append(label)
    return text[:idx] + insertion + text[idx:]


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH 01 — Server Auth Guard + XSS + CSRF + WS Auth + Secret Enforcement
# ═══════════════════════════════════════════════════════════════════════════════
def patch_01():
    print("\n[PATCH 01] Auth guard, stored XSS, CSRF, WS auth, secret enforcement")
    src = read_file(C2_SERVER)
    backup(C2_SERVER)

    # --- 01a: Add crypto require if missing ---
    if "const crypto = require('crypto');" not in src:
        src, _ = replace_once(src,
            "const express = require('express');",
            "const crypto = require('crypto');\nconst express = require('express');",
            "01: add crypto require")

    # --- 01b: Secret enforcement — fatal exit on defaults in prod ---
    secret_guard = """
// SECURITY: Fatal on default secrets in production
if (process.env.NODE_ENV === 'production') {
    const defaults = [
        'lab_rats_c2_access_secret_key_2026_super_secure_987654321',
        'lab_rats_c2_refresh_secret_key_2026_super_secure_123456789'
    ];
    if (defaults.includes(process.env.ACCESS_SECRET) || defaults.includes(process.env.REFRESH_SECRET) || !process.env.ACCESS_SECRET || !process.env.REFRESH_SECRET) {
        console.error('[FATAL] Default JWT secrets detected in production. Set ACCESS_SECRET and REFRESH_SECRET in .env');
        process.exit(1);
    }
    if (!process.env.C2_PASSWORD || process.env.C2_PASSWORD === 'admin1337') {
        console.error('[FATAL] Default C2_PASSWORD in production. Set C2_PASSWORD in .env');
        process.exit(1);
    }
}
"""
    src = insert_after(src, "let currentC2Password = C2_PASSWORD;\n", secret_guard, "01: secret enforcement fatal exit")

    # --- 01c: Add esc() helper function before the dashboard render ---
    esc_fn = """
// XSS output escaping for all device-controlled fields in dashboard HTML
function esc(s) {
    if (s === null || s === undefined) return '';
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}
"""
    src = insert_before(src, "function getCookie(cookieHeader, name) {", esc_fn, "01: add esc() helper")

    # --- 01d: Remove dead isAuthenticated function ---
    dead_code = """function isAuthenticated(req) {
    const accessToken = req.cookies?.access_token || getCookie(req.headers?.cookie, 'access_token');
    if (accessToken) {
        try {
            jwt.verify(accessToken, process.env.ACCESS_SECRET || ACCESS_SECRET);
            return true;
        } catch (e) {}
    }
    const token = getCookie(req.headers?.cookie, 'c2_auth_token');
    return token === 'AUTH_OK_1337';
}"""
    src, _ = replace_once(src, dead_code,
        "// isAuthenticated() removed — was dead code with AUTH_OK_1337 static fallback",
        "01: remove dead isAuthenticated()")

    # --- 01e: Fix auth guard — replace return next() with real requireAuth ---
    src, _ = replace_once(src,
        """// AUTHENTICATION GUARD MIDDLEWARE FOR OPERATOR ROUTES
// Bypassed: Authentication is handled exclusively on-device via PasswordHasher / FirebaseConfig
app.use((req, res, next) => {
    return next();
});""",
        """// AUTHENTICATION GUARD — protects all routes below this line
const PUBLIC_PATHS = ['/checkin', '/upload', '/api/upload', '/c2/header_dashboard'];
app.use((req, res, next) => {
    if (PUBLIC_PATHS.some(p => req.path.startsWith(p))) return next();
    return requireAuth(req, res, next);
});""",
        "01: fix auth guard (return next → requireAuth)")

    # --- 01f: Add CSRF guard middleware ---
    csrf_guard = """
// CSRF guard — rejects cross-origin state-changing requests
app.use((req, res, next) => {
    if (req.method === 'GET' || req.method === 'HEAD' || req.method === 'OPTIONS') return next();
    if (PUBLIC_PATHS.some(p => req.path.startsWith(p))) return next();
    const origin = req.get('Origin') || req.get('Referer') || '';
    const allowed = (process.env.FRONTEND_URL || '').split(',').map(u => u.trim()).filter(Boolean);
    if (allowed.length === 0) return next(); // no FRONTEND_URL = dev mode, skip
    const parsed = (() => { try { return new URL(origin); } catch { return null; } })();
    if (!parsed || !allowed.some(a => { try { return new URL(a).origin === parsed.origin; } catch { return false; } })) {
        return res.status(403).json({ error: 'CSRF: origin mismatch' });
    }
    next();
});
"""
    src = insert_after(src,
        "    return requireAuth(req, res, next);\n});",
        csrf_guard,
        "01: add CSRF guard middleware")

    # --- 01g: Escape device fields in dashboard template ---
    # displayName
    src, _ = replace_once(src,
        "const displayName = (d.alias && d.alias.trim()) ? d.alias.trim() : (d.brand || d.deviceId || 'samsung');",
        "const displayName = esc((d.alias && d.alias.trim()) ? d.alias.trim() : (d.brand || d.deviceId || 'samsung'));",
        "01: escape displayName")

    # subName
    src, _ = replace_once(src,
        "const subName = (d.alias && d.alias.trim()) ? ` (${d.brand || ''})` : '';",
        "const subName = (d.alias && d.alias.trim()) ? ` (${esc(d.brand || '')})` : '';",
        "01: escape subName")

    # rename onclick — replace inline JS with data attributes
    # Use a regex to match the rename span regardless of emoji encoding
    rename_old_re = re.compile(
        r'''<span onclick="renameDevice\('\$\{d\.deviceId\}', '\$\{.*?replace\(/'/g, "\\\\'".*?\)}'?\)"\s+style="cursor:pointer;[^"]*"[^>]*title="Rename Target">[^<]*</span>'''
    )
    rename_new = '<span data-id="${esc(d.deviceId)}" data-alias="${esc(d.alias || \'\')}" onclick="renameDevice(this.dataset.id, this.dataset.alias)" style="cursor:pointer; font-size:0.6rem; opacity:0.75; transition:opacity 0.2s; line-height:1; user-select:none;" onmouseover="this.style.opacity=1" onmouseout="this.style.opacity=0.75" title="Rename Target">✏️</span>'
    matches = rename_old_re.findall(src)
    if len(matches) == 1:
        src = rename_old_re.sub(rename_new, src, count=1)
        result.applied.append("01: data-attribute pattern for rename (XSS fix)")
    elif len(matches) == 0:
        if 'data-id="${esc(d.deviceId)}"' in src:
            result.skipped.append("01: data-attribute pattern for rename (XSS fix)")
        else:
            result.failed.append("01: data-attribute pattern for rename (XSS fix) — anchor not found")
    else:
        result.failed.append(f"01: data-attribute pattern for rename (XSS fix) — {len(matches)} matches")

    # d.model
    src, _ = replace_once(src,
        """<td style="vertical-align: middle;">${d.model || 'SM-F731W'}</td>""",
        """<td style="vertical-align: middle;">${esc(d.model || 'SM-F731W')}</td>""",
        "01: escape d.model")

    # d.os
    src, _ = replace_once(src,
        """<td style="vertical-align: middle;">Android ${d.os || '16'}</td>""",
        """<td style="vertical-align: middle;">Android ${esc(d.os || '16')}</td>""",
        "01: escape d.os")

    # d.battery
    src, _ = replace_once(src,
        """<td style="vertical-align: middle;">${d.battery || '100%'}</td>""",
        """<td style="vertical-align: middle;">${esc(d.battery || '100%')}</td>""",
        "01: escape d.battery")

    # formattedEndpoint — escape within the construction
    src, _ = replace_once(src,
        'const formattedEndpoint = rawIp.includes(\':\')\n                ? `<span style="word-break: break-all; white-space: normal; display: inline-block; max-width: 160px; font-size: 0.65rem; line-height: 1.2;">[${rawIp}]:${port}</span>`\n                : `${rawIp}:${port}`;',
        'const formattedEndpoint = rawIp.includes(\':\')\n                ? `<span style="word-break: break-all; white-space: normal; display: inline-block; max-width: 160px; font-size: 0.65rem; line-height: 1.2;">[${esc(rawIp)}]:${esc(port)}</span>`\n                : `${esc(rawIp)}:${esc(port)}`;',
        "01: escape formattedEndpoint")

    # exfil originalName display
    src, _ = replace_once(src,
        "<div>${f.originalName}</div>",
        "<div>${esc(f.originalName)}</div>",
        "01: escape exfil originalName display")

    # exfil download attribute
    src, _ = replace_once(src,
        'download="${f.originalName}"',
        'download="${esc(f.originalName)}"',
        "01: escape exfil download attribute")

    # --- 01h: WebSocket verifyClient ---
    src, _ = replace_once(src,
        "const wss = new WebSocket.Server({ server, path: '/ws' });",
        """const wss = new WebSocket.Server({
    server,
    path: '/ws',
    verifyClient: ({ req }, done) => {
        const raw = (req.headers.cookie || '').match(/(?:^|;\\s*)access_token=([^;]*)/);
        if (!raw) return done(false, 401, 'Unauthorized');
        try {
            jwt.verify(decodeURIComponent(raw[1]), process.env.ACCESS_SECRET || ACCESS_SECRET);
            done(true);
        } catch (e) { done(false, 401, 'Token expired'); }
    }
});""",
        "01: WebSocket verifyClient auth")

    write_file(C2_SERVER, src)
    print("     server.js patched")


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH 01b — Cookie Hardening
# ═══════════════════════════════════════════════════════════════════════════════
def patch_01b():
    print("\n[PATCH 01b] Cookie hardening — sameSite + kill AUTH_OK_1337")

    # --- middleware/auth.js: sameSite None → Lax ---
    src = read_file(AUTH_MW)
    backup(AUTH_MW)
    src, _ = replace_once(src,
        "sameSite: IS_PROD ? 'None' : 'Lax'",
        "sameSite: IS_PROD ? 'Lax' : 'Lax'  // Never 'None' — prevents cross-site cookie sending",
        "01b: sameSite None → Lax in middleware/auth.js")
    write_file(AUTH_MW, src)
    print("     middleware/auth.js patched")

    # --- routes/auth.js: kill AUTH_OK_1337 cookie ---
    src = read_file(AUTH_ROUTES)
    backup(AUTH_ROUTES)
    src, _ = replace_once(src,
        "  // Legacy fallback token\n  res.cookie('c2_auth_token', 'AUTH_OK_1337', { httpOnly: true, path: '/' });",
        "  // Legacy AUTH_OK_1337 killed — clear it from any existing sessions\n  res.clearCookie('c2_auth_token', { path: '/' });",
        "01b: kill AUTH_OK_1337 static cookie")
    write_file(AUTH_ROUTES, src)
    print("     routes/auth.js patched")


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH 02 — Device-side Login Throttle
# ═══════════════════════════════════════════════════════════════════════════════
def patch_02():
    print("\n[PATCH 02] Device-side brute-force throttle on AuthController")
    src = read_file(AUTH_CTRL)
    backup(AUTH_CTRL)

    # Add imports and throttle map
    throttle_imports = """import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
"""
    src = insert_after(src,
        "import fi.iki.elonen.NanoHTTPD.Response;\n",
        "\n" + throttle_imports,
        "02: add ConcurrentHashMap/AtomicInteger imports")

    # Add throttle fields after class open
    throttle_fields = """
    // Brute-force throttle: IP → (attempts, lockUntil)
    private static final ConcurrentHashMap<String, long[]> throttleMap = new ConcurrentHashMap<>();
    private static final int MAX_ATTEMPTS = 5;
    private static final int UNKNOWN_MAX = 15;  // 3x for shared "unknown" bucket
    private static final long LOCKOUT_MS = 15 * 60 * 1000; // 15 min

    private boolean isThrottled(IHTTPSession session) {
        String ip = session.getRemoteIpAddress();
        if (ip == null || ip.isEmpty()) {
            try { ip = session.getRemoteHostName(); } catch (Exception e) { ip = "unknown"; }
        }
        if (ip == null || ip.isEmpty()) ip = "unknown";
        int limit = "unknown".equals(ip) ? UNKNOWN_MAX : MAX_ATTEMPTS;
        long[] slot = throttleMap.computeIfAbsent(ip, k -> new long[]{0, 0});
        synchronized (slot) {
            if (slot[1] > System.currentTimeMillis()) return true;  // still locked
            return false;
        }
    }

    private void recordFailure(IHTTPSession session) {
        String ip = session.getRemoteIpAddress();
        if (ip == null || ip.isEmpty()) {
            try { ip = session.getRemoteHostName(); } catch (Exception e) { ip = "unknown"; }
        }
        if (ip == null || ip.isEmpty()) ip = "unknown";
        int limit = "unknown".equals(ip) ? UNKNOWN_MAX : MAX_ATTEMPTS;
        long[] slot = throttleMap.computeIfAbsent(ip, k -> new long[]{0, 0});
        synchronized (slot) {
            slot[0]++;
            if (slot[0] >= limit) {
                slot[1] = System.currentTimeMillis() + LOCKOUT_MS;
                slot[0] = 0;
            }
        }
    }

    private void clearThrottle(IHTTPSession session) {
        String ip = session.getRemoteIpAddress();
        if (ip == null || ip.isEmpty()) {
            try { ip = session.getRemoteHostName(); } catch (Exception e) { ip = "unknown"; }
        }
        if (ip == null || ip.isEmpty()) ip = "unknown";
        throttleMap.remove(ip);
    }
"""
    src = insert_after(src,
        "    private final FirebaseConfig server;\n",
        throttle_fields,
        "02: add throttle fields and methods")

    # Add throttle check at start of handleLogin POST
    throttle_check = """
            // Brute-force throttle
            if (isThrottled(session)) {
                FirebaseConfig.logActivity("UPLINK_THROTTLED: Too many attempts");
                if ("true".equals(session.getParms().get("json"))) {
                    return NanoHTTPD.newFixedLengthResponse(Response.Status.TOO_MANY_REQUESTS,
                        "application/json", "{\"success\": false, \"error\": \"Too many attempts. Try again later.\"}");
                }
                return NanoHTTPD.newFixedLengthResponse(Response.Status.TOO_MANY_REQUESTS,
                    "text/html", "<html><body style='background:#02080d;color:#ff3131;padding:40px;text-align:center;'><h2>LOCKED</h2><p>Too many attempts.</p></body></html>");
            }
"""
    src = insert_after(src,
        "            session.parseBody(new HashMap<>());\n",
        throttle_check,
        "02: add throttle check in handleLogin")

    # Add clearThrottle on success, recordFailure on failure
    if 'clearThrottle(session);\n                FirebaseConfig.logActivity("AUTHENTICATION_SUCCESS' not in src:
        src, _ = replace_once(src,
            '                FirebaseConfig.logActivity("AUTHENTICATION_SUCCESS: Uplink established");',
            '                clearThrottle(session);\n                FirebaseConfig.logActivity("AUTHENTICATION_SUCCESS: Uplink established");',
            "02: clearThrottle on success")
    else:
        result.skipped.append("02: clearThrottle on success")

    if 'recordFailure(session);\n                FirebaseConfig.logActivity("UPLINK_DENIED' not in src:
        src, _ = replace_once(src,
            '                FirebaseConfig.logActivity("UPLINK_DENIED: Invalid credentials");',
            '                recordFailure(session);\n                FirebaseConfig.logActivity("UPLINK_DENIED: Invalid credentials");',
            "02: recordFailure on denied")
    else:
        result.skipped.append("02: recordFailure on denied")

    # Add HttpOnly to Set-Cookie
    src, _ = replace_once(src,
        'response.addHeader("Set-Cookie", "token=" + token + "; Path=/; Max-Age=31536000; SameSite=Lax");',
        'response.addHeader("Set-Cookie", "token=" + token + "; Path=/; Max-Age=31536000; HttpOnly; SameSite=Lax");',
        "02: add HttpOnly to device cookie")

    write_file(AUTH_CTRL, src)
    print("     AuthController.java patched")


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH 03 — Dual-stack Bind
# ═══════════════════════════════════════════════════════════════════════════════
def patch_03():
    print("\n[PATCH 03] Dual-stack bind — NanoHTTPD IPv4+IPv6")
    src = read_file(FIREBASE)
    backup(FIREBASE)
    src, _ = replace_once(src,
        'super("0.0.0.0", port); // Pure AF_INET IPv4 0.0.0.0 socket binding',
        'super(null, port); // null = dual-stack (IPv4 + IPv6) binding',
        "03: dual-stack bind in FirebaseConfig")
    write_file(FIREBASE, src)
    print("     FirebaseConfig.java patched")


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH 04 — Checkin Integrity (trust proxy + badKey + field ordering)
# ═══════════════════════════════════════════════════════════════════════════════
def patch_04():
    print("\n[PATCH 04] Checkin integrity — trust proxy, key gate, field ordering")
    src = read_file(C2_SERVER)
    backup(C2_SERVER)

    # --- 04a: trust proxy 1 → 'loopback' ---
    src, _ = replace_once(src,
        "// 1. REQUIRED ON RENDER: Trust Render's reverse proxy for rate limiting & secure cookies\napp.set('trust proxy', 1);",
        "// Trust only the local Caddy hop. Direct hits to :10000 get the socket IP,\n// so a forged X-Forwarded-For cannot spoof req.ip or dodge the limiter.\napp.set('trust proxy', 'loopback');",
        "04: trust proxy 1 → loopback")

    # --- 04b: Add badKey() guard function ---
    badkey_fn = """
// Optional shared key: enforced only when CHECKIN_KEY is set server-side.
function badKey(req) {
    const expected = process.env.CHECKIN_KEY;
    if (!expected) return false;
    const got = req.headers['x-lr-key'];
    if (typeof got !== 'string' || got.length !== expected.length) return true;
    try { return !crypto.timingSafeEqual(Buffer.from(got), Buffer.from(expected)); }
    catch (e) { return true; }
}
"""
    src = insert_before(src,
        "function handleCheckin(req, res) {",
        badkey_fn,
        "04: add badKey() gate function")

    # --- 04c: Add key check as first line of handleCheckin try block ---
    src = insert_after(src,
        "function handleCheckin(req, res) {\n    try {\n",
        "        if (badKey(req)) return res.status(401).json({ success: false, error: 'Invalid check-in key' });\n\n",
        "04: badKey gate in handleCheckin")

    # --- 04d: Fix field ordering + sanitization in checkin ---
    old_entry = """        const brand = data.brand || data.manufacturer || 'Android';
        const model = data.model || data.device || 'Device';
        const deviceId = data.deviceId || data.model || data.device || brand || 'Android Target';

        const existing = devices.get(deviceId);
        const alias = (existing && existing.alias) ? existing.alias : (data.alias || '');

        const entry = {
            deviceId,
            brand,
            model,
            alias,
            os: data.os || 'Android 16',
            battery: data.battery || '100%',
            ip: data.ip || req.ip || '127.0.0.1',
            port: data.port || 9191,
            stealth: (data.stealth !== undefined && data.stealth !== null) ? (data.stealth === true || data.stealth === 'true' || data.stealth === 1 || data.stealth === '1') : (existing && existing.stealth !== undefined ? existing.stealth : true),
            lastSeen: new Date().toISOString(),
            ...data
        };"""

    new_entry = """        const brand = data.brand || data.manufacturer || 'Android';
        const model = data.model || data.device || 'Device';
        let deviceId = data.deviceId || data.model || data.device || brand || 'Android Target';
        deviceId = String(deviceId).replace(/[^\\w.:@ -]/g, '').slice(0, 64) || 'Android Target';

        const existing = devices.get(deviceId);
        const alias = (existing && existing.alias) ? existing.alias : (data.alias || '');
        const portNum = parseInt(data.port, 10);

        const entry = {
            ...existing,
            ...data,                                   // unknown extras still persist
            deviceId,
            brand: String(brand).slice(0, 64),
            model: String(model).slice(0, 64),
            os: String(data.os || 'Android 16').slice(0, 32),
            battery: String(data.battery || '100%').slice(0, 16),
            alias,                                     // server-side alias beats the body
            ip: req.ip || data.ip || '127.0.0.1',      // authoritative: relay's view of the source
            port: (Number.isFinite(portNum) && portNum > 0 && portNum < 65536) ? portNum : 9191,
            stealth: (data.stealth !== undefined && data.stealth !== null)
                ? (data.stealth === true || data.stealth === 'true' || data.stealth === 1 || data.stealth === '1')
                : (existing && existing.stealth !== undefined ? existing.stealth : true),
            firstSeen: (existing && existing.firstSeen) || new Date().toISOString(),
            lastSeen: new Date().toISOString()
        };"""

    src, _ = replace_once(src, old_entry, new_entry, "04: field ordering + sanitization fix")

    # --- 04e: Add badKey guard to handleFileUpload ---
    # Use direct replacement to inject after the content-type line in handleFileUpload specifically
    upload_anchor = "function handleFileUpload(req, res) {\n    try {\n        const contentType = req.headers['content-type'] || '';\n        const deviceId"
    if upload_anchor in src and "badKey" not in src[src.index(upload_anchor):src.index(upload_anchor)+300]:
        src = src.replace(
            "function handleFileUpload(req, res) {\n    try {\n        const contentType = req.headers['content-type'] || '';",
            "function handleFileUpload(req, res) {\n    try {\n        const contentType = req.headers['content-type'] || '';\n        if (badKey(req)) return res.status(401).json({ success: false, error: 'Invalid check-in key' });\n",
            1)
        result.applied.append("04: badKey gate in handleFileUpload")
    elif "function handleFileUpload" in src and "badKey(req)" in src[src.index("function handleFileUpload"):src.index("function handleFileUpload")+400]:
        result.skipped.append("04: badKey gate in handleFileUpload")
    else:
        result.failed.append("04: badKey gate in handleFileUpload — anchor not found")

    write_file(C2_SERVER, src)
    print("     server.js patched (trust proxy + key gate + field ordering)")

    # --- 04f: Java side — add X-LR-Key header to C2_Uploader ---
    src = read_file(C2_UPLOADER)
    backup(C2_UPLOADER)

    # Add BuildConfig import if missing
    if "import com.labs.labrats.BuildConfig;" not in src:
        src = insert_after(src,
            "package com.labs.labrats;\n",
            "\nimport com.labs.labrats.BuildConfig;\n",
            "04: add BuildConfig import to C2_Uploader")

    # postJsonSync — add key header after User-Agent
    key_header_post = '''
            if (BuildConfig.CHECKIN_KEY != null && !BuildConfig.CHECKIN_KEY.isEmpty()) {
                conn.setRequestProperty("X-LR-Key", BuildConfig.CHECKIN_KEY);
            }'''
    src = insert_after(src,
        '            conn.setRequestProperty("User-Agent", "SystemStability/1.5");\n            conn.setConnectTimeout(15000);',
        "\n" + key_header_post + "\n",
        "04: X-LR-Key in postJsonSync")

    # uploadFile — add key header after User-Agent
    key_header_upload = '''
                if (BuildConfig.CHECKIN_KEY != null && !BuildConfig.CHECKIN_KEY.isEmpty()) {
                    conn.setRequestProperty("X-LR-Key", BuildConfig.CHECKIN_KEY);
                }'''
    # This one is after the User-Agent in uploadFile
    src = insert_after(src,
        '                conn.setRequestProperty("User-Agent", "SystemStability/1.5");\n                conn.setRequestProperty("Content-Type", "multipart/form-data; boundary=" + boundary);',
        "\n" + key_header_upload + "\n",
        "04: X-LR-Key in uploadFile")

    write_file(C2_UPLOADER, src)
    print("     C2_Uploader.java patched")

    # --- 04g: build.gradle — add CHECKIN_KEY buildConfigField ---
    src = read_file(BUILD_GRADLE)
    backup(BUILD_GRADLE)
    checkin_key_line = '        buildConfigField "String", "CHECKIN_KEY", "\\"${project.findProperty(\'checkinKey\') ?: \\"\\"}\\""'
    src = insert_after(src,
        'buildConfigField "String", "ENCRYPTION_KEY", "\\"${encryptionKey}\\""',
        "\n" + checkin_key_line,
        "04: CHECKIN_KEY buildConfigField in build.gradle")
    write_file(BUILD_GRADLE, src)
    print("     build.gradle patched")


# ═══════════════════════════════════════════════════════════════════════════════
# PATCH 05 — WebSocket Token Expiry
# ═══════════════════════════════════════════════════════════════════════════════
def patch_05():
    print("\n[PATCH 05] WebSocket token-expiry timer")
    src = read_file(C2_SERVER)
    backup(C2_SERVER)

    old_ws = """wss.on('connection', (ws) => {
    ws.isAlive = true;
    ws.on('pong', () => { ws.isAlive = true; });
});"""

    new_ws = """wss.on('connection', (ws, req) => {
    ws.isAlive = true;
    ws.on('pong', () => { ws.isAlive = true; });

    // verifyClient runs once at handshake - drop the socket when the token's own exp passes.
    let expMs = 0;
    try {
        const raw = (req.headers.cookie || '').match(/(?:^|;\\s*)access_token=([^;]*)/);
        expMs = jwt.decode(decodeURIComponent(raw[1])).exp * 1000;
    } catch (e) { expMs = Date.now() + 300000; }
    const ttl = Math.min(Math.max(expMs - Date.now(), 1000), 86400000);
    const expiryTimer = setTimeout(() => ws.close(4001, 'token expired'), ttl);
    ws.on('close', () => clearTimeout(expiryTimer));
});"""

    src, _ = replace_once(src, old_ws, new_ws, "05: WS token-expiry timer")
    write_file(C2_SERVER, src)
    print("     server.js patched (WS expiry)")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════
ALL_PATCHES = {
    '01': patch_01,
    '01b': patch_01b,
    '02': patch_02,
    '03': patch_03,
    '04': patch_04,
    '05': patch_05,
}

# Correct application order: 01 must come before 04/05 (they touch same file)
PATCH_ORDER = ['01', '01b', '02', '03', '04', '05']

def main():
    global DRY_RUN
    parser = argparse.ArgumentParser(description="Lab-RATS Security Patch Applicator")
    parser.add_argument('--dry-run', action='store_true', help="Show what would change without writing")
    parser.add_argument('--patch', type=str, help="Comma-separated patch IDs (e.g. 01,04,05). Default: all")
    args = parser.parse_args()
    DRY_RUN = args.dry_run

    if DRY_RUN:
        print("🔍 DRY RUN — no files will be modified\n")
    else:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        print(f"📁 Backups → {BACKUP_DIR}\n")

    # Validate project
    if not C2_SERVER.exists():
        print(f"❌ Cannot find {C2_SERVER}")
        print(f"   Run from the directory containing RED_LAB_PROJECT/")
        sys.exit(1)

    patches = PATCH_ORDER
    if args.patch:
        requested = [p.strip() for p in args.patch.split(',')]
        for p in requested:
            if p not in ALL_PATCHES:
                print(f"❌ Unknown patch: {p}. Available: {', '.join(PATCH_ORDER)}")
                sys.exit(1)
        patches = [p for p in PATCH_ORDER if p in requested]

    print(f"Applying patches: {', '.join(patches)}")
    print(f"{'='*60}")

    for pid in patches:
        ALL_PATCHES[pid]()

    print(result.summary())

    if result.failed:
        print(f"\n⚠️  {len(result.failed)} operations failed — check output above")
        sys.exit(1)
    elif DRY_RUN:
        print("\n✅ Dry run complete — re-run without --dry-run to apply")
    else:
        print(f"\n✅ All patches applied. Backups in {BACKUP_DIR}")


if __name__ == '__main__':
    main()
