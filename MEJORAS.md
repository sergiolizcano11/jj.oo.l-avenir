# Mejoras aplicadas — J.O. De l'Avenir

Aplicadas el 13 de diciembre de 2026 sobre la rama
`refactor/modular-jjoo-avenir`, a petición de Sergio: todo lo apuntado
en `REFACTOR_NOTES.md` más avatares nuevos y especiales, voz en
preguntas/respuestas/misiones y misiones con instrucciones claras.
`main` sigue intacta. Ningún código (misión, secreto o avatar
especial) aparece en claro en este repositorio: solo hashes SHA-256.
Los códigos en claro los tiene el profesor fuera del repo.

## Lo nuevo que pidió Sergio

- **Más avatares**: 25 normales para elegir (iconos y emojis) en vez de 5.
- **Avatares especiales con código del profesor**: 6 avatares bloqueados
  (🦊 🐉 🦉 🐬 🦁 🚀) con candado. Solo se desbloquean escribiendo su
  código en la caja «Avatares especiales» (pantalla inicial o perfil);
  cada código desbloquea su avatar y queda guardado en el progreso de
  ese alumno. La comprobación usa SHA-256 (`crypto.subtle`, con
  implementación síncrona de reserva).
- **Voz en el idioma elegido**: botón 🔊 en cada pregunta del arcade, en
  **cada respuesta**, en la tarjeta de cada misión y en su ventana.
  Habla en fr-FR / es-ES / en-GB según el idioma elegido (antes siempre
  en francés). Pulsar el altavoz no selecciona la respuesta.
- **Misiones con instrucciones**: cada tarjeta y cada ventana muestran
  el objetivo, el ODS y los pasos de qué hay que hacer, además de cómo
  validar (pedir el código al profesor al terminar).

## Los 14 puntos de REFACTOR_NOTES.md

1. **Misiones validables**: cada misión tiene código (hash) y ODS
   definidos (1, 10, 13, 16, 2 y 11). Los datos guardados antiguos sin
   código/ODS/descripción se migran conservando lo completado.
2. **Pantallas que se pintan al entrar**: nominados, diario y misiones
   se renderizan al navegar; la barra de impacto usa el elemento
   correcto; la estrella dorada existe y abre la ventana de leyenda,
   que también se abre sola al completar todas las misiones o llegar
   a 1000 XP (una vez por alumno).
3. **Capítulo y temporizador compartidos**: estado en servidor con
   `st.cache_resource` (`core/class_state.py`). El profesor lo cambia
   y los alumnos lo ven al recargar/interactuar. **Límite**: vale para
   la misma instancia de Streamlit Cloud; si la instancia se reinicia,
   vuelve a capítulo 1 / 45 min. No es una base de datos.
4. **Progreso por alumno**: guardado separado por nombre normalizado en
   el navegador, con chips para entrar como un alumno ya guardado,
   cambiar de alumno sin borrar a los demás y exportar/importar el
   progreso con un código copiable (`JOAVENIR1.…`) para moverlo de
   dispositivo. La barra «global» se etiqueta honestamente como
   personal; el impacto de clase se calcula reuniendo exportaciones.
5. **Analíticas honestas**: los datos de ejemplo se etiquetan como
   EJEMPLO en pantalla, PDF y Excel. El profesor puede pegar (o subir
   en .txt) los códigos de progreso exportados por los alumnos y
   generar tabla, gráfica, Excel y PDF con **datos reales**.
6. **Seguridad**: contraseña del profesor desde `st.secrets`
   (`prof_password`); si no está configurada se usa la de por defecto
   y la zona profesor avisa de ello (sin mostrarla). Códigos secretos
   hasheados (antes base64) y texto del alumno escapado en diario y
   chat (sin `innerHTML` sin escapar).
7. **Arcade**: opciones mezcladas (la correcta ya no es siempre la
   primera) y XP solo la primera vez que se acierta cada pregunta;
   repetir avisa y no da más XP.
8. **Idiomas completos**: dock, portfolio, temporizador, chat y título
   de capítulo siguen el idioma elegido, y se añade **inglés** como
   tercer idioma de interfaz (todas las claves traducidas).
9. **Dependencias**: fuera Lottie «latest» (ni siquiera se usaba);
   html2pdf fijado; fondo con degradado de reserva si la foto falla;
   utilidades CSS mínimas si Bootstrap no carga. **Plan sin internet
   para el tribunal**: la app en Streamlit Cloud necesita internet;
   llevar capturas/vídeo de la app funcionando y, si se quiere demo
   en directo, conexión del móvil como respaldo. El mapa de Google y
   las fuentes también necesitan conexión (sin ella, la app sigue
   usable con el degradado y las fuentes del sistema).
