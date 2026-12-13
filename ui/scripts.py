import json

from ui.home import build_home_js

# ==========================================================
# 5. JAVASCRIPT LOGIC (chatbot, dock, DUA, timer, misiones
#    validables, avatares especiales, voz, progreso por alumno)
# Los códigos (misiones, secretos y avatares especiales) solo
# aparecen como hashes SHA-256: nunca en claro en el repositorio.
# ==========================================================

# Hashes SHA-256 de los códigos de misión (el código en claro lo
# tiene solo el profesor y lo entrega en clase).
_MISSION_CODE_HASHES = {
    1: "dbbf9c4a24414dd39e71e121fadaadd4761a5efe0792249dde704586f8d62f7e",
    2: "59d53c88defaac0a880acad32de89c2da1db7ace9bd75bfa440f62771817c73e",
    3: "31a5dc523ad175ccac0a405246d49b74dd6077b90d6be038721a3ddabae4b5b8",
    4: "71f5434d6613db67dd6ea7e8c16be92b7433b5497d03fb4bed484488a861ef37",
    5: "c72affe6a7a39e7e6de7798492b23093ea9674494b16c8dc1670aeb24f1066ca",
    6: "66a8bbf330f4a242a4655a0c5925c7aaa11846374d97dda275a98f564d55fa4c",
}
_MISSION_ICONS = {1: "fa-coins", 2: "fa-users", 3: "fa-recycle",
                  4: "fa-scale-balanced", 5: "fa-apple-whole", 6: "fa-map"}

_TEXT_KEYS = [
    "alert_profile", "locked_chap", "validated_xp", "incorrect", "correct",
    "end_score", "code_used", "code_invalid", "already_voted", "vote_btn",
    "vote_current", "journal_empty", "journal_none", "error_toast",
    "special_unlocked", "special_invalid", "special_locked_msg",
    "import_ok", "import_invalid", "copied", "reset_confirm",
    "existing_students", "arcade_already_xp", "arcade_xp_earned",
    "time_up", "timer_pause", "timer_resume", "speak_label", "traits",
    "profil_btn", "progression", "campus_map", "journal_title",
    "arcade_title", "oscars_title", "waiting_code", "mission_tap_code",
    "mission_of", "error_log_empty", "copied",
    "cloud_saved", "cloud_syncing", "cloud_offline", "cloud_local",
    "recovery_restored", "recovery_not_found", "recovery_invalid",
    "recovery_unavailable", "recovery_show", "recovery_hide",
    "class_code_invalid", "class_joined_msg", "class_current", "class_none",
    "demo_cloud_status", "demo_action_blocked",
]


def _json_for_js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build_js_code(t, speech_lang="fr-FR", chapter=1, timer_min=45,
                  demo_mode=False, demo_data=None):
    missions = [
        {
            "id": i,
            "title": t[f"m{i}_title"],
            "desc": t[f"m{i}_desc"],
            "goal": t[f"m{i}_goal"],
            "steps": t[f"m{i}_steps"],
            "odd": t[f"m{i}_odd"],
            "icon": _MISSION_ICONS[i],
            "codeHash": _MISSION_CODE_HASHES[i],
        }
        for i in range(1, 7)
    ]
    texts = {k: t[k] for k in _TEXT_KEYS}
    js = _JS_TEMPLATE
    js = js.replace("__SPEECH_LANG__", _json_for_js(speech_lang))
    js = js.replace("__TEXTS__", _json_for_js(texts))
    js = js.replace("__MISSIONS__", _json_for_js(missions))
    js = js.replace("__CHAPTER_TITLE__", _json_for_js(t["chap_titles"][int(chapter)]))
    js = js.replace("__HOME_JS__", build_home_js(t))
    js = js.replace("__DEMO_MODE__", "true" if demo_mode else "false")
    js = js.replace("__DEMO_DATA__", _json_for_js(demo_data))
    js = js.replace("__CHAPTER__", str(int(chapter)))
    js = js.replace("__TIMER_MIN__", str(int(timer_min)))
    return js


