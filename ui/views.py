
from ui.home import build_home_html

# ==========================================================
# 6. HTML FINAL (VISTAS COMPLETAS)
# Mejoras: zoom permitido, textos según idioma (dock, portfolio,
# chat, temporizador), título de capítulo visible, estrella dorada
# presente, avatares especiales, exportar/importar progreso,
# cambiar de alumno, pasos de misión y accesibilidad (roles/aria).
# ==========================================================
def build_html_code(t, CSS_CODE, JS_CODE, lang_code="fr", chapter_title="", timer_min=45, firebase_js="", demo_mode=False):
    HTML_CODE = f"""
<!DOCTYPE html>
<html lang="{lang_code}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    {CSS_CODE}
</head>
<body>
    <!-- HEADER NATIVO CON ESPACIO PARA EL TEMPORIZADOR -->
    <div id="app-header" class="app-header">
        <button class="back-btn" aria-label="{t['back']}" onclick="window.app.nav('home')"><i class="fa-solid fa-chevron-left"></i></button>
        <div id="header-title" class="header-title">{chapter_title}</div>
        <div id="escape-timer" style="font-weight:bold; color:#dc3545; font-size:1.2rem; display:none; margin-right:15px;"></div>
    </div>

    <!-- BOTONES SUPERIORES (DUA Y ZEN FIJOS) -->
    <div style="position:fixed; top:10px; right:10px; z-index:9999; display:flex; gap:10px;">
        <button class="btn-dua" onclick="window.app.toggleDUA()">👁️ DUA</button>
        <button class="btn-zen" onclick="window.app.toggleZen()">🧠 Zen</button>
    </div>

    <!-- AVISO PERMANENTE DE MODO DEMOSTRACIÓN (bloque 3) -->
    <div id="demo-banner" role="status" style="display:{'block' if demo_mode else 'none'}; position:sticky; top:64px; z-index:1999; margin:64px auto -52px; background:#fff3cd; color:#664d03; border:2px solid #ffecb5; border-radius:12px; padding:6px 14px; font-weight:bold; font-size:0.85rem; max-width:92%; text-align:center;">{t['demo_banner'] if demo_mode else ''}</div>

    <!-- AVISO DISCRETO DE ERRORES (antes se ocultaban) -->
    <div id="error-toast" role="alert"></div>

    <!-- ESTADO DE SINCRONIZACIÓN CON LA NUBE (Firebase) -->
    <div id="cloud-status" role="status" aria-live="polite">{t['demo_cloud_status'] if demo_mode else t['cloud_local']}</div>

    <!-- CHATBOT FLOTANTE (COACH OLYMPIQUE) -->
    <div class="chatbot-toggle" role="button" tabindex="0" aria-label="Coach" onclick="window.app.toggleChat()">
        <i class="fa-solid fa-robot"></i>
    </div>
    <div id="chat-window" class="chat-window">
        <div class="chat-header">
            <span>🏅 Coach Olympique</span>
            <i class="fa-solid fa-xmark" style="cursor:pointer;" role="button" tabindex="0" aria-label="{t['close']}" onclick="window.app.toggleChat()"></i>
        </div>
        <div id="chat-body" class="chat-body">
            <div class="chat-bubble bot-bubble">{t['chat_hello']}</div>
        </div>
        <div class="chat-footer">
            <input type="text" id="chat-input" class="chat-input" placeholder="{t['chat_placeholder']}" onkeypress="if(event.key === 'Enter') window.app.sendChatMessage()">
            <button class="chat-send" aria-label="OK" onclick="window.app.sendChatMessage()"><i class="fa-solid fa-paper-plane"></i></button>
        </div>
    </div>

    <!-- PANTALLA LOGIN -->
    <section id="view-login" class="view active-view">
        <div class="glass-panel text-center mt-2">
            <h1 class="fw-bold" style="font-family: var(--font-head); font-size:2.5rem;">J.O. AVENIR</h1>
            <div class="badge bg-warning text-dark fs-6 mt-1">{t['chapter_now']}: {chapter_title}</div>
        </div>
        <div class="glass-panel mt-4">
            <h4 class="fw-bold">{t['create_athlete']}</h4>
            <p class="small text-secondary mb-2">{t['choose_champ']}</p>
            <div class="avatar-grid" id="sprite-container"></div>

            <!-- AVATARES ESPECIALES CON CÓDIGO DEL PROFESOR -->
            <div class="glass-panel" style="background:#fff8e1;">
                <h6 class="fw-bold text-dark">{t['special_title']}</h6>
                <p class="small text-secondary mb-2">{t['special_desc']}</p>
                <div class="d-flex gap-2">
                    <input type="text" id="special-code-input-login" class="solid-input mb-0" placeholder="{t['special_placeholder']}">
                    <button class="btn btn-dark" style="border-radius:8px; font-weight:bold;" onclick="window.app.unlockSpecial('login')">{t['unlock_btn']}</button>
                </div>
                <div id="special-msg-login" class="small mt-2 fw-bold"></div>
            </div>

            <!-- ALUMNOS YA GUARDADOS EN ESTE DISPOSITIVO -->
            <div id="existing-students" class="mb-3"></div>

            <!-- RECUPERAR PROGRESO DE LA NUBE CON CÓDIGO PERSONAL -->
            <div class="glass-panel" style="background:#e8f4ff;">
                <h6 class="fw-bold text-dark">{t['recovery_restore_title']}</h6>
                <div class="d-flex gap-2">
                    <input type="text" id="recovery-input-login" class="solid-input mb-0 text-uppercase" placeholder="{t['recovery_restore_placeholder']}" autocomplete="off">
                    <button class="btn btn-dark" style="border-radius:8px; font-weight:bold;" onclick="window.app.restoreFromRecovery('login')">{t['recovery_restore_btn']}</button>
                </div>
                <div id="recovery-msg-login" class="small mt-2 fw-bold"></div>
            </div>

            <!-- CONTENEDOR CON ALIAS (RGPD) -->
            <div class="d-flex gap-2 mb-2">
                <input type="text" id="player-name" class="solid-input mb-0" placeholder="{t['name_label']}">
                <button class="btn btn-dark" style="border-radius:10px;" onclick="window.app.generateAlias()">🎲 Alias</button>
            </div>
            <p class="small text-secondary mb-2">{t['alias_privacy_note']}</p>

            <!-- CÓDIGO DE CLASE (bloque 2: curso/año del profesor) -->
            <label class="small fw-bold text-dark" for="class-code-input">{t['class_code_label']}</label>
            <input type="text" id="class-code-input" class="solid-input mb-1 text-uppercase" placeholder="{t['class_code_placeholder']}" autocomplete="off">
            <p class="small text-secondary mb-3">{t['class_code_help']}</p>

            <!-- Selector de Habilidades Restaurado -->
            <div class="trait-selector" id="trait-container"></div>
            <button class="btn-glass mt-2" onclick="window.app.saveProfile()">{t['enter_stadium']}</button>
        </div>
    </section>

    <!-- MENÚ PRINCIPAL (HOME tipo videojuego: ui/home.py) -->
    <section id="view-home" class="view">
{build_home_html(t, chapter_title)}
        <div class="glass-panel mb-4">
            <h6 class="fw-bold"><i class="fa-solid fa-earth-americas text-primary"></i> {t['global_impact']}</h6>
            <div class="progress" style="height: 15px; border-radius: 10px; background:#fff;">
                <div id="global-xp" class="progress-bar fill-global bg-success progress-bar-striped progress-bar-animated" style="width: 0%"></div>
            </div>
            <small class="text-secondary">{t['obj_comm']} · {t['global_note']}</small>
        </div>

        <div class="row g-3 mb-4">
            <div class="col-6"><div class="home-btn" role="button" tabindex="0" aria-label="{t['profil_btn']}" onclick="window.app.nav('profil')"><i class="fa-solid fa-user text-secondary mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['profil_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" role="button" tabindex="0" aria-label="{t['missions_btn']}" style="background:#f0f4ff;" onclick="window.app.nav('missions')"><i class="fa-solid fa-route text-primary mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['missions_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" role="button" tabindex="0" aria-label="{t['arcade_btn']}" onclick="window.app.nav('games')"><i class="fa-solid fa-gamepad text-success mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['arcade_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" role="button" tabindex="0" aria-label="{t['map_btn']}" onclick="window.app.nav('map')"><i class="fa-solid fa-map-location-dot text-danger mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['map_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" role="button" tabindex="0" aria-label="{t['journal_btn']}" onclick="window.app.nav('journal')"><i class="fa-solid fa-book-open text-info mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['journal_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" role="button" tabindex="0" aria-label="{t['oscars_btn']}" style="background:#fff3e0;" onclick="window.app.nav('oscars')"><i class="fa-solid fa-award text-warning mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['oscars_btn']}</h6></div></div>
        </div>
    </section>

    <!-- SECCIÓN PERFIL Y CÓDIGOS -->
    <section id="view-profil" class="view">
        <div class="glass-panel mt-4">
            <h6 class="fw-bold"><i class="fa-solid fa-user text-info"></i> {t['personal_impact']}</h6>
            <div class="progress" style="height: 15px; border-radius: 10px; background:#fff;">
                <div id="personal-xp" class="progress-bar fill-personal bg-info progress-bar-striped progress-bar-animated" style="width: 0%"></div>
            </div>
            <div class="medal-box mt-2">
                <div id="m-bronze" class="medal"><i class="fa-solid fa-medal"></i></div>
                <div id="m-silver" class="medal"><i class="fa-solid fa-medal"></i></div>
                <div id="m-gold" class="medal"><i class="fa-solid fa-trophy"></i></div>
            </div>
        </div>

        <div class="glass-panel text-center">
            <h6 class="fw-bold text-dark"><i class="fa-solid fa-user-secret text-danger"></i> {t['secret_codes_title']}</h6>
            <p class="small text-secondary mb-2">{t['secret_codes_desc']}</p>
            <div class="d-flex gap-2">
                <input type="text" id="secret-code-input" class="solid-input mb-0" placeholder="CODE...">
                <button class="btn btn-dark" style="border-radius: 8px; font-weight:bold;" onclick="window.app.checkSecretCode()">GO</button>
            </div>
            <div id="secret-msg" class="small mt-2 fw-bold"></div>
        </div>

        <!-- AVATARES ESPECIALES (también desde el perfil) -->
        <div class="glass-panel text-center" style="background:#fff8e1;">
            <h6 class="fw-bold text-dark">{t['special_title']}</h6>
            <p class="small text-secondary mb-2">{t['special_desc']}</p>
            <div class="d-flex gap-2">
                <input type="text" id="special-code-input-profil" class="solid-input mb-0" placeholder="{t['special_placeholder']}">
                <button class="btn btn-dark" style="border-radius:8px; font-weight:bold;" onclick="window.app.unlockSpecial('profil')">{t['unlock_btn']}</button>
            </div>
            <div id="special-msg-profil" class="small mt-2 fw-bold"></div>
        </div>

        <!-- NUBE (Firebase) Y CÓDIGO DE RECUPERACIÓN PERSONAL -->
        <div class="glass-panel" style="background:#e8f4ff;">
            <h6 class="fw-bold text-dark">{t['cloud_title']}</h6>
            <p class="small text-secondary mb-2">{t['cloud_desc']}</p>
            <div id="cloud-status-profile" class="small fw-bold mb-3">{t['cloud_local']}</div>
            <h6 class="fw-bold text-dark">{t['recovery_title']}</h6>
            <p class="small text-secondary mb-2">{t['recovery_desc']}</p>
            <div id="recovery-code-display" class="fw-bold text-dark mb-2" style="font-size:1.3rem; letter-spacing:2px;">••••-••••-••••</div>
            <div class="d-flex gap-2">
                <button id="recovery-show-btn" class="btn btn-dark" style="border-radius:8px; font-weight:bold;" onclick="window.app.toggleRecoveryCode()">{t['recovery_show']}</button>
                <button class="btn btn-outline" style="border-radius:8px; font-weight:bold;" onclick="window.app.copyRecoveryCode()">{t['copy_btn']}</button>
            </div>
            <div id="recovery-copy-msg" class="small mt-2 fw-bold"></div>
            <h6 class="fw-bold text-dark mt-3">{t['recovery_restore_title']}</h6>
            <div class="d-flex gap-2">
                <input type="text" id="recovery-input-profil" class="solid-input mb-0 text-uppercase" placeholder="{t['recovery_restore_placeholder']}" autocomplete="off">
                <button class="btn btn-dark" style="border-radius:8px; font-weight:bold;" onclick="window.app.restoreFromRecovery('profil')">{t['recovery_restore_btn']}</button>
            </div>
            <div id="recovery-msg-profil" class="small mt-2 fw-bold"></div>
        </div>

        <!-- MI CLASE (bloque 2: unirse después con el código del profesor) -->
        <div class="glass-panel" style="background:#eef7ee;">
            <h6 class="fw-bold text-dark">{t['class_join_title']}</h6>
            <p class="small text-secondary mb-2">{t['class_join_desc']}</p>
            <div id="class-current" class="small fw-bold mb-2">{t['class_none']}</div>
            <div class="d-flex gap-2">
                <input type="text" id="class-code-profile" class="solid-input mb-0 text-uppercase" placeholder="{t['class_code_placeholder']}" autocomplete="off">
                <button class="btn btn-dark" style="border-radius:8px; font-weight:bold;" onclick="window.app.joinClass()">{t['class_join_btn']}</button>
            </div>
            <div id="class-msg" class="small mt-2 fw-bold"></div>
        </div>

        <!-- EXPORTAR / IMPORTAR PROGRESO, CAMBIAR DE ALUMNO, REINICIO -->
        <div class="glass-panel">
            <h6 class="fw-bold text-dark">{t['export_title']}</h6>
            <p class="small text-secondary mb-2">{t['export_desc']}</p>
            <button class="btn-glass" onclick="window.app.exportProgress()">{t['export_btn']}</button>
            <textarea id="export-code" class="solid-textarea mt-2" rows="3" readonly placeholder="JOAVENIR1...."></textarea>
            <button class="btn btn-dark w-100" onclick="window.app.copyProgress()">{t['copy_btn']}</button>
            <div id="export-msg" class="small mt-2 fw-bold"></div>
            <textarea id="import-code" class="solid-textarea mt-3" rows="3" placeholder="{t['import_placeholder']}"></textarea>
            <button class="btn-glass" style="background:#28a745;" onclick="window.app.importProgress()">{t['import_btn']}</button>
            <div id="import-msg" class="small mt-2 fw-bold"></div>
            <button class="btn btn-outline w-100 mt-3" onclick="window.app.changeStudent()">{t['change_student']}</button>
            <button class="btn btn-danger w-100 mt-2" onclick="window.app.resetCurrentStudent()">{t['reset_student']}</button>
        </div>

        <!-- REGISTRO DE ERRORES CON CÓDIGO (JJOO-E…) -->
        <div class="glass-panel">
            <h6 class="fw-bold text-dark">{t['error_log_title']}</h6>
            <p class="small text-secondary mb-2">{t['error_log_desc']}</p>
            <pre id="error-log" class="small text-dark" style="white-space:pre-wrap; background:#f8f9fa; border:2px solid #ddd; border-radius:10px; padding:10px; min-height:44px;"></pre>
            <button class="btn btn-dark w-100" onclick="window.app.copyErrorLog()">{t['error_log_copy']}</button>
            <button class="btn btn-outline w-100 mt-2" onclick="window.app.clearErrorLog()">{t['error_log_clear']}</button>
            <div id="error-log-msg" class="small mt-2 fw-bold"></div>
        </div>
    </section>

    <!-- SECCIÓN RUTA DE MISIONES CON EL BOTÓN DEL TEMPORIZADOR -->
    <section id="view-missions" class="view">
        <div class="text-center mb-3 timer-controls">
            <button id="start-timer-btn" class="btn btn-danger fw-bold" style="border-radius:20px; box-shadow: 0 4px 10px rgba(220,53,69,0.3);" onclick="window.app.startTimer()">{t['timer_start']} ({timer_min} min)</button>
            <button id="pause-timer-btn" class="btn btn-warning fw-bold" style="border-radius:20px; display:none;" onclick="window.app.toggleTimerPause()">{t['timer_pause']}</button>
            <button id="reset-timer-btn" class="btn btn-outline fw-bold" style="border-radius:20px; display:none;" onclick="window.app.resetTimer()">{t['timer_reset']}</button>
        </div>
        <div id="path-container" class="path-container"></div>
    </section>

    <!-- SECCIÓN ARCADE (CON FEEDBACK) -->
    <section id="view-games" class="view">
        <div id="game-menu" class="row g-2">
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('num')" style="cursor:pointer;"><i class="fa-solid fa-calculator fa-2x text-primary mb-2"></i><br><h6 class="mb-0 fw-bold small">NOMBRES</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('fut')" style="cursor:pointer;"><i class="fa-solid fa-rocket fa-2x text-warning mb-2"></i><br><h6 class="mb-0 fw-bold small">FUTUR</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('part')" style="cursor:pointer;"><i class="fa-solid fa-pizza-slice fa-2x text-danger mb-2"></i><br><h6 class="mb-0 fw-bold small">PARTITIFS</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('sport')" style="cursor:pointer;"><i class="fa-solid fa-person-running fa-2x text-success mb-2"></i><br><h6 class="mb-0 fw-bold small">SPORT</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('imp')" style="cursor:pointer;"><i class="fa-solid fa-bullhorn fa-2x text-info mb-2"></i><br><h6 class="mb-0 fw-bold small">IMPÉRATIF</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('odd')" style="cursor:pointer;"><i class="fa-solid fa-earth-europe fa-2x text-primary mb-2"></i><br><h6 class="mb-0 fw-bold small">QUIZ ODD</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('bio')" style="cursor:pointer;"><i class="fa-solid fa-leaf fa-2x text-success mb-2"></i><br><h6 class="mb-0 fw-bold small">SVT</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('geo')" style="cursor:pointer;"><i class="fa-solid fa-globe fa-2x text-info mb-2"></i><br><h6 class="mb-0 fw-bold small">GÉO</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('math')" style="cursor:pointer;"><i class="fa-solid fa-square-root-variable fa-2x text-secondary mb-2"></i><br><h6 class="mb-0 fw-bold small">MATHS</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" role="button" tabindex="0" onclick="window.app.startGame('fra')" style="cursor:pointer;"><i class="fa-solid fa-comment-dots fa-2x text-danger mb-2"></i><br><h6 class="mb-0 fw-bold small">FRANÇAIS</h6></div></div>
        </div>

        <div id="game-interface" style="display:none;">
            <div class="glass-panel">
                <div class="d-flex justify-content-center align-items-center mb-3">
                    <h5 id="game-question" class="fw-bold mb-0 text-center">...</h5>
                    <button class="speak-btn" aria-label="{t['speak_label']}" onclick="window.app.speakQuestion()" style="margin-left:10px;">🔊</button>
                </div>
                <div id="game-options"></div>

                <!-- CAJA DE FEEDBACK -->
                <div id="game-feedback" class="feedback-box">
                    <span id="feedback-text"></span>
                </div>

                <button id="btn-next-question" class="btn-glass mt-3" style="display:none;" onclick="window.app.nextQuestion()">{t['next']}</button>
            </div>
            <button onclick="window.app.exitGame()" class="btn btn-outline w-100">{t['quit']}</button>
        </div>
    </section>

    <!-- SECCIÓN MAPA -->
    <section id="view-map" class="view">
        <div class="glass-panel">
            <h4 class="fw-bold text-center">{t['campus_map']}</h4>
            <p class="small text-secondary text-center">{t['map_hint']}</p>
            <div class="map-container mt-3">
                 <iframe class="map-frame" title="{t['campus_map']}" src="https://maps.google.com/maps?q=38.9763185,-3.9443803&t=k&z=19&ie=UTF8&iwloc=&output=embed" frameborder="0"></iframe>
                 <div class="map-overlay" id="map-overlay">
                    <div id="pin1" class="map-pin pin-pulse" role="button" tabindex="0" aria-label="{t['p_start']}" style="top: 10%; left: 10%; background:#FFD93D;">🚀</div>
                    <div id="pin2" class="map-pin" role="button" tabindex="0" aria-label="{t['p_end']}" style="top: 10%; left: 30%; background:#FF6B6B;">🏁</div>
                    <div id="pin3" class="map-pin" role="button" tabindex="0" aria-label="{t['p_food']}" style="top: 10%; left: 50%; background:#4D79FF;">🍎</div>
                    <div id="pin4" class="map-pin" role="button" tabindex="0" aria-label="{t['p_recyc']}" style="top: 10%; left: 70%; background:#28a745;">♻️</div>
                    <div id="pin5" class="map-pin" role="button" tabindex="0" aria-label="{t['p_water']}" style="top: 30%; left: 10%; background:#17a2b8;">💧</div>
                    <div id="pin6" class="map-pin" role="button" tabindex="0" aria-label="{t['p_med']}" style="top: 30%; left: 30%; background:#e83e8c;">🏥</div>
                 </div>
            </div>
            <div class="glass-panel mt-3">
                <h6 class="text-dark mb-2 fw-bold" style="font-size: 0.85rem;"><i class="fa-solid fa-hand-pointer text-primary"></i> {t['legend']}</h6>
                <div class="row g-1 small text-dark" style="font-size: 0.7rem; font-weight: bold;">
                    <div class="col-4">🚀 {t['p_start']}</div> <div class="col-4">🏁 {t['p_end']}</div> <div class="col-4">🍎 {t['p_food']}</div>
                    <div class="col-4">♻️ {t['p_recyc']}</div> <div class="col-4">💧 {t['p_water']}</div> <div class="col-4">🏥 {t['p_med']}</div>
                </div>
            </div>
        </div>
    </section>

    <!-- SECCIÓN DIARIO DE A BORDO CON BOTÓN DE DESCARGA PDF -->
    <section id="view-journal" class="view">
        <h4 class="fw-bold mb-3 text-white" style="text-shadow: 1px 1px 3px rgba(0,0,0,0.5);">{t['journal_title']}</h4>
        <div class="glass-panel">
            <label class="small text-secondary mb-2">{t['mood']}</label>
            <div class="d-flex justify-content-between mb-3">
                <div class="mood-btn" role="button" tabindex="0" aria-label="🤩" onclick="window.app.selectMood(this, '🤩')">🤩</div>
                <div class="mood-btn" role="button" tabindex="0" aria-label="🙂" onclick="window.app.selectMood(this, '🙂')">🙂</div>
                <div class="mood-btn" role="button" tabindex="0" aria-label="😐" onclick="window.app.selectMood(this, '😐')">😐</div>
                <div class="mood-btn" role="button" tabindex="0" aria-label="🥱" onclick="window.app.selectMood(this, '🥱')">🥱</div>
            </div>
            <input type="hidden" id="selected-mood">
            <textarea id="journal-text" class="solid-textarea mt-2" rows="2" placeholder="{t['reflection']}"></textarea>
            <button onclick="window.app.saveJournal()" class="btn-glass mt-2">{t['post']}</button>
            <button onclick="window.app.downloadPortfolio()" class="btn-glass mt-2" style="background:#28a745;"><i class="fa-solid fa-file-pdf"></i> {t['portfolio_btn']}</button>
        </div>
        <div id="journal-feed" class="mt-4"></div>
    </section>

    <!-- SECCIÓN OSCARS (VOTACIONES) -->
    <section id="view-oscars" class="view">
        <h4 class="fw-bold mb-3 text-white" style="text-shadow: 1px 1px 3px rgba(0,0,0,0.5);">{t['oscars_title']}</h4>
        <div id="nominees-list"></div>
    </section>

    <!-- DOCK MENÚ INFERIOR (NAVEGACIÓN NATIVA) -->
    <div id="app-dock" class="dock-nav" style="display:none;">
        <div id="dock-home" class="dock-item" role="button" tabindex="0" aria-label="{t['home_btn']}" onclick="window.app.nav('home')">
            <i class="fa-solid fa-house"></i><span>{t['home_btn']}</span>
        </div>
        <div id="dock-missions" class="dock-item" role="button" tabindex="0" aria-label="{t['missions_btn']}" onclick="window.app.nav('missions')">
            <i class="fa-solid fa-route"></i><span>{t['missions_btn']}</span>
        </div>
        <div id="dock-games" class="dock-item" role="button" tabindex="0" aria-label="{t['arcade_btn']}" onclick="window.app.nav('games')">
            <i class="fa-solid fa-gamepad"></i><span>{t['arcade_btn']}</span>
        </div>
        <div id="dock-profil" class="dock-item" role="button" tabindex="0" aria-label="{t['profil_btn']}" onclick="window.app.nav('profil')">
            <i class="fa-solid fa-user"></i><span>{t['profil_btn']}</span>
        </div>
    </div>

    <!-- MODAL MISIONES: qué hay que hacer, paso a paso -->
    <div id="customModal" class="custom-modal">
        <div class="glass-panel" style="width: 90%; max-width: 440px; max-height: 90vh; overflow-y: auto;">
            <div class="d-flex justify-content-center align-items-center mb-2">
                <h4 id="modal-title" class="fw-bold mb-0">...</h4>
                <button class="speak-btn" aria-label="{t['speak_label']}" onclick="window.app.speakMission()" style="margin-left:10px;">🔊</button>
            </div>
            <div class="text-center"><span class="badge bg-warning text-dark mb-2" id="modal-odd">ODD</span></div>
            <p id="modal-desc" class="text-dark fw-bold mb-2">...</p>
            <h6 class="fw-bold">{t['what_to_do']}</h6>
            <ol id="modal-steps" class="mission-steps"></ol>
            <p class="small text-secondary">{t['how_validate']}</p>
            <div id="modal-done" class="small fw-bold mb-2" style="color:#28a745; display:none;">{t['mission_done']}</div>
            <input type="text" id="user-input" class="solid-input text-uppercase" placeholder="CODE">
            <button id="modal-validate-btn" onclick="window.app.validate()" class="btn-glass mb-2">{t['validate']}</button>
            <button onclick="window.app.closeModal()" class="btn btn-outline w-100">{t['close']}</button>
            <div id="feedback-msg" class="mt-3 small fw-bold text-center"></div>
        </div>
    </div>

    <!-- MODAL FINAL (ESTRELLA DORADA) -->
    <div id="ultimateModal" class="custom-modal">
        <div class="glass-panel" style="width: 90%; max-width: 400px; text-align: center; border: 4px solid #FFD700;">
            <i class="fa-solid fa-crown fa-4x mb-3" style="color: #FFD700; text-shadow: 0 4px 10px rgba(255,215,0,0.5);"></i>
            <h2 class="fw-bold text-dark">{t['legend_unlocked']}</h2>
            <h4 class="fw-bold text-danger mb-3">{t['org_top']}</h4>
            <p class="text-secondary small mb-4">{t['win_msg']}</p>
            <button onclick="document.getElementById('ultimateModal').classList.remove('show')" class="btn-glass" style="background:#FFD700; color:#000;">{t['amazing']}</button>
        </div>
    </div>

    <!-- MODAL CÓDIGO DE RECUPERACIÓN NUEVO (se muestra una vez) -->
    <div id="recoveryModal" class="custom-modal">
        <div class="glass-panel" style="width: 90%; max-width: 420px; text-align: center; border: 4px solid #4D79FF;">
            <h3 class="fw-bold text-dark">{t['recovery_new_title']}</h3>
            <div id="recovery-new-code" class="fw-bold text-dark my-3" style="font-size:1.8rem; letter-spacing:2px;">JO-XXXX-XXXX</div>
            <p class="text-secondary small mb-4">{t['recovery_new_warning']}</p>
            <button onclick="window.app.closeRecoveryModal()" class="btn-glass">{t['recovery_understood']}</button>
        </div>
    </div>

    {JS_CODE}
    {firebase_js}
</body>
</html>
"""
    return HTML_CODE
