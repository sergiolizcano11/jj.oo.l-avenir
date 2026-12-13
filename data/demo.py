"""Bloque 3: datos deterministas del modo demostración (tribunal).

Compartimento de DATOS de ejemplo, sin Streamlit ni Firebase: una
clase ficticia ``DEMO-2ESO`` con alias por número de lista (A01…A12,
sin nombres ni apellidos), el atleta protagonista que se ve en la
app del alumno y el guion guiado de 7 pasos en fr/es/en.

Todo es determinista (mismos valores en cada entrada) para que
Sergio pueda ensayar la presentación y sepa siempre qué va a ver.
Estos datos NUNCA se escriben en Firebase ni en el navegador: viven
en memoria durante la demo (ver core/demo_state.py y ui/demo.py).
"""
import copy

DEMO_CLASS_CODE = "DEMO-2ESO"
DEMO_PROTAGONIST_ALIAS = "A07"

# alias, XP, misiones completadas, preguntas arcade, entradas diario,
# última actualización (fija). Variedad realista de una clase de 2.º ESO
# a mitad de proyecto: unos van por la misión 4, otros acaban de entrar.
_DEMO_STUDENTS = [
    ("A01", 545, [1, 2, 3, 4], 22, 5, "2026-03-10T10:15:00"),
    ("A02", 430, [1, 2, 3], 18, 4, "2026-03-10T10:12:00"),
    ("A03", 365, [1, 2, 3], 15, 3, "2026-03-09T12:40:00"),
    ("A04", 290, [1, 2], 12, 3, "2026-03-10T09:58:00"),
    ("A05", 255, [1, 2], 11, 2, "2026-03-08T11:20:00"),
    ("A06", 210, [1, 2], 9, 2, "2026-03-10T10:05:00"),
    ("A07", 320, [1, 2], 14, 3, "2026-03-10T10:20:00"),  # protagonista
    ("A08", 175, [1], 8, 1, "2026-03-07T13:10:00"),
    ("A09", 140, [1], 7, 2, "2026-03-09T09:30:00"),
    ("A10", 95, [1], 5, 1, "2026-03-06T12:05:00"),
    ("A11", 60, [], 4, 1, "2026-03-10T10:01:00"),
    ("A12", 35, [], 2, 0, "2026-03-05T11:45:00"),
]

# Diario del protagonista: francés de nivel ESO, con errores leves y
# naturales (no es un texto perfecto de adulto). Entradas {d, m, t}
# como las guarda la app (fecha, ánimo, texto).
_DEMO_JOURNAL = [
    {"d": "10/03/2026", "m": "🤩",
     "t": "Aujourd'hui, mon équipe a fini la monnaie solidaire. "
          "Elle s'appelle « Soleil » et elle aide les familles. "
          "Je suis très content !"},
    {"d": "03/03/2026", "m": "🙂",
     "t": "Nous avons formé les équipes inclusives. Dans mon équipe, "
          "tout le monde a un rôle : je suis le porte-parole. "
          "C'est un peu difficile de parler en français, mais je progresse."},
    {"d": "24/02/2026", "m": "😐",
     "t": "Première séance du projet. Je ne comprends pas encore "
          "tous les ODD, mais je veux apprendre le futur : "
          "« je ferai », « nous irons »..."},
]

# Errores frecuentes plausibles para las analíticas demo (etiquetados
# DEMO en la interfaz; sirven para explicar la evaluación formativa).
DEMO_ERROR_RATES = [
    ("Futur simple", 62),
    ("Partitifs (du/de la/des)", 44),
    ("Impératif", 31),
    ("Nombres", 18),
    ("Vocabulaire du sport", 12),
]


def _progress(alias, xp, missions_done, arcade_count, journal_count):
    journal = copy.deepcopy(_DEMO_JOURNAL) if alias == DEMO_PROTAGONIST_ALIAS else [
        {"d": "10/03/2026", "m": "🙂",
         "t": "Entrée de journal de démonstration (DEMO)."}
        for _ in range(journal_count)
    ]
    return {
        "user": {
            "sprite": "emoji:🦅" if alias == DEMO_PROTAGONIST_ALIAS else "fa-bolt",
            "name": alias,
            "trait": "",
            "xp": xp,
            "classCode": DEMO_CLASS_CODE,
            "usedCodes": [],
            "myVote": "",
            "unlockedSpecials": [],
            "arcadeDone": [f"demo-q{i}" for i in range(1, arcade_count + 1)],
            "legendShown": False,
        },
        "missions": [{"id": i, "completed": i in missions_done}
                     for i in range(1, 7)],
        "journal": journal,
        "mapPins": {},
        "updatedAt": "2026-03-10T10:20:00",
    }


