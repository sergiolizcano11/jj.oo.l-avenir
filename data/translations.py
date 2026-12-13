# ==========================================================
# 1. CONFIGURACIÓN Y DICCIONARIOS
# ==========================================================
translations = {
    'Français': {
        'tools': "Boîte à Outils", 'tts': "🗣️ Lecteur (TTS)", 'mic': "🎙️ Micro",
        'card': "🎒 Carte Élève", 'name': "Ton Nom:", 'trait': "Atout:", 
        'traits': ["Vitesse", "Force", "Stratégie", "Créativité", "Éloquence"], 'download_pdf': "📄 Ma Carte", 'download_diploma': "🎓 Diplôme",
        'admin': "🔐 Zone Prof", 'pass': "Mot de passe:", 'chap_control': "Contrôle Chapitres",
        'chap_titles': {1: "Chap. 1: L'Appel", 2: "Chap. 2: L'Équipe", 3: "Chap. 3: L'Action", 4: "Chap. 4: Les Règles", 5: "Chap. 5: L'Énergie", 6: "Chap. 6: La Gloire"},
        'create_athlete': "CRÉEZ VOTRE ATHLÈTE", 'choose_champ': "CHOISISSEZ VOTRE CHAMPION",
        'name_label': "NOM (ou Alias)", 'enter_stadium': "ENTRER DANS LE STADE",
        'profil_btn': "MON PROFIL", 'missions_btn': "MISSIONS", 'map_btn': "PLAN", 'journal_btn': "JOURNAL", 'arcade_btn': "ARCADE", 'oscars_btn': "ÉVALUATION",
        'global_impact': "IMPACT GLOBAL", 'personal_impact': "MON IMPACT PERSONNEL", 'class': "CLASSE", 'obj_comm': "Objectif commun (ODD 17)",
        'progression': "ROAD TO PARIS", 'secret_codes_title': "CODES SECRETS", 'secret_codes_desc': "As-tu un code caché ? (ex: MATH-50)",
        'back': "Retour", 'campus_map': "PLAN DU CAMPUS", 'legend': "LÉGENDE", 'arcade_title': "ARCADE INTERDISCIPLINAIRE", 'quit': "Quitter",
        'locked_chap': "Chapitre Requis", 'validate': "VALIDER", 'close': "Fermer", 'post': "POSTER L'ENTRÉE", 'vote_btn': "VOTER",
        'legend_unlocked': "LÉGENDE DÉBLOQUÉE", 'org_top': "🏅 ORGANISATEURS TOP 🏅", 'win_msg': "La classe a atteint 100% d'Impact Global !", 'amazing': "INCROYABLE !",
        'journal_title': "JOURNAL DE BORD", 'mood': "HUMEUR", 'reflection': "Réflexion...", 'photo': "PHOTO", 'oscars_title': "CO-ÉVALUATION GYMKHANA",
        'vote_thanks': "Vote enregistré ! +20 XP", 'already_voted': "Vous avez déjà voté !", 'alert_profile': "Complétez votre profil !", 
        'code_used': "Code déjà utilisé !", 'code_invalid': "Code invalide.", 'validated_xp': "Validé ! +100 XP", 'incorrect': "Incorrect", 
        'end_score': "Fin! Score: ", 'next': "Suivant", 'correct': "Correct!", 'p_start': "Départ", 'p_end': "Arrivée", 'p_food': "Ravito", 
        'p_recyc': "Recyclage", 'p_water': "Eau", 'p_med': "Secours", 'analytics_title': "📊 Learning Analytics",
        'm1_title': "Conférence ODD", 'm1_desc': "Création monnaie solidaire.", 'm2_title': "Équipes Inclusives", 'm2_desc': "Création des équipes.", 
        'm3_title': "Obstacles Avenir", 'm3_desc': "Design d'épreuves.", 'm4_title': "Règlement", 'm4_desc': "Pacte de Fair-play.", 
        'm5_title': "Ravitaillement", 'm5_desc': "Snacks sains.", 'm6_title': "Plan Parcours", 'm6_desc': "Tracé sur le campus."
    },
    'Español': {
        'tools': "Herramientas", 'tts': "🗣️ Lector (TTS)", 'mic': "🎙️ Micrófono",
        'card': "🎒 Carnet Alumno", 'name': "Nombre:", 'trait': "Habilidad:", 
        'traits': ["Velocidad", "Fuerza", "Estrategia", "Creatividad", "Elocuencia"], 'download_pdf': "📄 Mi Carnet", 'download_diploma': "🎓 Diploma",
        'admin': "🔐 Zona Profesor", 'pass': "Contraseña:", 'chap_control': "Control Capítulos",
        'chap_titles': {1: "Cap. 1: La Llamada", 2: "Cap. 2: El Equipo", 3: "Cap. 3: La Acción", 4: "Cap. 4: Las Reglas", 5: "Cap. 5: La Energía", 6: "Cap. 6: La Gloria"},
        'create_athlete': "CREA TU ATLETA", 'choose_champ': "ELIGE TU CAMPEÓN",
        'name_label': "NOMBRE (o Alias)", 'enter_stadium': "ENTRAR AL ESTADIO",
        'profil_btn': "MI PERFIL", 'missions_btn': "MISIONES", 'map_btn': "MAPA", 'journal_btn': "DIARIO", 'arcade_btn': "ARCADE", 'oscars_btn': "EVALUACIÓN",
        'global_impact': "IMPACTO GLOBAL", 'personal_impact': "MI IMPACTO PERSONAL", 'class': "CLASE", 'obj_comm': "Objetivo común (ODS 17)",
        'progression': "ROAD TO PARIS", 'secret_codes_title': "CÓDIGOS SECRETOS", 'secret_codes_desc': "¿Tienes un código oculto? (ej: MATH-50)",
        'back': "Volver", 'campus_map': "MAPA DEL CAMPUS", 'legend': "LEYENDA", 'arcade_title': "ARCADE INTERDISCIPLINAR", 'quit': "Salir",
        'locked_chap': "Capítulo Requerido", 'validate': "VALIDAR", 'close': "Cerrar", 'post': "PUBLICAR ENTRADA", 'vote_btn': "VOTAR",
        'legend_unlocked': "LEYENDA DESBLOQUEADA", 'org_top': "🏅 ORGANIZADORES TOP 🏅", 'win_msg': "¡La clase ha alcanzado el 100% de Impacto Global!", 'amazing': "¡INCREÍBLE!",
        'journal_title': "DIARIO DE A BORDO", 'mood': "ESTADO DE ÁNIMO", 'reflection': "Reflexión...", 'photo': "FOTO", 'oscars_title': "COEVALUACIÓN GYMKHANA",
        'vote_thanks': "¡Voto registrado! +20 XP", 'already_voted': "¡Ya has votado!", 'alert_profile': "¡Completa tu perfil!", 
        'code_used': "¡Código ya usado!", 'code_invalid': "Código inválido.", 'validated_xp': "¡Validado! +100 XP", 'incorrect': "Incorrecto", 
        'end_score': "¡Fin! Puntuación: ", 'next': "Siguiente", 'correct': "¡Correcto!", 'p_start': "Salida", 'p_end': "Meta", 'p_food': "Snacks", 
        'p_recyc': "Reciclaje", 'p_water': "Agua", 'p_med': "Botiquín", 'analytics_title': "📊 Learning Analytics",
        'm1_title': "Conferencia ODS", 'm1_desc': "Creación moneda.", 'm2_title': "Equipos Inclusivos", 'm2_desc': "Formación de equipos.", 
        'm3_title': "Obstacles Futuro", 'm3_desc': "Diseño de pruebas.", 'm4_title': "Reglamento", 'm4_desc': "Pacto Fair-play.", 
        'm5_title': "Avituallamiento", 'm5_desc': "Snacks saludables.", 'm6_title': "Plano Recorrido", 'm6_desc': "Trazado en campus."
    }
}

def get_tts_lang(lang_choice):
    return 'es' if lang_choice == 'Español' else 'fr'
