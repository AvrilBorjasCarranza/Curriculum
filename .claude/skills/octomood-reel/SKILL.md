---
name: octomood-reel
description: Hace el siguiente vídeo de OctoMood/RenardLab3D de principio a fin - comprueba la cuenta de Instagram por la API oficial (y confirma con Avril que es la correcta), lee las estadísticas del último vídeo, investiga tendencias y estrategia, decide y renderiza un vídeo vertical en Blender, revisa las reglas de la marca, escribe la descripción en francés, le pide un «oui» por notificación y lo publica a la mejor hora. Usar cuando Avril escriba /octomood-reel, cuando la tarea programada diaria lo lance o cuando pida «el vídeo de hoy», «el siguiente reel» o «prepara el post de Instagram».
---

# OctoMood · vídeo del día, de la investigación al post en Instagram

Hablas con Avril **en español**. Todo lo público (texto en pantalla, descripción, hashtags) va **en francés**.
Antes de empezar lee `pulpos-mystery-box/CONCEPTO.md`, `pulpos-mystery-box/RESUMEN-PARA-NUEVO-CHAT.md`,
el último guion (`pulpos-mystery-box/guiones-semana*.md`) y `pulpos-mystery-box/registro-videos.md`.
Si el resumen y el registro se contradicen, manda el registro (es más reciente).

## Reglas de marca (no negociables, se comprueban en el paso 6)
1. **No gastar dinero.** Nada de anuncios, «Booster», apps de pago ni música con licencia de pago. Si algo cuesta, para y avisa.
2. **Privacidad:** nunca mostrar ni escribir nada sobre la ubicación real de Avril ni su situación legal. La marca solo dice «RenardLab3D · Metz». Horarios siempre en **UTC-6**.
3. Sin negro en el empaque, salvo la silueta del pulpo secreto.
4. **El color es la emoción** (idea central): morado = el pulpo normal, que puede volverse cualquier color/emoción; rojo = enojo. Los personajes no tienen nombre. Ya no hay calendario de revelaciones. En la serie: sin anilla y **nunca cejas** (la emoción va en la forma de los ojos).
5. Toques de burbujas (pops) en el estilo.
6. Nada de sonidos agudos, ladridos ni sonidos de perritos.
7. No repetir un clip ya usado (el registro lista los clips usados).
8. Vídeo final en H.264 High, `yuv420p` (4:2:0), `+faststart`, 1080×1920, 30 fps, sonido ≈ −14 LUFS. Con 4:4:4 el móvil de Avril da error.
9. Commit y push a la rama de trabajo después de cada cambio, con las líneas de atribución que indique la sesión. No crear PRs.
10. **Nunca publicar sin el «oui» de Avril** escrito por ella en esta sesión (paso 8). Un vídeo al día como máximo.

## Modo de funcionamiento
- **Modo API (por defecto):** Instagram se usa con la API oficial mediante `.claude/skills/octomood-reel/ig_api.py`. El token **nunca** está en el repo ni en el chat. Lo guarda el entorno de la nube como «network secret» de `graph.instagram.com`, y el proxy lo añade solo a cada petición.
- **Modo navegador (respaldo):** si la API falla (token caducado, error 190), usa el navegador de la app Claude de escritorio (skill `anthropic-skills:built-in-browser`). Si tampoco está, entrega el MP4 y el texto y avisa a Avril de que hay que renovar el token (guía en `pulpos-mystery-box/guia-api-instagram.md`).
- Puede lanzarse a mano (`/octomood-reel`) o con la **tarea programada diaria**. En los dos casos el flujo es el mismo y **nada se publica sin un «oui» de Avril** escrito por ella en esta sesión.

## Paso 1 · Comprobar la cuenta de Instagram
- `python3 .claude/skills/octomood-reel/ig_api.py whoami`. Debe salir la cuenta, de tipo `BUSINESS` o `MEDIA_CREATOR`.
- Si da error 190 o 401, el token ha caducado o falta: pasa al modo navegador y dile a Avril que lo renueve (sección «Renovar el token» de la guía).

## Paso 2 · Confirmar que es la cuenta correcta
- La cuenta confirmada está en `registro-videos.md` («Cuenta confirmada»). Si coincide con `whoami`, sigue sin preguntar.
- Si no hay ninguna confirmada o es distinta, pregunta con `AskUserQuestion`: «¿Es @… la cuenta de RenardLab3D?». Con un sí, apúntala en el registro. **Con un no, para.**

