"""Bloque 3: estado y aislamiento del modo demostración.

Compartimento de lógica pura (sin Streamlit ni Firebase) para poder
probar el aislamiento con tests:

- Entrar/salir de demo solo toca claves ``demo_*`` de la sesión y
  guarda/restaura el capítulo y el temporizador que se enseñan, sin
  tocar el estado compartido de la clase real ni alumnos reales.
- Las filas/resumen del panel demo salen de data/demo.py a través de
  core/classes.py, igual que el panel real pero sin leer Firestore.
- ``DEMO_FORBIDDEN_ACTIONS`` documenta lo que en demo queda
  desactivado o sustituido por datos de ejemplo.
"""
from core.classes import class_rows, class_summary
from data.demo import DEMO_CLASS_CODE, demo_students_docs

# En demo estas acciones reales quedan desactivadas (botones
# deshabilitados con aviso) o sustituidas por la clase de ejemplo.
DEMO_FORBIDDEN_ACTIONS = (
    "load_firebase_students",   # cargar alumnos reales de Firebase
    "archive_class",            # archivar un curso real
    "delete_archived",          # borrado definitivo
    "import_real_progress",     # importar progresos reales
    "reset_all_students",       # borrar alumnos del navegador
    "change_shared_chapter",    # capítulo/temporizador de la clase real
    "cloud_sync",               # leer/escribir Firebase desde el alumno
    "recovery_restore",         # recuperar progreso real con código
)

# Capítulo que se enseña en demo: la misión 3 es la próxima del
# atleta demo y debe salir desbloqueada esperando código.
DEMO_CHAPTER = 3
DEMO_TIMER_MIN = 45


def is_demo_query(params):
    """True si la URL trae ?demo=1 (también demo=true/si/yes)."""
    try:
        value = params.get("demo") if params else None
    except Exception:
        return False
    if isinstance(value, (list, tuple)):
        value = value[0] if value else None
    return str(value or "").strip().lower() in ("1", "true", "si", "sí", "yes")


def enter_demo(session):
    """Activa demo en un dict de sesión, guardando lo que se restaura."""
    if not session.get("demo_mode"):
        session["demo_saved_chapter"] = session.get("chapter")
        session["demo_saved_timer_min"] = session.get("timer_min")
    session["demo_mode"] = True
    session.setdefault("demo_step", 0)
    session.setdefault("demo_guide_open", True)
    return session


def exit_demo(session):
    """Sale de demo y restaura capítulo/temporizador anteriores.

    No toca ninguna otra clave: alumnos reales, panel real y estado
    compartido quedan como estaban antes de entrar.
    """
    session["demo_mode"] = False
    if session.get("demo_saved_chapter") is not None:
        session["chapter"] = session["demo_saved_chapter"]
    if session.get("demo_saved_timer_min") is not None:
        session["timer_min"] = session["demo_saved_timer_min"]
    session.pop("demo_saved_chapter", None)
    session.pop("demo_saved_timer_min", None)
    session["demo_step"] = 0
    return session


def demo_rows():
    """Filas del panel demo (clase DEMO-2ESO) vía core/classes.py."""
    return class_rows(demo_students_docs(), DEMO_CLASS_CODE)


def demo_summary(rows=None):
    return class_summary(rows if rows is not None else demo_rows())
