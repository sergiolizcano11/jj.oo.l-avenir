"""Bloque 3: modo demostración para el tribunal (interfaz Streamlit).

- ``render_demo_entry``: botón de entrada SOLO dentro de la zona del
  profesor tras su contraseña (ui/sidebar.py); sin sesión de profesor
  autenticada no se pinta ni se puede activar, para que el alumnado
  no pueda darle. ``?demo=1`` tampoco entra directo (ver app.py).
- ``render_demo_bar``: ya dentro de demo, aviso permanente, guion
  guiado de 7 pasos con siguiente/anterior y salida que restaura el
  estado anterior y vuelve a la zona del profesor autenticada.
- ``render_demo_panel``: panel del profesor con la clase de ejemplo
  DEMO-2ESO (tabla, resumen, errores frecuentes, Excel/PDF DEMO) y
  las acciones reales desactivadas con aviso.

Aislamiento: este módulo no importa core/teacher_data ni toca
Firebase; los datos salen de data/demo.py vía core/demo_state.py.
La app del alumno recibe el atleta demo en memoria y no carga el
script de Firebase (ver app.py y ui/scripts.py).
"""
import pandas as pd
import streamlit as st

from core.demo_state import demo_rows, demo_summary, enter_demo, exit_demo
from core.reports import generate_class_excel, generate_class_report
from data.demo import DEMO_CLASS_CODE, DEMO_ERROR_RATES, DEMO_GUIDE


def _enter():
    # Solo el profesor autenticado puede abrir la demo.
    if not st.session_state.get("prof_authenticated"):
        st.session_state.demo_mode = False
        st.session_state.demo_query_blocked = True
        st.rerun()
        return
    enter_demo(st.session_state)
    st.session_state.demo_query_blocked = False
    try:
        st.query_params["demo"] = "1"
    except Exception:
        pass
    st.rerun()


def _exit():
    # prof_authenticated se conserva: al salir se vuelve a la zona
    # del profesor ya autenticada, sin reescribir la contraseña.
    exit_demo(st.session_state)
    st.session_state.demo_query_blocked = False
    try:
        if "demo" in st.query_params:
            del st.query_params["demo"]
    except Exception:
        pass
    st.rerun()


_DEMO_CSS = """
<style>
/* Barra demo bien visible: tarjeta ámbar sobre la app, botón grande.
   Las clases st-key-* salen de las claves de contenedor/botón. */
.st-key-demo_bar {
    position: relative; z-index: 5;
    margin: 0 0 0.75rem 0; padding: 0.75rem 1rem;
    border: 3px solid #FFB100; border-radius: 16px;
    background: linear-gradient(135deg, #FFF7E0, #FFE9B8);
    box-shadow: 0 4px 14px rgba(0,0,0,0.25);
}
.st-key-demo_bar p, .st-key-demo_bar li { color: #1b1b1b; }
.st-key-demo_bar button p,
.st-key-demo_enter_teacher_btn button p,
.st-key-demo_exit_sidebar_btn button p { color: inherit !important; }
.st-key-demo_bar button[kind="primary"],
.st-key-demo_enter_teacher_btn button[kind="primary"],
.st-key-demo_exit_sidebar_btn button[kind="primary"] { color: #ffffff; }
.st-key-demo_bar button, .st-key-demo_enter_teacher_btn button,
.st-key-demo_exit_sidebar_btn button {
    min-height: 3.5rem; font-size: 1.1rem; font-weight: 800;
    white-space: normal; line-height: 1.25;
}
@media (max-width: 640px) {
    .st-key-demo_bar { padding: 0.5rem 0.6rem; }
    .st-key-demo_bar button { min-height: 3.25rem; font-size: 1rem; }
    /* Guion compacto en móvil: aviso, salir y paso sin scroll largo */
    .st-key-demo_bar [data-testid="stVerticalBlock"] { gap: 0.5rem; }
    .st-key-demo_bar h3 { font-size: 1.15rem; padding: 0.25rem 0; }
    .st-key-demo_bar p, .st-key-demo_bar li { font-size: 0.92rem; }
}
</style>
"""


def _demo_container():
    """Contenedor con clave para el CSS (respaldo si la versión es vieja)."""
    try:
        return st.container(key="demo_bar")
    except TypeError:
        return st.container()


def render_demo_entry(t, key="demo_enter_teacher_btn"):
    """Botón de entrada demo: solo zona del profesor autenticada.

    Si se llamara desde cualquier sitio sin autenticación, no pinta
    nada: el alumnado no ve botón demo en ninguna pantalla.
    """
    if not st.session_state.get("prof_authenticated"):
        return
    st.markdown(_DEMO_CSS, unsafe_allow_html=True)
    if st.button(t['demo_enter'], type="primary", use_container_width=True,
                 key=key):
        _enter()
    st.caption(t['demo_enter_help'])


