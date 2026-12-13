"""Estado compartido de la clase (capítulo y temporizador).

Antes cada sesión de Streamlit tenía su propio capítulo: el profesor lo
cambiaba en su pantalla y cada alumno seguía en el capítulo 1. Con
``st.cache_resource`` el diccionario vive en el servidor y lo comparten
todas las sesiones de la MISMA instancia de Streamlit Cloud, así que el
profesor desbloquea el capítulo para toda la clase y los alumnos lo ven
al recargar / interactuar.

Límite honesto: si Streamlit Cloud reinicia la instancia (o hay varias
réplicas), el estado vuelve a los valores por defecto. No es una base de
datos; para eso haría falta un servicio externo.
"""
import streamlit as st


@st.cache_resource
def get_class_state():
    """Diccionario compartido entre sesiones (una sola instancia)."""
    return {"chapter": 1, "timer_min": 45}


def set_chapter(chapter):
    state = get_class_state()
    state["chapter"] = max(1, min(6, int(chapter)))
    return state["chapter"]


def set_timer_min(minutes):
    state = get_class_state()
    state["timer_min"] = max(1, min(120, int(minutes)))
    return state["timer_min"]
