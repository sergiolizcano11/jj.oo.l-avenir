import io

import pandas as pd
from fpdf import FPDF

# ==========================================================
# 2. BACKEND Y GENERADORES DE PDF (PYTHON)
# ==========================================================
def get_mock_data():
    return pd.DataFrame({'Équipe': ['Les Titans', 'Eco-Warriors'], 'Missions Validées': [5, 4], 'XP Moyen': [850, 620]})

def generate_excel(df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Suivi')
    return buffer.getvalue()

def create_player_card(name, trait):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 28)
    pdf.cell(210, 15, "ACCRÉDITATION OFFICIELLE", 0, 1, 'C')
    pdf.set_font("Arial", 'B', 35)
    pdf.cell(210, 30, name.upper(), 0, 1, 'C')
    pdf.set_font("Arial", 'I', 18)
    pdf.cell(210, 15, f"Atout: {trait}", 0, 1, 'C')
    return pdf.output(dest='S').encode('latin-1')

def generate_diploma(name):
    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.add_page()
    pdf.set_line_width(5)
    pdf.set_draw_color(255, 215, 0)
    pdf.rect(10, 10, 277, 190)
    pdf.set_font("Arial", 'B', 45)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(277, 40, "DIPLÔME D'EXCELLENCE", 0, 1, 'C')
    pdf.set_font("Arial", 'I', 20)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(277, 20, "Décerné avec honneur à :", 0, 1, 'C')
    pdf.set_font("Arial", 'B', 55)
    pdf.set_text_color(220, 20, 60)
    pdf.cell(277, 30, name.upper(), 0, 1, 'C')
    pdf.set_font("Arial", '', 16)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(277, 20, "Pour sa participation exceptionnelle, son engagement envers les ODD et le Fair-Play.", 0, 1, 'C')
    pdf.set_font("Arial", 'I', 14)
    pdf.cell(277, 20, "Projet : J.O. De l'Avenir", 0, 1, 'C')
    return pdf.output(dest='S').encode('latin-1')

def generate_analytics_report():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 20)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(200, 15, "RAPPORT: LEARNING ANALYTICS (LOMLOE)", 0, 1, 'C')
    pdf.set_font("Arial", 'B', 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(200, 10, "Taux d'erreur par categorie (Interdisciplinaire):", 0, 1, 'L')
    pdf.set_font("Arial", '', 12)
    pdf.cell(200, 8, "- Futur Simple: 68% (Action requise: Revoir les terminaisons)", 0, 1, 'L')
    pdf.cell(200, 8, "- Partitifs: 45% (Action requise: Exercices pratiques)", 0, 1, 'L')
    pdf.cell(200, 8, "- Mathematiques: 30%", 0, 1, 'L')
    pdf.cell(200, 8, "- SVT (ODD): 15%", 0, 1, 'L')
    pdf.cell(200, 8, "- Geographie: 10%", 0, 1, 'L')
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    pdf.set_text_color(220, 20, 60)
    pdf.cell(200, 10, "Conclusion Formative : Le systeme a detecte une lacune en grammaire.", 0, 1, 'L')
    return pdf.output(dest='S').encode('latin-1')