_JS_TEMPLATE = r'''
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js" onerror="window.__html2pdfFailed=true"></script>
<script>
    const MAX_INDIVIDUAL_XP = 600;
    const SPEECH_LANG = __SPEECH_LANG__;
    const TEXTS = __TEXTS__;
    const MISSION_DEFS = __MISSIONS__;
    const CHAPTER_TITLE = __CHAPTER_TITLE__;
    // Bloque 3: modo demostración tribunal. DEMO_MODE aísla todo:
    // atleta de ejemplo en memoria, sin Firebase (ni se carga su
    // script), sin escribir localStorage real y sin alumnos reales.
    const DEMO_MODE = __DEMO_MODE__;
    const DEMO_DATA = __DEMO_DATA__;
    const STUDENTS_KEY = "jo_avenir_2026_students_v2";
    const CURRENT_KEY = "jo_avenir_2026_current";
    const LEGACY_KEY = "jo_avenir_2026";
    const RECOVERY_KEY = "jo_avenir_2026_recovery_codes"; // solo local, nunca a la nube ni al exportar

    // Avatares normales (muchos más que antes) + especiales con código del profesor.
    // De los códigos especiales solo se guardan hashes SHA-256, nunca en claro.
    const NORMAL_SPRITES = ["fa-dragon","fa-robot","fa-bolt","fa-leaf","fa-meteor",
        "fa-cat","fa-dog","fa-frog","fa-fish","fa-dove","fa-horse","fa-ghost",
        "fa-crown","fa-gem","fa-fire","emoji:🐯","emoji:🦅","emoji:🐼","emoji:🐨",
        "emoji:🥷","emoji:🧑‍🚀","emoji:⚽","emoji:🎮","emoji:🎧","emoji:🛹"];
    const SPECIAL_SPRITES = [
        { id: "renard", emoji: "🦊", hash: "7583543f659ea804492d67055f7468d6fb165a1e05d1d3c0dd8a40c9bed72694" },
        { id: "dragon", emoji: "🐉", hash: "b66871a99835b1f0f6e35a4b95f1fa70369bf3d8092acfb70c97718f7890ae82" },
        { id: "chouette", emoji: "🦉", hash: "990d48cac42bbff5ed66dbbca2703ace21db4abd4922ae3cd8c3e7c93ff27ae9" },
        { id: "dauphin", emoji: "🐬", hash: "470dcdae0078c5e0dd601d69e249675a7e0f792d51d26f680673c137f74a74bf" },
        { id: "lion", emoji: "🦁", hash: "1f8626f441c2f09d373cffbe52440aa747034ff1d83868dcd870a26850b6c98d" },
        { id: "fusee", emoji: "🚀", hash: "3c7cf04d7af9fb20a4a55ce1c9aea51936b5ede722ca4f210cfc6b602526b0fd" }
    ];
    // Códigos secretos de XP ya existentes, ahora solo como hashes SHA-256.
    const SECRET_CODES = {
        "c8704fa8f1b77937f859658d13c3bbebd53a9810ab6b0672b0fd94756846d744": { xp: 100, msg: "+100 XP" },
        "dbb4202f057b93bafa45715cf3b19572a84dd0cd518bda681bd0da9f1bb1e298": { xp: 50, msg: "+50 XP (SVT)" },
        "4a053b7c9d4ea0aba0ba32d4afaaf4a7134f242377fa06b42fb8852f3be2fdd7": { xp: 50, msg: "+50 XP (GÉO)" },
        "e5e6a1491e361230205062f6dcd059b1cf56f6f2d9d116f54144658e9fda6edc": { xp: 50, msg: "+50 XP (MATHS)" }
    };

    function escapeHtml(s) {
        return String(s == null ? "" : s).replace(/[&<>"']/g, function(c) {
            return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];
        });
    }
    function normalizeCode(code) {
        return String(code || "").trim().toUpperCase()
            .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
            .replace(/\s+/g, "-");
    }
    function normalizeNameKey(name) {
        return String(name || "").trim().replace(/\s+/g, " ").toLowerCase()
            .normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    }
    // Código de clase por curso/año (bloque 2): lo da el profesor,
    // p. ej. 2ESO-A-2026. Se guarda en claro (lo conoce la clase y el
    // profesor filtra por él); no es un secreto ni un dato personal.
    function normalizeClassCode(value) {
        return String(value || "").normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "").toUpperCase().trim()
            .replace(/[\s_/]+/g, "-").replace(/[^A-Z0-9-]/g, "")
            .replace(/-{2,}/g, "-").replace(/^-|-$/g, "").slice(0, 24);
    }
    function isValidClassCode(value) {
        const code = normalizeClassCode(value);
        return !code || (code.length >= 3 && /[A-Z]/.test(code) && /[0-9]/.test(code));
    }
    // Clave local del alumno: alias + clase, para que el mismo número
    // de lista (A07) en dos cursos no se mezcle en un aparato compartido.
    function studentKey(name, classCode) {
        const base = normalizeNameKey(name);
        const code = normalizeClassCode(classCode);
        return code ? base + "@" + code.toLowerCase() : base;
    }
    // SHA-256 síncrono (reserva si crypto.subtle no está disponible)
    function sha256Sync(input) {
        const K = [1116352408, 1899447441, 3049323471, 3921009573, 961987163, 1508970993, 2453635748, 2870763221, 3624381080, 310598401, 607225278, 1426881987, 1925078388, 2162078206, 2614888103, 3248222580, 3835390401, 4022224774, 264347078, 604807628, 770255983, 1249150122, 1555081692, 1996064986, 2554220882, 2821834349, 2952996808, 3210313671, 3336571891, 3584528711, 113926993, 338241895, 666307205, 773529912, 1294757372, 1396182291, 1695183700, 1986661051, 2177026350, 2456956037, 2730485921, 2820302411, 3259730800, 3345764771, 3516065817, 3600352804, 4094571909, 275423344, 430227734, 506948616, 659060556, 883997877, 958139571, 1322822218, 1537002063, 1747873779, 1955562222, 2024104815, 2227730452, 2361852424, 2428436474, 2756734187, 3204031479, 3329325298];
        let H = [1779033703, 3144134277, 1013904242, 2773480762, 1359893119, 2600822924, 528734635, 1541459225];
        const bytes = Array.from(new TextEncoder().encode(String(input)));
        const bitLen = bytes.length * 8;
        bytes.push(0x80);
        while ((bytes.length % 64) !== 56) bytes.push(0);
        bytes.push(0,0,0,0, (bitLen >>> 24) & 255, (bitLen >>> 16) & 255, (bitLen >>> 8) & 255, bitLen & 255);
        const rotr = (x, n) => ((x >>> n) | (x << (32 - n))) >>> 0;
        for (let block = 0; block < bytes.length; block += 64) {
            const w = new Array(64).fill(0);
            for (let i = 0; i < 16; i++) {
                const j = block + i * 4;
                w[i] = ((bytes[j] << 24) | (bytes[j+1] << 16) | (bytes[j+2] << 8) | bytes[j+3]) >>> 0;
            }
            for (let i = 16; i < 64; i++) {
                const s0 = (rotr(w[i-15],7) ^ rotr(w[i-15],18) ^ (w[i-15] >>> 3)) >>> 0;
                const s1 = (rotr(w[i-2],17) ^ rotr(w[i-2],19) ^ (w[i-2] >>> 10)) >>> 0;
                w[i] = (w[i-16] + s0 + w[i-7] + s1) >>> 0;
            }
            let [a,b,c,d,e,f,g,h] = H;
            for (let i = 0; i < 64; i++) {
                const S1 = (rotr(e,6) ^ rotr(e,11) ^ rotr(e,25)) >>> 0;
                const ch = ((e & f) ^ ((~e) & g)) >>> 0;
                const temp1 = (h + S1 + ch + K[i] + w[i]) >>> 0;
                const S0 = (rotr(a,2) ^ rotr(a,13) ^ rotr(a,22)) >>> 0;
                const maj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
                const temp2 = (S0 + maj) >>> 0;
                h=g; g=f; f=e; e=(d+temp1)>>>0; d=c; c=b; b=a; a=(temp1+temp2)>>>0;
            }
            H = H.map((v,i) => (v + [a,b,c,d,e,f,g,h][i]) >>> 0);
        }
        return H.map(v => v.toString(16).padStart(8,"0")).join("");
    }
    async function hashCode(code) {
        const normalized = normalizeCode(code);
        try {
            if (window.crypto && window.crypto.subtle && window.crypto.subtle.digest) {
                const buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(normalized));
                return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2,"0")).join("");
            }
        } catch (e) { /* se usa la reserva síncrona */ }
        return sha256Sync(normalized);
    }

    // ===== Capa de guardado local (preparada para sincronizar después,
    // p. ej. Firebase: loadStudentData/saveStudentData por alumno) =====
    const ERRORS_KEY = "jo_avenir_2026_errors";
    const _memoryStore = {};
    let _storageWarned = false;
    function storageGet(key) {
        // En demo nunca se lee el guardado real del navegador.
        if (DEMO_MODE) {
            return Object.prototype.hasOwnProperty.call(_memoryStore, key) ? _memoryStore[key] : null;
        }
        // Espejo en memoria: si localStorage está particionado/denegado
        // en el iframe, lo escrito en esta sesión se lee igual.
        try {
            const v = localStorage.getItem(key);
            if (v !== null) { _memoryStore[key] = v; return v; }
        } catch (e) { /* se usa el espejo */ }
        return Object.prototype.hasOwnProperty.call(_memoryStore, key) ? _memoryStore[key] : null;
    }
    function storageSet(key, value) {
        _memoryStore[key] = String(value);
        if (DEMO_MODE) return true; // demo: solo memoria, nada real
        try { localStorage.setItem(key, value); return true; }
        catch (e) {
            if (!_storageWarned) { _storageWarned = true; reportError("JJOO-E201", "guardado-local", e); }
            return false;
        }
    }
    function storageRemove(key) {
        delete _memoryStore[key];
        if (DEMO_MODE) return; // demo: nunca borrar datos reales
        try { localStorage.removeItem(key); } catch (e) {}
    }
    // Catálogo estable de códigos de error (ver ERRORES.md):
    // E101 misiones · E102 navegación · E201 guardado local ·
    // E202 importar/exportar · E203 sincronización nube (Firebase) ·
    // E301 voz · E401 PDF · E501 mapa ·
    // E404 demo · E601 chat/diario · E701 arcade · E801 avatares/códigos · E900 otro
    function inferErrorCode(text) {
        const t = String(text || "").toLowerCase();
        if (/renderpath|mission/.test(t)) return "JJOO-E101";
        if (/pushstate|nav\b|history|popstate/.test(t)) return "JJOO-E102";
        if (/localstorage|storage|quota/.test(t)) return "JJOO-E201";
        if (/firebase|firestore|auth|permission-denied|unavailable|network/.test(t)) return "JJOO-E203";
        if (/import|export|joavenir1/.test(t)) return "JJOO-E202";
        if (/speech|utterance|tts|voice/.test(t)) return "JJOO-E301";
        if (/html2pdf|pdf|portfolio/.test(t)) return "JJOO-E401";
        if (/map|pin|pointer/.test(t)) return "JJOO-E501";
        if (/chat|journal|diario|mood/.test(t)) return "JJOO-E601";
        if (/quiz|game|arcade|question/.test(t)) return "JJOO-E701";
        if (/avatar|sprite|special|secret|code/.test(t)) return "JJOO-E801";
        if (/demo|demostracion|demonstration/.test(t)) return "JJOO-E404";
        return "JJOO-E900";
    }
    function reportError(code, zone, err, opts) {
        const finalCode = code || inferErrorCode((err && (err.stack || err.message)) || zone);
        try {
            const entry = {
                code: finalCode, zone: String(zone || ""),
                date: new Date().toISOString(),
                message: String((err && err.message) || err || "").slice(0, 200)
            };
            let log = [];
            try { log = JSON.parse(storageGet(ERRORS_KEY) || "[]") || []; } catch (e) { log = []; }
            log.push(entry);
            if (log.length > 50) log = log.slice(-50);
            if (DEMO_MODE) { _memoryStore[ERRORS_KEY] = JSON.stringify(log); }
            else {
                try { localStorage.setItem(ERRORS_KEY, JSON.stringify(log)); }
                catch (e) { _memoryStore[ERRORS_KEY] = JSON.stringify(log); }
            }
            console.error("[" + finalCode + "]", zone, err);
            // Copia en la nube (colección errors, sin datos personales);
            // el módulo Firebase ignora los E203 para no inundar.
            try { if (!DEMO_MODE && window.__joCloud) window.__joCloud.logError(entry); } catch (e) {}
            const toast = document.getElementById('error-toast');
            if (toast && typeof TEXTS !== "undefined" && !(opts && opts.silent)) {
                toast.innerText = TEXTS.error_toast + " (" + finalCode + ")";
                toast.style.display = 'block';
                clearTimeout(window.__errorToastTimer);
                window.__errorToastTimer = setTimeout(() => { toast.style.display = 'none'; }, 5000);
            }
            if (window.app && window.app.renderErrorLog) window.app.renderErrorLog();
        } catch (e) { /* el registro de errores nunca debe romper la app */ }
        return finalCode;
    }
    // Guardado por alumno: punto único para enchufar sincronización futura
    function loadAllStudents() {
        try { return JSON.parse(storageGet(STUDENTS_KEY) || "{}") || {}; }
        catch (e) { reportError("JJOO-E201", "guardado-local", e); return {}; }
    }
    function saveAllStudents(students, currentKey) {
        storageSet(STUDENTS_KEY, JSON.stringify(students));
        if (currentKey) storageSet(CURRENT_KEY, currentKey);
    }
    // ===== Código de recuperación personal (identidad sin datos
    // personales): JO-XXXX-XXXX, 8 caracteres de un alfabeto de 32
    // sin ambiguos = 40 bits. En Firestore el documento se llama
    // SHA-256(código canónico); el código en claro solo vive en este
    // dispositivo (clave local separada) y en la nota del alumno.
    function loadRecoveryCodes() {
        try { return JSON.parse(storageGet(RECOVERY_KEY) || "{}") || {}; }
        catch (e) { return {}; }
    }
    function getRecoveryCode(studentKey) {
        if (!studentKey || studentKey === "__pending__") return null;
        return loadRecoveryCodes()[studentKey] || null;
    }
    function setRecoveryCode(studentKey, code) {
        const codes = loadRecoveryCodes();
        codes[studentKey] = code;
        storageSet(RECOVERY_KEY, JSON.stringify(codes));
    }
    function generateRecoveryCode() {
        const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
        const bytes = new Uint8Array(8);
        if (window.crypto && window.crypto.getRandomValues) window.crypto.getRandomValues(bytes);
        else for (let i = 0; i < 8; i++) bytes[i] = Math.floor(Math.random() * 256);
        const chars = Array.from(bytes).map(b => alphabet[b % 32]).join("");
        return "JO-" + chars.slice(0, 4) + "-" + chars.slice(4);
    }
    function canonicalRecoveryCode(code) {
        return String(code || "").trim().toUpperCase().replace(/[^A-Z0-9]/g, "");
    }
    function isValidRecoveryCode(code) {
        return /^JO[ABCDEFGHJKLMNPQRSTUVWXYZ23456789]{8}$/.test(canonicalRecoveryCode(code));
    }
    function recoveryHash(code) { return sha256Sync(canonicalRecoveryCode(code)); }
    function formatRecoveryCode(code) {
        const c = canonicalRecoveryCode(code);
        return isValidRecoveryCode(c) ? "JO-" + c.slice(2, 6) + "-" + c.slice(6) : null;
    }
    // Copia del progreso SIN campos locales (el código de recuperación
    // nunca va a la nube ni dentro del progreso exportado).
    function publicProgress(data) {
        const copy = JSON.parse(JSON.stringify(data || {}));
        delete copy._recoveryCode;
        return copy;
    }
    function cloneData(data) { return JSON.parse(JSON.stringify(data)); }

    window.app = {
        currentChapter: __CHAPTER__,
        timerMinutes: __TIMER_MIN__,
        students: {},
        currentKey: null,
        selectedSprite: "",
        selectedTrait: "",
        data: null,

        freshData: () => ({
            user: { sprite: "", name: "", trait: "", xp: 0, classCode: "", usedCodes: [], myVote: "",
                    unlockedSpecials: [], arcadeDone: [], legendShown: false },
            missions: MISSION_DEFS.map(m => Object.assign({}, m, { completed: false })),
            journal: [], mapPins: {}, updatedAt: null,
            _recoveryCode: null // solo local: nunca a la nube ni al exportar
        }),

        // Migración: datos antiguos sin code/odd/desc, códigos en base64, etc.
        normalizeData: (data) => {
            const fresh = window.app.freshData();
            if (!data || typeof data !== "object") return fresh;
            const user = Object.assign({}, fresh.user, data.user || {});
            user.xp = Number(user.xp) || 0;
            user.name = String(user.name || "").trim().replace(/\s+/g, " ");
            user.classCode = normalizeClassCode(user.classCode);
            user.unlockedSpecials = Array.isArray(user.unlockedSpecials) ? user.unlockedSpecials : [];
            user.arcadeDone = Array.isArray(user.arcadeDone) ? user.arcadeDone : [];
            user.usedCodes = (Array.isArray(user.usedCodes) ? user.usedCodes : []).map(entry => {
                const s = String(entry);
                if (/^[0-9a-f]{64}$/.test(s)) return s;           // ya es hash
                try { return sha256Sync(normalizeCode(atob(s))); } // antiguo base64 -> hash
                catch (e) { return s; }
            });
            const completedById = {};
            (Array.isArray(data.missions) ? data.missions : []).forEach(m => {
                if (m && m.id) completedById[m.id] = !!m.completed;
            });
            return {
                user: user,
                missions: MISSION_DEFS.map(m => Object.assign({}, m, { completed: !!completedById[m.id] })),
                journal: Array.isArray(data.journal) ? data.journal : [],
                mapPins: (data.mapPins && typeof data.mapPins === "object") ? data.mapPins : {},
                updatedAt: (typeof data.updatedAt === "string") ? data.updatedAt : null,
                _recoveryCode: formatRecoveryCode(data._recoveryCode)
            };
        },


        // Fusiona alumnos duplicados (misma persona bajo varias claves:
        // mismo nombre normalizado o mismo código de recuperación),
        // conservando progreso y código. Se usa al cargar, al guardar
        // y al pintar la lista, para que nunca salgan chips repetidos
        // ni tras recargar, cambiar de alumno o recuperar con código.
        dedupeStudents: (students) => {
            const codesMap = loadRecoveryCodes();
            const deduped = {};
            const keyByCode = {};
            let changed = false;
            Object.keys(students || {}).forEach(k => {
                const data = window.app.normalizeData(students[k]);
                if (!data._recoveryCode && codesMap[k]) {
                    data._recoveryCode = formatRecoveryCode(codesMap[k]);
                }
                let canon = data.user.name ? studentKey(data.user.name, data.user.classCode) : k;
                const code = formatRecoveryCode(data._recoveryCode)
                    || formatRecoveryCode(codesMap[canon]);
                if (code && keyByCode[code] && keyByCode[code] !== canon) {
                    canon = keyByCode[code]; // mismo código = mismo alumno
                }
                if (!data._recoveryCode && codesMap[canon]) {
                    data._recoveryCode = formatRecoveryCode(codesMap[canon]);
                }
                if (deduped[canon]) {
                    const merged = window.app.mergeProgress(deduped[canon], data);
                    merged._recoveryCode = deduped[canon]._recoveryCode
                        || data._recoveryCode || formatRecoveryCode(codesMap[canon]);
                    deduped[canon] = merged;
                    changed = true;
                } else {
                    deduped[canon] = data;
                    if (canon !== k) changed = true;
                }
                const finalCode = formatRecoveryCode(deduped[canon]._recoveryCode);
                if (finalCode) keyByCode[finalCode] = canon;
            });
            return { students: deduped, changed: changed };
        },

        loadStudents: () => {
            if (DEMO_MODE) {
                // Atleta de ejemplo en memoria; los alumnos reales de
                // este navegador ni se leen ni se mezclan.
                const demo = window.app.normalizeData(cloneData(DEMO_DATA));
                const key = studentKey(demo.user.name, demo.user.classCode);
                window.app.students = {};
                window.app.students[key] = cloneData(demo);
                window.app.currentKey = key;
                window.app.data = cloneData(demo);
                window.app.selectedSprite = demo.user.sprite || "";
                window.app.selectedTrait = demo.user.trait || "";
                return;
            }
            let students = {};
            students = loadAllStudents();
            if (!Object.keys(students).length) {
                // Migración desde la clave única antigua
                try {
                    const legacy = storageGet(LEGACY_KEY);
                    if (legacy) {
                        const data = window.app.normalizeData(JSON.parse(legacy));
                        const key = data.user.name ? studentKey(data.user.name, data.user.classCode) : "__pending__";
                        students[key] = data;
                        storageSet(LEGACY_KEY + "_backup", legacy);
                        storageRemove(LEGACY_KEY);
                    }
                } catch (e) { console.warn("Migración:", e); }
            }
            students = window.app.dedupeStudents(students).students;
            window.app.students = students;
            // Persistir la limpieza y el código dentro del registro del
            // alumno (misma escritura que el progreso: no se desincroniza
            // de la clave separada, que queda como espejo).
            try {
                saveAllStudents(students, null);
                const codes = loadRecoveryCodes();
                Object.keys(students).forEach(k => {
                    if (students[k]._recoveryCode) codes[k] = students[k]._recoveryCode;
                });
                storageSet(RECOVERY_KEY, JSON.stringify(codes));
            } catch (e) { /* la limpieza se reintenta al guardar */ }
            window.app.currentKey = storageGet(CURRENT_KEY) || null;
            if (window.app.currentKey && !students[window.app.currentKey]) {
                // La clave guardada puede ser una duplicada ya fusionada
                const canon = normalizeNameKey(window.app.currentKey);
                if (students[canon]) window.app.currentKey = canon;
                else {
                    const byName = Object.keys(students).filter(k =>
                        k === canon || k.startsWith(canon + "@"));
                    if (byName.length === 1) window.app.currentKey = byName[0];
                }
            }
            if (window.app.currentKey && students[window.app.currentKey]) {
                window.app.data = cloneData(students[window.app.currentKey]);
            } else if (students["__pending__"]) {
                window.app.data = cloneData(students["__pending__"]);
                window.app.currentKey = "__pending__";
            } else if (Object.keys(students).length === 1) {
                // Un solo alumno guardado (p. ej. recién migrado): entrar con él
                window.app.currentKey = Object.keys(students)[0];
                window.app.data = cloneData(students[window.app.currentKey]);
            } else {
                window.app.data = window.app.freshData();
                window.app.currentKey = null;
            }
            window.app.selectedSprite = window.app.data.user.sprite || "";
            window.app.selectedTrait = window.app.data.user.trait || "";
        },

        saveData: (opts) => {
            if (DEMO_MODE) {
                // Solo memoria: XP/misiones/diario de la demo no se
                // guardan en el navegador ni suben a Firebase.
                const key = window.app.currentKey || "demo";
                window.app.students[key] = cloneData(window.app.data);
                window.app.updateUI();
                window.app.setCloudStatus("demo");
                return;
            }
            try {
                const key = window.app.data.user.name
                    ? studentKey(window.app.data.user.name,
                                 window.app.data.user.classCode) : "__pending__";
                window.app.currentKey = key;
                if (!(opts && opts.keepUpdatedAt)) {
                    window.app.data.updatedAt = new Date().toISOString();
                }
                // Copia profunda: nunca compartir objeto entre claves
                // (eso duplicaba alumnos al cambiar de uno a otro).
                window.app.students[key] = cloneData(window.app.data);
                window.app.students = window.app.dedupeStudents(window.app.students).students;
                saveAllStudents(window.app.students, key);
            } catch (e) { reportError("JJOO-E201", "guardado-local", e); }
            window.app.updateUI();
            if (!(opts && opts.skipCloud)) window.app.scheduleCloudSave();
        },

        addXP: (amount) => {
            window.app.data.user.xp = (Number(window.app.data.user.xp) || 0) + amount;
            window.app.saveData();
            window.app.checkLegend();
        },

        setupErrorHandling: () => {
            window.onerror = function(message, source, lineno, colno, error) {
                const detail = (error && (error.stack || error.message)) || message;
                reportError(inferErrorCode(detail), "global", error || new Error(String(message)));
                return false;
            };
            window.onunhandledrejection = function(event) {
                const reason = event.reason;
                reportError(inferErrorCode((reason && (reason.stack || reason.message)) || reason),
                            "global", reason instanceof Error ? reason : new Error(String(reason)));
            };
        },
        renderErrorLog: () => {
            const box = document.getElementById('error-log');
            if (!box) return;
            let log = [];
            try { log = JSON.parse(storageGet(ERRORS_KEY) || "[]") || []; } catch (e) { log = []; }
            if (!log.length) { box.innerText = TEXTS.error_log_empty; return; }
            box.innerText = log.slice(-10).map(e =>
                e.code + " · " + e.zone + " · " + String(e.date || "").slice(0, 16).replace("T", " ")
                + (e.message ? " · " + e.message : "")).join("\n");
        },
        copyErrorLog: async () => {
            const box = document.getElementById('error-log');
            const text = box ? box.innerText : "";
            try { await navigator.clipboard.writeText(text); }
            catch (e) {
                const ta = document.createElement('textarea');
                ta.value = text; document.body.appendChild(ta); ta.select();
                try { document.execCommand('copy'); } catch (e2) {}
                ta.remove();
            }
            const msg = document.getElementById('error-log-msg');
            if (msg) { msg.innerText = TEXTS.copied; msg.style.color = "#28a745"; }
        },
        clearErrorLog: () => { storageRemove(ERRORS_KEY); window.app.renderErrorLog(); },

        // ===== Nube (Firebase): estado, código de recuperación,
        // sincronización y fusión. Si la nube falla, todo sigue en
        // local; el estado se muestra sin bloquear (JJOO-E203). =====
        _cloudStatus: "local",
        _cloudTimer: null,
        _cloudQueue: {}, // clave -> foto {code, alias, progress, updatedAt}
        _cloudErrorReportedAt: 0,
        _recoveryVisible: false,
        setCloudStatus: (state) => {
            window.app._cloudStatus = state;
            const label = DEMO_MODE ? TEXTS.demo_cloud_status
                : ({ saved: TEXTS.cloud_saved, syncing: TEXTS.cloud_syncing,
                     offline: TEXTS.cloud_offline, local: TEXTS.cloud_local }[state]
                   || TEXTS.cloud_local);
            ["cloud-status", "cloud-status-profile"].forEach(id => {
                const el = document.getElementById(id);
                if (el) el.innerText = label;
            });
        },
        cloudError: (err) => {
            // Registro silencioso y como mucho una vez cada 30 segundos:
            // sin toast, la app sigue en local.
            const now = Date.now();
            window.app.setCloudStatus(navigator.onLine ? "local" : "offline");
            if (now - window.app._cloudErrorReportedAt < 30000) return;
            window.app._cloudErrorReportedAt = now;
            reportError("JJOO-E203", "sincronizacion-nube", err, { silent: true });
        },
        cloudReady: () => {
            if (DEMO_MODE) return;
            // El módulo Firebase ya tiene sesión anónima: asegurar
            // código, bajar la copia de la nube y fusionar.
            window.app.ensureRecoveryCode(false);
            window.app.pullCloud();
        },
        ensureRecoveryCode: (showIfNew) => {
            if (DEMO_MODE) return null; // sin código ni nube en demo
            const key = window.app.currentKey;
            if (!key || key === "__pending__" || !window.app.data.user.name) return null;
            // Un único código estable: primero el guardado dentro del
            // registro del alumno, después el espejo de la clave
            // separada (migración). Solo se genera si no hay ninguno,
            // y se persiste ANTES de mostrarlo o subir nada, para que
            // modal, perfil y nube usen siempre el mismo.
            let code = formatRecoveryCode(window.app.data._recoveryCode)
                || formatRecoveryCode(getRecoveryCode(key));
            const isNew = !code;
            if (isNew) code = generateRecoveryCode();
            if (window.app.data._recoveryCode !== code) {
                window.app.data._recoveryCode = code;
                window.app.students[key] = cloneData(window.app.data);
                saveAllStudents(window.app.students, key);
            }
            if (getRecoveryCode(key) !== code) setRecoveryCode(key, code);
            if (isNew) {
                if (showIfNew) {
                    const el = document.getElementById('recovery-new-code');
                    if (el) el.innerText = code;
                    const modal = document.getElementById('recoveryModal');
                    if (modal) modal.classList.add('show');
                }
                window.app.scheduleCloudSave();
            }
            window.app.renderRecoveryCode();
            return code;
        },
        renderRecoveryCode: () => {
            const el = document.getElementById('recovery-code-display');
            if (!el) return;
            const code = formatRecoveryCode(window.app.data && window.app.data._recoveryCode)
                || formatRecoveryCode(getRecoveryCode(window.app.currentKey));
            el.innerText = code
                ? (window.app._recoveryVisible ? code : "••••-••••-••••")
                : "—";
            const btn = document.getElementById('recovery-show-btn');
            if (btn) btn.innerText = window.app._recoveryVisible ? TEXTS.recovery_hide : TEXTS.recovery_show;
        },
        toggleRecoveryCode: () => {
            window.app.ensureRecoveryCode(false);
            window.app._recoveryVisible = !window.app._recoveryVisible;
            window.app.renderRecoveryCode();
        },
        copyRecoveryCode: async () => {
            const code = window.app.ensureRecoveryCode(false);
            const msg = document.getElementById('recovery-copy-msg');
            if (!code) return;
            try { await navigator.clipboard.writeText(code); }
            catch (e) {
                const ta = document.createElement('textarea');
                ta.value = code; document.body.appendChild(ta); ta.select();
                try { document.execCommand('copy'); } catch (e2) {}
                ta.remove();
            }
            if (msg) { msg.innerText = TEXTS.copied; msg.style.color = "#28a745"; }
        },
        closeRecoveryModal: () => {
            const modal = document.getElementById('recoveryModal');
            if (modal) modal.classList.remove('show');
        },
        scheduleCloudSave: () => {
            if (DEMO_MODE) { window.app.setCloudStatus("demo"); return; }
            if (!window.app.data || !window.app.data.user.name) return;
            const key = window.app.currentKey;
            const code = formatRecoveryCode(window.app.data._recoveryCode)
                || formatRecoveryCode(getRecoveryCode(key));
            if (!key || !code) return;
            // Foto del alumno AHORA, con su código: si luego se cambia
            // de alumno, la subida pendiente sigue siendo de este y
            // bajo su código (antes un único temporizador leía el
            // alumno actual al ejecutarse y el código del modal podía
            // no llegar a escribirse nunca en la nube).
            window.app._cloudQueue[key] = {
                code: code,
                alias: String(window.app.data.user.name).slice(0, 60),
                classCode: normalizeClassCode(window.app.data.user.classCode),
                progress: publicProgress(window.app.data),
                updatedAt: window.app.data.updatedAt || new Date().toISOString()
            };
            window.app.setCloudStatus(navigator.onLine ? "syncing" : "offline");
            clearTimeout(window.app._cloudTimer);
            window.app._cloudTimer = setTimeout(() => window.app.flushCloudQueue(), 1200);
        },
        flushCloudQueue: async () => {
            const queue = window.app._cloudQueue;
            window.app._cloudQueue = {};
            for (const key of Object.keys(queue)) {
                await window.app.pushCloud(queue[key]);
            }
        },
        pushCloud: async (snapshot) => {
            if (!snapshot) { // compatibilidad: foto del alumno actual
                const code = window.app.ensureRecoveryCode(false);
                if (!code || !window.app.data.user.name) return;
                snapshot = {
                    code: code,
                    alias: String(window.app.data.user.name).slice(0, 60),
                    progress: publicProgress(window.app.data),
                    updatedAt: window.app.data.updatedAt || new Date().toISOString()
                };
            }
            if (!window.__joCloud) {
                window.app.cloudError(new Error("Firebase SDK no cargado"));
                return;
            }
            const result = await window.__joCloud.push(recoveryHash(snapshot.code), {
                alias: snapshot.alias,
                classCode: normalizeClassCode(snapshot.classCode),
                progress: snapshot.progress,
                updatedAt: snapshot.updatedAt
            });
            if (result.status === "unavailable" || result.status === "queued") {
                // En cola o fallida: nunca «guardado»; queda registrado.
                window.app.cloudError(result.error
                    || new Error("Escritura en la nube en cola sin confirmar"));
            }
        },
        // Fusión local/nube: gana el más reciente en datos de perfil,
        // pero nunca se pierde lo ya conseguido (XP máximo, misiones
        // completadas en cualquiera de las dos copias, códigos y
        // avatares desbloqueados unidos, diario unido sin duplicar).
        mergeProgress: (local, cloud) => {
            const a = window.app.normalizeData(local);
            const b = window.app.normalizeData(cloud);
            const cloudNewer = String(b.updatedAt || "") > String(a.updatedAt || "");
            const base = cloudNewer ? b : a;
            const other = cloudNewer ? a : b;
            const union = (x, y) => Array.from(new Set([].concat(x || [], y || [])));
            const completed = {};
            a.missions.concat(b.missions).forEach(m => {
                if (m.completed) completed[m.id] = true;
            });
            const journalSeen = new Set();
            const journal = a.journal.concat(b.journal).filter(entry => {
                const k = JSON.stringify(entry);
                if (journalSeen.has(k)) return false;
                journalSeen.add(k); return true;
            });
            const merged = {
                user: Object.assign({}, other.user, base.user, {
                    xp: Math.max(Number(a.user.xp) || 0, Number(b.user.xp) || 0),
                    usedCodes: union(a.user.usedCodes, b.user.usedCodes),
                    unlockedSpecials: union(a.user.unlockedSpecials, b.user.unlockedSpecials),
                    arcadeDone: union(a.user.arcadeDone, b.user.arcadeDone),
                    legendShown: !!(a.user.legendShown || b.user.legendShown),
                    myVote: base.user.myVote || other.user.myVote || "",
                    classCode: base.user.classCode || other.user.classCode || ""
                }),
                missions: MISSION_DEFS.map(m => Object.assign({}, m, { completed: !!completed[m.id] })),
                journal: journal,
                mapPins: Object.assign({}, other.mapPins, base.mapPins),
                updatedAt: [a.updatedAt, b.updatedAt].filter(Boolean).sort().pop() || null,
                _recoveryCode: a._recoveryCode || b._recoveryCode || null
            };
            return merged;
        },
        pullCloud: async () => {
            if (DEMO_MODE) return;
            const key = window.app.currentKey;
            const code = formatRecoveryCode(window.app.data._recoveryCode)
                || formatRecoveryCode(getRecoveryCode(key));
            if (!code || !window.__joCloud || !window.app.data.user.name) return;
            const result = await window.__joCloud.pull(recoveryHash(code));
            if (result.status === "ok" && result.data && result.data.progress) {
                if (result.data.classCode && result.data.progress.user
                    && !result.data.progress.user.classCode) {
                    result.data.progress.user.classCode = result.data.classCode;
                }
                const before = JSON.stringify(publicProgress(window.app.data));
                const localCode = window.app.data._recoveryCode;
                window.app.data = window.app.mergeProgress(window.app.data, result.data.progress);
                window.app.data._recoveryCode = formatRecoveryCode(localCode) || code;
                window.app.selectedSprite = window.app.data.user.sprite || window.app.selectedSprite;
                window.app.selectedTrait = window.app.data.user.trait || window.app.selectedTrait;
                window.app.saveData({ keepUpdatedAt: true, skipCloud: true });
                window.app.renderAvatars(); window.app.renderTraits();
                window.app.renderJournal(); window.app.renderNominees();
                window.app.restoreMapPins(); window.app.renderRecoveryCode();
                if (JSON.stringify(publicProgress(window.app.data)) !== before) window.app.scheduleCloudSave();
                else window.app.setCloudStatus(navigator.onLine ? "saved" : "offline");
            } else if (result.status === "not-found") {
                window.app.scheduleCloudSave(); // primera subida de este alumno
            } else if (result.status === "unavailable") {
                window.app.cloudError(result.error);
            }
        },
        demoBlocked: (msgEl) => {
            // Acción real desactivada en demo (JJOO-E404 si se fuerza).
            if (msgEl) { msgEl.innerText = TEXTS.demo_action_blocked; msgEl.style.color = "#dc3545"; }
            else alert(TEXTS.demo_action_blocked);
            return true;
        },
        restoreFromRecovery: async (where) => {
            if (DEMO_MODE) return window.app.demoBlocked(
                document.getElementById('recovery-msg-' + where));
            const input = document.getElementById('recovery-input-' + where);
            const msg = document.getElementById('recovery-msg-' + where);
            const show = (text, ok) => {
                if (msg) { msg.innerText = text; msg.style.color = ok ? "#28a745" : "#dc3545"; }
            };
            const code = canonicalRecoveryCode(input ? input.value : "");
            if (!isValidRecoveryCode(code)) return show(TEXTS.recovery_invalid, false);
            const formatted = "JO-" + code.slice(2, 6) + "-" + code.slice(6);
            if (!window.__joCloud) return show(TEXTS.recovery_unavailable, false);
            window.app.setCloudStatus("syncing");
            const result = await window.__joCloud.pull(recoveryHash(formatted));
            if (result.status === "not-found") {
                // No decir «guardado» si la nube no tiene ese código.
                window.app.setCloudStatus(navigator.onLine ? "local" : "offline");
                reportError("JJOO-E203", "recuperacion-nube",
                    new Error("Sin documento en la nube para el código introducido"),
                    { silent: true });
                return show(TEXTS.recovery_not_found, false);
            }
            if (result.status !== "ok" || !result.data || !result.data.progress) {
                window.app.cloudError(result.error);
                return show(TEXTS.recovery_unavailable, false);
            }
            const cloudData = window.app.normalizeData(result.data.progress);
            if (!cloudData.user.name) return show(TEXTS.recovery_not_found, false);
            if (result.data.classCode && !cloudData.user.classCode) cloudData.user.classCode = normalizeClassCode(result.data.classCode);
            const key = studentKey(cloudData.user.name, cloudData.user.classCode);
            const existing = window.app.students[key];
            window.app.data = existing
                ? window.app.mergeProgress(existing, cloudData) : cloudData;
            window.app.currentKey = key;
            // El código usado para recuperar es EL código de este alumno
            window.app.data._recoveryCode = formatted;
            setRecoveryCode(key, formatted);
            window.app.selectedSprite = window.app.data.user.sprite || "";
            window.app.selectedTrait = window.app.data.user.trait || "";
            const nameField = document.getElementById('player-name');
            if (nameField) nameField.value = window.app.data.user.name;
            window.app.renderClassCode();
            window.app.saveData({ keepUpdatedAt: true, skipCloud: true });
            window.app.renderAvatars(); window.app.renderTraits();
            window.app.renderJournal(); window.app.renderNominees();
            window.app.restoreMapPins(); window.app.renderRecoveryCode();
            window.app.setCloudStatus("saved");
            show(TEXTS.recovery_restored, true);
            window.app.scheduleCloudSave();
            window.app.nav('home');
        },

__HOME_JS__
        init: () => {
            window.app.setupErrorHandling();
            if (storageGet('jo_avenir_zen') === 'true') document.body.classList.add('mode-zen');
            if (storageGet('jo_avenir_dua') === 'true') document.body.classList.add('mode-dua');
            window.app.loadStudents();
            window.app.renderAvatars();
            window.app.renderTraits();
            window.app.renderExistingStudents();
            window.app.renderJournal();
            window.app.renderNominees();
            window.app.initMapPins();
            window.app.renderErrorLog();
            window.app.setCloudStatus(DEMO_MODE ? "demo"
                : (navigator.onLine ? "syncing" : "offline"));
            // Si el módulo Firebase no carga (CDN caído/sin red), no
            // quedarse en «sincronizando» para siempre: estado local.
            // En demo ni se carga Firebase: sin espera ni error.
            if (!DEMO_MODE) setTimeout(() => {
                if (!window.__joCloud) {
                    window.app.cloudError(new Error("Firebase SDK no cargado"));
                }
            }, 12000);
            if (!DEMO_MODE && window.app.data.user.name) {
                // Alumno existente sin código todavía: generarlo y
                // mostrárselo una vez para que lo guarde.
                window.app.ensureRecoveryCode(true);
                if (window.__joCloud) window.app.pullCloud();
            }
            window.app.renderRecoveryCode();
            window.app.renderClassCode();
            window.app.updateUI();
            // Teclado: Enter/Espacio activan elementos role=button
            document.addEventListener('keydown', (ev) => {
                const el = ev.target;
                if (el && el.getAttribute && el.getAttribute('role') === 'button'
                    && (ev.key === 'Enter' || ev.key === ' ')
                    && el.tagName !== 'BUTTON' && el.tagName !== 'INPUT') {
                    ev.preventDefault();
                    el.click();
                }
            });
            if (window.app.data.user.name) {
                const nameField = document.getElementById('player-name');
                if (nameField) nameField.value = window.app.data.user.name;
                window.app.renderClassCode();
                window.app.nav('home', false);
            } else {
                window.app.nav('login', false);
            }
        },

        generateAlias: () => {
            const adjs = ["Rapide", "Astucieux", "Vaillant", "Féroce", "Céleste", "Habile", "Intrépide", "Silencieux"];
            const nouns = ["Tigre", "Renard", "Dragon", "Aigle", "Loup", "Ours", "Faucon", "Panthère"];
            const res = nouns[Math.floor(Math.random() * nouns.length)] + " " + adjs[Math.floor(Math.random() * adjs.length)];
            const nameField = document.getElementById('player-name');
            if (nameField) nameField.value = res;
        },

        nav: (view, pushToHistory = true) => {
            document.querySelectorAll('.view').forEach(v => v.classList.remove('active-view'));
            const targetView = document.getElementById('view-' + view);
            if (targetView) targetView.classList.add('active-view');
            const header = document.getElementById('app-header');
            const title = document.getElementById('header-title');
            if (header && title) {
                if (view === 'login' || view === 'home') {
                    header.classList.remove('visible');
                    title.innerText = CHAPTER_TITLE;
                } else {
                    header.classList.add('visible');
                    const titles = {
                        'profil': TEXTS.profil_btn, 'missions': TEXTS.progression,
                        'map': TEXTS.campus_map, 'journal': TEXTS.journal_title,
                        'games': TEXTS.arcade_title, 'oscars': TEXTS.oscars_title
                    };
                    title.innerText = titles[view] || "J.O. AVENIR";
                }
            }
            const dock = document.getElementById('app-dock');
            if (dock) {
                if (view === 'login') { dock.style.display = 'none'; }
                else {
                    dock.style.display = 'flex';
                    document.querySelectorAll('.dock-item').forEach(i => i.classList.remove('active'));
                    const activeDock = document.getElementById('dock-' + view);
                    if (activeDock) activeDock.classList.add('active');
                }
            }
            // Cada pantalla se pinta al entrar (antes diario/nominados salían vacíos).
            // OJO: pintar ANTES de tocar el historial. En el iframe de Streamlit
            // (about:srcdoc, origen nulo) history.pushState lanza SecurityError;
            // si iba antes, abortaba nav() y misiones quedaba vacío con toast.
            const renders = {
                'missions': () => window.app.renderPath(),
                'journal': () => window.app.renderJournal(),
                'oscars': () => window.app.renderNominees(),
                'map': () => window.app.restoreMapPins(),
                'login': () => { window.app.renderAvatars(); window.app.renderTraits(); window.app.renderExistingStudents(); },
                'profil': () => { window.app.renderErrorLog(); window.app.renderRecoveryCode(); window.app.renderClassCode(); },
                'home': () => window.app.renderHome()
            };
            if (renders[view]) {
                try { renders[view](); }
                catch (e) { reportError(view === 'missions' ? "JJOO-E101" : "JJOO-E102", "nav-" + view, e); }
            }
            try { window.app.updateUI(); }
            catch (e) { reportError("JJOO-E102", "nav-updateUI", e); }
            if (pushToHistory) {
                try { history.pushState({ view: view }, "", "#" + view); }
                catch (e) { /* iframe srcdoc: sin historial, la app sigue igual */ }
            }
        },

        avatarHTML: (sprite) => {
            if (!sprite) return '<i class="fa-solid fa-user"></i>';
            if (sprite.startsWith('emoji:')) return '<span>' + escapeHtml(sprite.slice(6)) + '</span>';
            if (sprite.startsWith('special:')) {
                const sp = SPECIAL_SPRITES.find(s => s.id === sprite.slice(8));
                return '<span>' + (sp ? sp.emoji : '⭐') + '</span>';
            }
            return '<i class="fa-solid ' + escapeHtml(sprite) + '"></i>';
        },

        renderAvatars: () => {
            const grid = document.getElementById('sprite-container');
            if (!grid) return;
            grid.innerHTML = "";
            const unlocked = window.app.data.user.unlockedSpecials || [];
            NORMAL_SPRITES.forEach(sprite => {
                const div = document.createElement('div');
                div.className = "avatar-item" + (window.app.selectedSprite === sprite ? " selected" : "");
                div.setAttribute('role', 'button'); div.setAttribute('tabindex', '0');
                div.setAttribute('aria-label', sprite.replace('emoji:', ''));
                div.innerHTML = window.app.avatarHTML(sprite);
                div.onclick = () => { window.app.selectedSprite = sprite; window.app.renderAvatars(); };
                grid.appendChild(div);
            });
            SPECIAL_SPRITES.forEach(sp => {
                const sprite = 'special:' + sp.id;
                const isUnlocked = unlocked.includes(sp.id);
                const div = document.createElement('div');
                div.className = "avatar-item " + (isUnlocked ? "special-unlocked" : "locked")
                    + (window.app.selectedSprite === sprite ? " selected" : "");
                div.setAttribute('role', 'button'); div.setAttribute('tabindex', '0');
                div.setAttribute('aria-label', isUnlocked ? sp.emoji : TEXTS.special_locked_msg);
                div.innerHTML = '<span>' + sp.emoji + '</span>' + (isUnlocked ? '' : '<span class="lock-badge">🔒</span>');
                div.onclick = () => {
                    if (!isUnlocked) {
                        ['special-msg-login', 'special-msg-profil'].forEach(id => {
                            const el = document.getElementById(id);
                            if (el) { el.innerText = TEXTS.special_locked_msg; el.style.color = "#dc3545"; }
                        });
                        return;
                    }
                    window.app.selectedSprite = sprite;
                    window.app.renderAvatars();
                };
                grid.appendChild(div);
            });
        },

        unlockSpecial: async (where) => {
            const input = document.getElementById('special-code-input-' + where);
            const msg = document.getElementById('special-msg-' + where);
            if (!input) return;
            const hash = await hashCode(input.value);
            const sp = SPECIAL_SPRITES.find(s => s.hash === hash);
            if (!sp) {
                if (msg) { msg.innerText = TEXTS.special_invalid; msg.style.color = "#dc3545"; }
                return;
            }
            if (!window.app.data.user.unlockedSpecials.includes(sp.id)) {
                window.app.data.user.unlockedSpecials.push(sp.id);
            }
            window.app.selectedSprite = 'special:' + sp.id;
            window.app.data.user.sprite = window.app.selectedSprite;
            input.value = "";
            window.app.saveData();
            window.app.renderAvatars();
            if (msg) { msg.innerText = TEXTS.special_unlocked + " " + sp.emoji; msg.style.color = "#28a745"; }
        },

        renderTraits: () => {
            const tCont = document.getElementById('trait-container');
            if (!tCont) return;
            tCont.innerHTML = "";
            TEXTS.traits.forEach(trait => {
                const span = document.createElement('span');
                span.className = "trait-tag" + (window.app.selectedTrait === trait ? " selected" : "");
                span.setAttribute('role', 'button'); span.setAttribute('tabindex', '0');
                span.innerText = trait;
                span.onclick = () => { window.app.selectedTrait = trait; window.app.renderTraits(); };
                tCont.appendChild(span);
            });
        },

        renderExistingStudents: () => {
            const box = document.getElementById('existing-students');
            if (!box) return;
            const deduped = window.app.dedupeStudents(window.app.students);
            if (deduped.changed) {
                window.app.students = deduped.students;
                try {
                    saveAllStudents(window.app.students, null);
                    const codes = loadRecoveryCodes();
                    Object.keys(window.app.students).forEach(k => {
                        if (window.app.students[k]._recoveryCode) codes[k] = window.app.students[k]._recoveryCode;
                    });
                    storageSet(RECOVERY_KEY, JSON.stringify(codes));
                } catch (e) { /* se reintenta al guardar */ }
            }
            const keys = Object.keys(window.app.students).filter(k => k !== "__pending__");
            if (!keys.length) { box.innerHTML = ""; return; }
            box.innerHTML = '<div class="small text-secondary mb-1">' + escapeHtml(TEXTS.existing_students) + '</div>';
            keys.forEach(key => {
                const st = window.app.students[key];
                const chip = document.createElement('button');
                chip.className = "student-chip";
                chip.innerHTML = window.app.avatarHTML(st.user.sprite) + " " + escapeHtml(st.user.name)
                    + (st.user.classCode ? " · " + escapeHtml(st.user.classCode) : "");
                chip.onclick = () => window.app.loadStudent(key);
                box.appendChild(chip);
            });
        },

        loadStudent: (key) => {
            if (!window.app.students[key]) return;
            window.app.data = cloneData(window.app.normalizeData(window.app.students[key]));
            window.app.currentKey = key;
            window.app.selectedSprite = window.app.data.user.sprite || "";
            window.app.selectedTrait = window.app.data.user.trait || "";
            const nameField = document.getElementById('player-name');
            if (nameField) nameField.value = window.app.data.user.name;
            window.app.renderClassCode();
            window.app.saveData({ keepUpdatedAt: true });
            window.app.ensureRecoveryCode(true);
            window.app.pullCloud();
            window.app.renderAvatars(); window.app.renderTraits();
            window.app.renderJournal(); window.app.renderNominees(); window.app.restoreMapPins();
            window.app.nav('home');
        },

        changeStudent: () => {
            if (DEMO_MODE) return window.app.demoBlocked(null);
            window.app.saveData();
            // Alumno nuevo desde cero: reutilizar el objeto del anterior
            // duplicaba alumnos y cruzaba sus códigos de recuperación.
            window.app.data = window.app.freshData();
            window.app.currentKey = null;
            window.app.selectedSprite = ""; window.app.selectedTrait = "";
            window.app._recoveryVisible = false;
            const nameField = document.getElementById('player-name');
            if (nameField) nameField.value = "";
            window.app.renderAvatars(); window.app.renderTraits();
            window.app.renderExistingStudents(); window.app.renderRecoveryCode(); window.app.renderClassCode();
            window.app.nav('login');
        },

        resetCurrentStudent: () => {
            if (DEMO_MODE) return window.app.demoBlocked(null);
            if (!confirm(TEXTS.reset_confirm)) return;
            const key = window.app.currentKey;
            if (key) {
                delete window.app.students[key];
                const codes = loadRecoveryCodes();
                delete codes[key];
                storageSet(RECOVERY_KEY, JSON.stringify(codes));
            }
            window.app.data = window.app.freshData();
            window.app.currentKey = null;
            window.app.selectedSprite = ""; window.app.selectedTrait = "";
            try {
                saveAllStudents(window.app.students, null);
                storageRemove(CURRENT_KEY);
            } catch (e) {}
            const nameField = document.getElementById('player-name');
            if (nameField) nameField.value = "";
            window.app.renderAvatars(); window.app.renderTraits(); window.app.renderExistingStudents();
            window.app.renderJournal(); window.app.renderNominees(); window.app.updateUI();
            window.app.nav('login');
        },

        updateUI: () => {
            if (!window.app.data) return;
            const xp = Number(window.app.data.user.xp) || 0;
            document.querySelectorAll('.xp-counter').forEach(el => el.innerText = xp);
            document.querySelectorAll('.mini-avatar').forEach(el => {
                el.innerHTML = window.app.avatarHTML(window.app.data.user.sprite || window.app.selectedSprite);
            });
            const mb = document.getElementById('m-bronze'); if (mb) mb.className = 'medal' + (xp >= 100 ? ' unlocked bronze' : '');
            const ms = document.getElementById('m-silver'); if (ms) ms.className = 'medal' + (xp >= 300 ? ' unlocked silver' : '');
            const mg = document.getElementById('m-gold'); if (mg) mg.className = 'medal' + (xp >= 500 ? ' unlocked gold' : '');
            const globalPct = Math.min((xp / 1000) * 100, 100);
            const gb = document.getElementById('global-xp'); if (gb) gb.style.width = globalPct + "%";
            const personalPct = Math.min((xp / MAX_INDIVIDUAL_XP) * 100, 100);
            const pb = document.getElementById('personal-xp'); if (pb) pb.style.width = personalPct + "%";
            const allMissions = window.app.data.missions.length > 0
                && window.app.data.missions.every(m => m.completed);
            const gs = document.getElementById('golden-star');
            if (gs) gs.style.display = (globalPct >= 100 || allMissions) ? 'block' : 'none';
            if (window.app.renderHome) window.app.renderHome();
        },

        openLegend: () => {
            const modal = document.getElementById('ultimateModal');
            if (modal) modal.classList.add('show');
        },
        checkLegend: () => {
            const xp = Number(window.app.data.user.xp) || 0;
            const allMissions = window.app.data.missions.length > 0
                && window.app.data.missions.every(m => m.completed);
            if ((xp >= 1000 || allMissions) && !window.app.data.user.legendShown) {
                window.app.data.user.legendShown = true;
                window.app.saveData();
                window.app.openLegend();
            }
        },

        saveProfile: () => {
            const nameField = document.getElementById('player-name');
            if (!nameField) return;
            const name = nameField.value.trim().replace(/\s+/g, " ");
            if (!window.app.selectedSprite || !name || !window.app.selectedTrait) {
                return alert(TEXTS.alert_profile);
            }
            const classField = document.getElementById('class-code-input');
            const classCode = normalizeClassCode(classField ? classField.value : "");
            if (!isValidClassCode(classCode)) return alert(TEXTS.class_code_invalid);
            const key = studentKey(name, classCode);
            const pendingUnlocks = window.app.data.user.unlockedSpecials || [];
            if (window.app.students[key] && window.app.currentKey !== key) {
                // Alumno ya existente en este dispositivo: recuperar su progreso
                window.app.data = cloneData(window.app.normalizeData(window.app.students[key]));
                pendingUnlocks.forEach(id => {
                    if (!window.app.data.user.unlockedSpecials.includes(id)) {
                        window.app.data.user.unlockedSpecials.push(id);
                    }
                });
            } else if (!window.app.students[key]
                       && window.app.currentKey && window.app.currentKey !== "__pending__"
                       && window.app.currentKey !== key) {
                // Nombre nuevo tras otro alumno: empezar de cero, no
                // heredar su objeto (duplicados y códigos cruzados).
                window.app.data = window.app.freshData();
                window.app.data.user.unlockedSpecials = pendingUnlocks.slice();
            }
            window.app.data.user.name = name;
            if (classCode) window.app.data.user.classCode = classCode;
            window.app.data.user.sprite = window.app.selectedSprite;
            window.app.data.user.trait = window.app.selectedTrait;
            if (window.app.students["__pending__"] && key !== "__pending__") {
                delete window.app.students["__pending__"];
            }
            window.app.saveData();
            window.app.ensureRecoveryCode(true);
            window.app.pullCloud();
            window.app.renderJournal(); window.app.renderNominees(); window.app.restoreMapPins();
            window.app.nav('home');
        },

        // --- Clase por curso/año (bloque 2) ---
        renderClassCode: () => {
            const code = normalizeClassCode(
                window.app.data && window.app.data.user
                    ? window.app.data.user.classCode : "");
            const current = document.getElementById('class-current');
            if (current) current.innerText = code
                ? TEXTS.class_current.replace('{code}', code) : TEXTS.class_none;
            ['class-code-input', 'class-code-profile'].forEach(id => {
                const el = document.getElementById(id);
                if (el && code && !el.value) el.value = code;
            });
        },
        joinClass: () => {
            if (DEMO_MODE) return window.app.demoBlocked(
                document.getElementById('class-msg'));
            const input = document.getElementById('class-code-profile');
            const msg = document.getElementById('class-msg');
            const code = normalizeClassCode(input ? input.value : "");
            if (!code || !isValidClassCode(code)) {
                if (msg) { msg.innerText = TEXTS.class_code_invalid; msg.style.color = "#dc3545"; }
                return;
            }
            window.app.data.user.classCode = code;
            window.app.saveData();
            window.app.renderClassCode(); window.app.renderExistingStudents();
            if (msg) {
                msg.innerText = TEXTS.class_joined_msg.replace('{code}', code);
                msg.style.color = "#28a745";
            }
        },

        // --- Exportar / importar progreso (código copiable) ---
        exportProgress: () => {
            if (DEMO_MODE) return window.app.demoBlocked(
                document.getElementById('export-msg'));
            const json = JSON.stringify(publicProgress(window.app.data));
            const bytes = new TextEncoder().encode(json);
            let binary = "";
            bytes.forEach(b => { binary += String.fromCharCode(b); });
            const code = "JOAVENIR1." + btoa(binary) + "." + sha256Sync(json).slice(0, 10);
            const box = document.getElementById('export-code');
            if (box) { box.value = code; box.select(); }
            return code;
        },
        copyProgress: async () => {
            const box = document.getElementById('export-code');
            const msg = document.getElementById('export-msg');
            if (!box || !box.value) window.app.exportProgress();
            try {
                await navigator.clipboard.writeText(box.value);
            } catch (e) {
                box.select();
                try { document.execCommand('copy'); } catch (e2) {}
            }
            if (msg) { msg.innerText = TEXTS.copied; msg.style.color = "#28a745"; }
        },
        importProgress: () => {
            if (DEMO_MODE) return window.app.demoBlocked(
                document.getElementById('import-msg'));
            const box = document.getElementById('import-code');
            const msg = document.getElementById('import-msg');
            const fail = () => { if (msg) { msg.innerText = TEXTS.import_invalid; msg.style.color = "#dc3545"; } };
            try {
                const code = (box.value || "").trim();
                if (!code.startsWith("JOAVENIR1.")) return fail();
                const rest = code.slice("JOAVENIR1.".length);
                const dot = rest.lastIndexOf(".");
                if (dot < 0) return fail();
                let payload = rest.slice(0, dot);
                const checksum = rest.slice(dot + 1);
                payload += "=".repeat((4 - payload.length % 4) % 4);
                const binary = atob(payload);
                const bytes = Uint8Array.from(binary, c => c.charCodeAt(0));
                const json = new TextDecoder().decode(bytes);
                if (sha256Sync(json).slice(0, 10) !== checksum) return fail();
                const imported = window.app.normalizeData(JSON.parse(json));
                imported._recoveryCode = null; // el código nunca viaja en la exportación
                if (!imported.user.name) return fail();
                window.app.data = imported;
                window.app.selectedSprite = imported.user.sprite || "";
                window.app.selectedTrait = imported.user.trait || "";
                window.app.saveData();
                window.app.ensureRecoveryCode(true);
                window.app.renderAvatars(); window.app.renderTraits();
                window.app.renderJournal(); window.app.renderNominees(); window.app.restoreMapPins();
                if (msg) { msg.innerText = TEXTS.import_ok; msg.style.color = "#28a745"; }
                window.app.nav('home');
            } catch (e) { reportError("JJOO-E202", "importar-progreso", e); fail(); }
        },

        // --- Misiones: qué hay que hacer, paso a paso, y validables ---
        renderPath: () => {
            const container = document.getElementById('path-container');
            if (!container) return;
            container.innerHTML = "";
            // Las 6 misiones SIEMPRE visibles, también bloqueadas o
            // pendientes de código: si los datos guardados vinieran
            // vacíos/corruptos, se reconstruyen desde las definiciones.
            let missions = (window.app.data && Array.isArray(window.app.data.missions))
                ? window.app.data.missions : [];
            if (missions.length !== MISSION_DEFS.length) {
                const doneById = {};
                missions.forEach(m => { if (m && m.id) doneById[m.id] = !!m.completed; });
                missions = MISSION_DEFS.map(m => Object.assign({}, m, { completed: !!doneById[m.id] }));
                if (window.app.data) window.app.data.missions = missions;
            }
            missions.forEach((m, idx) => {
                const isLeft = idx % 2 === 0;
                const reqChapter = idx + 1;
                const missionNumber = TEXTS.mission_of.replace('{n}', String(idx + 1));
                let statusClass = m.completed ? 'completed' : '';
                let iconClass = m.completed ? 'fa-check' : m.icon;
                if (window.app.currentChapter < reqChapter && !m.completed) {
                    statusClass = 'locked'; iconClass = 'fa-lock';
                } else if (!m.completed && (idx === 0 || window.app.data.missions[idx-1].completed)) {
                    statusClass = 'active';
                }
                const stepsHtml = (m.steps || []).map((s, i) =>
                    '<span class="mission-card-desc small">' + (i+1) + '. ' + escapeHtml(s) + '</span>').join("");
                const node = document.createElement('div');
                node.className = 'mission-node ' + (isLeft ? 'left' : 'right') + ' ' + statusClass;
                node.setAttribute('role', 'button'); node.setAttribute('tabindex', '0');
                node.setAttribute('aria-label', m.title);
                node.innerHTML =
                    '<div class="node-icon"><i class="fa-solid ' + iconClass + '"></i></div>' +
                    '<div style="flex-grow:1;">' +
                      '<span class="badge bg-dark text-white">' + escapeHtml(missionNumber) + '</span>' +
                      '<h5 class="mb-0 fw-bold">' + escapeHtml(m.title) + '</h5>' +
                      '<span class="badge bg-warning text-dark">' + escapeHtml(m.odd) + '</span>' +
                      '<span class="mission-card-desc fw-bold small">' + escapeHtml(m.goal) + '</span>' +
                      stepsHtml +
                      (statusClass === 'locked'
                          ? '<span class="mission-card-desc small text-danger fw-bold">' + escapeHtml(TEXTS.locked_chap) + ' ' + reqChapter + '</span>' : '') +
                      (m.completed
                          ? '<span class="mission-card-desc small fw-bold" style="color:#28a745;">✅</span>'
                          : '<span class="mission-card-desc small fw-bold text-danger">' + escapeHtml(TEXTS.waiting_code) + '</span>'
                            + '<span class="mission-card-desc small">' + escapeHtml(TEXTS.mission_tap_code) + '</span>') +
                    '</div>' +
                    '<button class="speak-btn" aria-label="' + escapeHtml(TEXTS.speak_label) + '">🔊</button>';
                node.onclick = () => window.app.openModal(m.id, statusClass);
                const speakBtn = node.querySelector('.speak-btn');
                speakBtn.onclick = (ev) => { ev.stopPropagation(); window.app.speakMissionById(m.id); };
                container.appendChild(node);
            });
        },

        openModal: (id, status) => {
            window.app.currentId = id;
            window.app.currentMissionStatus = status;
            const m = window.app.data.missions.find(x => x.id === id);
            if (!m) return;
            document.getElementById('modal-title').innerText = m.title;
            document.getElementById('modal-desc').innerText = m.goal;
            document.getElementById('modal-odd').innerText = m.odd;
            const stepsEl = document.getElementById('modal-steps');
            stepsEl.innerHTML = "";
            (m.steps || []).forEach(s => {
                const li = document.createElement('li');
                li.innerText = s;
                stepsEl.appendChild(li);
            });
            const doneEl = document.getElementById('modal-done');
            const inputEl = document.getElementById('user-input');
            const btnEl = document.getElementById('modal-validate-btn');
            const canValidate = !m.completed && status !== 'locked';
            doneEl.style.display = m.completed ? 'block' : 'none';
            inputEl.style.display = canValidate ? 'block' : 'none';
            btnEl.style.display = canValidate ? 'block' : 'none';
            inputEl.value = "";
            const fb = document.getElementById('feedback-msg');
            fb.innerText = (status === 'locked' && !m.completed)
                ? TEXTS.locked_chap + " " + id : "";
            fb.style.color = "#dc3545";
            document.getElementById('customModal').classList.add('show');
        },
        closeModal: () => { document.getElementById('customModal').classList.remove('show'); },

        validate: async () => {
            const m = window.app.data.missions.find(x => x.id === window.app.currentId);
            if (!m || m.completed) return;
            const hash = await hashCode(document.getElementById('user-input').value);
            const fb = document.getElementById('feedback-msg');
            if (hash === m.codeHash) {
                m.completed = true;
                fb.innerText = TEXTS.validated_xp;
                fb.style.color = "#28a745";
                window.app.addXP(100);
                setTimeout(() => { window.app.closeModal(); window.app.renderPath(); }, 1200);
            } else {
                fb.innerText = TEXTS.incorrect;
                fb.style.color = "#dc3545";
            }
        },

        speakMissionById: (id) => {
            const m = window.app.data.missions.find(x => x.id === id);
            if (!m) return;
            window.app.speakText(m.title + ". " + m.goal + " " + (m.steps || []).join(" "));
        },
        speakMission: () => { window.app.speakMissionById(window.app.currentId); },

        // === ARCADE: opciones mezcladas y XP solo la primera vez ===
        startGame: (category) => {
            const QUIZ = {
                num: [
                    { q: "10 stylos = 20€. 1 stylo = ?", a: ["2€", "5€", "1€"], c: 0, f: "20 divisé par 10 fait 2. Un stylo coûte 2€." },
                    { q: "90 + 9 = ?", a: ["99", "89", "19"], c: 0, f: "Quatre-vingt-dix (90) plus neuf (9) = Quatre-vingt-dix-neuf (99)." },
                    { q: "La moitié de 50 ?", a: ["25", "20", "30"], c: 0, f: "50 divisé par 2 est égal à 25." }
                ],
                fut: [
                    { q: "Demain je ___ (manger)", a: ["mangerai", "mangerais", "mange"], c: 0, f: "Le futur simple avec 'je' se termine toujours par -ai." },
                    { q: "Nous ___ (finir)", a: ["finirons", "finissons", "finiront"], c: 0, f: "Au futur, la terminaison pour 'Nous' est -ons." },
                    { q: "Ils ___ (aller)", a: ["iront", "allent", "allons"], c: 0, f: "Le verbe 'aller' est irrégulier. Son radical au futur est 'ir-'." }
                ],
                part: [
                    { q: "Je veux ___ eau", a: ["de l'", "du", "de la"], c: 0, f: "Devant une voyelle ou un 'h' muet, on utilise 'de l''." },
                    { q: "Il mange ___ pain", a: ["du", "de la", "des"], c: 0, f: "Pain est masculin singulier, on utilise donc 'du'." },
                    { q: "Elle boit ___ limonade", a: ["de la", "du", "des"], c: 0, f: "Limonade est féminin, on utilise 'de la'." }
                ],
                sport: [
                    { q: "Le sport dans l'eau ?", a: ["Natation", "Judo", "Tennis"], c: 0, f: "La natation se pratique dans une piscine ou en eau libre." },
                    { q: "Pour courir il faut des...", a: ["Baskets", "Gants", "Lunettes"], c: 0, f: "Les baskets (chaussures de sport) sont essentielles pour courir." },
                    { q: "Le Tour de France est une course de...", a: ["Cyclisme", "Natation", "Athlétisme"], c: 0, f: "C'est la course cycliste la plus célèbre au monde." }
                ],
                imp: [
                    { q: "(Courir) ___ vite !", a: ["Cours", "Coures", "Courir"], c: 0, f: "À l'impératif, les verbes en -ir (comme courir) prennent un 's' à la 2e personne." },
                    { q: "(Arrêter) ___ de parler ! (vous)", a: ["Arrêtez", "Arrêter", "Arrêtes"], c: 0, f: "Avec 'vous', la terminaison est -ez." },
                    { q: "(Être) ___ gentil !", a: ["Sois", "Es", "Est"], c: 0, f: "Le verbe être est irrégulier : Sois, soyons, soyez." }
                ],
                odd: [
                    { q: "ODD 13 c'est pour...", a: ["Le Climat", "La Faim", "L'Eau"], c: 0, f: "L'ODD 13 concerne les mesures relatives à la lutte contre les changements climatiques." },
                    { q: "ODD 5 c'est...", a: ["Égalité", "Santé", "Villes"], c: 0, f: "L'ODD 5 vise à parvenir à l'égalité des sexes." },
                    { q: "ODD 14 protège...", a: ["Les Océans", "Les Forêts", "Les Villes"], c: 0, f: "La vie aquatique et la protection des océans." }
                ],
                bio: [
                    { q: "Où jeter une bouteille en plastique ?", a: ["Poubelle Jaune", "Poubelle Verte", "Poubelle Bleue"], c: 0, f: "Le bac jaune est destiné aux emballages plastiques et cartons." },
                    { q: "Quel gaz cause l'effet de serre ?", a: ["Le CO2", "L'Oxygène", "L'Azote"], c: 0, f: "Le dioxyde de carbone (CO2) retient la chaleur dans l'atmosphère." },
                    { q: "L'énergie solaire est...", a: ["Renouvelable", "Fossile", "Polluante"], c: 0, f: "Le soleil fournit une énergie propre et inépuisable." }
                ],
                geo: [
                    { q: "Où sont nés les Jeux Olympiques ?", a: ["En Grèce", "En France", "En Italie"], c: 0, f: "Ils ont été créés à Olympie, en Grèce antique." },
                    { q: "Combien d'anneaux sur le drapeau olympique ?", a: ["5", "6", "4"], c: 0, f: "Les 5 anneaux représentent les 5 continents unis par le sport." },
                    { q: "Quelle est la capitale de la France ?", a: ["Paris", "Lyon", "Marseille"], c: 0, f: "Paris accueillera les J.O. en 2024 !" }
                ],
                math: [
                    { q: "Un athlète court 100m en 10s. Vitesse ?", a: ["10 m/s", "100 m/s", "1 m/s"], c: 0, f: "Vitesse = Distance / Temps. 100 / 10 = 10 m/s." },
                    { q: "Aire d'un terrain de 50m x 20m ?", a: ["1000 m²", "100 m²", "500 m²"], c: 0, f: "L'aire d'un rectangle = Longueur x Largeur. 50 x 20 = 1000." },
                    { q: "5 x 5 x 5 = ?", a: ["125", "25", "15"], c: 0, f: "5 au cube (5³) fait 125." }
                ],
                fra: [
                    { q: "Il faut que nous _____ (participer).", a: ["participions", "participons", "participerons"], c: 0, f: "Après 'Il faut que', on utilise le subjonctif présent." },
                    { q: "Synonyme de 'Gagner' ?", a: ["Remporter", "Perdre", "Échouer"], c: 0, f: "Remporter la victoire, c'est gagner." },
                    { q: "Le contraire de 'Rapide' ?", a: ["Lent", "Fort", "Vite"], c: 0, f: "Lent est l'antonyme de rapide." }
                ]
            };
            const questions = QUIZ[category] || [
                { q: "Question générique ?", a: ["Option A", "Option B"], c: 0, f: "Explication de la réponse." }
            ];
            window.app.currentCategory = category;
            window.app.currentQuiz = questions.map((q, i) => Object.assign({}, q, { id: category + "-" + i }));
            window.app.qIndex = 0;
            window.app.score = 0;
            window.app.xpEarnedThisGame = 0;
            document.getElementById('game-menu').style.display = 'none';
            document.getElementById('game-interface').style.display = 'block';
            window.app.renderQuestion();
        },

        renderQuestion: () => {
            if (window.app.qIndex >= window.app.currentQuiz.length) {
                alert(TEXTS.end_score + window.app.score + "\n" + TEXTS.arcade_xp_earned + window.app.xpEarnedThisGame);
                document.getElementById('game-interface').style.display = 'none';
                document.getElementById('game-menu').style.display = 'flex';
                return;
            }
            const q = window.app.currentQuiz[window.app.qIndex];
            document.getElementById('game-question').innerText = q.q;
            // Mezclar opciones: la correcta ya no es siempre la primera
            const order = q.a.map((_, i) => i);
            for (let i = order.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [order[i], order[j]] = [order[j], order[i]];
            }
            window.app.currentOrder = order;
            window.app.currentCorrectPos = order.indexOf(q.c);
            window.app.answeredCurrent = false;
            const optionsDiv = document.getElementById('game-options');
            optionsDiv.innerHTML = "";
            order.forEach((origIdx, pos) => {
                const div = document.createElement('div');
                div.className = 'game-opt';
                div.setAttribute('role', 'button'); div.setAttribute('tabindex', '0');
                div.innerHTML = '<span class="opt-text">' + escapeHtml(q.a[origIdx]) + '</span>'
                    + '<button class="speak-btn" aria-label="' + escapeHtml(TEXTS.speak_label) + '">🔊</button>';
                div.onclick = () => window.app.checkAnswer(pos, div);
                div.querySelector('.speak-btn').onclick = (ev) => {
                    ev.stopPropagation();
                    window.app.speakText(q.a[origIdx]);
                };
                optionsDiv.appendChild(div);
            });
            document.getElementById('game-feedback').style.display = "none";
            document.getElementById('btn-next-question').style.display = "none";
        },

        checkAnswer: (selectedPos, btnElement) => {
            if (window.app.answeredCurrent) return;
            window.app.answeredCurrent = true;
            document.querySelectorAll('.game-opt').forEach(el => el.classList.add('disabled'));
            const q = window.app.currentQuiz[window.app.qIndex];
            const feedbackBox = document.getElementById('game-feedback');
            const feedbackText = document.getElementById('feedback-text');
            const btnNext = document.getElementById('btn-next-question');
            if (selectedPos === window.app.currentCorrectPos) {
                window.app.score += 10;
                btnElement.style.border = "3px solid #28a745";
                feedbackBox.className = "feedback-box correct";
                if (window.app.data.user.arcadeDone.includes(q.id)) {
                    feedbackText.innerHTML = '<strong>' + escapeHtml(TEXTS.arcade_already_xp) + '</strong><br><small>' + escapeHtml(q.f) + '</small>';
                } else {
                    window.app.data.user.arcadeDone.push(q.id);
                    window.app.xpEarnedThisGame += 10;
                    feedbackText.innerHTML = '<strong>' + escapeHtml(TEXTS.correct) + ' +10 XP</strong><br><small>' + escapeHtml(q.f) + '</small>';
                    window.app.addXP(10);
                }
            } else {
                btnElement.style.border = "3px solid #dc3545";
                const opts = document.querySelectorAll('.game-opt');
                if (opts[window.app.currentCorrectPos]) opts[window.app.currentCorrectPos].style.border = "3px solid #28a745";
                feedbackBox.className = "feedback-box incorrect";
                feedbackText.innerHTML = '<strong>' + escapeHtml(TEXTS.incorrect) + '</strong><br><small>' + escapeHtml(q.f) + '</small>';
            }
            feedbackBox.style.display = "block";
            btnNext.style.display = "block";
        },
        nextQuestion: () => { window.app.qIndex++; window.app.renderQuestion(); },
        exitGame: () => {
            document.getElementById('game-interface').style.display = 'none';
            document.getElementById('game-menu').style.display = 'flex';
        },

        // === CÓDIGOS SECRETOS DE XP (hashes) ===
        checkSecretCode: async () => {
            const inputEl = document.getElementById('secret-code-input');
            const hash = await hashCode(inputEl.value);
            const msgBox = document.getElementById('secret-msg');
            if (window.app.data.user.usedCodes.includes(hash)) {
                msgBox.innerText = TEXTS.code_used; msgBox.style.color = "#dc3545";
                return;
            }
            if (SECRET_CODES[hash]) {
                window.app.data.user.usedCodes.push(hash);
                window.app.addXP(SECRET_CODES[hash].xp);
                msgBox.innerText = SECRET_CODES[hash].msg;
                msgBox.style.color = "#28a745";
                inputEl.value = "";
            } else {
                msgBox.innerText = TEXTS.code_invalid;
                msgBox.style.color = "#dc3545";
            }
        },

        downloadPortfolio: () => {
            const element = document.getElementById('journal-feed');
            if (!element || !window.app.data.journal.length) return alert(TEXTS.journal_empty);
            if (typeof html2pdf === "undefined" || window.__html2pdfFailed) {
                reportError("JJOO-E401", "pdf-portfolio", new Error("html2pdf no disponible"));
                return;
            }
            const opt = {
              margin: 10, filename: 'Mon_Portfolio_JO.pdf',
              image: { type: 'jpeg', quality: 0.98 },
              html2canvas: { scale: 2 },
              jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }
            };
            html2pdf().set(opt).from(element).save().catch(err => {
                reportError("JJOO-E401", "pdf-portfolio", err);
            });
        },

        // === TEMPORIZADOR con pausa y reinicio ===
        timerRemaining: null, timerInterval: null, timerPaused: false,
        renderTimer: () => {
            const timerEl = document.getElementById('escape-timer');
            if (!timerEl || window.app.timerRemaining == null) return;
            const m = Math.floor(window.app.timerRemaining / 60);
            const s = window.app.timerRemaining % 60;
            timerEl.innerText = "⏱️ " + m + ":" + (s < 10 ? '0' : '') + s;
        },
        startTimer: () => {
            if (window.app.timerInterval) return;
            window.app.timerRemaining = window.app.timerMinutes * 60;
            window.app.timerPaused = false;
            const timerEl = document.getElementById('escape-timer');
            timerEl.style.display = 'block';
            timerEl.style.color = '#dc3545';
            document.getElementById('start-timer-btn').style.display = 'none';
            document.getElementById('pause-timer-btn').style.display = 'inline-block';
            document.getElementById('pause-timer-btn').innerText = TEXTS.timer_pause;
            document.getElementById('reset-timer-btn').style.display = 'inline-block';
            window.app.renderTimer();
            window.app.timerInterval = setInterval(() => {
                if (window.app.timerPaused) return;
                window.app.timerRemaining--;
                window.app.renderTimer();
                if (window.app.timerRemaining <= 0) {
                    clearInterval(window.app.timerInterval);
                    window.app.timerInterval = null;
                    window.app.timerRemaining = 0;
                    window.app.renderTimer();
                    document.getElementById('pause-timer-btn').style.display = 'none';
                    alert(TEXTS.time_up);
                }
            }, 1000);
        },
        toggleTimerPause: () => {
            window.app.timerPaused = !window.app.timerPaused;
            document.getElementById('pause-timer-btn').innerText =
                window.app.timerPaused ? TEXTS.timer_resume : TEXTS.timer_pause;
        },
        resetTimer: () => {
            if (window.app.timerInterval) clearInterval(window.app.timerInterval);
            window.app.timerInterval = null;
            window.app.timerRemaining = null;
            window.app.timerPaused = false;
            document.getElementById('escape-timer').style.display = 'none';
            document.getElementById('start-timer-btn').style.display = 'inline-block';
            document.getElementById('pause-timer-btn').style.display = 'none';
            document.getElementById('reset-timer-btn').style.display = 'none';
        },

        selectMood: (e, m) => {
            document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('selected'));
            e.classList.add('selected');
            document.getElementById('selected-mood').value = m;
        },
        saveJournal: () => {
            const m = document.getElementById('selected-mood').value;
            const text = document.getElementById('journal-text').value.trim();
            if (!m || !text) return;
            window.app.data.journal.unshift({ d: new Date().toLocaleDateString(), m: m, t: text });
            window.app.addXP(20);
            window.app.saveData();
            window.app.renderJournal();
            document.getElementById('journal-text').value = "";
            document.getElementById('selected-mood').value = "";
            document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('selected'));
        },
        renderJournal: () => {
            const c = document.getElementById('journal-feed');
            if (!c || !window.app.data) return;
            c.innerHTML = "";
            if (!window.app.data.journal.length) {
                c.innerHTML = '<div class="glass-panel text-center text-secondary">' + escapeHtml(TEXTS.journal_none) + '</div>';
                return;
            }
            window.app.data.journal.forEach(e => {
                const div = document.createElement('div');
                div.className = 'glass-panel';
                div.innerHTML = '<div class="d-flex justify-content-between mb-2">'
                    + '<span class="text-secondary small fw-bold">' + escapeHtml(e.d) + '</span>'
                    + '<span style="font-size:1.5rem;">' + escapeHtml(e.m) + '</span></div>'
                    + '<p class="text-dark mb-0">' + escapeHtml(e.t) + '</p>';
                c.appendChild(div);
            });
        },

        // --- Mapa: Pointer Events (dedo y ratón) + posiciones guardadas ---
        restoreMapPins: () => {
            if (!window.app.data) return;
            const pins = window.app.data.mapPins || {};
            Object.keys(pins).forEach(id => {
                const el = document.getElementById(id);
                if (el && pins[id]) { el.style.left = pins[id].x + "%"; el.style.top = pins[id].y + "%"; }
            });
        },
        initMapPins: () => {
            const overlay = document.getElementById('map-overlay');
            if (!overlay) return;
            window.app.restoreMapPins();
            overlay.querySelectorAll('.map-pin').forEach(pin => {
                pin.addEventListener('pointerdown', (ev) => {
                    ev.preventDefault();
                    pin.classList.add('dragging');
                    try { pin.setPointerCapture(ev.pointerId); } catch (e) {}
                    const move = (e2) => {
                        const rect = overlay.getBoundingClientRect();
                        const x = Math.max(2, Math.min(98, ((e2.clientX - rect.left) / rect.width) * 100));
                        const y = Math.max(2, Math.min(98, ((e2.clientY - rect.top) / rect.height) * 100));
                        pin.style.left = x + "%"; pin.style.top = y + "%";
                        window.app.data.mapPins[pin.id] = { x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10 };
                    };
                    const up = () => {
                        pin.classList.remove('dragging');
                        pin.removeEventListener('pointermove', move);
                        pin.removeEventListener('pointerup', up);
                        pin.removeEventListener('pointercancel', up);
                        window.app.saveData();
                    };
                    pin.addEventListener('pointermove', move);
                    pin.addEventListener('pointerup', up);
                    pin.addEventListener('pointercancel', up);
                });
                pin.addEventListener('keydown', (ev) => {
                    const step = 2;
                    let x = parseFloat(pin.style.left) || 10;
                    let y = parseFloat(pin.style.top) || 10;
                    if (ev.key === 'ArrowLeft') x -= step;
                    else if (ev.key === 'ArrowRight') x += step;
                    else if (ev.key === 'ArrowUp') y -= step;
                    else if (ev.key === 'ArrowDown') y += step;
                    else return;
                    ev.preventDefault();
                    x = Math.max(2, Math.min(98, x)); y = Math.max(2, Math.min(98, y));
                    pin.style.left = x + "%"; pin.style.top = y + "%";
                    window.app.data.mapPins[pin.id] = { x: x, y: y };
                    window.app.saveData();
                });
            });
        },
        // Compatibilidad con el arrastre antiguo
        allowDrop: (ev) => { ev.preventDefault(); },
        drag: (ev) => { if (ev.dataTransfer) ev.dataTransfer.setData("text", ev.target.id); },
        drop: (ev) => {
            ev.preventDefault();
            const el = document.getElementById(ev.dataTransfer.getData("text"));
            if (!el) return;
            const rect = ev.currentTarget.getBoundingClientRect();
            el.style.left = (((ev.clientX - rect.left) / rect.width) * 100) + "%";
            el.style.top = (((ev.clientY - rect.top) / rect.height) * 100) + "%";
        },

        renderNominees: () => {
            const list = document.getElementById('nominees-list');
            if (!list || !window.app.data) return;
            list.innerHTML = "";
            const nominees = ["Les Titans", "Eco-Warriors", "Cyber-Français", "Green Team"];
            const myVote = window.app.data.user.myVote || "";
            nominees.forEach(n => {
                const div = document.createElement('div');
                div.className = 'glass-panel d-flex justify-content-between align-items-center mb-2';
                div.innerHTML = '<span class="fw-bold text-dark">' + escapeHtml(n)
                    + (myVote === n ? ' ✅' : '') + '</span>';
                const btn = document.createElement('button');
                btn.className = 'btn btn-warning fw-bold';
                btn.style.borderRadius = '8px';
                btn.innerText = TEXTS.vote_btn;
                btn.disabled = !!myVote;
                btn.onclick = () => window.app.submitVote(n);
                div.appendChild(btn);
                list.appendChild(div);
            });
            if (myVote) {
                const note = document.createElement('div');
                note.className = 'glass-panel text-center fw-bold';
                note.innerText = TEXTS.vote_current + myVote;
                list.appendChild(note);
            }
        },
        submitVote: (name) => {
            if (window.app.data.user.myVote) { alert(TEXTS.already_voted); return; }
            if (confirm(TEXTS.vote_btn + " : " + name + " ?")) {
                window.app.data.user.myVote = name;
                window.app.addXP(20);
                window.app.saveData();
                window.app.renderNominees();
            }
        },

        // --- Voz en el idioma elegido: preguntas, respuestas y misiones ---
        speakText: (text) => {
            try {
                window.speechSynthesis.cancel();
                const msg = new SpeechSynthesisUtterance(String(text || ""));
                msg.lang = SPEECH_LANG;
                const voice = (window.speechSynthesis.getVoices() || [])
                    .find(v => v.lang && v.lang.toLowerCase().startsWith(SPEECH_LANG.slice(0, 2)));
                if (voice) msg.voice = voice;
                window.speechSynthesis.speak(msg);
            } catch (e) { reportError("JJOO-E301", "voz", e); }
        },
        speakQuestion: () => { window.app.speakText(document.getElementById('game-question').innerText); },

        toggleZen: () => { document.body.classList.toggle('mode-zen'); storageSet('jo_avenir_zen', document.body.classList.contains('mode-zen')); },
        toggleDUA: () => { document.body.classList.toggle('mode-dua'); storageSet('jo_avenir_dua', document.body.classList.contains('mode-dua')); },

        toggleChat: () => { document.getElementById('chat-window').classList.toggle('show'); },
        sendChatMessage: () => {
            const input = document.getElementById('chat-input');
            const rawText = input.value.trim();
            const text = rawText.toLowerCase();
            if (!text) return;
            const body = document.getElementById('chat-body');
            const userBubble = document.createElement('div');
            userBubble.className = 'chat-bubble user-bubble';
            userBubble.innerText = rawText;
            body.appendChild(userBubble);
            input.value = "";
            body.scrollTop = body.scrollHeight;
            let reply = "Je suis ton Coach Olympique. Pose-moi une question ! / Soy tu Coach Olímpico. ¡Pregúntame algo! / I am your Olympic Coach. Ask me anything!";
            if (text.includes('mission 1') || text.includes('misión 1') || text.includes('mision 1') || text.includes('mission one') || text.includes('odd') || text.includes('ods') || text.includes('sdg')) {
                reply = "💡 Indice (Mission 1) : L'ODD 1 parle de la pauvreté. / El ODS 1 trata sobre la pobreza. / SDG 1 is about poverty.";
            } else if (text.includes('futur') || text.includes('future') || text.includes('grammaire') || text.includes('gramática') || text.includes('grammar')) {
                reply = "💡 Indice (Grammaire) : Le futur simple se forme avec l'infinitif + ai, as, a, ons, ez, ont. / Recuerda las terminaciones del futuro en francés.";
            } else if (text.includes('math') || text.includes('mate') || text.includes('vitesse') || text.includes('velocidad') || text.includes('speed')) {
                reply = "💡 Indice (Maths) : La vitesse est la distance divisée par le temps (V = d/t). / La velocidad es distancia dividida por el tiempo.";
            } else if (text.includes('code') || text.includes('código') || text.includes('codigo') || text.includes('secret') || text.includes('secreto')) {
                reply = "🕵️ Les codes sont cachés dans les activités de classe. / Los códigos están escondidos en las actividades de clase. / Codes are hidden in class activities.";
            } else if (text.includes('aide') || text.includes('ayuda') || text.includes('help') || text.includes('pista') || text.includes('hint')) {
                reply = "Demande-moi des indices sur les 'missions', les 'maths', le 'futur' ou les 'codes' ! / ¡Pregúntame por 'misiones', 'mates', 'futuro' o 'códigos'!";
            }
            setTimeout(() => {
                const botBubble = document.createElement('div');
                botBubble.className = 'chat-bubble bot-bubble';
                botBubble.innerText = reply;
                body.appendChild(botBubble);
                body.scrollTop = body.scrollHeight;
            }, 800);
        }
    };

    window.addEventListener('popstate', (event) => {
        if (event.state && event.state.view) window.app.nav(event.state.view, false);
        else window.app.nav('home', false);
    });

    setTimeout(() => window.app.init(), 200);
</script>

'''