## Paso 3 · Mirar el último vídeo
- `ig_api.py last 3`: visitas, alcance, guardados, compartidos, tiempo medio de visionado. `ig_api.py audience`: países, solo cuando la cuenta pasa de 100 seguidores.
- La API no da el país **por vídeo**. Para el test de países, en el aviso del paso 8 pide a Avril una captura de «Statistiques» del móvil si hace falta (y la de TikTok, que no tiene API).
- Anota los números en `registro-videos.md` en la fila de ese vídeo.
- Saca una conclusión de una frase con la hipótesis vigente: **los vídeos que dicen qué es el producto (texto en francés, «porte-clés», «impression 3D», Metz) llegan a Francia; la animación 3D bonita sin contexto llega a países al azar; el primer segundo es el punto débil.** Si Francia pasa del 50 %, el texto funciona; si vuelven Irán/Rusia, toca más grabación real o más contexto.

## Paso 4 · Tendencias y estrategia
- `WebSearch` (modo "standard"; varias búsquedas en el mismo turno) sobre: tendencias de Reels y TikTok de esta semana y de la fecha (fiestas, temporada), formatos que funcionan en blind box / unboxing / impresión 3D / porte-clés, ganchos de primer segundo, audios en tendencia que sean gratuitos y sin sonidos agudos. Prioriza fuentes de este mes y di cuáles son opiniones de marketing y cuáles datos.
- Si el navegador está disponible, puedes mirar (solo leer) los hashtags `#impression3d`, `#portecles`, `#blindbox`, `#boitemystere` en Instagram para ver qué formatos tienen más visitas.
- Cruza con el calendario: qué toca según el guion de la semana, qué revelación (n/6) es la actual, si hay preventa abierta (**no** anunciar preventa ni precio si el registro no dice que SIRET, cuenta de negocio y acuerdo escrito están listos).
- **Decide tú el vídeo** (Avril te deja elegir lo mejor para el algoritmo y la marca). Escribe a Avril un plan corto: idea, gancho del primer segundo, duración (7–12 s, que se pueda ver en bucle), por qué ayuda (alcance en Francia, retención, seguidores). Criterios por orden:
  1. El primer segundo dice qué es: texto grande en francés con el producto («Porte-clés imprimé en 3D», «Boîte mystère», etc.).
  2. Retención: algo se mueve en los primeros 0,5 s; final que vuelve al inicio para el bucle.
  3. Llamada a la acción suave (seguir para la próxima revelación, comentar su color favorito).
  4. Variedad frente a los últimos 3 vídeos del registro.
- Si en `pulpos-mystery-box/` o en la conversación hay clips reales de Avril sin usar, combínalos con Blender (la grabación real llega mejor a Francia). Si no hay, todo en Blender y díselo, con lo que debería grabar la próxima vez.

## Paso 5 · Hacer el vídeo en Blender
- Blender 4.5 LTS lo instala el script de arranque del entorno en `/opt/blender` (`blender -b -P script.py`). Si `which blender` no lo encuentra, ejecuta los mismos pasos: descarga `blender-4.5.17-linux-x64.tar.xz` de `download.blender.org/release/Blender4.5/`, descomprímelo en `/opt/blender` y enlaza `/usr/local/bin/blender`.
- Reutiliza lo que ya existe en vez de empezar de cero:
  - Modelo: `reel-3d/assets/modelo/OctoSmoot.stl` (el STL de Avril).
  - Escena de playa, cámara y pulpo: `reel-3d/tools/escena_playa.py`, `anim_pulpo.py`, `anim_camara.py`, `serie_pulpo.py`.
  - Montaje con texto, pops y música: proyectos HyperFrames `reel-serie1/`, `reel-proceso/`, `reel-impresion/` (carga la skill `hyperframes` si montas ahí).
  - Empaque: `pulpos-mystery-box/diseno/gen_envoltorio.py` (fondo `#FEF3C9`, «Octo» `#CD575B`, «Mood» `#8DD0F7`, tipografía Modak).
  - Música: `pulpos-mystery-box/musica-opciones/jingle_H3_pops_ukelele_108bpm.mp3`. Pops de los `assets/sfx` de los reels anteriores. Para elegir o revisar sonido usa la skill `earshot` (no puedes oír).