10. **Accesibilidad**: zoom permitido en móvil, elementos pulsables con
    `role=button`, `tabindex`, Enter/Espacio y `aria-label`, foco
    visible y voz en el idioma elegido.
11. **PDF robustos**: nombres con acentos, eñes o emojis ya no rompen
    la descarga (transliteración a latin-1); errores visibles en la UI
    y aviso discreto en pantalla si algo falla en el navegador (antes
    se silenciaban).
12. **Mapa y temporizador**: pines arrastrables con Pointer Events
    (dedo y ratón, también flechas del teclado) con posiciones
    guardadas por alumno; temporizador con pausa, seguir y reiniciar.
13. **Perfil**: nombre recortado, cambiar de alumno en el mismo
    dispositivo y reinicio solo del alumno actual con confirmación.
14. **Versiones y tamaño**: `fpdf` → `fpdf2` (código compatible con
    ambos), pins aflojados, `qrcode` retirado (no se usaba),
    micrófono opcional si la librería falla y altura de la app
    ampliada a 1050px con scroll interno.

## Configurar la contraseña del profesor en Streamlit

1. En Streamlit Cloud, abre la app → menú ⋮ → **Settings** → **Secrets**.
2. Añade una línea: `prof_password = "la-contraseña-que-quieras"`
3. Guarda y reinicia la app. Desde entonces solo vale esa contraseña
   y desaparece el aviso de contraseña por defecto.

## Límites honestos que quedan

- El progreso vive en el navegador de cada alumno (con exportación
  manual para moverlo o entregarlo al profesor); no hay cuentas ni
  base de datos, así que borrar datos del navegador lo pierde si no
  se exportó antes.
- Capítulo/temporizador compartidos solo dentro de la misma instancia
  de Streamlit Cloud (ver punto 3).
- Los códigos se comprueban en el navegador con hashes: un alumno muy
  espabilado con acceso al código podría intentar fuerza bruta fuera
  de la app; para un uso en clase es suficiente, y los códigos se
  pueden cambiar regenerando sus hashes.
- Sin internet no hay Streamlit Cloud, mapa ni fuentes externas
  (ver plan en el punto 9).

## Corrección 13 dic 2026: misiones vacías en Streamlit + códigos de error

En vivo, la sección de misiones salía vacía con el aviso de «petit
souci technique». Causa raíz reproducida en Chromium real: en el
iframe de Streamlit (`about:srcdoc`, origen nulo),
`history.pushState(...)` lanza `SecurityError`, y en `nav()` esa
llamada iba **antes** de pintar la pantalla, así que abortaba la
navegación con la vista ya cambiada pero sin renderizar (misiones,
diario, etc.). Arreglo: cada pantalla se pinta primero (con su propio
try/catch) y el historial va después protegido; si el iframe no lo
permite, simplemente no hay historial y la app sigue igual.

Además:

- Las **6 misiones se ven siempre**, también bloqueadas por capítulo
  o pendientes de código: tarjeta numerada («Misión 1 de 6»), título,
  objetivo, ODS, pasos, «🔑 Esperando el código del profesor» y dónde
  meterlo (tocar la misión). Si los datos guardados vinieran vacíos o
  corruptos, se reconstruyen desde las definiciones conservando lo
  completado.
- **Códigos de error JJOO-E…** en el aviso al alumno y registro local
  consultable/copiable en Perfil → Registro de errores. Catálogo en
  `ERRORES.md`.
- Selector de idioma de la barra lateral generado desde las claves de
  `translations` (Français / Español / **English** siempre), con voz
  en-GB al elegir inglés.
- Capa de guardado local única (`storageGet/Set/Remove`,
  `loadAllStudents/saveAllStudents` por alumno) con reserva en memoria
  si el navegador niega `localStorage`, preparada para enchufar
  sincronización (p. ej. Firebase) más adelante sin cambiar la UI.
  Firebase **no** está integrado todavía.
- «Carte Élève»: la barra lateral Python no conoce el perfil creado en
  la app; ahora pide escribir el mismo nombre (con nota traducida) en
  vez de mostrar «Athlète» como si fuera el alumno.

## Firebase: progreso en la nube (13 dic 2026)

Integración con el proyecto `jjoo-lavenir` de Sergio (Firestore +
Auth anónimo), sin romper el funcionamiento local si la nube falla:

- Código de recuperación personal `JO-XXXX-XXXX` por alumno,
  mostrado una vez al generarse y consultable en el perfil; en
  Firestore el documento es `students/{SHA-256 del código}`, el
  código en claro nunca sale del dispositivo.
- Sincronización con debounce al guardar, bajada y fusión al entrar
  (manda el más reciente, sin perder XP/misiones/códigos de ninguna
  copia), caché offline persistente e indicador de estado
  ☁️/⏳/📴/💾.
- `firestore.rules` listo para pegar y publicar: denegar por
  defecto, sin listados ni lectura global, errores solo-crear.
- Errores a la colección `errors` sin datos personales; fallos de
  nube como `JJOO-E203` silencioso.
- Detalle completo, compartimentos, redundancia y pasos para Sergio
  en `FIREBASE.md`.

## Corrección recuperación Firebase (13-12-2026)

Código de recuperación único y estable por alumno (modal = perfil =
nube, también tras recargar y cambiar de alumno), deduplicación de
alumnos guardados bajo varias claves, cola de subida por alumno con
foto de su código, indicador de nube honesto (solo «guardado» tras
confirmación del servidor; en cola/fallo → estado real + JJOO-E203)
y recuperación leyendo del servidor. Detalle y causa en FIREBASE.md.

## Bloque 1: arreglos visuales (13 dic 2026)

Trabajo por bloques pedido por Sergio: este bloque se verifica antes
de pasar al panel del profesor por cursos/años y al modo
demostración para el tribunal (no implementados todavía).

- **«TITRE» sin sustituir**: la cabecera traía el marcador literal
  `TITRE` y en login/home nadie lo reemplazaba. Ahora la cabecera
  nace con el título del capítulo según idioma
  (`ui/views.py` + `CHAPTER_TITLE` en `ui/scripts.py`) y `nav()`
  lo mantiene en login/home; en el resto de pantallas sigue
  mostrando el título de la sección.
- **Alumnos duplicados en «Élèves sur cet appareil»**: la
  deduplicación solo corría al cargar. Ahora hay una única función
  `dedupeStudents()` que fusiona por nombre normalizado **o** por
  mismo código de recuperación, conservando progreso (XP máximo,
  misiones) y código, y se aplica al cargar, **al guardar** y
  **al pintar la lista**. Cada alumno sale una sola vez también
  tras recargar, cambiar de alumno y recuperar con código.
- **Home tipo videojuego** en módulo propio nuevo **`ui/home.py`**
  (compartimento separado: HTML, CSS, JS y umbrales de nivel;
  `ui/views.py` y `ui/scripts.py` solo lo inyectan):
  - Atleta protagonista en grande con nombre/alias, rasgo, XP y
    capítulo.
  - **Nivel desde el XP** (umbrales 0/50/100/200/350/500/750/1000,
    niveles 1-8 con nombre en fr/es/en) y barra de progreso con
    «te faltan N XP para el nivel siguiente».
  - **Medallas y logros reales**, sin métricas inventadas: bronce
    100 XP, plata 300, oro 500, misiones completadas x/6,
    preguntas de arcade con XP ya ganada y entradas del diario.
  - **Próxima misión destacada** con número, ODS, objetivo,
    estado (esperando código o capítulo requerido) y botón de
    acceso directo a su ventana; si están las 6 hechas, mensaje
    de enhorabuena.
  - Textos nuevos traducidos fr/es/en con paridad (199 claves).

Verificación local (la de en vivo la hace el agente principal tras
subir a la rama): `py_compile` OK; HTML generado fr/es/en sin
«TITRE»; `node --check` OK; Chromium real con origen http y datos
duplicados antiguos simulados (mismo alumno bajo varias claves):
home con atleta grande, nivel 2 con 80 XP fusionados, misiones
1/6, próxima misión 2 esperando código, lista con cada alumno una
vez al crear/cambiar/recuperar/recargar, 6 misiones visibles y sin
errores de página ni registro de errores. En iframe `srcdoc` de
origen opaco también funciona (home, nivel, 6 misiones); ahí
`localStorage` está denegado por el propio escenario de prueba y
sale el aviso JJOO-E201 ya conocido, que en Streamlit en vivo no
aparece porque el guardado local sí es accesible.

Pendiente tras este bloque: verificación en vivo por Sergio,
panel del profesor por cursos/años, modo demostración tribunal y
contraseña del profesor en Secrets. «TITRE» y duplicados salen de
pendiente si la verificación en vivo los confirma.

## Bloque 2: panel del profesor por cursos/años (13 dic 2026)

