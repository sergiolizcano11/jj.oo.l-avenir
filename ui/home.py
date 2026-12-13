# ==========================================================
# HOME / PANTALLA INICIAL TIPO VIDEOJUEGO (bloque 1)
# Compartimento propio: tarjeta del atleta protagonista, nivel
# calculado desde el XP, medallas/logros reales (misiones, arcade,
# diario) y próxima misión destacada. La lógica de niveles vive
# aquí (umbrales) y se inyecta al JS; los textos salen de
# data/translations.py (fr/es/en).
# ==========================================================
import json

# XP acumulada necesaria para alcanzar cada nivel (nivel 1 = 0 XP).
LEVEL_THRESHOLDS = [0, 50, 100, 200, 350, 500, 750, 1000]

_HOME_TEXT_KEYS = [
    "level_label", "level_next_xp", "level_max", "next_mission",
    "all_missions_done", "missions_done_label", "achievements_label",
    "arcade_done_label", "journal_entries_label", "home_go_mission",
    "level_names", "waiting_code", "locked_chap", "mission_of",
]


def _json_for_js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build_home_html(t, chapter_title=""):
    """Tarjeta del atleta + próxima misión. Los valores dinámicos
    (avatar, nombre, nivel, barra, medallas, misión) los pinta
    renderHome() en el JS de este mismo módulo."""
    return f"""
        <!-- TARJETA DEL ATLETA (home tipo videojuego, bloque 1) -->
        <style>
            .athlete-card {{ position:relative; overflow:hidden; border:3px solid rgba(255,177,0,0.85);
                background:linear-gradient(150deg, rgba(255,255,255,0.96), rgba(255,243,214,0.92) 55%, rgba(219,234,255,0.95)); }}
            .athlete-card::after {{ content:"🏅"; position:absolute; right:-12px; top:-18px; font-size:6rem; opacity:0.14; pointer-events:none; }}
            .athlete-main {{ display:flex; align-items:center; gap:16px; position:relative; z-index:1; }}
            .athlete-big {{ width:104px; height:104px; min-width:104px; border-radius:50%;
                background:radial-gradient(circle at 35% 30%, #ffffff, #ffe9b8 70%, #ffd93d);
                border:4px solid var(--accent); box-shadow:0 8px 22px rgba(0,0,0,0.25);
                display:flex; align-items:center; justify-content:center; font-size:3.6rem; color:var(--primary); }}
            .athlete-name {{ font-family:var(--font-head); font-weight:900; font-size:1.7rem; line-height:1.1; color:#16283f; word-break:break-word; }}
            .athlete-trait {{ font-weight:bold; color:#5a6b80; }}
            .level-row {{ display:flex; align-items:center; gap:10px; margin-top:14px; position:relative; z-index:1; }}
            .level-badge {{ background:var(--primary); color:#fff; font-family:var(--font-head); font-weight:900;
                border-radius:16px; padding:6px 14px; white-space:nowrap; box-shadow:0 4px 10px rgba(0,102,204,0.35); }}
            .level-bar {{ flex-grow:1; height:18px; background:#e8edf3; border-radius:12px; overflow:hidden; border:2px solid #fff; }}
            .level-fill {{ height:100%; width:0%; border-radius:12px; transition:width 0.8s ease-out;
                background:linear-gradient(90deg,#28a745,#FFD93D,#FF8A00); }}
            .level-next {{ font-size:0.85rem; font-weight:bold; color:#44576e; margin-top:6px; position:relative; z-index:1; }}
            .achievements-row {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; position:relative; z-index:1; }}
            .achievement-chip {{ background:#fff; border:2px solid #e3e9f2; border-radius:18px; padding:6px 12px;
                font-weight:bold; font-size:0.9rem; color:#22344d; box-shadow:0 2px 6px rgba(0,0,0,0.08); }}
            .achievement-chip.locked {{ opacity:0.45; filter:grayscale(1); }}
            .next-mission-card {{ border:3px solid var(--primary); background:linear-gradient(150deg,#ffffff,#eaf2ff); }}
            .next-mission-goal {{ font-weight:bold; color:#22344d; }}
            @media (max-width:480px) {{
                .athlete-big {{ width:84px; height:84px; min-width:84px; font-size:2.9rem; }}
                .athlete-name {{ font-size:1.35rem; }}
            }}
            body.mode-dua .athlete-card, body.mode-dua .next-mission-card {{ background:#fff !important; }}
            body.mode-zen .athlete-card, body.mode-zen .next-mission-card {{ background:#fff !important; box-shadow:none !important; }}
        </style>
        <div class="glass-panel athlete-card mb-4">
            <button id="golden-star" aria-label="{t['legend_unlocked']}" onclick="window.app.openLegend()">⭐</button>
            <div class="athlete-main">
                <div id="home-athlete-avatar" class="athlete-big" aria-hidden="true"></div>
                <div style="flex-grow:1; min-width:0;">
                    <div id="home-athlete-name" class="athlete-name"></div>
                    <div id="home-athlete-trait" class="athlete-trait"></div>
                    <div class="mt-1">
                        <span class="badge bg-warning text-dark fs-6"><i class="fa-solid fa-star"></i> <span class="xp-counter">0</span> XP</span>
                        <span class="badge bg-success text-white fs-6">{chapter_title}</span>
                    </div>
                </div>
            </div>
            <div class="level-row">
                <span id="home-level-badge" class="level-badge"></span>
                <div class="level-bar" role="progressbar" aria-label="{t['level_label']}"
                     aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" id="home-level-bar">
                    <div id="home-level-fill" class="level-fill"></div>
                </div>
            </div>
            <div id="home-level-next" class="level-next"></div>
            <div class="achievements-row" aria-label="{t['achievements_label']}">
                <span id="home-medal-bronze" class="achievement-chip locked">🥉 100 XP</span>
                <span id="home-medal-silver" class="achievement-chip locked">🥈 300 XP</span>
                <span id="home-medal-gold" class="achievement-chip locked">🏆 500 XP</span>
                <span id="home-ach-missions" class="achievement-chip"></span>
                <span id="home-ach-arcade" class="achievement-chip"></span>
                <span id="home-ach-journal" class="achievement-chip"></span>
            </div>
        </div>

        <div class="glass-panel next-mission-card mb-4">
            <h6 class="fw-bold text-primary mb-1">🎯 {t['next_mission']}</h6>
            <div id="home-next-mission"></div>
        </div>
    """


