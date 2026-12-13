import streamlit as st
import streamlit.components.v1 as components

from data.translations import translations
from ui.scripts import build_js_code
from ui.sidebar import render_sidebar
from ui.styles import CSS_CODE
from ui.views import build_html_code

# ==========================================================
# 1. CONFIGURACIÓN Y DICCIONARIOS
# ==========================================================
st.set_page_config(page_title="J.O. De l'Avenir", layout="wide", initial_sidebar_state="collapsed", page_icon="🏅")

if 'lang' not in st.session_state: st.session_state.lang = 'Français'
if 'chapter' not in st.session_state: st.session_state.chapter = 1
if 'timer_min' not in st.session_state: st.session_state.timer_min = 45 # Temporizador por defecto

t = translations.get(st.session_state.lang, translations['Français'])
dynamic_title = t['chap_titles'][st.session_state.chapter]

# ==========================================================
# 3. BARRA LATERAL DEL PROFESOR Y ANALÍTICAS
# ==========================================================
render_sidebar()

# Ocultar footer y menú principal, pero DEJAR VISIBLE la flecha lateral del profesor
st.markdown("<style>#MainMenu {visibility: hidden;} footer {visibility: hidden;} .block-container {padding:0; padding-top: 1rem;}</style>", unsafe_allow_html=True)

JS_CODE = build_js_code(t)

HTML_CODE = build_html_code(t, CSS_CODE, JS_CODE)

components.html(HTML_CODE, height=900, scrolling=True)
