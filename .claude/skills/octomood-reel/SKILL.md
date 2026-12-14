---
name: octomood-reel
description: Hace el siguiente vídeo de OctoMood/RenardLab3D de principio a fin - abre el navegador de la app Claude de escritorio de Avril, comprueba la cuenta de Instagram y le pregunta si es la correcta, lee las estadísticas del último vídeo, investiga tendencias y estrategia, decide y renderiza un vídeo vertical en Blender, revisa las reglas de la marca, escribe la descripción en francés y lo deja todo cargado en Instagram parado justo antes de «Partager». Usar cuando Avril escriba /octomood-reel o pida «el vídeo de hoy», «el siguiente reel» o «prepara el post de Instagram».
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
4. **Sin rojo** hasta que el 2/6 se revele oficialmente (míralo en el registro).
5. Toques de burbujas (pops) en el estilo.
6. Nada de sonidos agudos, ladridos ni sonidos de perritos.
7. No repetir un clip ya usado (el registro lista los clips usados).
8. Vídeo final en H.264 High, `yuv420p` (4:2:0), `+faststart`, 1080×1920, 30 fps, sonido ≈ −14 LUFS. Con 4:4:4 el móvil de Avril da error.
9. Commit y push a la rama de trabajo después de cada cambio, con las líneas de atribución que indique la sesión. No crear PRs.
10. **Nunca publicar.** La skill se detiene antes de «Partager». Publicar lo hace Avril.

## Paso 1 · Abrir el navegador y comprobar Instagram
- Avril usa el **navegador integrado de la app Claude de escritorio**. Carga primero la skill `anthropic-skills:built-in-browser` y sigue sus instrucciones (en sesión en la nube las herramientas son `mcp__remote-devices__Claude_Browser__*`; puede que antes haya que activarlas con `enable__mcp__remote-devices__Claude_Browser`).
- Si el ordenador no está conectado, díselo en una línea (abrir la app Claude de escritorio y activar Remote Control) y sigue con los pasos 3–7, que no necesitan su navegador. El paso 2 y el 8 se hacen cuando vuelva.
- Abre `https://www.instagram.com/` y comprueba: ¿carga?, ¿hay sesión iniciada?, ¿qué cuenta es (nombre de usuario y foto)? Si pide iniciar sesión, **no escribas contraseñas tú**: pídele que inicie sesión ella en el panel.
- No hagas clic en nada que publique, siga, dé «me gusta» o envíe mensajes.

## Paso 2 · Preguntar si es la cuenta correcta
Usa `AskUserQuestion` con el nombre de usuario que ves: «¿Es @… la cuenta de RenardLab3D?» (Sí / No, cambio de cuenta).
Si dice que no, espera a que cambie de cuenta en el panel y vuelve a comprobar. No sigas hasta tener un «sí».

## Paso 3 · Mirar el último vídeo
- En Instagram, abre el último reel de la cuenta y sus estadísticas («Voir les statistiques»): visitas, % por país, tiempo medio / abandono, seguidores ganados, guardados, compartidos.
- Si no se ven en el navegador, pídele a Avril una captura de las estadísticas del móvil (Instagram y TikTok).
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
- Blender no viene instalado. Descarga gratis la versión LTS de Linux desde `download.blender.org` al scratchpad, descomprime y usa `blender -b -P script.py`. Si la red lo bloquea, dilo y no busques instaladores de pago.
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
- Sin rojo (mira fotogramas con un histograma de tonos rojos además de a ojo). Sin negro salvo la silueta secreta.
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

## Paso 8 · Dejarlo listo en Instagram (sin publicar)
- El vídeo está en este contenedor y el navegador en el ordenador de Avril: para subirlo, envíale el MP4 y la portada con `SendUserFile` y pídele que los guarde en su ordenador; luego, en el panel del navegador, crea el reel («Créer» → «Publication»/«Reel»), selecciona el archivo (si el selector de archivos no se puede manejar desde el panel, pídele que elija ella el archivo), recorte 9:16, portada, pega la descripción, añade la ubicación Metz.
- **Detente en la pantalla final, antes de «Partager».** instagram.com no permite guardar borradores: díselo a Avril y dale dos opciones — que pulse «Partager» ella a la hora recomendada, o que guarde el borrador desde la app del móvil con el MP4 y el texto que le has enviado.
- Si no hay navegador conectado, entrega el MP4, la portada y la descripción (en un bloque de texto listo para copiar).

## Paso 9 · Registro, commit y push
- Añade una fila a `pulpos-mystery-box/registro-videos.md`: fecha, nombre del vídeo, idea y gancho, clips usados, hashtags, hora prevista, y columnas vacías de resultados para rellenar en el paso 3 de la próxima vez.
- `graphify update .`, commit y push a la rama de trabajo.
- Termina con un resumen corto en español: qué vídeo es y por qué, dónde está, qué falta que haga Avril.
