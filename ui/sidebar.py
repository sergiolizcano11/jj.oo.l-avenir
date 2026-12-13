import io

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from gtts import gTTS
from st_audiorec import st_audiorec

from core.reports import (
    generate_analytics_report,
    generate_diploma,
    generate_excel,
    create_player_card,
    get_mock_data,
)
from data.translations import get_tts_lang, translations

# ==========================================================
# 3. BARRA LATERAL DEL PROFESOR Y ANALÍTICAS
# ==========================================================
def render_sidebar():
    with st.sidebar:
        st.selectbox("🌐 Langue / Idioma", ["Français", "Español"], key='lang')
        t = translations.get(st.session_state.lang, translations['Français'])
    
        st.title(t['tools'])
    
        with st.expander(t.get('tts', "Lecteur")):
            text_to_speak = st.text_input("", "Allez!")
            if st.button("🔊" if 'listen' not in t else t['listen']):
                try:
                    tts = gTTS(text=text_to_speak, lang=get_tts_lang(st.session_state.lang))
                    audio_bytes = io.BytesIO()
                    tts.write_to_fp(audio_bytes)
                    st.audio(audio_bytes, format='audio/mp3')
                except Exception as e:
                    st.error("Erreur TTS")

        with st.expander(t.get('mic', "Micro")):
            wav_audio_data = st_audiorec()
            if wav_audio_data is not None:
                st.audio(wav_audio_data, format='audio/wav')

        st.divider()
    
        st.markdown(f"### {t.get('card', 'Carte')}")
        player_name = st.text_input(t.get('name', 'Nom'), "Athlète")
        player_trait = st.selectbox(t.get('trait', 'Atout'), t.get('traits', []))
    
        col_pdf1, col_pdf2 = st.columns(2)
        with col_pdf1:
            if st.button("🎒 Card"):
                try:
                    pdf_data = create_player_card(player_name, player_trait)
                    st.download_button("📥 PDF", pdf_data, file_name="carte.pdf", mime="application/pdf")
                except: st.error("Erreur")
        with col_pdf2:
            if st.button("🎓 Diplôme"):
                try:
                    diploma_data = generate_diploma(player_name)
                    st.download_button("📥 PDF", diploma_data, file_name="diplome.pdf", mime="application/pdf")
                except: st.error("Erreur")

        st.divider()
    
        st.markdown(f"### {t.get('admin', 'Admin')}")
        password = st.text_input(t.get('pass', 'Mot de passe'), type="password")
    
        if password == "prof123": 
            st.success("Admin Connecté")
        
            # CONTROLES DEL PROFESOR
            col1, col2, col3 = st.columns([1,2,1])
            if col1.button("⏪"): st.session_state.chapter = max(1, st.session_state.chapter - 1)
            col2.markdown(f"<div style='text-align:center;'>{st.session_state.chapter}</div>", unsafe_allow_html=True)
            if col3.button("⏩"): st.session_state.chapter = min(6, st.session_state.chapter + 1)
        
            # TEMPORIZADOR MODIFICABLE PARA EL ESCAPE ROOM
            st.markdown("---")
            st.markdown("**⏱️ Timer Escape Room**")
            st.session_state.timer_min = st.number_input("Minutes", 1, 120, st.session_state.timer_min)
        
            st.download_button("📥 Rapport Excel", data=generate_excel(get_mock_data()), file_name="rapport.xlsx", use_container_width=True)
        
            st.markdown("---")
            st.markdown(f"**{t['analytics_title']}**")
            analytics_data = pd.DataFrame({
                'Catégorie': ['Futur', 'Partitifs', 'Maths', 'Bio', 'Géo'],
                'Erreurs (%)': [68, 45, 30, 15, 10]
            }).set_index('Catégorie')
            st.bar_chart(analytics_data)
        
            try:
                analytics_pdf = generate_analytics_report()
                st.download_button("📊 Télécharger Rapport PDF", analytics_pdf, file_name="learning_analytics.pdf", mime="application/pdf", use_container_width=True)
            except: pass

            st.markdown("---")
            if st.button("🗑️ Réinitialiser / Borrar Todo", type="primary", use_container_width=True):
                st.warning("⚠️ Action irréversible.")
                components.html("""
                <script>
                    try {
                        localStorage.removeItem('jo_avenir_2026');
                        window.parent.location.reload();
                    } catch(e) { console.error("Error al resetear:", e); }
                </script>
            """, height=0)
