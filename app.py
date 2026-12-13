import streamlit as st
import streamlit.components.v1 as components

from core.class_state import get_class_state
from core.demo_state import DEMO_CHAPTER, DEMO_TIMER_MIN, enter_demo, is_demo_query
from data.demo import demo_protagonist
from data.firebase_config import APP_VERSION, FIREBASE_CONFIG
from data.translations import get_html_lang, get_speech_lang, translations
from ui.demo import render_demo_bar
from ui.firebase import build_firebase_js
from ui.scripts import build_js_code
from ui.sidebar import render_sidebar
from ui.styles import CSS_CODE
from ui.views import build_html_code

# ==========================================================
# 1. CONFIGURACIÓN Y DICCIONARIOS
# ==========================================================
# Bloque 3 (ajuste Sergio): la demo solo se abre desde la zona del
# profesor tras su contraseña, para que el alumnado no pueda darle.
# ?demo=1 ya NO entra directo: sin sesión de profesor autenticada se
# muestra la app normal y un aviso en la zona del profesor. La barra
# lateral se despliega en ese caso para que Sergio vea dónde entrar.
if 'prof_authenticated' not in st.session_state:
    st.session_state.prof_authenticated = False
if 'demo_mode' not in st.session_state:
    st.session_state.demo_mode = False
if 'demo_query_blocked' not in st.session_state:
    st.session_state.demo_query_blocked = False
if is_demo_query(st.query_params) and not st.session_state.demo_mode:
    if st.session_state.prof_authenticated:
        enter_demo(st.session_state)
        st.session_state.demo_query_blocked = False
    else:
        st.session_state.demo_query_blocked = True
        # Quitar ?demo=1 de la URL: la entrada será explícita con el
        # botón de la zona del profesor, nunca automática al
        # autenticarse ni al tocar cualquier otro control.
        try:
            del st.query_params["demo"]
        except Exception:
            pass
# Defensa en profundidad: demo sin profesor autenticado no existe.
if st.session_state.demo_mode and not st.session_state.prof_authenticated:
    st.session_state.demo_mode = False
    st.session_state.demo_query_blocked = True

st.set_page_config(
    page_title="J.O. De l'Avenir", layout="wide",
    initial_sidebar_state=("expanded"
                           if (st.session_state.demo_mode
                               or st.session_state.demo_query_blocked)
                           else "collapsed"),
    page_icon="🏅")

if 'lang' not in st.session_state:
    st.session_state.lang = 'Français'

# Capítulo y temporizador compartidos con toda la clase (ver
# core/class_state.py): el profesor los cambia y cada sesión los
# recoge al recargar/interactuar.
class_state = get_class_state()
# En demo se enseña el capítulo 3 (próxima misión del atleta demo)
# sin tocar el capítulo compartido de la clase real.
if st.session_state.demo_mode:
    st.session_state.chapter = DEMO_CHAPTER
    st.session_state.timer_min = DEMO_TIMER_MIN
else:
    st.session_state.chapter = int(class_state["chapter"])
    st.session_state.timer_min = int(class_state["timer_min"])

t = translations.get(st.session_state.lang, translations['Français'])
dynamic_title = t['chap_titles'][st.session_state.chapter]

# CSS global ANTES de pintar nada: la cabecera fija de Streamlit
# mide ~3.5rem; si el contenedor principal tiene menos padding-top
# (antes 1rem), la primera barra (aviso/guion demo ya dentro) queda
# tapada bajo la cabecera y no se ve ni se puede pulsar. Con 4.75rem
# la barra demo queda visible sin scroll en escritorio y móvil.
st.markdown(
    "<style>#MainMenu {visibility: hidden;} footer {visibility: hidden;} "
    ".block-container {max-width: none; padding: 4.75rem 1rem 1rem 1rem;}"
    "@media (max-width: 640px) {.block-container "
    "{padding: 4.5rem 0.5rem 0.5rem 0.5rem;}}</style>",
    unsafe_allow_html=True)

# ==========================================================
# 3. BARRA LATERAL DEL PROFESOR Y ANALÍTICAS
# ==========================================================
render_sidebar()

# La barra lateral puede haber cambiado capítulo/temporizador/idioma:
# recoger los valores finales antes de montar la app.
if st.session_state.demo_mode:
    st.session_state.chapter = DEMO_CHAPTER
    st.session_state.timer_min = DEMO_TIMER_MIN
else:
    st.session_state.chapter = int(class_state["chapter"])
    st.session_state.timer_min = int(class_state["timer_min"])
t = translations.get(st.session_state.lang, translations['Français'])
dynamic_title = t['chap_titles'][st.session_state.chapter]

# Bloque 3: en la zona principal solo se pinta la barra demo YA
# dentro (aviso + guion + salida). La entrada vive únicamente en la
# zona del profesor tras contraseña (ver ui/sidebar.py).
render_demo_bar(t)

JS_CODE = build_js_code(
    t,
    speech_lang=get_speech_lang(st.session_state.lang),
    chapter=st.session_state.chapter,
    timer_min=st.session_state.timer_min,
    demo_mode=bool(st.session_state.demo_mode),
    demo_data=(demo_protagonist(trait=(t.get('traits') or [""])[0])
               if st.session_state.demo_mode else None),
)

HTML_CODE = build_html_code(
    t, CSS_CODE, JS_CODE,
    lang_code=get_html_lang(st.session_state.lang),
    chapter_title=dynamic_title,
    timer_min=st.session_state.timer_min,
    # En demo NO se carga Firebase: aislamiento total del tribunal.
    firebase_js=("" if st.session_state.demo_mode
                 else build_firebase_js(FIREBASE_CONFIG, APP_VERSION)),
    demo_mode=bool(st.session_state.demo_mode),
)

# Altura más adaptable que los 900px fijos de antes (Streamlit exige
# un número; el scroll interno absorbe pantallas pequeñas).
components.html(HTML_CODE, height=1050, scrolling=True)
