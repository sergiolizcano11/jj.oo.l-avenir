# Firebase: progreso en la nube sin perderlo

Proyecto de Sergio: **`jjoo-lavenir`** (plan Spark, gratuito).
Objetivo: que el progreso del alumnado no se pierda al salir de la
app, cambiar de aparato o quedarse sin internet un rato.

## Cómo funciona para el alumno

1. Al crear su atleta (o al entrar con uno ya existente), la app le
   genera un **código de recuperación personal** tipo `JO-XXXX-XXXX`
   y se lo muestra una vez con el aviso de guardarlo. También puede
   verlo/copiarlo en **Perfil → Mi código de recuperación** (oculto
   por defecto).
2. Su progreso se guarda en tres sitios (redundancia, abajo): el
   navegador, la nube (Firestore) y el código de exportar de siempre.
3. En otro aparato, en la pantalla inicial, **«Recuperar mi
   progreso»** + su código: la app baja su copia de la nube y sigue
   donde estaba.
4. Abajo a la izquierda se ve el estado: ☁️ guardado en la nube,
   ⏳ sincronizando, 📴 sin conexión (guardado en el aparato, se
   sincroniza al volver internet) o 💾 solo guardado local.

Sin internet la app funciona igual: Firestore guarda las escrituras
en su caché persistente (IndexedDB) y las sube al volver la conexión.
Si Firebase no responde (reglas sin publicar, Auth anónimo sin
activar, CDN caído), la app sigue en local sin bloquear y registra
el fallo con el código **JJOO-E203** (ver `ERRORES.md`).

## Identidad sin datos personales

- Sin correos, sin apellidos, sin cuentas: **alias + código de
  recuperación**. Authentication anónimo solo da una sesión técnica
  para que las reglas puedan exigir «hay sesión».
- En Firestore, el documento del alumno se llama
  `students/{SHA-256 del código}`: **el código en claro nunca llega
  a la nube** ni va dentro del progreso exportado. Solo vive en el
  dispositivo (clave local separada) y en la nota del alumno.
- El documento contiene: alias, progreso (XP, misiones, diario,
  mapa, avatares desbloqueados), `updatedAt`, versión de la app.
  Nada más.

## Compartimentación de seguridad

| Compartimento | Qué contiene | Quién accede |
|---|---|---|
| Identidad | Alias + código de recuperación (hash como id) | Solo quien conoce el código |
| Progreso `students/{hash}` | Progreso de **un** alumno | Leer/escribir solo conociendo su hash; **sin listados** ni lectura global |
| Errores `errors/{id}` | Código JJOO-E, zona, fecha, versión (sin datos personales) | La app solo puede **crear**; leerlos, solo Sergio en la consola |
| Profesor/analíticas | En esta fase, importación de códigos de progreso exportados (barra lateral) | Solo el profesor, con su contraseña de Streamlit |
| Secretos | Contraseña del profesor en Secrets de Streamlit; códigos de misión/avatares solo como hashes | Nunca en el repositorio en claro |

Reglas en **`firestore.rules`** (raíz del repo): denegar todo por
defecto, sesión obligatoria, validación de campos y tamaños
(alias ≤ 60, misiones ≤ 6, diario ≤ 200 entradas, errores acotados).

La configuración web (`data/firebase_config.py`) **no es un
secreto**: es el identificador público del proyecto y viaja en el
navegador. La seguridad la ponen Auth + reglas. Nunca subir claves
privadas ni archivos de cuenta de servicio.

## Redundancia (tres capas)

1. **Local**: `localStorage` por alumno (con reserva en memoria si
   el navegador lo niega).
2. **Nube**: Firestore con caché offline; sincroniza solo.
3. **Exportación**: código copiable `JOAVENIR1.…` de siempre, útil
   como copia de seguridad y para las analíticas del profesor.

Fusión al sincronizar: manda el más reciente en datos de perfil,
pero **nunca se pierde lo conseguido**: XP máximo de las dos copias,
misiones completadas en cualquiera, códigos y avatares desbloqueados
unidos, diario unido sin duplicar.

## Lo que tiene que hacer Sergio en la consola (una vez)

