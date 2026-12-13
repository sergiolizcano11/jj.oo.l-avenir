# ==========================================================
# Configuración web de Firebase (proyecto de Sergio: jjoo-lavenir)
#
# OJO: esto NO es un secreto. La configuración web de Firebase es un
# identificador público del proyecto (viaja en el navegador de cada
# alumno); la seguridad real la ponen Authentication y las reglas de
# Firestore (ver firestore.rules y FIREBASE.md). Nunca pongas aquí
# claves privadas ni archivos de cuenta de servicio.
# ==========================================================

FIREBASE_CONFIG = {
    "apiKey": "AIzaSyB2OrvmdPm2BFlZmlxgsfj4qFLces7TTnQ",
    "authDomain": "jjoo-lavenir.firebaseapp.com",
    "projectId": "jjoo-lavenir",
    "storageBucket": "jjoo-lavenir.firebasestorage.app",
    "messagingSenderId": "910180396328",
    "appId": "1:910180396328:web:839221e80f5fd9eee8b41d",
}

# Versión de la app que se guarda junto al progreso y en los errores
# de la nube, para saber con qué versión se generó cada dato.
APP_VERSION = "2026-12-13-firebase1"