def demo_students_docs():
    """Documentos con la misma forma que Firestore (students/{id}).

    Así el panel demo reutiliza core/classes.py tal cual (filas,
    resumen, Excel/PDF) sin tocar Firebase. IDs ``demo-a01``… para
    que se vea que no son documentos reales.
    """
    docs = {}
    for alias, xp, missions, arcade, journal, updated in _DEMO_STUDENTS:
        docs[f"demo-{alias.lower()}"] = {
            "alias": alias,
            "classCode": DEMO_CLASS_CODE,
            "progress": _progress(alias, xp, missions, arcade, journal),
            "updatedAt": updated,
            "demo": True,
        }
    return docs


def demo_protagonist(trait=""):
    """Progreso del atleta demo que se carga en la app del alumno.

    A07 con 320 XP (nivel 4, medallas bronce y plata), misiones 1 y 2
    hechas y la 3 (ODS 13, clima) como próxima misión esperando el
    código del profesor: perfecto para enseñar el flujo completo.
    """
    alias, xp, missions, arcade, journal, _updated = next(
        s for s in _DEMO_STUDENTS if s[0] == DEMO_PROTAGONIST_ALIAS)
    data = _progress(alias, xp, missions, arcade, journal)
    data["user"]["name"] = f"{alias} (DEMO)"
    data["user"]["trait"] = trait
    data["_recoveryCode"] = None  # en demo no hay código ni nube
    return data


