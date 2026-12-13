"""Bloque 2: clases por curso/año y resumen para el profesor.

Compartimento propio, sin Streamlit ni Firebase: normalización del
código de clase, nivel desde XP, fila de alumno para la tabla del
profesor, resumen de clase y copia de seguridad. Así se puede probar
con datos simulados y reutilizar en Excel/PDF.

Privacidad: el código de clase (p. ej. ``2ESO-A-2026``) se guarda en
claro en Firestore porque lo conoce toda la clase y el profesor
necesita filtrar/listar sus cursos; no es un secreto fuerte ni un
dato personal. Lo que identifica al alumno es su alias (número de
lista que asigna el profesor, p. ej. ``A07``); la correspondencia
alias -> alumno vive fuera de la app, en el cuaderno del profesor.
Sin nombres ni apellidos de menores en la nube.
"""
import json
import re
import unicodedata
from datetime import datetime, timezone

# Mismos umbrales que el home del alumno (ui/home.py).
LEVEL_THRESHOLDS = [0, 50, 100, 200, 350, 500, 750, 1000]

# ODS de cada misión (id -> número ODS), para el resumen de clase.
MISSION_ODS = {1: 1, 2: 10, 3: 13, 4: 16, 5: 2, 6: 11}

NO_CLASS = ""          # alumnos antiguos / de prueba sin clase
ARCHIVED_ONLY = "__ARCHIVED__"


def normalize_class_code(value):
    """Normaliza un código de clase: mayúsculas, sin acentos, guiones.

    ``" 2 eso_a 2026 "`` -> ``"2-ESO-A-2026"``. Vacío -> ``""``
    (alumno sin clase, válido para migración/pruebas).
    """
    text = unicodedata.normalize("NFD", str(value or ""))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.upper().strip()
    text = re.sub(r"[\s_/]+", "-", text)
    text = re.sub(r"[^A-Z0-9-]", "", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text[:24]


def is_valid_class_code(value):
    """Vacío (sin clase) o 3-24 caracteres con al menos letra y dígito."""
    code = normalize_class_code(value)
    if not code:
        return True
    return (3 <= len(code) <= 24
            and any(c.isalpha() for c in code)
            and any(c.isdigit() for c in code))


def level_for_xp(xp):
    xp = max(0, int(xp or 0))
    level = 1
    for i, threshold in enumerate(LEVEL_THRESHOLDS):
        if xp >= threshold:
            level = i + 1
    return level


def _progress_of(doc):
    progress = (doc or {}).get("progress") or {}
    return progress if isinstance(progress, dict) else {}


def student_class_code(doc):
    """Código de clase de un documento Firestore (top-level o progreso)."""
    doc = doc or {}
    code = doc.get("classCode")
    if not code:
        user = _progress_of(doc).get("user") or {}
        code = user.get("classCode")
    return normalize_class_code(code)


def is_archived(doc):
    """Archivado para su curso actual.

    Si el alumno se une después a otro curso (classCode distinto del
    archivado), vuelve a contar como activo en ese curso nuevo.
    """
    doc = doc or {}
    if not doc.get("archived"):
        return False
    archived_for = normalize_class_code(doc.get("archivedClassCode"))
    return archived_for == student_class_code(doc)


def summarise_student(doc_id, doc):
    """Fila de tabla del profesor a partir de un documento Firestore."""
    doc = doc or {}
    progress = _progress_of(doc)
    user = progress.get("user") or {}
    missions = progress.get("missions") or []
    done_ids = sorted(
        int(m["id"]) for m in missions
        if isinstance(m, dict) and m.get("completed") and str(m.get("id", "")).isdigit()
    )
    xp = int(user.get("xp", 0) or 0)
    return {
        "doc_id": str(doc_id),
        "Clase": student_class_code(doc),
        "Alias": str(doc.get("alias") or user.get("name") or "").strip() or "(sin alias)",
        "XP": xp,
        "Nivel": level_for_xp(xp),
        "Misiones": f"{len(done_ids)}/6",
        "Misiones hechas": ", ".join(str(i) for i in done_ids),
        "ODS trabajados": ", ".join(str(MISSION_ODS[i]) for i in done_ids if i in MISSION_ODS),
        "Preguntas arcade": len(user.get("arcadeDone") or []),
        "Entradas diario": len(progress.get("journal") or []),
        "Última actualización": str(doc.get("updatedAt") or progress.get("updatedAt") or ""),
        "Archivado": "Sí" if is_archived(doc) else "No",
    }


def list_classes(docs):
    """Códigos de clase activos detectados, ordenados (sin duplicados)."""
    codes = {student_class_code(d) for d in (docs or {}).values()}
    return sorted(c for c in codes if c)


def filter_students(docs, class_code, include_archived=False):
    """Documentos de un curso (o sin clase / solo archivados).

    ``class_code`` vacío = alumnos sin clase (pruebas/antiguos).
    ``ARCHIVED_ONLY`` = archivados de cualquier curso.
    """
    wanted = normalize_class_code(class_code)
    out = {}
    for doc_id, doc in (docs or {}).items():
        archived = is_archived(doc)
        if class_code == ARCHIVED_ONLY:
            if archived:
                out[doc_id] = doc
            continue
        if student_class_code(doc) != wanted:
            continue
        if archived and not include_archived:
            continue
        out[doc_id] = doc
    return out


def class_rows(docs, class_code, include_archived=False):
    rows = [summarise_student(i, d)
            for i, d in filter_students(docs, class_code, include_archived).items()]
    return sorted(rows, key=lambda r: (r["Alias"].lower(), r["doc_id"]))


def class_summary(rows):
    rows = rows or []
    ods = sorted({int(x) for r in rows
                  for x in str(r.get("ODS trabajados", "")).split(",")
                  if x.strip().isdigit()})
    total_missions = sum(
        int(str(r.get("Misiones", "0/6")).split("/")[0] or 0) for r in rows)
    return {
        "alumnos": len(rows),
        "xp_media": round(sum(r["XP"] for r in rows) / len(rows), 1) if rows else 0,
        "xp_total": sum(r["XP"] for r in rows),
        "misiones_completadas": total_missions,
        "ods_trabajados": ods,
    }


def backup_bytes(docs, class_code):
    """Copia de seguridad JSON del curso antes de archivar/borrar.

    Incluye los documentos tal cual (alias y progreso, sin códigos de
    recuperación: nunca estuvieron en la nube) y la fecha de copia.
    """
    selected = filter_students(docs, class_code, include_archived=True)
    payload = {
        "app": "J.O. De l'Avenir",
        "classCode": normalize_class_code(class_code),
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "students": selected,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2,
                      default=str).encode("utf-8")
