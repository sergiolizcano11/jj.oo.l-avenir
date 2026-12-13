import io
import re
import unicodedata

import pandas as pd
from fpdf import FPDF

# ==========================================================
# 2. BACKEND Y GENERADORES DE PDF (PYTHON)
# Mejoras: nombres con acentos/emojis no rompen el PDF,
# compatible con fpdf2, y datos de ejemplo etiquetados como tal.
# ==========================================================

def _pdf_text(text):
    """Deja el texto en latin-1 seguro para las fuentes Arial de FPDF.

    Conserva acentos (á, é, ñ, ü...), transliterar lo que se pueda
    (œ -> oe) y retira emojis/caracteres fuera de latin-1 en vez de
    romper la descarga.
    """
    text = str(text or "")
    replacements = {"œ": "oe", "Œ": "OE", "æ": "ae", "Æ": "AE",
                    "’": "'", "‘": "'", "“": '"', "”": '"',
                    "–": "-", "—": "-", "…": "...", "€": "EUR"}
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    # Descomponer y recomponer: mantiene acentos latin-1, quita el resto
    text = unicodedata.normalize("NFC", text)
    text = text.encode("latin-1", "ignore").decode("latin-1")
    text = re.sub(r"\s+", " ", text).strip()
    return text or "Athlete"


def _pdf_bytes(pdf):
    """fpdf2 devuelve bytearray; el fpdf antiguo, str latin-1."""
    out = pdf.output(dest="S")
    if isinstance(out, (bytes, bytearray)):
        return bytes(out)
    return out.encode("latin-1", "ignore")


def get_mock_data():
    """Datos de EJEMPLO (ficticios). Etiquetados como ejemplo en la
    propia tabla para que nunca se confundan con alumnado real."""
    return pd.DataFrame({
        'Tipo': ['EJEMPLO', 'EJEMPLO'],
        'Équipe': ['Les Titans', 'Eco-Warriors'],
        'Missions Validées': [5, 4],
        'XP Moyen': [850, 620],
    })


def generate_excel(df, sheet_name='Suivi'):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    return buffer.getvalue()


def create_player_card(name, trait):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 28)
    pdf.cell(210, 15, _pdf_text("ACCRÉDITATION OFFICIELLE"), 0, 1, 'C')
    pdf.set_font("Arial", 'B', 35)
    pdf.cell(210, 30, _pdf_text(name).upper(), 0, 1, 'C')
    pdf.set_font("Arial", 'I', 18)
    pdf.cell(210, 15, _pdf_text(f"Atout: {trait}"), 0, 1, 'C')
    return _pdf_bytes(pdf)


def generate_diploma(name):
    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.add_page()
    pdf.set_line_width(5)
    pdf.set_draw_color(255, 215, 0)
    pdf.rect(10, 10, 277, 190)
    pdf.set_font("Arial", 'B', 45)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(277, 40, _pdf_text("DIPLÔME D'EXCELLENCE"), 0, 1, 'C')
    pdf.set_font("Arial", 'I', 20)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(277, 20, _pdf_text("Décerné avec honneur à :"), 0, 1, 'C')
    pdf.set_font("Arial", 'B', 55)
    pdf.set_text_color(220, 20, 60)
    pdf.cell(277, 30, _pdf_text(name).upper(), 0, 1, 'C')
    pdf.set_font("Arial", '', 16)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(277, 20, _pdf_text("Pour sa participation exceptionnelle, son engagement envers les ODD et le Fair-Play."), 0, 1, 'C')
    pdf.set_font("Arial", 'I', 14)
    pdf.cell(277, 20, _pdf_text("Projet : J.O. De l'Avenir"), 0, 1, 'C')
    return _pdf_bytes(pdf)