def render_demo_exit(t, key="demo_exit_sidebar_btn"):
    """Botón de salida demo de respaldo (barra lateral)."""
    st.markdown(_DEMO_CSS, unsafe_allow_html=True)
    if st.button(t['demo_exit'], type="primary", use_container_width=True,
                 key=key):
        _exit()


def render_demo_bar(t):
    """Aviso + guion + salida (zona principal, solo ya en demo).

    Fuera de demo no pinta nada: la entrada está únicamente en la
    zona del profesor tras contraseña. Ya dentro, va lo primero de
    la zona principal, en tarjeta ámbar, visible sin scroll.
    """
    if not st.session_state.get("demo_mode"):
        return
    with _demo_container():
        _render_demo_bar_inner(t)


def _render_demo_bar_inner(t):
    st.markdown(_DEMO_CSS, unsafe_allow_html=True)

    st.warning(t['demo_banner'])
    guide = DEMO_GUIDE.get(st.session_state.get("lang")) or DEMO_GUIDE["Español"]
    step = max(0, min(int(st.session_state.get("demo_step", 0)), len(guide) - 1))
    st.session_state.demo_step = step

    col_guide, col_exit = st.columns([2, 1])
    with col_guide:
        label = (t['demo_guide_close'] if st.session_state.get("demo_guide_open", True)
                 else t['demo_guide_open'])
        if st.button("🎤 " + label, use_container_width=True, key="demo_guide_btn"):
            st.session_state.demo_guide_open = not st.session_state.get(
                "demo_guide_open", True)
            st.rerun()
    with col_exit:
        if st.button(t['demo_exit'], type="primary", use_container_width=True,
                     key="demo_exit_btn"):
            _exit()

    if st.session_state.get("demo_guide_open", True):
        current = guide[step]
        st.markdown(f"**{t['demo_guide_title']}** · " + t['demo_step_of'].format(
            n=step + 1, total=len(guide)))
        st.markdown(f"### {current['title']}")
        st.markdown(f"- {current['click']}\n- {current['say']}\n- {current['shows']}")
        col_prev, col_next = st.columns(2)
        with col_prev:
            if st.button(t['demo_prev'], use_container_width=True,
                         disabled=step == 0, key="demo_prev_btn"):
                st.session_state.demo_step = step - 1
                st.rerun()
        with col_next:
            if st.button(t['demo_next'], use_container_width=True,
                         disabled=step >= len(guide) - 1, key="demo_next_btn"):
                st.session_state.demo_step = step + 1
                st.rerun()
    st.caption(t['demo_offline_note'])


def render_demo_panel(t):
    """Panel del profesor DEMO (barra lateral, tras su contraseña)."""
    st.markdown("---")
    st.markdown(f"**{t['demo_panel_title']}**")
    st.caption(t['demo_panel_desc'])
    st.warning(t['demo_banner'])

    rows = demo_rows()
    summary = demo_summary(rows)
    st.write(t['teacher_summary'].format(
        alumnos=summary["alumnos"], xp_media=summary["xp_media"],
        misiones=summary["misiones_completadas"],
        ods=", ".join(str(o) for o in summary["ods_trabajados"]) or "-"))
    table = pd.DataFrame(rows).drop(columns=["doc_id"], errors="ignore")
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.bar_chart(table.set_index("Alias")["XP"])

    st.markdown(f"**{t['demo_analytics_title']}**")
    errors = pd.DataFrame(
        DEMO_ERROR_RATES, columns=["Catégorie (DEMO)", "Erreurs (%) (DEMO)"]
    ).set_index("Catégorie (DEMO)")
    st.bar_chart(errors)

    try:
        st.download_button(
            t['demo_excel'],
            data=generate_class_excel(rows, summary, DEMO_CLASS_CODE, demo=True),
            file_name="curso_demo-2eso_DEMO.xlsx", use_container_width=True,
            key="demo_excel_dl")
        st.download_button(
            t['demo_pdf'],
            data=generate_class_report(rows, summary, DEMO_CLASS_CODE, demo=True),
            file_name="curso_demo-2eso_DEMO.pdf", mime="application/pdf",
            use_container_width=True, key="demo_pdf_dl")
    except Exception as exc:  # JJOO-E401, como el resto de PDF
        st.error(t['teacher_error'].format(code="JJOO-E401") + str(exc))

    # Acciones reales desactivadas en demo, con aviso visible.
    st.caption(t['demo_disabled_note'])
    st.button(t['teacher_load_btn'], use_container_width=True, disabled=True,
              key="demo_load_disabled")
    st.button(t['teacher_archive_btn'], type="primary",
              use_container_width=True, disabled=True, key="demo_archive_disabled")
    st.button(t['teacher_delete_btn'], type="primary",
              use_container_width=True, disabled=True, key="demo_delete_disabled")