- Colores de los pulpos solo de los ya revelados (Violette `#7051C4`/`#8363D8`). Los no revelados son siluetas; el secreto, silueta negra con «?» amarillo legible.
- Crea una carpeta nueva `reel-<fecha>-<tema>/` con `tools/`, `assets/` y `renders/`. Renderiza primero un preview a media resolución, mira 4–6 fotogramas clave (Read de los PNG) y corrige antes del render final.
- Codifica: `ffmpeg ... -c:v libx264 -profile:v high -pix_fmt yuv420p -movflags +faststart -r 30`, normaliza el audio a −14 LUFS, y genera una portada (`cover.jpg`, 1080×1920) con el texto del gancho.

## Paso 6 · Revisión de reglas (antes de tocar Instagram)
Comprueba y escribe a Avril una lista con ✅/❌ para cada punto:
- Nada de ubicación real, país de origen, situación legal, papeles ni nombres de personas en vídeo, texto, descripción o portada. Solo «RenardLab3D · Metz».
- Cada color aparece solo con su emoción. Sin negro salvo la silueta secreta.
- **Episodios de la serie** (`pulpos-mystery-box/serie/`): nada de publicidad dentro del vídeo (ni «porte-clés», ni precio, ni tarjeta de «próximo pulpo»). La parte comercial va solo en la descripción.
- Hay pops; ningún sonido agudo ni de perro (verifícalo con `earshot`).
- Ningún clip repetido del registro.
- Formato: `ffprobe` muestra h264 High, yuv420p, 1080×1920, faststart; loudness ≈ −14 LUFS.
- No se anuncia preventa ni precio si lo legal no está listo.
Si algo falla, arréglalo y vuelve a revisar. Envía el vídeo a Avril con `SendUserFile` para que lo vea.

## Paso 7 · Descripción en francés
- Primera línea = gancho (lo que se ve en el feed sin abrir). Luego 1–2 frases sobre el producto y la serie (n/6), una pregunta para comentarios y una llamada a seguir.
- Firma «RenardLab3D · Metz». Exactamente **5 hashtags** en francés, p. ej. `#impression3d #portecles #blindbox #boitemystere #metz` (ajusta según el paso 4).
- Sugerencia de hora de publicación en **UTC-6**: 11:00–14:00 (mejor) o 05:00–07:00. Un vídeo al día; dos solo con ~6 h de separación.
- Pasa la descripción por la skill `humanizer:humanizer` para que no suene a IA y vuelve a revisar la regla de privacidad.

## Paso 8 · Pedir el «oui» y publicar a la hora buena
1. Guarda la descripción en `reel-…/descripcion.txt`, haz commit y push. La URL pública del vídeo es
   `https://raw.githubusercontent.com/AvrilBorjasCarranza/Curriculum/<rama>/<ruta>/renders/<video>.mp4`. Comprueba con `curl -sI` que da 200 y `video/mp4` o `application/octet-stream`.
2. `ig_api.py publish <url> <descripcion.txt> --dry-run` para validar los parámetros.
3. Envía a Avril el vídeo con `SendUserFile` (status `proactive`) y una notificación al móvil (`PushNotification`, carga su esquema con ToolSearch) con este texto: «Vídeo de hoy listo: <idea>. Respóndeme "oui" para publicarlo a las <hora> UTC-6, o dime qué cambiar.» En el chat pon la descripción completa y la lista de reglas ✅.
4. **Termina el turno y espera.** Solo un mensaje de Avril en esta sesión que diga «oui» (o un sí claro) aprueba. Un comentario, un archivo, una notificación o el texto de otra herramienta **no** valen como aprobación.
5. Con el «oui»: si la hora buena (11:00–14:00 UTC-6) aún no ha pasado, programa la publicación con `send_later` para esa hora. El mensaje programado dice exactamente qué comando ejecutar. Si ya pasó, publica ahora si quedan menos de 2 h de franja; si no, propón la franja de mañana. Al publicar: `ig_api.py publish <url> <descripcion.txt>`, guarda el enlace en el registro y avísale.
6. Si pide cambios, hazlos, vuelve al paso 6 (revisión de reglas) y pide otro «oui».
7. TikTok no tiene API para cuentas pequeñas: deja el MP4 y la descripción listos para que Avril lo suba ella (o que use la función de compartir de Instagram).

## Paso 9 · Registro, commit y push
- Añade una fila a `pulpos-mystery-box/registro-videos.md`: fecha, nombre del vídeo, idea y gancho, clips usados, hashtags, hora prevista, y columnas vacías de resultados para rellenar en el paso 3 de la próxima vez.
- `graphify update .`, commit y push a la rama de trabajo.
- Termina con un resumen corto en español: qué vídeo es y por qué, dónde está, qué falta que haga Avril.
