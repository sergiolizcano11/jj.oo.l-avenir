# Refactor modular — J.O. De l'Avenir

Reorganización del código en bloques/carpetas, igual que en la app del dragón.
No se ha cambiado ningún texto, pregunta, opción, código, umbral ni
comportamiento: solo se ha movido cada bloque a su carpeta y se han ajustado
los imports y las llamadas mínimas para que funcione igual.

La versión original queda intacta en `main`; esta reorganización va en la rama
`refactor/modular-jjoo-avenir` para poder comparar las dos en Streamlit, sin
fusionar todavía.

## Estructura

- `app.py` — principal/orquestador: configuración de la página, estado de
  sesión (idioma, capítulo, temporizador), barra lateral y montaje final del
  HTML que se muestra.
- `data/translations.py` — diccionarios de textos en francés y español y el
  idioma del lector de voz (TTS).
- `core/reports.py` — backend en Python: datos de ejemplo, Excel, carnet del
  alumno en PDF, diploma y informe de analíticas en PDF.
- `ui/sidebar.py` — barra lateral: herramientas (TTS y micrófono), carnet y
  diploma, y zona del profesor con capítulo, temporizador y analíticas.
- `ui/styles.py` — todo el CSS de la app (modos Zen y DUA, chatbot, dock...).
- `ui/scripts.py` — todo el JavaScript: misiones, arcade con sus preguntas,
  códigos secretos, diario, votaciones, mapa, temporizador y chatbot.
- `ui/views.py` — todo el HTML de las pantallas: login, menú, perfil,
  misiones, arcade, mapa, diario y evaluación.
- `requirements.txt` — sin cambios.

Nota: se han retirado los imports que no se usaban en ningún sitio
(`qrcode`, `tempfile`, `os`, `json`); el QR estaba importado pero no se
generaba ninguno. No cambia el comportamiento.

## Comprobación realizada

- Todos los archivos compilan (`py_compile`).
- Los 636 textos del original se conservan idénticos en el conjunto
  refactorizado (mismo multiconjunto de textos, sin faltar ni sobrar
  ninguno), y también los 146 números (umbrales de XP, temporizador, etc.).
- Ejecutando el original y el refactorizado con sustitutos de Streamlit, el
  HTML final generado es idéntico byte a byte en francés y en español, con
  distintos capítulos y temporizadores, y también con la zona del profesor
  abierta; las llamadas de la barra lateral coinciden igualmente.

## Mejoras posibles (apuntadas, NO aplicadas)

Lista para revisar con Sergio antes de tocar nada. Ninguna está aplicada en
esta rama:

1. **Las misiones no se pueden validar tal como están definidas**: al crear
   las misiones en el JavaScript no se les pone ni el código (`code`) ni el
   ODD (`odd`), pero la ventana de misión muestra `m.odd` y la validación
   compara con `m.code`. Sin datos guardados de una versión anterior que sí
   los tuviera, ningún código validará una misión. Es lo primero que habría
   que revisar.
2. **Pantallas que no se pintan al entrar**: la lista de nominados de la
   evaluación y el diario no se renderizan al iniciar ni al navegar (solo
   tras votar o guardar una entrada), así que al abrir esas secciones pueden
   salir vacías aunque haya datos. Igual con la barra de impacto global (el
   JavaScript busca una clase que el HTML no tiene), la estrella dorada (no
   existe el elemento) y la ventana final de leyenda (nunca se abre).
3. **Capítulo y temporizador por sesión, no para la clase**: el control del
   profesor cambia el capítulo solo en su propia sesión de Streamlit; cada
   alumno entra con el capítulo 1 en su dispositivo. Para desbloquear
   capítulos a toda la clase a la vez haría falta un estado compartido.
4. **Progreso guardado solo en cada navegador** (`localStorage`): se pierde
   si se borran los datos del navegador, no se comparte entre dispositivos,
   en un dispositivo compartido se mezclan alumnos, y el «impacto global» en
   realidad se calcula con el XP individual. Además, los títulos de misión
   guardados quedan en el idioma en que se guardaron.
5. **Analíticas y Excel con datos de ejemplo fijos**: los porcentajes de
   error, el informe PDF y el Excel salen siempre con los mismos números de
   demostración, no con datos reales del alumnado. Conviene decidir si se
   conectan a datos reales o se marcan claramente como ejemplo, sobre todo
   si se enseña al tribunal.
6. **Seguridad en el cliente**: la contraseña del profesor y los códigos
   secretos están en el código que ve cualquiera (los códigos solo están en
   base64, que se lee de vuelta sin esfuerzo), y el diario y el chat meten el
   texto del alumno con `innerHTML`, lo que permite inyectar HTML. Para un
   uso en clase puede valer, pero mejor saberlo y valorar mover la zona del
   profesor a secretos de Streamlit.
7. **Arcade**: la respuesta correcta es siempre la primera opción y las
   opciones no se mezclan, así que se aprende el truco enseguida. Además se
   puede repetir el mismo quiz y sumar XP cada vez sin límite.
8. **Idiomas a medias**: la interfaz solo tiene francés y español (el inglés
   solo está en respuestas del chatbot), y quedan textos fijos en francés
   aunque se elija español (dock inferior, botón del portfolio, aviso del
   temporizador, placeholder del chat). El título dinámico del capítulo se
   calcula pero no se usa.
9. **Dependencias externas y conexión**: fuentes, Bootstrap, Font Awesome,
   Lottie (con versión «latest» sin fijar), la foto de fondo, html2pdf y el
   mapa de Google se cargan de internet; sin conexión o si un CDN falla, la
   app se degrada. Para enseñarla al tribunal convendría fijar versiones y
   tener un plan sin internet. El mapa además apunta a unas coordenadas
   concretas del centro.
10. **Accesibilidad**: el zoom está desactivado en el móvil
    (`user-scalable=no`), casi todo se pulsa con `div` sin teclado ni
    etiquetas para lector de pantalla, y el lector de voz de las preguntas
    siempre habla en francés aunque la interfaz esté en español.
11. **PDF con acentos y nombres**: los PDF se generan en latin-1 con fuente
    Arial; nombres con caracteres fuera de ese juego (emojis, por ejemplo)
    pueden romper la descarga, y los errores se silencian con `except`
    genéricos, igual que el cazador de errores global del JavaScript, que
    oculta fallos en vez de mostrarlos. Eso dificulta saber qué ha fallado
    en clase.
12. **Mapa y temporizador**: arrastrar los pines con HTML5 no funciona bien
    con el dedo en móvil y las posiciones no se guardan; el temporizador no
    se puede pausar ni reiniciar una vez lanzado.
13. **Detalles de perfil y sesión**: el nombre no se recorta de espacios, no
    hay forma de cambiar de alumno en el mismo dispositivo sin borrar todo,
    y el botón de reinicio actúa sobre el navegador donde se pulsa.
14. **Versiones y tamaño**: algunas librerías están fijadas a versiones
    antiguas (`fpdf`, `streamlit-audiorec`), el TTS y el micrófono dependen
    de servicios externos y permisos del navegador, y la app se muestra con
    una altura fija de 900px que puede no encajar en todas las pantallas.


## Actualización 13-12-2026: mejoras aplicadas

Las 14 mejoras de arriba ya están aplicadas, junto con avatares nuevos
y especiales con código del profesor, voz en preguntas/respuestas/
misiones en el idioma elegido y misiones con instrucciones paso a
paso. Detalle completo, límites y configuración del secreto del
profesor en `MEJORAS.md`.
