"""Bloque 2: lectura del profesor desde el servidor de Streamlit.

La clave privada de la cuenta de servicio de Firebase vive SOLO en
los Secrets de Streamlit (``firebase_service_account``), nunca en el
repositorio, el chat ni los logs. Con ella, el servidor (no el
navegador del alumno) puede listar la colección ``students`` y
archivar/borrar por curso; las reglas de Firestore siguen impidiendo
listados desde el cliente.

Se usa la API REST de Firestore con google-auth (más ligera que
firebase-admin y suficiente: listar, actualizar campos, borrar).
La interfaz ``list_students/archive_students/delete_students`` se
puede sustituir por un doble simulado en tests.
"""
import json
from datetime import datetime, timezone

from core.classes import normalize_class_code

FIRESTORE_BASE = "https://firestore.googleapis.com/v1"
SCOPES = ["https://www.googleapis.com/auth/datastore"]


class TeacherDataError(RuntimeError):
    """Error del panel del profesor (JJOO-E402 lectura / E403 archivo)."""

    def __init__(self, message, code="JJOO-E402"):
        super().__init__(message)
        self.code = code


def _plain(value):
    """Convierte AttrDict de st.secrets y similares a dict/list simples."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def parse_service_account(secret):
    """Acepta la cuenta de servicio como tabla TOML o como JSON string.

    Devuelve el dict o ``None`` si no está configurada / no es válida.
    Nunca incluye el contenido en mensajes de error.
    """
    if not secret:
        return None
    data = secret
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except Exception:
            return None
    data = _plain(data)
    if not isinstance(data, dict):
        return None
    required = ("project_id", "client_email", "private_key")
    if any(not data.get(k) for k in required):
        return None
    data = dict(data)
    # En TOML la clave suele pegarse con \n literales.
    data["private_key"] = str(data["private_key"]).replace("\\n", "\n")
    data.setdefault("type", "service_account")
    data.setdefault("token_uri", "https://oauth2.googleapis.com/token")
    return data


def _decode_value(value):
    if not isinstance(value, dict):
        return value
    if "stringValue" in value:
        return value["stringValue"]
    if "integerValue" in value:
        return int(value["integerValue"])
    if "doubleValue" in value:
        return float(value["doubleValue"])
    if "booleanValue" in value:
        return bool(value["booleanValue"])
    if "nullValue" in value:
        return None
    if "timestampValue" in value:
        return value["timestampValue"]
    if "arrayValue" in value:
        return [_decode_value(v) for v in value["arrayValue"].get("values", [])]
    if "mapValue" in value:
        return {k: _decode_value(v)
                for k, v in value["mapValue"].get("fields", {}).items()}
    return value


def _encode_value(value):
    if isinstance(value, bool):
        return {"booleanValue": value}
    if isinstance(value, str):
        return {"stringValue": value}
    if value is None:
        return {"nullValue": None}
    raise TypeError(f"Tipo no soportado para parche: {type(value).__name__}")


class FirestoreTeacherStore:
    """Acceso servidor a Firestore con la cuenta de servicio."""

    def __init__(self, service_account, session=None):
        self._account = service_account
        self._project = service_account["project_id"]
        self._session = session  # inyectable en tests
        self._credentials = None

    def _http(self):
        if self._session is not None:
            return self._session
        import requests
        from google.auth.transport.requests import AuthorizedSession
        from google.oauth2 import service_account as sa

        if self._credentials is None:
            self._credentials = sa.Credentials.from_service_account_info(
                self._account, scopes=SCOPES)
        self._session = AuthorizedSession(self._credentials)
        # requests se importa para que el error de dependencia sea claro
        _ = requests
        return self._session

    def _url(self, path):
        return (f"{FIRESTORE_BASE}/projects/{self._project}"
                f"/databases/(default)/documents/{path}")

    def list_students(self):
        """Todos los documentos de students: {doc_id: dict}."""
        docs = {}
        page_token = None
        try:
            while True:
                params = {"pageSize": 300}
                if page_token:
                    params["pageToken"] = page_token
                resp = self._http().get(self._url("students"),
                                        params=params, timeout=30)
                if resp.status_code != 200:
                    raise TeacherDataError(
                        f"Firestore respondió {resp.status_code} al listar alumnos")
                payload = resp.json()
                for doc in payload.get("documents", []):
                    doc_id = doc.get("name", "").rsplit("/", 1)[-1]
                    docs[doc_id] = {
                        k: _decode_value(v)
                        for k, v in doc.get("fields", {}).items()
                    }
                page_token = payload.get("nextPageToken")
                if not page_token:
                    return docs
        except TeacherDataError:
            raise
        except Exception as exc:
            raise TeacherDataError(
                f"No se pudo leer Firestore desde el servidor: {exc}") from exc

    def _patch_fields(self, doc_id, fields):
        mask = "&".join(f"updateMask.fieldPaths={k}" for k in fields)
        body = {"fields": {k: _encode_value(v) for k, v in fields.items()}}
        resp = self._http().patch(
            f"{self._url('students/' + doc_id)}?{mask}",
            json=body, timeout=30)
        if resp.status_code != 200:
            raise TeacherDataError(
                f"Firestore respondió {resp.status_code} al actualizar un alumno",
                code="JJOO-E403")

    def archive_students(self, doc_ids, class_code):
        """Marca archivados SOLO los documentos dados (un curso).

        Archivar no borra: el progreso queda en Firestore con fecha y
        curso archivado, fuera de las vistas activas. Es la opción
        segura para evaluación; el borrado definitivo es aparte.
        """
        now = datetime.now(timezone.utc).isoformat()
        fields = {
            "archived": True,
            "archivedAt": now,
            "archivedClassCode": normalize_class_code(class_code),
        }
        done = 0
        try:
            for doc_id in doc_ids:
                self._patch_fields(doc_id, fields)
                done += 1
        except TeacherDataError:
            raise
        except Exception as exc:
            raise TeacherDataError(
                f"Fallo al archivar ({done} de {len(doc_ids)}): {exc}",
                code="JJOO-E403") from exc
        return done

    def delete_students(self, doc_ids):
        """Borrado definitivo de los documentos dados. Irreversible."""
        done = 0
        try:
            for doc_id in doc_ids:
                resp = self._http().delete(
                    self._url("students/" + doc_id), timeout=30)
                if resp.status_code not in (200, 204):
                    raise TeacherDataError(
                        f"Firestore respondió {resp.status_code} al borrar",
                        code="JJOO-E403")
                done += 1
        except TeacherDataError:
            raise
        except Exception as exc:
            raise TeacherDataError(
                f"Fallo al borrar ({done} de {len(doc_ids)}): {exc}",
                code="JJOO-E403") from exc
        return done


def get_teacher_store(secrets):
    """Store si hay cuenta de servicio en Secrets; si no, None."""
    try:
        secret = secrets.get("firebase_service_account") if secrets else None
    except Exception:
        secret = None
    account = parse_service_account(secret)
    return FirestoreTeacherStore(account) if account else None
