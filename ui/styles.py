# ==========================================================
# 4. CSS (APP NATIVA, DUA Y CHATBOT)
# ==========================================================
CSS_CODE = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;700&family=Montserrat:wght@800&display=swap');
    :root { --primary: #0066CC; --accent: #FFB100; --font-head: 'Montserrat', sans-serif; --font-body: 'Poppins', sans-serif; }
    body { background-color: #1b3a6b; background-image: linear-gradient(160deg, rgba(0,102,204,0.55), rgba(255,177,0,0.35)), url('https://images.unsplash.com/photo-1533107862482-0e6974b06ec4?q=80&w=2574&auto=format&fit=crop'); background-size: cover; background-attachment: fixed; color: #111; font-family: var(--font-body); margin: 0; padding-bottom: 90px; padding-top: 60px; overflow-x: hidden;}
    
    /* MODO ZEN */
    body.mode-zen { background-image: none !important; background-color: #FDF6E3 !important; font-family: 'Comic Sans MS', sans-serif !important; }
    body.mode-zen .glass-panel, body.mode-zen .chat-window { box-shadow: none !important; border: 2px solid #ccc !important; background-color: #fff !important; backdrop-filter: none; }
    
    /* MODO DUA (ACCESIBILIDAD DISLEXIA & CONTRASTE) */
    body.mode-dua * { font-family: 'Comic Sans MS', 'OpenDyslexic', sans-serif !important; letter-spacing: 0.1em !important; line-height: 1.6 !important; font-size: 105%; }
    body.mode-dua .glass-panel, body.mode-dua .chat-window { background: #ffffff !important; border: 3px solid #000000 !important; color: #000000 !important; box-shadow: none !important; backdrop-filter: none !important; }
    body.mode-dua .btn-glass { background: #000000 !important; border: 3px solid #FFB100 !important; color: #FFB100 !important; }
    
    /* BOTONES FLOTANTES SUPERIORES (ZEN Y DUA) */
    .btn-zen { background: #FFB100; color: black; border: 2px solid white; padding: 8px 15px; border-radius: 20px; font-weight: bold; cursor: pointer; box-shadow: 0 4px 10px rgba(0,0,0,0.2); transition: 0.2s;}
    .btn-dua { background: #0066CC; color: white; border: 2px solid white; padding: 8px 15px; border-radius: 20px; font-weight: bold; cursor: pointer; box-shadow: 0 4px 10px rgba(0,0,0,0.2); transition: 0.2s;}
    .btn-zen:active, .btn-dua:active { transform: scale(0.95); }

    .app-header { position: fixed; top: 0; left: 0; width: 100%; height: 60px; background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); display: flex; align-items: center; padding: 0 15px; z-index: 2000; box-shadow: 0 2px 15px rgba(0,0,0,0.1); transition: transform 0.3s; transform: translateY(-100%); }
    .app-header.visible { transform: translateY(0); }
    .back-btn { font-size: 1.5rem; color: var(--primary); cursor: pointer; border: none; background: transparent; padding: 10px; }
    .header-title { flex-grow: 1; text-align: center; font-weight: 800; font-family: var(--font-head); margin-right: 20px; text-transform: uppercase; color: #222;}

    .glass-panel { background: rgba(255, 255, 255, 0.85); backdrop-filter: blur(12px); border-radius: 20px; padding: 20px; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2); margin-bottom: 20px; }
    
    .view { display: none; padding: 20px; min-height: 100vh; animation: slideIn 0.4s ease-out; }
    .active-view { display: block; }
    @keyframes slideIn { from { opacity: 0; transform: translateX(20px); } to { opacity: 1; transform: translateX(0); } }

    .btn-glass { background: rgba(0, 102, 204, 0.9); color: white; border: none; border-radius: 12px; padding: 12px 20px; font-weight: bold; width: 100%; transition: 0.2s; box-shadow: 0 4px 0 #004c99; margin-top: 10px;}
    .btn-glass:active { transform: translateY(4px); box-shadow: none; }
    .solid-input, .solid-textarea { background-color: #f8f9fa; border: 2px solid #ddd; padding: 12px; border-radius: 10px; width: 100%; font-family: var(--font-body); text-align: center; margin-bottom:10px;}
    .home-btn { background-color: white; border: none; border-radius: 18px; padding: 15px 5px; text-align: center; cursor: pointer; display: flex; flex-direction: column; align-items: center; box-shadow: 0 4px 10px rgba(0,0,0,0.1); transition: transform 0.2s; }
    .home-btn:hover { transform: scale(1.05); }

    .feedback-box { border-radius: 10px; padding: 15px; margin-top: 15px; display: none; animation: fadeIn 0.3s; text-align: center;}
    .feedback-box.correct { background: #d4edda; border: 2px solid #28a745; color: #155724; display: block; }
    .feedback-box.incorrect { background: #f8d7da; border: 2px solid #dc3545; color: #721c24; display: block; }
    .game-opt { background: #f0f0f0; padding: 15px; margin-bottom: 10px; border-radius: 8px; cursor: pointer; text-align: center; font-weight: bold; transition: 0.2s; border: 2px solid transparent;}
    .game-opt:hover { background: #e2e2e2; }
    .game-opt.disabled { pointer-events: none; opacity: 0.6; }

    .path-container { display: flex; flex-direction: column; align-items: center; position: relative; padding: 20px 0; }
    .path-container::before { content: ''; position: absolute; width: 6px; background: rgba(255,255,255,0.8); top: 0; bottom: 0; left: 50%; transform: translateX(-50%); z-index: 0; }
    .mission-node { position: relative; z-index: 1; width: 85%; background: white; border-radius: 20px; padding: 15px; display: flex; align-items: center; box-shadow: 0 5px 15px rgba(0,0,0,0.2); margin-bottom: 30px; border: 4px solid transparent; cursor: pointer; }
    .mission-node.left { align-self: flex-start; margin-right: 10%; }
    .mission-node.right { align-self: flex-end; margin-left: 10%; flex-direction: row-reverse; text-align: right; }
    .mission-node.locked { background: rgba(220,220,220,0.9); opacity: 0.9; }
    .mission-node.active { border-color: var(--primary); animation: pulse 2s infinite; }
    .mission-node.completed { border-color: #00b894; background: #f0fff4; }
    .node-icon { width: 60px; height: 60px; background: #eee; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; margin: 0 15px; }
    .completed .node-icon { background: #00b894; color: white; }
    .active .node-icon { background: var(--primary); color: white; }
    @keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(0, 102, 204, 0.4); } 70% { box-shadow: 0 0 0 15px rgba(0, 102, 204, 0); } 100% { box-shadow: 0 0 0 0 rgba(0, 102, 204, 0); } }
    
    .avatar-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-bottom: 20px; }
    .avatar-item { background: white; border: 2px solid #ccc; border-radius: 10px; padding: 12px; text-align: center; cursor: pointer; font-size: 1.5rem; }
    .avatar-item.selected { border-color: var(--primary); border-width: 4px; transform: scale(1.1); }
    .avatar-item.locked { background: #444; border-color: #222; color: #777; }
    .avatar-item.unlocked { background: #FFD700; border-color: #b8860b; color: #222; box-shadow: 0 0 10px rgba(255,215,0,0.5); }
    
    .trait-selector { display: flex; overflow-x: auto; padding-bottom: 10px; gap: 8px; justify-content: center; margin-bottom: 15px; }
    .trait-tag { background: white; border: 2px solid #ccc; color: #333; padding: 8px 15px; border-radius: 20px; white-space: nowrap; cursor: pointer; font-size: 0.9rem; }
    .trait-tag.selected { background: var(--accent); color: black; font-weight: 800; border-color: #e6a000; transform: scale(1.05); }

    .progress-bar-bg { background: #e9ecef; height: 20px; border-radius: 10px; overflow: hidden; margin-top: 8px; border: 1px solid #ccc;}
    .fill-global { background: linear-gradient(90deg, #FFD93D, #FF6B6B); height: 100%; width: 0%; transition: width 1s ease-out; }
    .fill-personal { background: linear-gradient(90deg, #00d2ff, #3a7bd5); height: 100%; width: 0%; transition: width 1s ease-out; }
    .xp-badge { background: var(--accent); color: #000; font-weight: 900; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem; border: 2px solid #fff; display: inline-block;}
    
    .mood-btn { font-size: 2.5rem; background: #fff; border: 2px solid #eee; border-radius: 12px; padding: 5px; cursor: pointer; flex: 1; text-align: center; margin: 0 3px; }
    .mood-btn.selected { background: #e6f0ff; border-color: var(--primary); transform: scale(1.1); }
    .custom-file-input { width: 100%; padding: 10px; background: #222; color: white; border-radius: 8px; cursor: pointer; margin-bottom: 10px; }
    .map-container { position: relative; width: 100%; height: 650px; background: #eee; border-radius: 15px; overflow: hidden; border: 4px solid white; box-shadow: 0 5px 25px rgba(0,0,0,0.3); display: flex; justify-content: center; align-items: center; }
    .map-frame { width: 150%; height: 150%; border: 0; pointer-events: none; transform: rotate(90deg); flex-shrink: 0; filter: contrast(1.1) saturate(1.1); }
    .map-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 5; }
    .map-pin { position: absolute; width: 55px; height: 55px; background: var(--accent); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #000; font-weight: 900; cursor: grab; border: 3px solid #fff; box-shadow: 0 6px 12px rgba(0,0,0,0.5); font-size: 1.8rem; z-index: 10; transform: translate(-50%, -50%); transition: transform 0.1s; }
    
    .custom-modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.8); z-index: 2000; justify-content: center; align-items: center; }
    .custom-modal.show { display: flex; }
    #golden-star { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-size: 4rem; text-shadow: 0 0 20px #FFD700; cursor: pointer; z-index: 100; display: none; }
    
    .medal-box { display: flex; gap: 10px; margin-top: 10px; }
    .medal { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.2rem; background: #eee; color: #aaa; border: 2px solid #ccc; transition: 0.3s; }
    .medal.unlocked.bronze { background: #cd7f32; color: white; border-color: #8c5622; box-shadow: 0 0 10px rgba(205,127,50,0.5); }
    .medal.unlocked.silver { background: #c0c0c0; color: white; border-color: #888; box-shadow: 0 0 10px rgba(192,192,192,0.5); }
    .medal.unlocked.gold { background: #ffd700; color: white; border-color: #b8860b; box-shadow: 0 0 15px rgba(255,215,0,0.8); }

    /* CHATBOT PEDAGÓGICO (COACH) */
    .chatbot-toggle { position: fixed; bottom: 80px; right: 20px; width: 60px; height: 60px; background: var(--primary); border-radius: 50%; display: flex; justify-content: center; align-items: center; font-size: 1.8rem; color: white; box-shadow: 0 4px 15px rgba(0,0,0,0.3); cursor: pointer; z-index: 2500; transition: 0.3s; border: 2px solid white; }
    .chatbot-toggle:hover { transform: scale(1.1); }
    .chat-window { position: fixed; bottom: 150px; right: 20px; width: 320px; max-width: 90vw; background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); border: 1px solid rgba(0,0,0,0.1); z-index: 2499; display: none; flex-direction: column; overflow: hidden; animation: slideUp 0.3s ease-out; }
    .chat-window.show { display: flex; }
    .chat-header { background: var(--primary); color: white; padding: 12px; font-weight: bold; font-family: var(--font-head); display: flex; justify-content: space-between; align-items: center; }
    .chat-body { padding: 15px; height: 250px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; background: #f8f9fa; }
    .chat-bubble { padding: 10px 15px; border-radius: 15px; font-size: 0.9rem; max-width: 85%; }
    .bot-bubble { background: #e9ecef; color: #111; align-self: flex-start; border-bottom-left-radius: 0; }
    .user-bubble { background: var(--primary); color: white; align-self: flex-end; border-bottom-right-radius: 0; }
    .chat-footer { padding: 10px; background: white; border-top: 1px solid #ddd; display: flex; gap: 5px; }
    .chat-input { flex-grow: 1; border: 1px solid #ccc; border-radius: 20px; padding: 8px 15px; outline: none; }
    .chat-send { background: var(--accent); border: none; border-radius: 50%; width: 40px; height: 40px; color: black; font-weight: bold; cursor: pointer; }
    @keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

    /* DOCK MENÚ INFERIOR */
    .dock-nav { position: fixed; bottom: 0; left: 0; width: 100%; background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(15px); border-top: 1px solid rgba(0,0,0,0.1); display: flex; justify-content: space-around; padding: 12px 0; z-index: 2000; box-shadow: 0 -5px 20px rgba(0,0,0,0.05); padding-bottom: calc(12px + env(safe-area-inset-bottom)); }
    .dock-item { font-size: 1.5rem; color: #aaa; cursor: pointer; transition: 0.2s; display: flex; flex-direction: column; align-items: center; gap: 4px;}
    .dock-item span { font-size: 0.6rem; font-weight: bold; font-family: var(--font-head); }
    .dock-item.active { color: var(--primary); transform: translateY(-3px); }

    /* === MEJORAS: accesibilidad, altavoces, misiones, avisos === */
    :focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
    .speak-btn { background: #fff; border: 2px solid var(--primary); border-radius: 50%; width: 38px; height: 38px; min-width: 38px; font-size: 1rem; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; }
    .speak-btn:active { transform: scale(0.92); }
    .game-opt { display: flex; align-items: center; gap: 10px; justify-content: space-between; }
    .game-opt .opt-text { flex-grow: 1; }
    .mission-steps { text-align: left; margin: 0 0 12px 0; padding-left: 22px; }
    .mission-steps li { margin-bottom: 6px; }
    .mission-card-desc { display: block; margin-top: 4px; }
    .avatar-item { position: relative; }
    .avatar-item.locked { filter: grayscale(1); opacity: 0.75; }
    .avatar-item .lock-badge { position: absolute; top: -6px; right: -6px; font-size: 0.85rem; background: #222; color: #FFD700; border-radius: 50%; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; }
    .avatar-item.special-unlocked { background: linear-gradient(145deg, #fff3b0, #FFD700); border-color: #b8860b; box-shadow: 0 0 12px rgba(255,215,0,0.7); }
    #error-toast { position: fixed; left: 50%; bottom: 95px; transform: translateX(-50%); background: #333; color: #fff; padding: 10px 18px; border-radius: 20px; z-index: 3000; display: none; font-size: 0.85rem; box-shadow: 0 4px 15px rgba(0,0,0,0.4); max-width: 90vw; text-align: center; }
    #cloud-status { position: fixed; left: 10px; bottom: 80px; background: rgba(255,255,255,0.92); color: #222; padding: 6px 12px; border-radius: 16px; z-index: 2400; font-size: 0.75rem; font-weight: bold; box-shadow: 0 2px 8px rgba(0,0,0,0.25); max-width: 70vw; }
    .map-pin { touch-action: none; user-select: none; -webkit-user-select: none; }
    .map-pin.dragging { transform: translate(-50%, -50%) scale(1.15); z-index: 20; }
    #golden-star { background: none; border: none; }
    .student-chip { display: inline-block; background: #fff; border: 2px solid var(--primary); color: #111; border-radius: 18px; padding: 6px 14px; margin: 3px; cursor: pointer; font-weight: bold; }
    .timer-controls { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; }
    /* Utilidades mínimas de reserva si el CDN de Bootstrap falla */
    .d-flex{display:flex}.gap-2{gap:.5rem}.mb-0{margin-bottom:0}.mb-2{margin-bottom:.5rem}.mb-3{margin-bottom:1rem}.mb-4{margin-bottom:1.5rem}
    .mt-1{margin-top:.25rem}.mt-2{margin-top:.5rem}.mt-3{margin-top:1rem}.mt-4{margin-top:1.5rem}
    .text-center{text-align:center}.fw-bold{font-weight:700}.small{font-size:.875em}
    .text-secondary{color:#6c757d}.text-dark{color:#212529}.text-white{color:#fff}
    .row{display:flex;flex-wrap:wrap}.col-6{width:50%;padding:0 4px;box-sizing:border-box}.col-4{width:33.333%;box-sizing:border-box}
    .badge{display:inline-block;padding:.35em .65em;border-radius:.375rem;font-weight:700}
    .bg-warning{background:#ffc107}.bg-success{background:#198754}.text-dark{color:#212529}
    .progress{display:flex;height:1rem;background:#e9ecef;border-radius:.375rem;overflow:hidden}
    .progress-bar{height:100%;transition:width .6s ease}
    .btn{display:inline-block;padding:.375rem .75rem;border-radius:.375rem;border:1px solid transparent;cursor:pointer;font-weight:600}
    .btn-dark{background:#212529;color:#fff}.btn-danger{background:#dc3545;color:#fff}.btn-warning{background:#ffc107;color:#000}
    .btn-outline{background:transparent;border-color:#6c757d;color:#333}.w-100{width:100%}
    .justify-content-between{justify-content:space-between}.justify-content-center{justify-content:center}
    .align-items-center{align-items:center}.g-3{gap:1rem}.g-2{gap:.5rem}.g-1{gap:.25rem}
    .p-3{padding:1rem}.fs-1{font-size:2.5rem}.fs-6{font-size:1rem}
</style>
"""
