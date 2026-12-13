"""Importación de progresos exportados por el alumnado.

El alumno exporta su progreso desde la app como un código copiable:
``JOAVENIR1.<base64 utf-8 del JSON>.<checksum sha256[:10]>``
El profesor pega esos códigos en la zona admin y aquí se decodifican
para generar analíticas REALES (sin inventar datos).
"""
import base64
import hashlib
import json

PREFIX = "JOAVENIR1."


def decode_progress_code(code):
    """Devuelve el dict de progreso o lanza ValueError con el motivo."""
    code = (code or "").strip()
    if not code.startswith(PREFIX):
        raise ValueError("prefijo no reconocido")
    parts = code[len(PREFIX):].rsplit(".", 1)
    if len(parts) != 2:
        raise ValueError("formato incompleto")
    payload_b64, checksum = parts
    # Restaurar padding de base64 si el alumno lo perdió al copiar
    payload_b64 += "=" * (-len(payload_b64) % 4)
    try:
        raw = base64.b64decode(payload_b64, validate=False)
        text = raw.decode("utf-8")
    except Exception as exc:
        raise ValueError(f"base64/utf-8 no válido: {exc}") from exc
    if hashlib.sha256(text.encode("utf-8")).hexdigest()[:10] != checksum:
        raise ValueError("checksum no coincide (código cortado o modificado)")
    try:
        data = json.loads(text)
    except Exception as exc:
        raise ValueError(f"JSON no válido: {exc}") from exc
    if not isinstance(data, dict) or "user" not in data:
        raise ValueError("el código no contiene un perfil de alumno")
    return data


def summarise_progress(data):
    """Resume un progreso importado en una fila para analíticas."""
    user = data.get("user", {}) or {}
    missions = data.get("missions", []) or []
    journal = data.get("journal", []) or []
    return {
        "Alumno": str(user.get("name", "")).strip() or "(sin nombre)",
        "XP": int(user.get("xp", 0) or 0),
        "Misiones validadas": sum(1 for m in missions if isinstance(m, dict) and m.get("completed")),
        "Entradas diario": len(journal),
        "Preguntas arcade acertadas": len(user.get("arcadeDone", []) or []),
        "Voto evaluación": str(user.get("myVote", "") or ""),
        "Avatar especial": "Sí" if user.get("unlockedSpecials") else "No",
    }


def parse_progress_codes(text):
    """Parsea varios códigos (uno por línea). Devuelve (filas, errores)."""
    rows, errors = [], []
    for i, line in enumerate((text or "").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(summarise_progress(decode_progress_code(line)))
        except ValueError as exc:
            errors.append(f"Línea {i}: {exc}")
    return rows, errors
