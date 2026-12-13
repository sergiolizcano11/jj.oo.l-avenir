"""Bloque 2: panel del profesor por cursos/años (barra lateral).

Solo se muestra tras la contraseña del profesor. Lee Firestore desde
el servidor con la cuenta de servicio de los Secrets de Streamlit
(core/teacher_data.py); sin esa clave muestra instrucciones y el
fallback de importar progresos sigue disponible en ui/sidebar.py.
"""
import json

import pandas as pd
import streamlit as st

from core.classes import (
    ARCHIVED_ONLY, NO_CLASS, backup_bytes, class_rows, class_summary,
    filter_students, list_classes, normalize_class_code,
)
from core.reports import generate_class_excel, generate_class_report
from core.teacher_data import TeacherDataError, get_teacher_store

_SETUP_EXAMPLE = """prof_password = "tu-contraseña-del-profesor"

[firebase_service_account]
type = "service_account"
project_id = "jjoo-lavenir"
private_key_id = "…"
private_key = "-----BEGIN PRIVATE KEY-----\\n…\\n-----END PRIVATE KEY-----\\n"
client_email = "…@jjoo-lavenir.iam.gserviceaccount.com"
client_id = "…"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
"""


def _setup_instructions(t):
    st.markdown(f"**{t['teacher_panel_title']}**")
    st.caption(t['teacher_panel_desc'])
    st.warning(t['teacher_setup_title'])
    st.markdown(
        "1. Firebase Console → ⚙️ **Configuración del proyecto** → "
        "**Cuentas de servicio** → **Generar nueva clave privada**. "
        "Se descarga un archivo JSON: es una clave privada, no la "
        "subas a GitHub ni la pegues en el chat.\n"
        "2. Streamlit → tu app → **Manage app** → **Settings** → "
        "**Secrets**: pega `prof_password` y la tabla "
        "`firebase_service_account` con los valores de ese JSON "
        "(formato de ejemplo abajo, sin valores reales).\n"
        "3. Guarda los Secrets, reinicia la app (**Reboot app**) y "
        "vuelve a esta zona: aparecerá el botón para cargar tu clase.\n"
        "4. Publica también las reglas nuevas de `firestore.rules` "
        "en Firebase → Firestore → Reglas (ver FIREBASE.md)."
    )
    st.code(_SETUP_EXAMPLE, language="toml")
    st.caption(
        "Alternativa aceptada: pegar todo el JSON como texto en "
        "`firebase_service_account = \"{...}\"`.")