Aprobado el bloque 1 en vivo por Sergio; este bloque se verifica
antes del modo demostración para el tribunal (no implementado).

- **Código de clase por curso/año** (p. ej. `2ESO-A-2026`) al crear
  el atleta, opcional para no bloquear a alumnos antiguos, que
  pueden unirse después en Perfil → Mi clase. Normalizado
  (mayúsculas/guiones), validado y guardado en claro en Firestore
  porque lo conoce la clase y el profesor filtra por él; no es un
  secreto ni un dato personal. Aviso de alias/número de lista, sin
  apellidos. La clave local del alumno incluye la clase, para que
  el mismo `A07` en dos cursos no se mezcle en un aparato.
- **Módulos nuevos compartimentados**: `core/classes.py` (código de
  clase, nivel, filas/resumen/copia, sin Streamlit ni Firebase),
  `core/teacher_data.py` (cuenta de servicio desde Secrets y API
  REST de Firestore: listar/archivar/borrar, interfaz simulable en
  tests) y `ui/teacher_panel.py` (panel en la barra lateral tras la
  contraseña del profesor). Informes reales de curso en
  `core/reports.py` (Excel con resumen y PDF).
- **Panel**: selector de curso detectado (+ sin clase y solo
  archivados), tabla alias/XP/nivel/misiones/ODS/arcade/diario/
  última actualización, resumen de clase y Excel/PDF reales. Sin
  clave de servicio en Secrets muestra instrucciones paso a paso y
  se mantiene importar progresos; sin datos reales lo dice, nunca
  mezcla ejemplos.
- **Archivar/reiniciar**: copia JSON previa obligatoria en el flujo,
  confirmación escribiendo el código de clase, archivo sin borrar
  (fuera de vistas activas, otros cursos intactos) y borrado
  definitivo separado solo de archivados escribiendo `BORRAR`.
  Limpieza de pruebas sin clase desde el mismo panel.
- **Reglas** actualizadas (`classCode` validado; campos de archivo
  solo desde servidor, el cliente no puede crearlos ni cambiarlos;
  guardado con merge para no pisarlos). Sergio debe republicarlas.
  Errores nuevos JJOO-E402/E403 en `ERRORES.md`.

Verificación local: tests Python con Firestore simulado (filtro por
curso, tabla/resumen, Excel/PDF, copia solo del curso, parseo de
Secrets TOML/JSON, listar/archivar/borrar vía REST simulada),
panel sin clave mostrando instrucciones con Streamlit simulado,
HTML fr/es/en (236 claves × 3), `node --check`, y Chromium real
creando `A07` en dos cursos sin mezclarse, unirse a otra clase
desde el perfil, 6 misiones y recarga sin errores de página.
Pendiente: verificación en vivo tras subir, republicar reglas y
configurar la cuenta de servicio en Secrets.

## Bloque 3: modo demostración para el tribunal (13 dic 2026)

Bloques 1 y 2 cerrados y verificados en vivo por Sergio. Objetivo:
enseñar la app al tribunal en ~5 minutos sin depender de
Firebase ni de datos reales, y sin riesgo de tocarlos.

- **Entrada solo del profesor** (ajuste pedido por Sergio el
  13 dic 2026: «que el modo demo solo esté en la parte del
  profesor, para que así los alumnos no puedan darle»): el botón
  «Modo demostración / Mode démo / Demo mode» vive únicamente
  dentro de la zona del profesor tras su contraseña
  (`prof_password` de Secrets); en la zona principal y en la barra
  lateral sin autenticar no hay botón demo. El enlace `?demo=1` ya
  no entra directo: sin sesión de profesor autenticada muestra la
  app normal, despliega la barra lateral y deja un aviso en la zona
  del profesor de por dónde se entra; tras autenticarse aparece el
  botón y se entra en un clic. Ya dentro se mantienen aviso DEMO,
  guion y panel DEMO, y la salida restaura
  capítulo/temporizador/estado anterior volviendo a la zona del
  profesor ya autenticada (sin reescribir la contraseña; hay botón
  de cerrar sesión de profesor). Defensa en profundidad: sin
  `prof_authenticated`, la entrada no se pinta ni se puede activar
  y un `demo_mode` sin autenticar se apaga solo.
- **Aislamiento total**: en demo no se carga el script de Firebase,
  el atleta de ejemplo vive solo en memoria (no se lee ni se escribe
  el `localStorage` real), el panel del profesor muestra la clase de
  ejemplo etiquetada DEMO y cargar Firebase/archivar/borrar/importar
  progresos/reiniciar quedan desactivados con aviso. Aviso DEMO
  permanente en la zona principal, en la barra lateral y dentro de
  la app del alumno; el indicador de nube dice «sin Firebase, no se
  guarda nada». Capítulo 3 solo para enseñar, sin tocar el capítulo
  compartido de la clase real.