# Guion guiado para el tribunal: 7 pasos, ~5 minutos. Cada paso dice
# qué pulsar, qué decir (una frase) y qué demuestra. Claves de idioma
# iguales que data/translations.py; paridad comprobada en tests.
DEMO_GUIDE = {
    "Español": [
        {"title": "1 · Objetivo didáctico: JJOO + ODS",
         "click": "Qué pulsar: nada todavía; deja ver la pantalla inicial.",
         "say": "Qué decir: «Es una gincana olímpica en francés: cada misión trabaja un ODS y un contenido de lengua.»",
         "shows": "Demuestra: proyecto interdisciplinar con finalidad, no un juego de relleno."},
        {"title": "2 · Atleta, nivel y motivación",
         "click": "Qué pulsar: señala la tarjeta del atleta A07 (DEMO), su nivel y sus medallas.",
         "say": "Qué decir: «Cada alumno es un atleta: gana XP, sube de nivel y ve su próxima misión; la motivación es visible y continua.»",
         "shows": "Demuestra: gamificación con progreso claro y logros reales, sin ranking humillante."},
        {"title": "3 · Misión con código del profesor",
         "click": "Qué pulsar: «Ver la misión» (misión 3, ODS 13) y muestra los pasos; el código lo entregas tú en clase.",
         "say": "Qué decir: «La misión se hace en equipo y en el aula; la app no valida hasta que yo entrego el código.»",
         "shows": "Demuestra: la tecnología apoya la actividad presencial, no la sustituye."},
        {"title": "4 · Arcade con voz e idioma",
         "click": "Qué pulsar: entra en Arcade, abre una pregunta y pulsa el altavoz 🔊 de la pregunta y de una respuesta.",
         "say": "Qué decir: «Practican gramática y vocabulario con voz en el idioma elegido; repetir no da XP extra.»",
         "shows": "Demuestra: práctica autónoma, accesibilidad (voz) y diseño antitrampa."},
        {"title": "5 · Diario de a bordo",
         "click": "Qué pulsar: abre el Diario y enseña las entradas en francés del atleta demo.",
         "say": "Qué decir: «Escriben una reflexión breve en francés y cómo se sienten; yo veo su evolución escrita.»",
         "shows": "Demuestra: producción escrita real de nivel ESO y seguimiento emocional."},
        {"title": "6 · Panel del profesor y evaluación",
         "click": "Qué pulsar: en la barra lateral, el panel DEMO con la clase DEMO-2ESO; enseña la tabla y los botones Excel/PDF.",
         "say": "Qué decir: «Veo por curso quién avanza, qué ODS se han trabajado y descargo Excel o PDF para evaluar.»",
         "shows": "Demuestra: evaluación formativa por curso/año con datos, no a ojo."},
        {"title": "7 · Privacidad: alias, Firebase y archivo",
         "click": "Qué pulsar: señala el aviso DEMO y el botón de salir de la demostración.",
         "say": "Qué decir: «Sin apellidos en la nube: alias por número de lista, código de recuperación personal y archivo por curso al terminar el año; y esta demostración solo se abre tras mi contraseña de profesor.»",
         "shows": "Demuestra: protección de datos de menores y gestión por cursos sin perder el progreso."},
    ],
    "Français": [
        {"title": "1 · Objectif didactique : JO + ODD",
         "click": "À cliquer : rien pour le moment ; laissez voir l'écran d'accueil.",
         "say": "À dire : « C'est une gymkhana olympique en français : chaque mission travaille un ODD et un contenu de langue. »",
         "shows": "Montre : un projet interdisciplinaire avec un but, pas un jeu de remplissage."},
        {"title": "2 · Athlète, niveau et motivation",
         "click": "À cliquer : montrez la carte de l'athlète A07 (DEMO), son niveau et ses médailles.",
         "say": "À dire : « Chaque élève est un athlète : il gagne des XP, monte de niveau et voit sa prochaine mission. »",
         "shows": "Montre : une gamification au progrès clair, sans classement humiliant."},
        {"title": "3 · Mission avec le code du professeur",
         "click": "À cliquer : « Voir la mission » (mission 3, ODD 13) et montrez les étapes ; le code, c'est vous qui le donnez en classe.",
         "say": "À dire : « La mission se fait en équipe et en classe ; l'app ne valide que lorsque je donne le code. »",
         "shows": "Montre : la technologie soutient l'activité en présentiel, elle ne la remplace pas."},
        {"title": "4 · Arcade avec voix et langue",
         "click": "À cliquer : entrez dans l'Arcade, ouvrez une question et touchez le haut-parleur 🔊 de la question et d'une réponse.",
         "say": "À dire : « Ils pratiquent grammaire et vocabulaire avec la voix dans la langue choisie ; répéter ne donne pas d'XP en plus. »",
         "shows": "Montre : pratique autonome, accessibilité (voix) et conception anti-triche."},
        {"title": "5 · Journal de bord",
         "click": "À cliquer : ouvrez le Journal et montrez les entrées en français de l'athlète démo.",
         "say": "À dire : « Ils écrivent une courte réflexion en français et comment ils se sentent ; je suis leur évolution écrite. »",
         "shows": "Montre : production écrite réelle de niveau collège et suivi émotionnel."},
        {"title": "6 · Panel du professeur et évaluation",
         "click": "À cliquer : dans la barre latérale, le panel DEMO avec la classe DEMO-2ESO ; montrez le tableau et les boutons Excel/PDF.",
         "say": "À dire : « Je vois par classe qui avance, quels ODD ont été travaillés, et je télécharge Excel ou PDF pour évaluer. »",
         "shows": "Montre : évaluation formative par classe/année avec des données."},
        {"title": "7 · Vie privée : alias, Firebase et archive",
         "click": "À cliquer : montrez l'avis DEMO et le bouton pour quitter la démonstration.",
         "say": "À dire : « Aucun nom de famille dans le cloud : alias par numéro de liste, code de récupération personnel et archive par classe en fin d'année ; et cette démo ne s'ouvre que derrière mon mot de passe d'enseignant. »",
         "shows": "Montre : protection des données des mineurs et gestion par classes sans perdre les progrès."},
    ],
    "English": [
        {"title": "1 · Teaching goal: Olympics + SDGs",
         "click": "Click: nothing yet; let the home screen show.",
         "say": "Say: “It is an Olympic gymkhana in French: each mission works on an SDG and a language point.”",
         "shows": "Shows: an interdisciplinary project with a purpose, not a filler game."},
        {"title": "2 · Athlete, level and motivation",
         "click": "Click: point to athlete A07 (DEMO), their level and medals.",
         "say": "Say: “Each student is an athlete: they earn XP, level up and see their next mission.”",
         "shows": "Shows: gamification with clear progress and no humiliating ranking."},
        {"title": "3 · Mission with the teacher's code",
         "click": "Click: “See the mission” (mission 3, SDG 13) and show the steps; you hand out the code in class.",
         "say": "Say: “The mission is done as a team in the classroom; the app only validates when I give the code.”",
         "shows": "Shows: technology supports face-to-face activity, it does not replace it."},
        {"title": "4 · Arcade with voice and language",
         "click": "Click: open Arcade, open a question and tap the 🔊 speaker on the question and on an answer.",
         "say": "Say: “They practise grammar and vocabulary with voice in the chosen language; repeating gives no extra XP.”",
         "shows": "Shows: autonomous practice, accessibility (voice) and anti-cheating design."},
        {"title": "5 · Logbook",
         "click": "Click: open the Journal and show the demo athlete's French entries.",
         "say": "Say: “They write a short reflection in French and how they feel; I can follow their writing.”",
         "shows": "Shows: real written production at secondary level and emotional follow-up."},
        {"title": "6 · Teacher panel and assessment",
         "click": "Click: in the sidebar, the DEMO panel with class DEMO-2ESO; show the table and the Excel/PDF buttons.",
         "say": "Say: “I can see by class who is progressing, which SDGs were covered, and download Excel or PDF to assess.”",
         "shows": "Shows: formative assessment by class/year based on data."},
        {"title": "7 · Privacy: aliases, Firebase and archiving",
         "click": "Click: point to the DEMO notice and the exit-demo button.",
         "say": "Say: “No surnames in the cloud: list-number aliases, a personal recovery code and per-class archiving at year end; and this demo only opens behind my teacher password.”",
         "shows": "Shows: protection of minors' data and per-class management without losing progress."},
    ],
}