1. **Authentication anónimo**: Firebase Console → Seguridad →
   Authentication → Comenzar → método **Anónimo** → Activar →
   Guardar. (Si ya está activado, nada.)
2. **Publicar las reglas**: Firestore Database → pestaña **Reglas**
   → borrar lo que haya, pegar el contenido completo de
   `firestore.rules` → **Publicar**.
3. **Comprobar que sincroniza**: abrir la app, crear un atleta de
   prueba, apuntar su código `JO-…`, ganar algo de XP y mirar que
   abajo pone ☁️. En la consola, Firestore → Datos → colección
   `students` debe tener un documento con nombre largo de letras y
   números (el hash). Después, en otro navegador/aparato, usar
   «Recuperar mi progreso» con el código y comprobar que vuelve.
4. No hace falta crear colecciones a mano: la app las crea al
   guardar. No hace falta plan de pago para una clase.

## Límites honestos

- **El código de recuperación es como una contraseña**: quien lo
  conoce puede leer y modificar ese progreso. Hay que tratarlo así
  (no compartirlo, no pegarlo en la pared). Si un alumno lo pierde
  y también pierde el aparato, su copia de la nube queda inaccesible
  (ni siquiera Sergio puede saber qué documento es el suyo, porque
  el id es un hash). Por eso el aviso de apuntarlo.
- Las reglas impiden listar y leer a otros, pero alguien con sesión
  anónima podría crear documentos basura acotados por la validación.
  Para una clase es suficiente; si algún día hiciera falta más,
  Firebase App Check sería el siguiente paso.
- Las analíticas del profesor **no** leen la nube en esta fase:
  siguen por importación de progresos exportados, para no abrir
  lectura global del alumnado.
- La región de la base de datos se eligió al crearla y no se puede
  cambiar después; conviene que sea europea (p. ej. europe-west9,
  París) por protección de datos de menores.
- Sin internet no hay Streamlit Cloud ni primera carga de la app;
  la nube protege el progreso entre sesiones y ante cortes una vez
  cargada, no convierte la app en una app offline completa.

## Corrección 13-12-2026: recuperación con código

En la primera verificación en vivo, recuperar con el código del
modal devolvía «sin progreso encontrado» y el código del perfil no
coincidía con el del modal, con alumnos duplicados en el aparato.
Causa: al cambiar de alumno se reutilizaba el objeto del anterior
(el mismo alumno quedaba guardado bajo varias claves, cada una con
su código), un único temporizador de subida leía el alumno actual
al ejecutarse (la subida del código mostrado podía no escribirse
nunca) y el indicador decía «guardado en la nube» solo por tener
sesión anónima, sin confirmación de escritura.

Corrección: el código de recuperación vive dentro del registro
local del alumno (misma escritura que su progreso; nunca va a la
nube ni a la exportación) y es único y estable entre modal, perfil
y nube; los duplicados antiguos se fusionan al cargar conservando
progreso y código; cambiar de alumno empieza de cero; cada subida
lleva una foto del alumno y su código en el momento de programarla;
«guardado en la nube» solo aparece tras confirmar la escritura
leyendo el documento del servidor, y si queda en cola o falla se
muestra el estado real y se registra **JJOO-E203**. La recuperación
lee del servidor, no de la caché, para no dar falsos
«no encontrado».

## Bloque 2: panel del profesor por cursos/años

### Cómo sabe el profesor quién es cada alumno

1. El profesor crea un **código de clase por curso/año**
   (p. ej. `2ESO-A-2026`, `2ESO-A-2027`) y se lo da a su clase.
2. Cada alumno crea su atleta con ese código y un **alias asignado
   por el profesor**, normalmente su número de lista (`A07`, `A12`…).
   La app avisa de no usar apellidos. La correspondencia
   alias → alumno la guarda el profesor fuera de la app.
3. El código de clase se guarda en claro en Firestore
   (`classCode`): lo conoce toda la clase, no es un secreto ni un
   dato personal, y permite al profesor filtrar por curso. El alias
   es lo único que identifica al alumno en la nube.
