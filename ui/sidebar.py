import io

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from gtts import gTTS

try:
    from st_audiorec import st_audiorec
except Exception:  # micrófono opcional: la app sigue sin él
    st_audiorec = None

from core.class_state import get_class_state, set_chapter, set_timer_min
from core.progress import parse_progress_codes
from core.reports import (
    generate_analytics_report,
    generate_diploma,
    generate_excel,
    create_player_card,
    get_mock_data,
)
from data.translations import get_tts_lang, translations
from ui.demo import render_demo_entry, render_demo_exit, render_demo_panel
from ui.teacher_panel import render_teacher_panel

# Contraseña por defecto SOLO si no hay secreto configurado en Streamlit.
# Para cambiarla: Streamlit Cloud -> Settings -> Secrets -> prof_password = "..."
_DEFAULT_PASSWORD = "prof123"


def _configured_password():
    try:
        value = st.secrets.get("prof_password")
    except Exception:
        value = None
    return str(value) if value else None


def _prof_logout():
    """Cierra la sesión de profesor (y con ella el acceso a demo)."""
    st.session_state.prof_authenticated = False
    st.session_state.demo_mode = False
    st.session_state["prof_password_input"] = ""


# ==========================================================
# 3. BARRA LATERAL DEL PROFESOR Y ANALÍTICAS
# ==========================================================
def render_sidebar():
    class_state = get_class_state()
    with st.sidebar:
        # Opciones desde translations: Français, Español y English siempre
        st.selectbox("🌐 Langue / Idioma / Language",
                     list(translations.keys()), key='lang')
        t = translations.get(st.session_state.lang, translations['Français'])

        st.title(t['tools'])

        # Bloque 3: en demo la barra lateral es SOLO el panel de
        # ejemplo. Nada de contraseña real, Firebase, importar
        # progresos, capítulo compartido ni borrado de alumnos.
        if st.session_state.get("demo_mode"):
            st.warning(t['demo_banner'])
            # Salida de respaldo también en la lateral.
            render_demo_exit(t)
            render_demo_panel(t)
            return

        # Sin entrada demo aquí: solo aparece dentro de la zona del
        # profesor tras su contraseña (abajo), para que el alumnado
        # no pueda darle aunque abra la barra lateral.
        with st.expander(t.get('tts', "Lecteur")):
            text_to_speak = st.text_input("", "Allez!")
            if st.button(t.get('listen', "🔊")):
                try:
                    tts = gTTS(text=text_to_speak, lang=get_tts_lang(st.session_state.lang))
                    audio_bytes = io.BytesIO()
                    tts.write_to_fp(audio_bytes)
                    st.audio(audio_bytes, format='audio/mp3')
                except Exception as e:
                    st.error(f"{t['tts_error']}{e}")

        with st.expander(t.get('mic', "Micro")):
            if st_audiorec is None:
                st.info(t['mic_unavailable'])
            else:
                wav_audio_data = st_audiorec()
                if wav_audio_data is not None:
                    st.audio(wav_audio_data, format='audio/wav')

        st.divider()

        st.markdown(f"### {t.get('card', 'Carte')}")
        # La barra lateral Python no conoce el perfil creado en el iframe JS:
        # el alumno escribe aquí el mismo nombre para su carnet/diploma.
        st.caption(t.get('card_name_note', ''))
        player_name = st.text_input(t.get('name', 'Nom'), "",
                                    placeholder="Athlète").strip() or "Athlète"
        player_trait = st.selectbox(t.get('trait', 'Atout'), t.get('traits', []))

        col_pdf1, col_pdf2 = st.columns(2)
        with col_pdf1:
            if st.button("🎒 Card"):
                try:
                    pdf_data = create_player_card(player_name, player_trait)
                    st.download_button("📥 PDF", pdf_data, file_name="carte.pdf", mime="application/pdf")
                except Exception as e:
                    st.error(f"{t['pdf_error']}{e}")
        with col_pdf2:
            if st.button("🎓 Diplôme"):
                try:
                    diploma_data = generate_diploma(player_name)
                    st.download_button("📥 PDF", diploma_data, file_name="diplome.pdf", mime="application/pdf")
                except Exception as e:
                    st.error(f"{t['pdf_error']}{e}")

        st.divider()

        st.markdown(f"### {t.get('admin', 'Admin')}")
        configured = _configured_password()
        expected = configured if configured else _DEFAULT_PASSWORD
        # Autenticación antes de pintar el aviso: si la contraseña
        # recién escrita es correcta, el aviso no debe quedarse en
        # pantalla junto a la zona ya autenticada.
        typed = st.session_state.get("prof_password_input") or ""
        if typed:
            # Contraseña escrita: manda ella. En blanco se conserva
            # la sesión ya autenticada (p. ej. al salir de la demo).
            st.session_state.prof_authenticated = (typed == expected)
        if st.session_state.get("prof_authenticated"):
            st.session_state.demo_query_blocked = False
        elif st.session_state.get("demo_query_blocked"):
            # Llegó con ?demo=1 sin autenticar: app normal y aviso
            # aquí, en la zona del profesor, de por dónde se entra.
            st.info(t['demo_query_blocked'])
        password = st.text_input(t.get('pass', 'Mot de passe'),
                                 type="password", key="prof_password_input")
        if password:
            st.session_state.prof_authenticated = (password == expected)
        if st.session_state.get("prof_authenticated"):
            st.session_state.demo_query_blocked = False
            st.success(t['admin_connected'])
            st.button(t['prof_logout'], key="prof_logout_btn",
                      on_click=_prof_logout)
            if configured:
                st.caption(t['prof_secret_ok'])
            else:
                st.warning(t['prof_default_warn'])
            st.caption(t['class_state_note'])
            st.caption(t.get('teacher_error_note', ''))

            # --- Bloque 3: demo solo para el profesor autenticado ---
            st.markdown("---")
            st.markdown(f"**{t['demo_teacher_title']}**")
            render_demo_entry(t, key="demo_enter_teacher_btn")

            # CONTROLES DEL PROFESOR (compartidos con toda la clase)
            col1, col2, col3 = st.columns([1, 2, 1])
            if col1.button("⏪"):
                st.session_state.chapter = set_chapter(class_state["chapter"] - 1)
            col2.markdown(
                f"<div style='text-align:center;'>{class_state['chapter']} · "
                f"{t['chap_titles'][class_state['chapter']]}</div>",
                unsafe_allow_html=True)
            if col3.button("⏩"):
                st.session_state.chapter = set_chapter(class_state["chapter"] + 1)

            # TEMPORIZADOR COMPARTIDO PARA EL ESCAPE ROOM
            st.markdown("---")
            st.markdown("**⏱️ Timer Escape Room**")
            timer_val = st.number_input(t['timer_label'], 1, 120,
                                        int(class_state["timer_min"]))
            if int(timer_val) != int(class_state["timer_min"]):
                st.session_state.timer_min = set_timer_min(timer_val)

            # --- Bloque 2: panel del profesor por cursos/años ---
            render_teacher_panel(t)

            # --- Analíticas: ejemplo etiquetado + datos reales importados ---
            st.markdown("---")
            st.markdown(f"**{t['analytics_title']}**")
            st.warning(t['analytics_example'])
            analytics_data = pd.DataFrame({
                'Catégorie': ['Futur', 'Partitifs', 'Maths', 'Bio', 'Géo'],
                'Erreurs (%)': [68, 45, 30, 15, 10]
            }).set_index('Catégorie')
            st.bar_chart(analytics_data)
            st.download_button(t['excel_example'],
                               data=generate_excel(get_mock_data(), sheet_name='EJEMPLO'),
                               file_name="rapport_exemple.xlsx", use_container_width=True)
            try:
                st.download_button(t['report_example'], generate_analytics_report(),
                                   file_name="learning_analytics_exemple.pdf",
                                   mime="application/pdf", use_container_width=True)
            except Exception as e:
                st.error(f"{t['pdf_error']}{e}")

            st.markdown("---")
            st.markdown(f"**{t['import_progress_title']}**")
            st.caption(t['import_progress_desc'])
            pasted = st.text_area("JOAVENIR1....", height=120, key='progress_codes')
            uploaded = st.file_uploader(".txt", type=["txt"], key='progress_file')
            if st.button(t['import_progress_btn'], use_container_width=True):
                text = pasted or ""
                if uploaded is not None:
                    try:
                        text += "\n" + uploaded.getvalue().decode("utf-8", "ignore")
                    except Exception as e:
                        st.error(str(e))
                rows, errors = parse_progress_codes(text)
                for err in errors:
                    st.error(err)
                st.session_state.real_progress_rows = rows

            rows = st.session_state.get('real_progress_rows') or []
            if rows:
                st.success(t['analytics_real'])
                st.write(f"{t['students_imported']}{len(rows)}")
                real_df = pd.DataFrame(rows)
                st.dataframe(real_df, use_container_width=True)
                st.bar_chart(real_df.set_index('Alumno')['XP'])
                st.download_button(t['excel_real'],
                                   data=generate_excel(real_df, sheet_name='Datos reales'),
                                   file_name="rapport_reel.xlsx", use_container_width=True)
                try:
                    st.download_button(t['report_real'], generate_analytics_report(rows),
                                       file_name="learning_analytics_reel.pdf",
                                       mime="application/pdf", use_container_width=True)
                except Exception as e:
                    st.error(f"{t['pdf_error']}{e}")

            st.markdown("---")
            confirm_reset = st.checkbox("⚠️ " + t['reset_all'])
            if st.button(t['reset_all'], type="primary", use_container_width=True,
                         disabled=not confirm_reset):
                components.html("""
                <script>
                    try {
                        ['jo_avenir_2026', 'jo_avenir_2026_backup',
                         'jo_avenir_2026_students_v2', 'jo_avenir_2026_current',
                         'jo_avenir_zen', 'jo_avenir_dua'].forEach(function(k) {
                            localStorage.removeItem(k);
                        });
                        window.parent.location.reload();
                    } catch(e) { console.error("Error al resetear:", e); }
                </script>
            """, height=0)
