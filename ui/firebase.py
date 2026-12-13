import json

# ==========================================================
# Firebase (Firestore + Auth anónimo) en un script type=module
# separado del JS clásico. SDK modular oficial de gstatic con
# versión FIJADA (nada de latest).
#
# Puente con la app clásica: este módulo expone window.__joCloud
# { ready, push(hash, payload), pull(hash), logError(entry) } y
# avisa del estado con window.app.setCloudStatus(...). Si Firebase
# falla (sin red, Auth anónimo sin activar, reglas sin publicar),
# devuelve "unavailable" y la app sigue en local sin bloquear.
# ==========================================================

FIREBASE_SDK_VERSION = "10.14.1"


def _json_for_js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build_firebase_js(firebase_config, app_version):
    js = _FIREBASE_TEMPLATE
    js = js.replace("__SDK_VERSION__", FIREBASE_SDK_VERSION)
    js = js.replace("__FIREBASE_CONFIG__", _json_for_js(firebase_config))
    js = js.replace("__APP_VERSION__", _json_for_js(app_version))
    return js


_FIREBASE_TEMPLATE = r'''
<script type="module">
    // ===== Firebase: guardado en la nube con copia local =====
    // Compartimentos: students/{hash} = progreso de UN alumno (el id es
    // el hash SHA-256 de su código de recuperación, nunca el código);
    // errors/{id} = errores sin datos personales. Reglas en
    // firestore.rules: sin listados, sin lectura global.
    import { initializeApp } from "https://www.gstatic.com/firebasejs/__SDK_VERSION__/firebase-app.js";
    import { getAuth, signInAnonymously, setPersistence,
             browserLocalPersistence, inMemoryPersistence }
        from "https://www.gstatic.com/firebasejs/__SDK_VERSION__/firebase-auth.js";
    import { initializeFirestore, getFirestore, persistentLocalCache,
             persistentMultipleTabManager, doc, getDoc, getDocFromServer, setDoc,
             addDoc, collection, serverTimestamp }
        from "https://www.gstatic.com/firebasejs/__SDK_VERSION__/firebase-firestore.js";

    const firebaseConfig = __FIREBASE_CONFIG__;
    const APP_VERSION = __APP_VERSION__;
    let db = null;
    let authReady = false;
    let initError = null;
    const pendingErrors = [];

    function setStatus(state) {
        try {
            if (window.app && window.app.setCloudStatus) window.app.setCloudStatus(state);
        } catch (e) { /* el indicador nunca debe romper la app */ }
    }
    function reportCloudError(err) {
        try {
            if (window.app && window.app.cloudError) window.app.cloudError(err);
        } catch (e) { /* idem */ }
    }
    function withTimeout(promise, ms) {
        return Promise.race([
            promise,
            new Promise((resolve) => setTimeout(() => resolve({ __timeout: true }), ms))
        ]);
    }

    async function flushPendingErrors() {
        while (pendingErrors.length && authReady && db) {
            const entry = pendingErrors.shift();
            try { await writeError(entry); } catch (e) { /* silencioso: no recursión */ }
        }
    }
    async function writeError(entry) {
        await addDoc(collection(db, "errors"), {
            code: String(entry.code || "JJOO-E900").slice(0, 12),
            zone: String(entry.zone || "").slice(0, 40),
            message: String(entry.message || "").slice(0, 200),
            appVersion: APP_VERSION,
            clientDate: String(entry.date || new Date().toISOString()).slice(0, 40),
            createdAt: serverTimestamp()
        });
    }

    const ready = (async () => {
        try {
            const app = initializeApp(firebaseConfig);
            // Caché persistente offline (IndexedDB): las escrituras sin
            // conexión quedan en cola y se sincronizan al volver la red.
            // En contextos con origen opaco (iframe srcdoc) IndexedDB
            // puede estar denegado: se cae a caché en memoria.
            try {
                db = initializeFirestore(app, {
                    localCache: persistentLocalCache({
                        tabManager: persistentMultipleTabManager()
                    })
                });
            } catch (e) {
                try { db = initializeFirestore(app, {}); }
                catch (e2) { db = getFirestore(app); }
            }
            const auth = getAuth(app);
            try { await setPersistence(auth, browserLocalPersistence); }
            catch (e) {
                try { await setPersistence(auth, inMemoryPersistence); } catch (e2) {}
            }
            if (!auth.currentUser) await signInAnonymously(auth);
            authReady = true;
            // Tener sesión NO es haber guardado: «guardado» solo tras
            // escritura confirmada en el servidor (ver push/pull).
            setStatus(navigator.onLine ? "syncing" : "offline");
            flushPendingErrors();
            try {
                if (window.app && window.app.cloudReady) window.app.cloudReady();
            } catch (e) { reportCloudError(e); }
            return true;
        } catch (err) {
            // Auth anónimo sin activar, reglas sin publicar, sin red en
            // el primer arranque... La app sigue en local (JJOO-E203).
            initError = err;
            authReady = false;
            setStatus("local");
            reportCloudError(err);
            return false;
        }
    })();

    window.addEventListener("online", () => { if (authReady) setStatus("syncing"); });
    window.addEventListener("offline", () => setStatus("offline"));

    window.__joCloud = {
        ready: ready,
        isReady: () => authReady,
        // Guardar progreso: payload ya construido por la app clásica.
        // Sin conexión, Firestore encola la escritura (caché persistente)
        // y se devuelve "queued" sin bloquear la interfaz.
        push: async (hash, payload) => {
            await ready;
            if (!authReady || !db) return { status: "unavailable", error: initError };
            const ref = doc(db, "students", hash);
            // merge: no pisar archived/archivedAt que pone el panel
            // del profesor desde el servidor al archivar un curso.
            const write = setDoc(ref, Object.assign({}, payload, {
                appVersion: APP_VERSION,
                schemaVersion: 1,
                serverUpdatedAt: serverTimestamp()
            }), { merge: true });
            // Si la escritura tarda o queda en cola offline, su
            // resolución tardía actualiza el indicador (y un rechazo
            // tardío se registra como JJOO-E203, no se traga).
            write.then(() => { if (navigator.onLine) setStatus("saved"); },
                       (err) => { setStatus(navigator.onLine ? "local" : "offline");
                                  reportCloudError(err); });
            if (!navigator.onLine) { setStatus("offline"); return { status: "queued" }; }
            setStatus("syncing");
            try {
                const result = await withTimeout(write, 8000);
                if (result && result.__timeout) {
                    setStatus("offline");
                    return { status: "queued",
                             error: new Error("Escritura sin confirmar en 8 s") };
                }
                // Confirmación real: leer del servidor (no de la caché)
                // y comprobar que el documento existe con este updatedAt.
                const snap = await withTimeout(getDocFromServer(ref), 8000);
                if (!snap || snap.__timeout || !snap.exists()
                    || snap.data().updatedAt !== payload.updatedAt) {
                    setStatus("offline");
                    return { status: "queued",
                             error: new Error("Escritura no confirmada en el servidor") };
                }
                setStatus("saved");
                return { status: "saved" };
            } catch (err) {
                setStatus(navigator.onLine ? "local" : "offline");
                return { status: "unavailable", error: err };
            }
        },
        // Leer progreso por hash del código de recuperación.
        pull: async (hash) => {
            await ready;
            if (!authReady || !db) return { status: "unavailable", error: initError };
            try {
                // Leer del servidor: la caché local puede decir
                // «no existe» de un documento recién creado en otro
                // aparato. Sin conexión, solo vale la caché si existe;
                // si no, es «no disponible», nunca un falso no-encontrado.
                let snap;
                if (navigator.onLine) {
                    snap = await withTimeout(getDocFromServer(doc(db, "students", hash)), 8000);
                } else {
                    snap = await withTimeout(getDoc(doc(db, "students", hash)), 8000);
                    if (snap && !snap.__timeout && !snap.exists()) {
                        return { status: "unavailable", error: new Error("offline") };
                    }
                }
                if (snap && snap.__timeout) return { status: "unavailable", error: new Error("timeout") };
                if (!snap.exists()) return { status: "not-found" };
                return { status: "ok", data: snap.data() };
            } catch (err) {
                return { status: "unavailable", error: err };
            }
        },
        // Errores a la nube sin datos personales; si falla, silencio
        // (nunca debe generar otro error en bucle).
        logError: (entry) => {
            if (!entry || entry.code === "JJOO-E203") return; // no inundar con fallos de nube
            if (!authReady || !db) {
                if (pendingErrors.length < 20) pendingErrors.push(entry);
                return;
            }
            writeError(entry).catch(() => {});
        }
    };
</script>
'''
