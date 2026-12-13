# Códigos de error de la app (JJOO-E…)

Cuando algo falla en el navegador del alumno, la app muestra un aviso
con un código, por ejemplo: «Petit souci technique… (JJOO-E101)».
El alumno solo tiene que decir ese código al profesor; con él sabemos
en qué zona de la app ocurrió el fallo sin pedirle datos personales.

El registro completo (código, zona, fecha y mensaje técnico breve, sin
datos personales; últimos 50) queda guardado en el navegador y se puede
ver, copiar o borrar en **Perfil → Registro de errores**. La zona del
profesor de la barra lateral no puede leer ese registro (vive en el
iframe de la app), por eso se consulta desde el perfil del alumno.

## Catálogo estable

| Código | Zona | Qué suele significar |
|---|---|---|
| `JJOO-E101` | Misiones | Fallo al pintar/abrir las misiones |
| `JJOO-E102` | Navegación | Fallo al cambiar de pantalla |
| `JJOO-E201` | Guardado local | No se pudo guardar en el navegador (permisos/cuota); se sigue en memoria |
| `JJOO-E202` | Importar/exportar | Código de progreso no válido o fallo al importarlo |
| `JJOO-E301` | Voz (TTS) | El navegador no pudo leer en voz alta |
| `JJOO-E401` | PDF | Fallo al generar el portfolio PDF |
| `JJOO-E501` | Mapa | Fallo con los pines/mapa |
| `JJOO-E601` | Chat/diario | Fallo en el coach o el diario |
| `JJOO-E701` | Arcade | Fallo en un quiz del arcade |
| `JJOO-E801` | Avatares/códigos | Fallo con avatares especiales o códigos secretos |
| `JJOO-E900` | Desconocido | Error global sin zona identificada |

El cazador global de errores asigna el código según la zona que se
deduce del mensaje/pila cuando es posible, y `JJOO-E900` si no.
Los códigos no cambian entre versiones: si Sergio nos dice «salió un
E101», es misiones, hoy y dentro de un mes.