def render_teacher_panel(t):
    """Panel por curso/año. Devuelve True si hay lectura real activa."""
    st.markdown("---")
    store = get_teacher_store(st.secrets)
    if store is None:
        _setup_instructions(t)
        return False

    st.markdown(f"**{t['teacher_panel_title']}**")
    st.caption(t['teacher_panel_desc'])

    if st.button(t['teacher_load_btn'], use_container_width=True,
                 key="teacher_load"):
        try:
            with st.spinner("Firebase…"):
                st.session_state.teacher_docs = store.list_students()
            st.session_state.pop("teacher_backup_ready", None)
        except TeacherDataError as exc:
            st.error(t['teacher_error'].format(code=exc.code) + str(exc))

    docs = st.session_state.get("teacher_docs")
    if docs is None:
        return True
    st.success(t['teacher_loaded'].format(n=len(docs)))

    classes = list_classes(docs)
    options = classes + [NO_CLASS, ARCHIVED_ONLY]

    def label(code):
        if code == NO_CLASS:
            return t['teacher_no_class']
        if code == ARCHIVED_ONLY:
            return t['teacher_archived_class']
        return code

    selected = st.selectbox(t['teacher_select_class'], options,
                            format_func=label, key="teacher_class")
    show_archived = st.checkbox(t['teacher_show_archived'],
                                key="teacher_show_archived")
    rows = class_rows(docs, selected,
                      include_archived=show_archived or selected == ARCHIVED_ONLY)
    summary = class_summary(rows)
    display_code = "" if selected in (NO_CLASS, ARCHIVED_ONLY) else selected

    if not rows:
        st.info(t['teacher_no_data'])
    else:
        st.write(t['teacher_summary'].format(
            alumnos=summary["alumnos"], xp_media=summary["xp_media"],
            misiones=summary["misiones_completadas"],
            ods=", ".join(str(o) for o in summary["ods_trabajados"]) or "-"))
        table = pd.DataFrame(rows).drop(columns=["doc_id"], errors="ignore")
        st.dataframe(table, use_container_width=True, hide_index=True)
        st.bar_chart(table.set_index("Alias")["XP"])

        suffix = (display_code or "sin-clase").lower()
        st.download_button(
            t['teacher_excel'],
            data=generate_class_excel(rows, summary, display_code),
            file_name=f"curso_{suffix}.xlsx", use_container_width=True,
            key="teacher_excel_dl")
        try:
            st.download_button(
                t['teacher_pdf'],
                data=generate_class_report(rows, summary, display_code),
                file_name=f"curso_{suffix}.pdf", mime="application/pdf",
                use_container_width=True, key="teacher_pdf_dl")
        except Exception as exc:
            st.error(t['teacher_error'].format(code="JJOO-E401") + str(exc))

    # Copia de seguridad previa, obligatoria antes de archivar/borrar.
    if selected == ARCHIVED_ONLY:
        backup = json.dumps(
            {"app": "J.O. De l'Avenir", "archivedOnly": True,
             "students": filter_students(docs, ARCHIVED_ONLY)},
            ensure_ascii=False, indent=2, default=str).encode("utf-8")
    else:
        backup = backup_bytes(docs, selected)
    if True:
        if st.download_button(
                t['teacher_backup'], data=backup,
                file_name=f"copia_{(display_code or 'sin-clase').lower()}.json",
                mime="application/json", use_container_width=True,
                key="teacher_backup_dl"):
            st.session_state.teacher_backup_ready = selected

    active_docs = filter_students(docs, selected) \
        if selected != ARCHIVED_ONLY else {}
    if active_docs:
        st.markdown(f"**{t['teacher_archive_title']}**")
        st.caption(t['teacher_archive_desc'])
        confirm = st.text_input(t['teacher_confirm_label'],
                                key="teacher_archive_confirm")
        expected = display_code or "SIN-CLASE"
        backup_done = st.session_state.get("teacher_backup_ready") == selected
        if not backup_done:
            st.caption("⬆️ " + t['teacher_backup'])
        if st.button(t['teacher_archive_btn'], type="primary",
                     use_container_width=True,
                     disabled=not (backup_done
                                   and normalize_class_code(confirm) == expected),
                     key="teacher_archive_btn"):
            try:
                done = store.archive_students(list(active_docs), display_code)
                st.success(t['teacher_archived_ok'].format(n=done))
                st.session_state.teacher_docs = store.list_students()
                st.session_state.pop("teacher_backup_ready", None)
                st.rerun()
            except TeacherDataError as exc:
                st.error(t['teacher_error'].format(code=exc.code) + str(exc))

    archived_docs = filter_students(docs, selected, include_archived=True)
    archived_docs = {i: d for i, d in archived_docs.items()
                     if str(i) in {r["doc_id"] for r in rows
                                    if r["Archivado"] == "Sí"}}
    if archived_docs:
        st.markdown(f"**{t['teacher_delete_title']}**")
        st.caption(t['teacher_delete_desc'])
        confirm_delete = st.text_input(t['teacher_delete_confirm'],
                                       key="teacher_delete_confirm")
        if st.button(t['teacher_delete_btn'], type="primary",
                     use_container_width=True,
                     disabled=confirm_delete.strip().upper() != "BORRAR",
                     key="teacher_delete_btn"):
            try:
                done = store.delete_students(list(archived_docs))
                st.success(t['teacher_deleted_ok'].format(n=done))
                st.session_state.teacher_docs = store.list_students()
                st.rerun()
            except TeacherDataError as exc:
                st.error(t['teacher_error'].format(code=exc.code) + str(exc))
    return True
