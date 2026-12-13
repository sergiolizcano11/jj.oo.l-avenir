# Códigos de error de la app (JJOO-E…)

Cuando algo falla en el navegador del alumno, la app muestra un aviso
con un código, por ejemplo: «Petit souci technique… (JJOO-E101)».
El alumno solo tiene que decir ese código al profesor; con él sabemos
en qué zona de la app ocurrió el fallo sin pedirle datos personales.

El registro completo (código, zona, fecha y mensaje técnico breve, sin
datos personales; últimos 50) queda guardado en el navegador y se puede
ver, copiar o borrar en **Perfil → Registro de errores**. Además, si
Firebase responde, cada error (salvo los E203 de la propia nube) se
copia a la colección `errors` de Firestore, que solo Sergio puede leer
en la consola (ver `FIREBASE.md`). La zona del
profesor de la barra lateral no puede leer ese registro (vive en el
iframe de la app), por eso se consulta desde el perfil del alumno.

## Catálogo estable

| Código | Zona | Qué suele significar |
|---|---|---|
| `JJOO-E101` | Misiones | Fallo al pintar/abrir las misiones |
| `JJOO-E102` | Navegación | Fallo al cambiar de pantalla |
| `JJOO-E201` | Guardado local | No se pudo guardar en el navegador (permisos/cuota); se sigue en memoria |
| `JJOO-E202` | Importar/exportar | Código de progreso no válido o fallo al importarlo |
| `JJOO-E203` | Sincronización nube | Firebase no responde (sin red, Auth anónimo sin activar o reglas sin publicar); la app sigue en local y el estado se ve abajo a la izquierda. Se registra sin aviso emergente, como mucho una vez cada 5 minutos, y no se sube a la colección de errores para no inundarla |
| `JJOO-E301` | Voz (TTS) | El navegador no pudo leer en voz alta |
| `JJOO-E401` | PDF | Fallo al generar el portfolio PDF |
| `JJOO-E402` | Panel del profesor (lectura) | El servidor no pudo leer la clase de Firebase (clave de servicio en Secrets, red o permisos); la app del alumno sigue funcionando |
| `JJOO-E403` | Panel del profesor (archivar/borrar) | Fallo al archivar o borrar un curso desde el panel; comprobar en Firebase qué documentos cambiaron antes de repetir |
| `JJOO-E404` | Modo demostración | Fallo o acción real intentada dentro de la demo del tribunal; la demo no toca Firebase ni alumnos reales, salir y volver a entrar suele bastar |
| `JJOO-E501` | Mapa | Fallo con los pines/mapa |
| `JJOO-E601` | Chat/diario | Fallo en el coach o el diario |
| `JJOO-E701` | Arcade | Fallo en un quiz del arcade |
| `JJOO-E801` | Avatares/códigos | Fallo con avatares especiales o códigos secretos |
| `JJOO-E900` | Desconocido | Error global sin zona identificada |

El cazador global de errores asigna el código según la zona que se
deduce del mensaje/pila cuando es posible, y `JJOO-E900` si no.
Los códigos no cambian entre versiones: si Sergio nos dice «salió un
E101», es misiones, hoy y dentro de un mes.