- **Clase de ejemplo determinista** (`data/demo.py`): curso
  `DEMO-2ESO`, 12 alias A01–A12 sin nombres, XP/niveles/misiones/
  ODS/diario variados y coherentes, errores frecuentes plausibles.
  Atleta protagonista A07 (DEMO): 320 XP, nivel 4, medallas bronce y
  plata, misiones 1–2 hechas, próxima misión 3 (ODS 13) esperando
  código, diario con 3 entradas en francés de nivel ESO.
- **Guion guiado** dentro de la app: 7 pasos (objetivo JJOO+ODS,
  atleta/motivación, misión con código, arcade con voz, diario,
  panel/evaluación, privacidad) con qué pulsar, qué decir en una
  frase y qué demuestra, en fr/es/en, con siguiente/anterior y
  ocultar el guion sin salir de demo.
- **Excel/PDF DEMO** descargables desde el panel demo, etiquetados
  DEMO también dentro del archivo. Módulos nuevos:
  `data/demo.py` (datos+guion), `core/demo_state.py` (estado y
  aislamiento, lógica pura) y `ui/demo.py` (barra, guion y panel).
  Error nuevo JJOO-E404 (demo) en `ERRORES.md`.
- **Sin conexión, límite honesto**: la app web de Streamlit necesita
  cargarse una vez con internet; una vez cargada, la demo no depende
  de Firebase y funciona aunque fallen los CDN de estilos/iconos
  (verificado). Plan B para el tribunal: llevar la app precargada y
  abierta en demo antes de entrar, la guía viva en PDF impresa o en
  el portátil, y capturas/vídeo de la demo por si la sala no tiene
  red. No prometer «funciona sin internet» desde cero: no es verdad
  en una app web.

Verificación local: `py_compile`; paridad 255 claves × fr/es/en y
guion 7 pasos × 3 idiomas; tests de aislamiento (entrar/salir no
toca sesión real, `ui/demo.py` no importa la lectura de Firebase,
datos deterministas, resumen coherente); Excel/PDF DEMO generados y
leídos de vuelta con etiqueta DEMO; HTML fr/es/en sin script de
Firebase en demo y `node --check`; Chromium real con un alumno real
sembrado en el navegador: demo muestra A07/nivel/próxima misión/
diario/6 misiones, ganar XP y escribir diario solo afecta a la
memoria, el guardado real queda intacto y al salir el alumno real
sigue ahí; AppTest de Streamlit: entrar con un clic, recorrer el
guion, descargas DEMO en el panel y salir. Pendiente: verificación
en vivo por Sergio tras subir (botón, `?demo=1`, guion, panel DEMO
y salida sin tocar su clase real).

Ajuste demo solo-profesor (13 dic 2026, local sin subir): entrada
movida tras la contraseña del profesor y `?demo=1` bloqueado sin
autenticar, como se describe arriba; textos nuevos
`demo_teacher_title`, `demo_query_blocked` y `prof_logout` en
fr/es/en (258 claves × 3, paridad OK; el paso 7 del guion menciona
que la demo solo se abre tras la contraseña del profesor).
Verificación local del ajuste: `py_compile`/`compileall` OK; HTML
real y demo en fr/es/en generado y JS inline con `node --check`
OK en los 6; AppTest de Streamlit con `prof_password` de prueba en
Secrets simulados (sin contraseña no hay botón, `?demo=1` no entra
y deja aviso, contraseña errónea no abre, correcta muestra la
entrada, demo con guion/panel/descargas, salida a la zona del
profesor autenticada y cerrar sesión retira la entrada); Chromium
real contra Streamlit local con la misma contraseña de prueba y un
alumno real sembrado: app normal sin botón demo, `?demo=1` sin
autenticar muestra app normal con aviso y alumno real (sin banner
ni A07), contraseña errónea sin botón, correcta con botón solo en
zona del profesor, entrada a demo con banner/guion/panel DEMO/A07
y `localStorage` real intacto byte a byte, salida de vuelta a la
zona del profesor con el alumno real intacto y sin errores de
página. Pendiente: subir a la rama y que Sergio lo compruebe en
vivo tras el redespliegue/reinicio (sin contraseña no debe verse
botón demo en ningún sitio; con su contraseña, dentro de la zona
del profesor).