4. Alumnos antiguos sin clase siguen funcionando y pueden unirse
   después en **Perfil → Mi clase**. En el panel aparecen en
   «(Sin clase: pruebas y antiguos)» para poder limpiarlos.

### Panel del profesor (lectura desde el servidor)

En la zona del profesor de la barra lateral, tras la contraseña
(`prof_password` en Secrets; si sigue la de por defecto, la app
avisa). Para leer la clase, el **servidor** de Streamlit usa una
cuenta de servicio de Firebase guardada **solo en los Secrets de
Streamlit** (`firebase_service_account`, como tabla TOML o como
JSON en texto). Nunca en el repositorio, el chat ni los logs.
Las reglas de Firestore siguen impidiendo listados desde el
navegador del alumno; la cuenta de servicio es la única vía de
lectura global y solo la usa el panel tras la contraseña.

El panel muestra por curso: alias, XP, nivel, misiones x/6 y
cuáles, ODS trabajados, preguntas de arcade, entradas del diario y
última actualización; resumen de clase (alumnos, XP media,
misiones completadas, ODS) y descarga Excel/PDF con datos reales.
Si no hay datos de ese curso, lo dice: nunca mezcla datos de
ejemplo. Sin la clave configurada, el panel muestra las
instrucciones y sigue disponible importar progresos exportados.

### Archivar / reiniciar por curso

- **Archivar (recomendado)**: primero se descarga la copia de
  seguridad JSON del curso, después se escribe el código de clase
  para confirmar. Los documentos quedan en Firestore con
  `archived`, fecha y curso archivado, fuera de las vistas activas
  y sin tocar otros cursos. Si un alumno se une a un curso nuevo,
  vuelve a contar como activo en ese curso. Ideal para cerrar un
  año conservando la evaluación.
- **Borrado definitivo**: solo sobre documentos ya archivados,
  escribiendo `BORRAR`. Irreversible; la copia previa es la única
  red de seguridad. Útil para datos de prueba sin clase.
- Retención sugerida: archivar al terminar el curso/año, guardar
  Excel/PDF + copia JSON en el archivo del profesor y borrar de
  Firestore cuando ya no haga falta para evaluación.

### Lo que tiene que hacer Sergio (bloque 2)

1. **Republicar reglas**: Firebase Console → Firestore Database →
   **Reglas** → pegar el `firestore.rules` actualizado → **Publicar**
   (añade `classCode` y protege los campos de archivo).
2. **Clave del profesor**: Firebase Console → ⚙️ Configuración del
   proyecto → **Cuentas de servicio** → **Generar nueva clave
   privada** (se descarga un JSON privado).
3. **Secrets de Streamlit**: app → Manage app → Settings →
   **Secrets** → pegar `prof_password` y la tabla
   `[firebase_service_account]` con los valores de ese JSON
   (el panel muestra el formato exacto de ejemplo sin valores
   reales) → guardar y **Reboot app**.
4. **Comprobar**: entrar en la zona del profesor, cargar alumnos,
   crear un atleta de prueba con alias `A99` y código de clase de
   prueba, ganar XP y ver que aparece en su curso; descargar
   Excel/PDF y la copia JSON; archivar ese curso de prueba y
   comprobar que desaparece de activos sin tocar otros cursos.

Errores del panel: **JJOO-E402** (lectura) y **JJOO-E403**
(archivar/borrar), ver `ERRORES.md`.

### Modo demostración y Firebase (bloque 3)

En modo demostración (solo desde la zona del profesor tras su
contraseña; `?demo=1` sin autenticar ya no entra, para que el
alumnado no pueda abrirla) Firebase no se lee ni se escribe: ni
siquiera se carga su script en
la app del alumno, el panel del profesor muestra la clase de
ejemplo `DEMO-2ESO` sin usar la cuenta de servicio, y archivar/
borrar/cargar quedan desactivados. Es la forma segura de enseñar la
app al tribunal sin exponer ni arriesgar datos reales. Al salir de
la demo, todo vuelve al estado anterior. Límite honesto: la app web
necesita cargarse una vez con internet; la demo precargada ya no
depende de Firebase. Plan B: guía PDF y capturas/vídeo.
