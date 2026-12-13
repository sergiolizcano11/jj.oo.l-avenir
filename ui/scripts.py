import streamlit as st

# ==========================================================
# 5. JAVASCRIPT LOGIC (INCLUYE CHATBOT, DOCK, ERROR HANDLER, DUA Y TIMER)
# ==========================================================
def build_js_code(t):
    JS_CODE = f"""
<script src="https://unpkg.com/@lottiefiles/lottie-player@latest/dist/lottie-player.js"></script>
<!-- Librería para generar el PDF del Portfolio directamente desde el navegador -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
<script>
    const MAX_INDIVIDUAL_XP = 600; 

    window.app = {{
        currentChapter: {st.session_state.chapter},
        data: {{ user: {{ sprite: "", name: "", trait: "", xp: 0, usedCodes: [] }}, missions: [], journal: [] }},
        
        // --- 🛡️ CAZADOR DE ERRORES GLOBAL SILENCIOSO ---
        setupErrorHandling: () => {{
            window.onerror = function(message, source, lineno, colno, error) {{
                console.error("🚨 Fallo detectado (Capturado y silenciado para UX):", message, "en ligne", lineno);
                return true; 
            }};
            window.onunhandledrejection = function(event) {{
                console.error("🚨 Promesa fallida (Capturada):", event.reason);
            }};
        }},

        init: () => {{
            window.app.setupErrorHandling();

            // Cargar preferencias DUA/Zen
            if(localStorage.getItem('jo_avenir_zen') === 'true') document.body.classList.add('mode-zen');
            if(localStorage.getItem('jo_avenir_dua') === 'true') document.body.classList.add('mode-dua');

            window.app.data.missions = [
                {{ id: 1, title: "{t['m1_title']}", desc: "{t['m1_desc']}", icon: "fa-coins", completed: false }},
                {{ id: 2, title: "{t['m2_title']}", desc: "{t['m2_desc']}", icon: "fa-users", completed: false }},
                {{ id: 3, title: "{t['m3_title']}", desc: "{t['m3_desc']}", icon: "fa-recycle", completed: false }},
                {{ id: 4, title: "{t['m4_title']}", desc: "{t['m4_desc']}", icon: "fa-scale-balanced", completed: false }},
                {{ id: 5, title: "{t['m5_title']}", desc: "{t['m5_desc']}", icon: "fa-apple-whole", completed: false }},
                {{ id: 6, title: "{t['m6_title']}", desc: "{t['m6_desc']}", icon: "fa-map", completed: false }}
            ];

            try {{
                const localData = localStorage.getItem("jo_avenir_2026");
                if (localData) window.app.data = JSON.parse(localData);
            }} catch (error) {{
                console.warn("Parse error:", error);
                try {{ localStorage.removeItem("jo_avenir_2026"); }} catch(e) {{}}
            }}

            window.app.renderAvatars();
            
            // PROGRAMACIÓN DEFENSIVA: Evitar choque si falta contenedor
            const tCont = document.getElementById('trait-container');
            if (tCont) {{
                tCont.innerHTML = "";
                const TRAITS = ["{t['traits'][0]}", "{t['traits'][1]}", "{t['traits'][2]}", "{t['traits'][3]}", "{t['traits'][4]}"];
                TRAITS.forEach(t => {{
                    const span = document.createElement('span'); 
                    span.className = "trait-tag";
                    if(window.app.data.user.trait === t) span.classList.add('selected');
                    span.innerText = t;
                    span.onclick = function() {{
                        document.querySelectorAll('.trait-tag').forEach(el => el.classList.remove('selected'));
                        this.classList.add('selected');
                        window.app.data.user.trait = t;
                    }};
                    tCont.appendChild(span);
                }});
            }}

            window.app.updateUI();
            
            if (window.app.data.user.name && window.app.data.user.name !== "") {{
                const nameField = document.getElementById('player-name');
                if(nameField) nameField.value = window.app.data.user.name;
                window.app.nav('home', false);
            }} else {{
                window.app.nav('login', false);
            }}
        }},

        saveData: () => {{
            try {{ localStorage.setItem("jo_avenir_2026", JSON.stringify(window.app.data)); }} catch(e) {{}}
            window.app.updateUI();
        }},

        addXP: (amount) => {{ window.app.data.user.xp += amount; window.app.saveData(); }},

        // --- 🎲 GENERADOR DE ALIAS (RGPD) ---
        generateAlias: () => {{
            const adjs = ["Rapide", "Astucieux", "Vaillant", "Féroce", "Céleste", "Habile", "Intrépide", "Silencieux"];
            const nouns = ["Tigre", "Renard", "Dragon", "Aigle", "Loup", "Ours", "Faucon", "Panthère"];
            const res = nouns[Math.floor(Math.random() * nouns.length)] + " " + adjs[Math.floor(Math.random() * adjs.length)];
            const nameField = document.getElementById('player-name');
            if (nameField) nameField.value = res;
        }},

        nav: (view, pushToHistory = true) => {{
            document.querySelectorAll('.view').forEach(v => v.classList.remove('active-view'));
            const targetView = document.getElementById('view-' + view);
            if(targetView) targetView.classList.add('active-view');
            
            const header = document.getElementById('app-header');
            const title = document.getElementById('header-title');
            
            if(header && title) {{
                if(view === 'login' || view === 'home') {{
                    header.classList.remove('visible');
                }} else {{
                    header.classList.add('visible');
                    const titles = {{
                        'profil': "{t['profil_btn']}", 'missions': "{t['progression']}",
                        'map': "{t['campus_map']}", 'journal': "{t['journal_title']}",
                        'games': "{t['arcade_title']}", 'oscars': "{t['oscars_title']}"
                    }};
                    title.innerText = titles[view] || "J.O. AVENIR";
                }}
            }}

            // GESTIÓN DEL DOCK MENÚ (Barra Inferior)
            const dock = document.getElementById('app-dock');
            if (dock) {{
                if (view === 'login') {{
                    dock.style.display = 'none';
                }} else {{
                    dock.style.display = 'flex';
                    document.querySelectorAll('.dock-item').forEach(i => i.classList.remove('active'));
                    const activeDock = document.getElementById('dock-' + view);
                    if (activeDock) activeDock.classList.add('active');
                }}
            }}

            // CONEXIÓN CON EL BOTÓN "ATRÁS" DEL MÓVIL
            if (pushToHistory) {{
                history.pushState({{ view: view }}, "", "#" + view);
            }}

            if(view === 'missions') window.app.renderPath();
        }},

        renderAvatars: () => {{
            const grid = document.getElementById('sprite-container');
            if(!grid) return;
            grid.innerHTML = "";
            const SPRITES = ["fa-dragon", "fa-robot", "fa-bolt", "fa-leaf", "fa-meteor"];
            SPRITES.forEach(icon => {{
                const div = document.createElement('div'); div.className = "avatar-item";
                if(window.app.data.user.sprite === icon) div.classList.add('selected');
                div.innerHTML = `<i class="fa-solid ${{icon}}"></i>`;
                div.onclick = function() {{
                    document.querySelectorAll('.avatar-item').forEach(el => el.classList.remove('selected'));
                    this.classList.add('selected'); window.app.data.user.sprite = icon;
                }};
                grid.appendChild(div);
            }});
        }},

        updateUI: () => {{
            const xp = window.app.data.user.xp || 0;
            document.querySelectorAll('.xp-counter').forEach(el => el.innerText = xp);
            if(window.app.data.user.sprite) {{
                document.querySelectorAll('.mini-avatar').forEach(el => el.innerHTML = `<i class="fa-solid ${{window.app.data.user.sprite}}"></i>`);
            }}
            
            const mb = document.getElementById('m-bronze'); if(mb && xp >= 100) mb.classList.add('unlocked', 'bronze');
            const ms = document.getElementById('m-silver'); if(ms && xp >= 300) ms.classList.add('unlocked', 'silver');
            const mg = document.getElementById('m-gold'); if(mg && xp >= 500) mg.classList.add('unlocked', 'gold');
            
            let globalPct = Math.min((xp / 1000) * 100, 100);
            const gb = document.querySelector('.fill-global'); if(gb) gb.style.width = globalPct + "%";
            
            let personalPct = Math.min((xp / MAX_INDIVIDUAL_XP) * 100, 100);
            const pb = document.getElementById('personal-xp'); if(pb) pb.style.width = personalPct + "%";
            
            const gs = document.getElementById('golden-star'); if(gs && globalPct >= 100) gs.style.display = 'block';
        }},

        saveProfile: () => {{
            const nameField = document.getElementById('player-name');
            if(!nameField) return;
            const name = nameField.value;
            if(!window.app.data.user.sprite || !name || !window.app.data.user.trait) {{
                return alert("{t['alert_profile']}");
            }}
            window.app.data.user.name = name;
            window.app.saveData();
            window.app.nav('home');
        }},

        renderPath: () => {{
            const container = document.getElementById('path-container'); 
            if(!container) return;
            container.innerHTML = "";
            window.app.data.missions.forEach((m, idx) => {{
                const isLeft = idx % 2 === 0; const reqChapter = idx + 1;
                let statusClass = m.completed ? 'completed' : ''; let iconClass = m.completed ? 'fa-check' : m.icon;
                
                if (window.app.currentChapter < reqChapter) {{ statusClass = 'locked'; iconClass = 'fa-lock'; }} 
                else if (!m.completed && (idx === 0 || window.app.data.missions[idx-1].completed)) {{ statusClass = 'active'; }}
                
                container.innerHTML += `
                <div class="mission-node ${{isLeft ? 'left' : 'right'}} ${{statusClass}}" onclick="window.app.openModal(${{m.id}}, '${{statusClass}}')">
                    <div class="node-icon"><i class="fa-solid ${{iconClass}}"></i></div>
                    <div><h5 class="mb-0 fw-bold">${{m.title}}</h5><small class="text-secondary">${{statusClass==='locked' ? "{t['locked_chap']} "+reqChapter : m.desc}}</small></div>
                </div>`;
            }});
        }},

        openModal: (id, status) => {{
            if(status === 'locked' || status === 'completed') return;
            window.app.currentId = id; 
            const m = window.app.data.missions.find(x => x.id === id);
            document.getElementById('modal-title').innerText = m.title; 
            document.getElementById('modal-desc').innerText = m.desc; 
            document.getElementById('modal-odd').innerText = m.odd;
            document.getElementById('user-input').value = ""; 
            document.getElementById('feedback-msg').innerText = ""; 
            document.getElementById('customModal').classList.add('show');
        }},

        closeModal: () => {{ document.getElementById('customModal').classList.remove('show'); }},

        validate: () => {{
            const inp = document.getElementById('user-input').value.trim().toUpperCase(); 
            const hashedInp = btoa(inp); 
            const m = window.app.data.missions.find(x => x.id === window.app.currentId);
            if(hashedInp === m.code) {{
                m.completed = true; 
                document.getElementById('feedback-msg').innerText = "{t['validated_xp']}"; 
                document.getElementById('feedback-msg').style.color = "#28a745"; 
                window.app.addXP(100);
                setTimeout(() => {{ window.app.closeModal(); window.app.renderPath(); }}, 1200);
            }} else {{
                document.getElementById('feedback-msg').innerText = "{t['incorrect']}"; 
                document.getElementById('feedback-msg').style.color = "#dc3545";
            }}
        }},

        // === ARCADE FULL 10 CATEGORIES ===
        startGame: (t) => {{
            const QUIZ = {{
                num: [
                    {{ q: "10 stylos = 20€. 1 stylo = ?", a: ["2€", "5€", "1€"], c: 0, f: "20 divisé par 10 fait 2. Un stylo coûte 2€." }},
                    {{ q: "90 + 9 = ?", a: ["99", "89", "19"], c: 0, f: "Quatre-vingt-dix (90) plus neuf (9) = Quatre-vingt-dix-neuf (99)." }},
                    {{ q: "La moitié de 50 ?", a: ["25", "20", "30"], c: 0, f: "50 divisé par 2 est égal à 25." }}
                ],
                fut: [
                    {{ q: "Demain je ___ (manger)", a: ["mangerai", "mangerais", "mange"], c: 0, f: "Le futur simple avec 'je' se termine toujours par -ai." }},
                    {{ q: "Nous ___ (finir)", a: ["finirons", "finissons", "finiront"], c: 0, f: "Au futur, la terminaison pour 'Nous' est -ons." }},
                    {{ q: "Ils ___ (aller)", a: ["iront", "allent", "allons"], c: 0, f: "Le verbe 'aller' est irrégulier. Son radical au futur est 'ir-'." }}
                ],
                part: [
                    {{ q: "Je veux ___ eau", a: ["de l'", "du", "de la"], c: 0, f: "Devant une voyelle ou un 'h' muet, on utilise 'de l''." }},
                    {{ q: "Il mange ___ pain", a: ["du", "de la", "des"], c: 0, f: "Pain est masculin singulier, on utilise donc 'du'." }},
                    {{ q: "Elle boit ___ limonade", a: ["de la", "du", "des"], c: 0, f: "Limonade est féminin, on utilise 'de la'." }}
                ],
                sport: [
                    {{ q: "Le sport dans l'eau ?", a: ["Natation", "Judo", "Tennis"], c: 0, f: "La natation se pratique dans une piscine ou en eau libre." }},
                    {{ q: "Pour courir il faut des...", a: ["Baskets", "Gants", "Lunettes"], c: 0, f: "Les baskets (chaussures de sport) sont essentielles pour courir." }},
                    {{ q: "Le Tour de France est une course de...", a: ["Cyclisme", "Natation", "Athlétisme"], c: 0, f: "C'est la course cycliste la plus célèbre au monde." }}
                ],
                imp: [
                    {{ q: "(Courir) ___ vite !", a: ["Cours", "Coures", "Courir"], c: 0, f: "À l'impératif, les verbes en -ir (comme courir) prennent un 's' à la 2e personne." }},
                    {{ q: "(Arrêter) ___ de parler ! (vous)", a: ["Arrêtez", "Arrêter", "Arrêtes"], c: 0, f: "Avec 'vous', la terminaison est -ez." }},
                    {{ q: "(Être) ___ gentil !", a: ["Sois", "Es", "Est"], c: 0, f: "Le verbe être est irrégulier : Sois, soyons, soyez." }}
                ],
                odd: [
                    {{ q: "ODD 13 c'est pour...", a: ["Le Climat", "La Faim", "L'Eau"], c: 0, f: "L'ODD 13 concerne les mesures relatives à la lutte contre les changements climatiques." }},
                    {{ q: "ODD 5 c'est...", a: ["Égalité", "Santé", "Villes"], c: 0, f: "L'ODD 5 vise à parvenir à l'égalité des sexes." }},
                    {{ q: "ODD 14 protège...", a: ["Les Océans", "Les Forêts", "Les Villes"], c: 0, f: "La vie aquatique et la protection des océans." }}
                ],
                bio: [
                    {{ q: "Où jeter une bouteille en plastique ?", a: ["Poubelle Jaune", "Poubelle Verte", "Poubelle Bleue"], c: 0, f: "Le bac jaune est destiné aux emballages plastiques et cartons." }},
                    {{ q: "Quel gaz cause l'effet de serre ?", a: ["Le CO2", "L'Oxygène", "L'Azote"], c: 0, f: "Le dioxyde de carbone (CO2) retient la chaleur dans l'atmosphère." }},
                    {{ q: "L'énergie solaire est...", a: ["Renouvelable", "Fossile", "Polluante"], c: 0, f: "Le soleil fournit une énergie propre et inépuisable." }}
                ],
                geo: [
                    {{ q: "Où sont nés les Jeux Olympiques ?", a: ["En Grèce", "En France", "En Italie"], c: 0, f: "Ils ont été créés à Olympie, en Grèce antique." }},
                    {{ q: "Combien d'anneaux sur le drapeau olympique ?", a: ["5", "6", "4"], c: 0, f: "Les 5 anneaux représentent les 5 continents unis par le sport." }},
                    {{ q: "Quelle est la capitale de la France ?", a: ["Paris", "Lyon", "Marseille"], c: 0, f: "Paris accueillera les J.O. en 2024 !" }}
                ],
                math: [
                    {{ q: "Un athlète court 100m en 10s. Vitesse ?", a: ["10 m/s", "100 m/s", "1 m/s"], c: 0, f: "Vitesse = Distance / Temps. 100 / 10 = 10 m/s." }},
                    {{ q: "Aire d'un terrain de 50m x 20m ?", a: ["1000 m²", "100 m²", "500 m²"], c: 0, f: "L'aire d'un rectangle = Longueur x Largeur. 50 x 20 = 1000." }},
                    {{ q: "5 x 5 x 5 = ?", a: ["125", "25", "15"], c: 0, f: "5 au cube (5³) fait 125." }}
                ],
                fra: [
                    {{ q: "Il faut que nous _____ (participer).", a: ["participions", "participons", "participerons"], c: 0, f: "Après 'Il faut que', on utilise le subjonctif présent." }},
                    {{ q: "Synonyme de 'Gagner' ?", a: ["Remporter", "Perdre", "Échouer"], c: 0, f: "Remporter la victoire, c'est gagner." }},
                    {{ q: "Le contraire de 'Rapide' ?", a: ["Lent", "Fort", "Vite"], c: 0, f: "Lent est l'antonyme de rapide." }}
                ]
            }};
            
            window.app.currentQuiz = QUIZ[t] || [
                {{ q: "Question générique ?", a: ["Option A", "Option B"], c: 0, f: "Explication de la réponse." }}
            ];
            
            window.app.qIndex = 0; 
            window.app.score = 0; 
            
            document.getElementById('game-menu').style.display = 'none'; 
            document.getElementById('game-interface').style.display = 'block'; 
            window.app.renderQuestion(); 
        }},

        renderQuestion: () => {{
            if(window.app.qIndex >= window.app.currentQuiz.length) {{
                alert("{t['end_score']}" + window.app.score); 
                window.app.addXP(window.app.score); 
                document.getElementById('game-interface').style.display = 'none'; 
                document.getElementById('game-menu').style.display = 'flex';
                return;
            }} 
            const q = window.app.currentQuiz[window.app.qIndex]; 
            document.getElementById('game-question').innerText = q.q; 
            
            const optionsDiv = document.getElementById('game-options'); 
            optionsDiv.innerHTML = ""; 
            q.a.forEach((ans, i) => {{
                optionsDiv.innerHTML += `<div class='game-opt' onclick='window.app.checkAnswer(${{i}}, this)'>${{ans}}</div>`;
            }});
            
            document.getElementById('game-feedback').style.display = "none";
            document.getElementById('btn-next-question').style.display = "none";
        }},

        checkAnswer: (selectedIdx, btnElement) => {{
            document.querySelectorAll('.game-opt').forEach(el => el.classList.add('disabled'));
            
            const q = window.app.currentQuiz[window.app.qIndex];
            const feedbackBox = document.getElementById('game-feedback');
            const feedbackText = document.getElementById('feedback-text');
            const btnNext = document.getElementById('btn-next-question');

            if(selectedIdx === q.c) {{
                window.app.score += 10; 
                btnElement.style.border = "3px solid #28a745";
                feedbackBox.className = "feedback-box correct";
                feedbackText.innerHTML = `<strong>{t['correct']}</strong><br><small>${{q.f}}</small>`;
            }} else {{
                btnElement.style.border = "3px solid #dc3545";
                document.querySelectorAll('.game-opt')[q.c].style.border = "3px solid #28a745";
                feedbackBox.className = "feedback-box incorrect";
                feedbackText.innerHTML = `<strong>{t['incorrect']}</strong><br><small>${{q.f}}</small>`;
            }}

            feedbackBox.style.display = "block";
            btnNext.style.display = "block";
        }},

        nextQuestion: () => {{
            window.app.qIndex++; 
            window.app.renderQuestion();
        }},
        
        exitGame: () => {{
            document.getElementById('game-interface').style.display = 'none'; 
            document.getElementById('game-menu').style.display = 'flex'; 
        }},

        // === CÓDIGOS SECRETOS ===
        checkSecretCode: () => {{
            const input = document.getElementById('secret-code-input').value.trim().toUpperCase();
            const hashedInput = btoa(input);
            const SECRET_CODES = {{
                "UkVMQUlTLTEwMA==": {{ xp: 100, msg: "+100 XP" }}, 
                "QklPUy01MA==": {{ xp: 50, msg: "+50 XP (SVT)" }}, 
                "QVRMQVMtNTA=": {{ xp: 50, msg: "+50 XP (GÉO)" }}, 
                "TUFUSC01MA==": {{ xp: 50, msg: "+50 XP (MATHS)" }}
            }};
            const msgBox = document.getElementById('secret-msg');
            
            if(window.app.data.user.usedCodes.includes(hashedInput)) {{
                msgBox.innerText = "{t['code_used']}"; msgBox.style.color = "#dc3545";
                return;
            }}
            
            if(SECRET_CODES[hashedInput]) {{
                window.app.data.user.usedCodes.push(hashedInput);
                window.app.addXP(SECRET_CODES[hashedInput].xp);
                msgBox.innerText = SECRET_CODES[hashedInput].msg; 
                msgBox.style.color = "#28a745"; 
                document.getElementById('secret-code-input').value = "";
            }} else {{
                msgBox.innerText = "{t['code_invalid']}"; 
                msgBox.style.color = "#dc3545";
            }}
        }},

        // === 📁 DESCARGA DEL PORTFOLIO (PDF DESDE JS) ===
        downloadPortfolio: () => {{
            const element = document.getElementById('journal-feed');
            if(element.innerHTML.trim() === "") return alert("Le journal est vide ! / ¡El diario está vacío!");
            
            const opt = {{
              margin:       10,
              filename:     'Mon_Portfolio_JO.pdf',
              image:        {{ type: 'jpeg', quality: 0.98 }},
              html2canvas:  {{ scale: 2 }},
              jsPDF:        {{ unit: 'mm', format: 'a4', orientation: 'portrait' }}
            }};
            
            // Genera y descarga el PDF usando la librería inyectada
            html2pdf().set(opt).from(element).save();
        }},

        // === ⏱️ TEMPORIZADOR ESCAPE ROOM ===
        startTimer: () => {{
            if(window.app.timerInterval) return; // Evita lanzar dos veces
            let time = {st.session_state.timer_min} * 60; // Minutos elegidos por el profe en Python
            const timerEl = document.getElementById('escape-timer');
            const btnEl = document.getElementById('start-timer-btn');
            
            timerEl.style.display = 'block';
            if(btnEl) btnEl.style.display = 'none';
            
            window.app.timerInterval = setInterval(() => {{
                let m = Math.floor(time / 60); 
                let s = time % 60;
                // Formateo del tiempo: "45:00"
                timerEl.innerText = `⏱️ ${{m}}:${{s < 10 ? '0' : ''}}${{s}}`;
                
                if(time <= 0) {{
                    clearInterval(window.app.timerInterval);
                    timerEl.innerText = "⏱️ 00:00";
                    timerEl.style.color = "red";
                    alert("⏰ Temps écoulé ! Fin de l'Escape Room.");
                }}
                time--;
            }}, 1000);
        }},

        // === OTROS ===
        selectMood: (e,m) => {{
            document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('selected'));
            e.classList.add('selected'); document.getElementById('selected-mood').value = m;
        }},
        saveJournal: () => {{ 
            const m = document.getElementById('selected-mood').value;
            const t = document.getElementById('journal-text').value;
            if(!m || !t) return; 
            if(!window.app.data.journal) window.app.data.journal = [];
            window.app.data.journal.unshift({{d: new Date().toLocaleDateString(), m: m, t: t}});
            window.app.addXP(20); window.app.saveData(); window.app.renderJournal();
            document.getElementById('journal-text').value = ""; document.getElementById('selected-mood').value = "";
            document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('selected'));
        }},
        renderJournal: () => {{
            const c = document.getElementById('journal-feed'); c.innerHTML = ""; 
            if(!window.app.data.journal) window.app.data.journal = []; 
            window.app.data.journal.forEach(e => {{ 
                c.innerHTML += `<div class='glass-panel'><div class='d-flex justify-content-between mb-2'><span class="text-secondary small fw-bold">${{e.d}}</span><span style="font-size:1.5rem;">${{e.m}}</span></div><p class='text-dark mb-0'>${{e.t}}</p></div>`;
            }}); 
        }},
        allowDrop: (ev) => {{ ev.preventDefault(); }},
        drag: (ev) => {{ ev.dataTransfer.setData("text", ev.target.id); }},
        drop: (ev) => {{ 
            ev.preventDefault(); 
            const data = ev.dataTransfer.getData("text"); 
            const el = document.getElementById(data); 
            const rect = ev.currentTarget.getBoundingClientRect(); 
            const x = ev.clientX - rect.left; const y = ev.clientY - rect.top; 
            el.style.left = ((x / rect.width) * 100) + "%"; el.style.top = ((y / rect.height) * 100) + "%"; 
        }},
        renderNominees: () => {{
            const list = document.getElementById('nominees-list'); list.innerHTML = "";
            const nominees = ["Les Titans", "Eco-Warriors", "Cyber-Français", "Green Team"];
            nominees.forEach(n => {{
                list.innerHTML += `<div class='glass-panel d-flex justify-content-between align-items-center mb-2'><span class="fw-bold text-dark">${{n}}</span><button class='btn btn-warning fw-bold' style='border-radius:8px;' onclick='window.app.submitVote("${{n}}")'>{t['vote_btn']}</button></div>`;
            }});
        }},
        submitVote: (name) => {{
            if(window.app.data.user.myVote && window.app.data.user.myVote !== "") {{ alert("{t['already_voted']}"); return; }}
            if(confirm("Voter pour " + name + " ?")) {{ window.app.data.user.myVote = name; window.app.addXP(20); window.app.saveData(); window.app.renderNominees(); }}
        }},
        speakText: (text) => {{
            window.speechSynthesis.cancel(); 
            const msg = new SpeechSynthesisUtterance(); msg.text = text; msg.lang = 'fr-FR'; 
            window.speechSynthesis.speak(msg);
        }},
        speakQuestion: () => {{ window.app.speakText(document.getElementById('game-question').innerText); }},
        
        // --- BOTONES FLOTANTES: DUA Y ZEN ---
        toggleZen: () => {{ document.body.classList.toggle('mode-zen'); localStorage.setItem('jo_avenir_zen', document.body.classList.contains('mode-zen')); }},
        toggleDUA: () => {{ document.body.classList.toggle('mode-dua'); localStorage.setItem('jo_avenir_dua', document.body.classList.contains('mode-dua')); }},
        
        // === BOT CHAT (COACH OLYMPIQUE) MULTILINGÜE ===
        toggleChat: () => {{
            const chat = document.getElementById('chat-window');
            chat.classList.toggle('show');
        }},
        sendChatMessage: () => {{
            const input = document.getElementById('chat-input');
            const text = input.value.trim().toLowerCase();
            if(!text) return;
            
            const body = document.getElementById('chat-body');
            body.innerHTML += `<div class="chat-bubble user-bubble">${{text}}</div>`;
            input.value = "";
            body.scrollTop = body.scrollHeight;
            
            let reply = "Je suis ton Coach Olympique. Pose-moi une question ! / Soy tu Coach Olímpico. ¡Pregúntame algo! / I am your Olympic Coach. Ask me anything!";
            
            if(text.includes('mission 1') || text.includes('misión 1') || text.includes('mission one') || text.includes('odd') || text.includes('ods') || text.includes('sdg')) {{
                reply = "💡 Indice (Mission 1) : L'ODD 1 parle de la pauvreté. / El ODS 1 trata sobre la pobreza. / SDG 1 is about poverty.";
            }} else if(text.includes('futur') || text.includes('future') || text.includes('grammaire') || text.includes('gramática') || text.includes('grammar')) {{
                reply = "💡 Indice (Grammaire) : Le futur simple se forme avec l'infinitif + ai, as, a, ons, ez, ont. / Recuerda las terminaciones del futuro en francés.";
            }} else if(text.includes('math') || text.includes('mate') || text.includes('vitesse') || text.includes('velocidad') || text.includes('speed')) {{
                reply = "💡 Indice (Maths) : La vitesse est la distance divisée par le temps (V = d/t). / La velocidad es distancia dividida por el tiempo.";
            }} else if(text.includes('code') || text.includes('código') || text.includes('codigo') || text.includes('secret') || text.includes('secreto')) {{
                reply = "🕵️ Les codes sont cachés dans les activités de classe. / Los códigos están escondidos en las actividades de clase. / Codes are hidden in class activities.";
            }} else if(text.includes('aide') || text.includes('ayuda') || text.includes('help') || text.includes('pista') || text.includes('hint')) {{
                reply = "Demande-moi des indices sur les 'missions', les 'maths', le 'futur' ou les 'codes' ! / ¡Pregúntame por 'misiones', 'mates', 'futuro' o 'códigos'!";
            }}
            
            setTimeout(() => {{
                body.innerHTML += `<div class="chat-bubble bot-bubble">${{reply}}</div>`;
                body.scrollTop = body.scrollHeight;
            }}, 800);
        }}
    }};

    // ESCUCHADOR DEL BOTÓN ATRÁS DEL NAVEGADOR
    window.addEventListener('popstate', (event) => {{
        if (event.state && event.state.view) {{
            window.app.nav(event.state.view, false);
        }} else {{
            window.app.nav('home', false);
        }}
    }});

    setTimeout(() => window.app.init(), 200);
</script>
"""
    return JS_CODE
