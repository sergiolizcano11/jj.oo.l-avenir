import streamlit as st
import streamlit.components.v1 as components

from core.class_state import get_class_state
from data.firebase_config import APP_VERSION, FIREBASE_CONFIG
from data.translations import get_html_lang, get_speech_lang, translations
from ui.firebase import build_firebase_js
from ui.scripts import build_js_code
from ui.sidebar import render_sidebar
from ui.styles import CSS_CODE
from ui.views import build_html_code

# ==========================================================
# 1. CONFIGURACIÓN Y DICCIONARIOS
# ==========================================================
st.set_page_config(page_title="J.O. De l'Avenir", layout="wide", initial_sidebar_state="collapsed", page_icon="🏅")

if 'lang' not in st.session_state:
    st.session_state.lang = 'Français'

# Capítulo y temporizador compartidos con toda la clase (ver
# core/class_state.py): el profesor los cambia y cada sesión los
# recoge al recargar/interactuar.
class_state = get_class_state()
st.session_state.chapter = int(class_state["chapter"])
st.session_state.timer_min = int(class_state["timer_min"])

t = translations.get(st.session_state.lang, translations['Français'])
dynamic_title = t['chap_titles'][st.session_state.chapter]

# ==========================================================
# 3. BARRA LATERAL DEL PROFESOR Y ANALÍTICAS
# ==========================================================
render_sidebar()

# La barra lateral puede haber cambiado capítulo/temporizador/idioma:
# recoger los valores finales antes de montar la app.
st.session_state.chapter = int(class_state["chapter"])
st.session_state.timer_min = int(class_state["timer_min"])
t = translations.get(st.session_state.lang, translations['Français'])
dynamic_title = t['chap_titles'][st.session_state.chapter]

# Ocultar footer y menú principal, pero DEJAR VISIBLE la flecha lateral del profesor
st.markdown("<style>#MainMenu {visibility: hidden;} footer {visibility: hidden;} .block-container {padding:0; padding-top: 1rem;}</style>", unsafe_allow_html=True)

JS_CODE = build_js_code(
    t,
    speech_lang=get_speech_lang(st.session_state.lang),
    chapter=st.session_state.chapter,
    timer_min=st.session_state.timer_min,
)

HTML_CODE = build_html_code(
    t, CSS_CODE, JS_CODE,
    lang_code=get_html_lang(st.session_state.lang),
    chapter_title=dynamic_title,
    timer_min=st.session_state.timer_min,
    firebase_js=build_firebase_js(FIREBASE_CONFIG, APP_VERSION),
)

# Altura más adaptable que los 900px fijos de antes (Streamlit exige
# un número; el scroll interno absorbe pantallas pequeñas).
components.html(HTML_CODE, height=1050, scrolling=True)
