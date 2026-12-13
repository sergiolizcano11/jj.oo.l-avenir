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