def build_home_js(t):
    """JS del home: nivel desde XP, medallas/logros y próxima misión.
    Se inyecta dentro del objeto window.app (ver ui/scripts.py)."""
    texts = {k: t[k] for k in _HOME_TEXT_KEYS}
    return (
        "        // ===== Home tipo videojuego (ui/home.py) =====\n"
        "        _homeTexts: " + _json_for_js(texts) + ",\n"
        "        _levelThresholds: " + _json_for_js(LEVEL_THRESHOLDS) + ",\n"
        + _HOME_JS
    )


_HOME_JS = r"""
        levelForXp: (xp) => {
            const th = window.app._levelThresholds;
            let level = 1;
            for (let i = 0; i < th.length; i++) if (xp >= th[i]) level = i + 1;
            const isMax = level >= th.length;
            const current = th[level - 1];
            const next = isMax ? null : th[level];
            const pct = isMax ? 100 : Math.min(100, Math.max(0,
                ((xp - current) / (next - current)) * 100));
            return { level: level, isMax: isMax, pct: pct,
                     xpToNext: isMax ? 0 : next - xp };
        },
        renderHome: () => {
            if (!window.app.data) return;
            const T = window.app._homeTexts;
            const user = window.app.data.user;
            const xp = Number(user.xp) || 0;
            const avatar = document.getElementById('home-athlete-avatar');
            if (avatar) avatar.innerHTML = window.app.avatarHTML(user.sprite || window.app.selectedSprite);
            const name = document.getElementById('home-athlete-name');
            if (name) name.innerText = user.name || "";
            const trait = document.getElementById('home-athlete-trait');
            if (trait) trait.innerText = user.trait || "";
            const info = window.app.levelForXp(xp);
            const names = T.level_names || [];
            const levelName = names[info.level - 1] || "";
            const badge = document.getElementById('home-level-badge');
            if (badge) badge.innerText = T.level_label.replace('{n}', String(info.level))
                + (levelName ? " · " + levelName : "");
            const fill = document.getElementById('home-level-fill');
            if (fill) fill.style.width = info.pct + "%";
            const bar = document.getElementById('home-level-bar');
            if (bar) bar.setAttribute('aria-valuenow', String(Math.round(info.pct)));
            const nextEl = document.getElementById('home-level-next');
            if (nextEl) nextEl.innerText = info.isMax ? T.level_max
                : T.level_next_xp.replace('{n}', String(info.xpToNext))
                      .replace('{level}', String(info.level + 1));
            const setChip = (id, unlocked) => {
                const el = document.getElementById(id);
                if (el) el.classList.toggle('locked', !unlocked);
            };
            setChip('home-medal-bronze', xp >= 100);
            setChip('home-medal-silver', xp >= 300);
            setChip('home-medal-gold', xp >= 500);
            const missions = Array.isArray(window.app.data.missions) ? window.app.data.missions : [];
            const done = missions.filter(m => m.completed).length;
            const achMissions = document.getElementById('home-ach-missions');
            if (achMissions) achMissions.innerText = "🗺️ " + T.missions_done_label
                .replace('{done}', String(done)).replace('{total}', String(missions.length || 6));
            const achArcade = document.getElementById('home-ach-arcade');
            if (achArcade) achArcade.innerText = "🕹️ " + T.arcade_done_label
                .replace('{n}', String((user.arcadeDone || []).length));
            const achJournal = document.getElementById('home-ach-journal');
            if (achJournal) achJournal.innerText = "📓 " + T.journal_entries_label
                .replace('{n}', String((window.app.data.journal || []).length));
            const box = document.getElementById('home-next-mission');
            if (!box) return;
            const idx = missions.findIndex(m => !m.completed);
            if (idx === -1) {
                box.innerHTML = '<div class="next-mission-goal">🏆 '
                    + escapeHtml(T.all_missions_done) + '</div>';
                return;
            }
            const m = missions[idx];
            const locked = window.app.currentChapter < idx + 1;
            box.innerHTML =
                '<span class="badge bg-dark text-white">'
                + escapeHtml(T.mission_of.replace('{n}', String(idx + 1))) + '</span> '
                + '<span class="badge bg-warning text-dark">' + escapeHtml(m.odd) + '</span>'
                + '<h5 class="fw-bold mt-2 mb-1">' + escapeHtml(m.title) + '</h5>'
                + '<div class="next-mission-goal">' + escapeHtml(m.goal) + '</div>'
                + '<div class="small fw-bold mt-1" style="color:' + (locked ? '#dc3545' : '#dc3545') + ';">'
                + escapeHtml(locked ? (T.locked_chap + ' ' + (idx + 1)) : T.waiting_code) + '</div>'
                + '<button class="btn-glass" onclick="window.app.openNextMission()">'
                + escapeHtml(T.home_go_mission) + '</button>';
        },
        openNextMission: () => {
            const missions = (window.app.data && window.app.data.missions) || [];
            const idx = missions.findIndex(m => !m.completed);
            if (idx === -1) { window.app.nav('missions'); return; }
            const status = window.app.currentChapter < idx + 1 ? 'locked'
                : ((idx === 0 || missions[idx - 1].completed) ? 'active' : '');
            window.app.nav('missions');
            window.app.openModal(missions[idx].id, status);
        },
"""
