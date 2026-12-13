import streamlit as st

# ==========================================================
# 6. HTML FINAL (VISTAS COMPLETAS)
# ==========================================================
def build_html_code(t, CSS_CODE, JS_CODE):
    HTML_CODE = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    {CSS_CODE}
</head>
<body>
    <!-- HEADER NATIVO CON ESPACIO PARA EL TEMPORIZADOR -->
    <div id="app-header" class="app-header">
        <button class="back-btn" onclick="window.app.nav('home')"><i class="fa-solid fa-chevron-left"></i></button>
        <div id="header-title" class="header-title">TITRE</div>
        <div id="escape-timer" style="font-weight:bold; color:#dc3545; font-size:1.2rem; display:none; margin-right:15px;"></div>
    </div>

    <!-- BOTONES SUPERIORES (DUA Y ZEN FIJOS) -->
    <div style="position:fixed; top:10px; right:10px; z-index:9999; display:flex; gap:10px;">
        <button class="btn-dua" onclick="window.app.toggleDUA()">👁️ DUA</button>
        <button class="btn-zen" onclick="window.app.toggleZen()">🧠 Zen</button>
    </div>

    <!-- CHATBOT FLOTANTE (COACH OLYMPIQUE) -->
    <div class="chatbot-toggle" onclick="window.app.toggleChat()">
        <i class="fa-solid fa-robot"></i>
    </div>
    <div id="chat-window" class="chat-window">
        <div class="chat-header">
            <span>🏅 Coach Olympique</span>
            <i class="fa-solid fa-xmark" style="cursor:pointer;" onclick="window.app.toggleChat()"></i>
        </div>
        <div id="chat-body" class="chat-body">
            <div class="chat-bubble bot-bubble">Bonjour ! Besoin d'un indice ? / ¿Necesitas una pista? / Need a hint?</div>
        </div>
        <div class="chat-footer">
            <input type="text" id="chat-input" class="chat-input" placeholder="Pose ta question..." onkeypress="if(event.key === 'Enter') window.app.sendChatMessage()">
            <button class="chat-send" onclick="window.app.sendChatMessage()"><i class="fa-solid fa-paper-plane"></i></button>
        </div>
    </div>

    <!-- PANTALLA LOGIN -->
    <section id="view-login" class="view active-view">
        <div class="glass-panel text-center mt-2">
            <h1 class="fw-bold" style="font-family: var(--font-head); font-size:2.5rem;">J.O. AVENIR</h1>
        </div>
        <div class="glass-panel mt-4">
            <h4 class="fw-bold">{t['create_athlete']}</h4>
            <div class="avatar-grid" id="sprite-container"></div>
            
            <!-- CONTENEDOR CON ALIAS (RGPD) -->
            <div class="d-flex gap-2 mb-3">
                <input type="text" id="player-name" class="solid-input mb-0" placeholder="{t['name_label']}">
                <button class="btn btn-dark" style="border-radius:10px;" onclick="window.app.generateAlias()">🎲 Alias</button>
            </div>
            
            <!-- Selector de Habilidades Restaurado -->
            <div class="trait-selector" id="trait-container"></div>
            <button class="btn-glass mt-2" onclick="window.app.saveProfile()">{t['enter_stadium']}</button>
        </div>
    </section>

    <!-- MENÚ PRINCIPAL (HOME) -->
    <section id="view-home" class="view">
        <div class="d-flex align-items-center justify-content-between mb-4 mt-2">
            <div>
                <h1 style="font-family: var(--font-head); font-weight: 900; font-size: 2rem; color: #222; margin:0;">J.O. AVENIR</h1>
                <div class="badge bg-warning text-dark fs-6 mt-1"><i class="fa-solid fa-star"></i> <span class="xp-counter">0</span> XP</div>
            </div>
            <div class="mini-avatar" style="font-size: 2.2rem; color: var(--primary); background: white; padding: 15px; border-radius: 50%; box-shadow: 0 4px 10px rgba(0,0,0,0.1);"></div>
        </div>

        <div class="glass-panel mb-4">
            <h6 class="fw-bold"><i class="fa-solid fa-earth-americas text-primary"></i> {t['global_impact']}</h6>
            <div class="progress" style="height: 15px; border-radius: 10px; background:#fff;">
                <div id="global-xp" class="progress-bar bg-success progress-bar-striped progress-bar-animated" style="width: 15%"></div>
            </div>
            <small class="text-secondary">{t['obj_comm']}</small>
        </div>

        <div class="row g-3 mb-4">
            <div class="col-6"><div class="home-btn" onclick="window.app.nav('profil')"><i class="fa-solid fa-user text-secondary mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['profil_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" style="background:#f0f4ff;" onclick="window.app.nav('missions')"><i class="fa-solid fa-route text-primary mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['missions_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" onclick="window.app.nav('games')"><i class="fa-solid fa-gamepad text-success mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['arcade_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" onclick="window.app.nav('map')"><i class="fa-solid fa-map-location-dot text-danger mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['map_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" onclick="window.app.nav('journal')"><i class="fa-solid fa-book-open text-info mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['journal_btn']}</h6></div></div>
            <div class="col-6"><div class="home-btn" style="background:#fff3e0;" onclick="window.app.nav('oscars')"><i class="fa-solid fa-award text-warning mb-2 fs-1"></i><h6 class="fw-bold mb-0">{t['oscars_btn']}</h6></div></div>
        </div>
    </section>

    <!-- SECCIÓN PERFIL Y CÓDIGOS -->
    <section id="view-profil" class="view">
        <div class="glass-panel mt-4">
            <h6 class="fw-bold"><i class="fa-solid fa-user text-info"></i> {t['personal_impact']}</h6>
            <div class="progress" style="height: 15px; border-radius: 10px; background:#fff;">
                <div id="personal-xp" class="progress-bar bg-info progress-bar-striped progress-bar-animated" style="width: 0%"></div>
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
    </section>

    <!-- SECCIÓN RUTA DE MISIONES CON EL BOTÓN DEL TEMPORIZADOR -->
    <section id="view-missions" class="view">
        <div class="text-center mb-3">
            <!-- El profesor decide los minutos en la pestaña admin de python y se inyectan aquí -->
            <button id="start-timer-btn" class="btn btn-danger fw-bold" style="border-radius:20px; box-shadow: 0 4px 10px rgba(220,53,69,0.3);" onclick="window.app.startTimer()">▶️ Lancer Chrono ({st.session_state.timer_min} min)</button>
        </div>
        <div id="path-container" class="path-container"></div>
    </section>

    <!-- SECCIÓN ARCADE (CON FEEDBACK) -->
    <section id="view-games" class="view">
        <div id="game-menu" class="row g-2">
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('num')" style="cursor:pointer;"><i class="fa-solid fa-calculator fa-2x text-primary mb-2"></i><br><h6 class="mb-0 fw-bold small">NOMBRES</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('fut')" style="cursor:pointer;"><i class="fa-solid fa-rocket fa-2x text-warning mb-2"></i><br><h6 class="mb-0 fw-bold small">FUTUR</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('part')" style="cursor:pointer;"><i class="fa-solid fa-pizza-slice fa-2x text-danger mb-2"></i><br><h6 class="mb-0 fw-bold small">PARTITIFS</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('sport')" style="cursor:pointer;"><i class="fa-solid fa-person-running fa-2x text-success mb-2"></i><br><h6 class="mb-0 fw-bold small">SPORT</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('imp')" style="cursor:pointer;"><i class="fa-solid fa-bullhorn fa-2x text-info mb-2"></i><br><h6 class="mb-0 fw-bold small">IMPÉRATIF</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('odd')" style="cursor:pointer;"><i class="fa-solid fa-earth-europe fa-2x text-primary mb-2"></i><br><h6 class="mb-0 fw-bold small">QUIZ ODD</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('bio')" style="cursor:pointer;"><i class="fa-solid fa-leaf fa-2x text-success mb-2"></i><br><h6 class="mb-0 fw-bold small">SVT</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('geo')" style="cursor:pointer;"><i class="fa-solid fa-globe fa-2x text-info mb-2"></i><br><h6 class="mb-0 fw-bold small">GÉO</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('math')" style="cursor:pointer;"><i class="fa-solid fa-square-root-variable fa-2x text-secondary mb-2"></i><br><h6 class="mb-0 fw-bold small">MATHS</h6></div></div>
            <div class="col-6"><div class="glass-panel p-3 mb-2 text-center" onclick="window.app.startGame('fra')" style="cursor:pointer;"><i class="fa-solid fa-comment-dots fa-2x text-danger mb-2"></i><br><h6 class="mb-0 fw-bold small">FRANÇAIS</h6></div></div>
        </div>
        
        <div id="game-interface" style="display:none;">
            <div class="glass-panel">
                <div class="d-flex justify-content-center align-items-center mb-3">
                    <h5 id="game-question" class="fw-bold mb-0 text-center">...</h5>
                    <button class="tts-btn" onclick="window.app.speakQuestion()" style="background:none; border:none; font-size:1.5rem; margin-left:10px;">🔊</button>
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
            <div class="map-container mt-3">
                 <iframe class="map-frame" src="https://maps.google.com/maps?q=38.9763185,-3.9443803&t=k&z=19&ie=UTF8&iwloc=&output=embed" frameborder="0"></iframe>
                 <div class="map-overlay" ondrop="window.app.drop(event)" ondragover="window.app.allowDrop(event)">
                    <div id="pin1" class="map-pin pin-pulse" draggable="true" ondragstart="window.app.drag(event)" style="top: 10%; left: 10%; background:#FFD93D;">🚀</div>
                    <div id="pin2" class="map-pin" draggable="true" ondragstart="window.app.drag(event)" style="top: 10%; left: 30%; background:#FF6B6B;">🏁</div>
                    <div id="pin3" class="map-pin" draggable="true" ondragstart="window.app.drag(event)" style="top: 10%; left: 50%; background:#4D79FF;">🍎</div>
                    <div id="pin4" class="map-pin" draggable="true" ondragstart="window.app.drag(event)" style="top: 10%; left: 70%; background:#28a745;">♻️</div>
                    <div id="pin5" class="map-pin" draggable="true" ondragstart="window.app.drag(event)" style="top: 30%; left: 10%; background:#17a2b8;">💧</div>
                    <div id="pin6" class="map-pin" draggable="true" ondragstart="window.app.drag(event)" style="top: 30%; left: 30%; background:#e83e8c;">🏥</div>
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
                <div class="mood-btn" onclick="window.app.selectMood(this, '🤩')">🤩</div>
                <div class="mood-btn" onclick="window.app.selectMood(this, '🙂')">🙂</div>
                <div class="mood-btn" onclick="window.app.selectMood(this, '😐')">😐</div>
                <div class="mood-btn" onclick="window.app.selectMood(this, '🥱')">🥱</div>
            </div>
            <input type="hidden" id="selected-mood">
            <textarea id="journal-text" class="solid-textarea mt-2" rows="2" placeholder="{t['reflection']}"></textarea>
            <button onclick="window.app.saveJournal()" class="btn-glass mt-2">{t['post']}</button>
            <button onclick="window.app.downloadPortfolio()" class="btn-glass mt-2" style="background:#28a745;"><i class="fa-solid fa-file-pdf"></i> Télécharger Portfolio (PDF)</button>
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
        <div id="dock-home" class="dock-item" onclick="window.app.nav('home')">
            <i class="fa-solid fa-house"></i><span>ACCUEIL</span>
        </div>
        <div id="dock-missions" class="dock-item" onclick="window.app.nav('missions')">
            <i class="fa-solid fa-route"></i><span>MISSIONS</span>
        </div>
        <div id="dock-games" class="dock-item" onclick="window.app.nav('games')">
            <i class="fa-solid fa-gamepad"></i><span>ARCADE</span>
        </div>
        <div id="dock-profil" class="dock-item" onclick="window.app.nav('profil')">
            <i class="fa-solid fa-user"></i><span>PROFIL</span>
        </div>
    </div>

    <!-- MODAL MISIONES -->
    <div id="customModal" class="custom-modal">
        <div class="glass-panel" style="width: 90%; max-width: 400px; text-align: center;">
            <h4 id="modal-title" class="fw-bold mb-2">...</h4>
            <div class="badge bg-warning text-dark mb-2" id="modal-odd">ODD</div>
            <p id="modal-desc" class="text-secondary small mb-4">...</p>
            <input type="text" id="user-input" class="solid-input text-uppercase" placeholder="CODE">
            <button onclick="window.app.validate()" class="btn-glass mb-2">{t['validate']}</button>
            <button onclick="window.app.closeModal()" class="btn btn-outline">{t['close']}</button>
            <div id="feedback-msg" class="mt-3 small fw-bold"></div>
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

    {JS_CODE}
</body>
</html>
"""
    return HTML_CODE