def generate_analytics_report(rows=None):
    """Informe de analíticas.

    Sin ``rows``: informe de EJEMPLO, etiquetado claramente como
    ficticio en el propio PDF. Con ``rows`` (progresos reales
    importados por el profesor): informe con datos reales.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 20)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(200, 15, _pdf_text("RAPPORT: LEARNING ANALYTICS (LOMLOE)"), 0, 1, 'C')
    pdf.set_text_color(0, 0, 0)

    if rows:
        pdf.set_font("Arial", 'B', 13)
        pdf.set_text_color(0, 128, 0)
        pdf.cell(200, 10, _pdf_text(f"DONNEES REELLES - {len(rows)} eleve(s) importe(s)"), 0, 1, 'L')
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", '', 12)
        total_xp = sum(int(r.get("XP", 0) or 0) for r in rows)
        total_missions = sum(int(r.get("Misiones validadas", 0) or 0) for r in rows)
        pdf.cell(200, 8, _pdf_text(f"XP total de la classe : {total_xp}"), 0, 1, 'L')
        pdf.cell(200, 8, _pdf_text(f"Missions validees (total) : {total_missions}"), 0, 1, 'L')
        pdf.ln(4)
        for r in rows:
            line = (f"- {r.get('Alumno', '')} : {r.get('XP', 0)} XP, "
                    f"{r.get('Misiones validadas', 0)} mission(s), "
                    f"{r.get('Entradas diario', 0)} entree(s) journal, "
                    f"{r.get('Preguntas arcade acertadas', 0)} question(s) arcade")
            pdf.cell(200, 8, _pdf_text(line), 0, 1, 'L')
        return _pdf_bytes(pdf)

    # --- Ejemplo ficticio, etiquetado sin ambigüedad ---
    pdf.set_font("Arial", 'B', 14)
    pdf.set_text_color(220, 20, 60)
    pdf.cell(200, 10, _pdf_text("EXEMPLE FICTIF - DONNEES DE DEMONSTRATION"), 0, 1, 'C')
    pdf.cell(200, 10, _pdf_text("(aucun eleve reel : importez les progres pour un rapport reel)"), 0, 1, 'C')
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(200, 10, _pdf_text("Taux d'erreur par categorie (Interdisciplinaire) - EXEMPLE:"), 0, 1, 'L')
    pdf.set_font("Arial", '', 12)
    pdf.cell(200, 8, _pdf_text("- Futur Simple: 68% (Action requise: Revoir les terminaisons)"), 0, 1, 'L')
    pdf.cell(200, 8, _pdf_text("- Partitifs: 45% (Action requise: Exercices pratiques)"), 0, 1, 'L')
    pdf.cell(200, 8, _pdf_text("- Mathematiques: 30%"), 0, 1, 'L')
    pdf.cell(200, 8, _pdf_text("- SVT (ODD): 15%"), 0, 1, 'L')
    pdf.cell(200, 8, _pdf_text("- Geographie: 10%"), 0, 1, 'L')
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    pdf.set_text_color(220, 20, 60)
    pdf.cell(200, 10, _pdf_text("Conclusion Formative (EXEMPLE) : Le systeme a detecte une lacune en grammaire."), 0, 1, 'L')
    return _pdf_bytes(pdf)


def generate_class_excel(rows, summary=None, class_code="", demo=False):
    """Excel de un curso: hoja de alumnos + hoja de resumen.

    Con ``demo=True`` (bloque 3) todo va etiquetado DEMO en el propio
    archivo para que nunca se confunda con evaluación real.
    """
    buffer = io.BytesIO()
    df = pd.DataFrame(rows or [])
    if "doc_id" in df.columns:
        df = df.drop(columns=["doc_id"])
    if demo and not df.empty:
        df.insert(0, "Tipo", "DEMO")
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        sheet = f"DEMO {class_code}" if demo else f"Curso {class_code}"
        df.to_excel(writer, index=False, sheet_name=(sheet or "Curso")[:31])
        if summary:
            summary_df = pd.DataFrame([summary])
            if demo:
                summary_df.insert(0, "Tipo", "DEMO")
            summary_df.to_excel(writer, index=False, sheet_name="Resumen")
    return buffer.getvalue()


def generate_class_report(rows, summary, class_code="", demo=False):
    """PDF de un curso para evaluar (alias, sin datos personales).

    Con ``demo=True`` el título y la cabecera dicen DEMO/datos de
    ejemplo en el propio PDF (bloque 3, tribunal)."""
    rows = rows or []
    summary = summary or {}
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", 'B', 20)
    pdf.set_text_color(0, 102, 204)
    title = f"RAPPORT DE CLASSE - {class_code}" if class_code else "RAPPORT DE CLASSE"
    if demo:
        title = "DEMO - " + title
    pdf.cell(200, 15, _pdf_text(title), 0, 1, 'C')
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 8, _pdf_text(
        (f"DEMO - donnees d'exemple, aucun eleve reel - "
         f"{summary.get('alumnos', len(rows))} alias de demonstration")
        if demo else
        (f"Donnees reelles Firebase - {summary.get('alumnos', len(rows))} eleve(s) "
         f"(alias uniquement, sans donnees personnelles)")), 0, 1, 'L')
    pdf.set_font("Arial", '', 12)
    pdf.cell(200, 8, _pdf_text(
        f"XP moyenne : {summary.get('xp_media', 0)} - XP totale : "
        f"{summary.get('xp_total', 0)} - Missions validees : "
        f"{summary.get('misiones_completadas', 0)}"), 0, 1, 'L')
    ods = summary.get('ods_trabajados') or []
    pdf.cell(200, 8, _pdf_text(
        "ODD travailles : " + (", ".join(str(o) for o in ods) if ods else "-")),
        0, 1, 'L')
    pdf.ln(4)
    if not rows:
        pdf.cell(200, 8, _pdf_text("Aucun eleve dans ce cours pour le moment."),
                 0, 1, 'L')
    for r in rows:
        line = (f"- {r.get('Alias', '')} : niveau {r.get('Nivel', '')}, "
                f"{r.get('XP', 0)} XP, missions {r.get('Misiones', '0/6')} "
                f"({r.get('Misiones hechas', '') or '-'}), "
                f"arcade {r.get('Preguntas arcade', 0)}, "
                f"journal {r.get('Entradas diario', 0)}, "
                f"maj {str(r.get('Última actualización', ''))[:10]}")
        pdf.multi_cell(200, 8, _pdf_text(line))
    return _pdf_bytes(pdf)
