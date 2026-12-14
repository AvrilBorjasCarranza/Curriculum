# Resumen para continuar en otro chat (14 dic 2026)

Pega este documento al inicio del chat nuevo. El repo es `AvrilBorjasCarranza/Curriculum`, rama `ccr-a2323f3b-oz0dut`. Las notas del proyecto están en `pulpos-mystery-box/CONCEPTO.md`.

## 1. Quién soy y qué hacemos
- Me llamo Avril. Tengo un micro-negocio, **RenardLab3D** (impresión 3D, Metz, Francia), y quiero hacer crecer Instagram y TikTok.
- Hablamos casi siempre en español. Los textos, descripciones y guiones públicos van **en francés**.
- Proyecto actual: **OctoMood**, llaveros de pulpo en cajas misteriosas (blind box).
  - Es un modelo propio hecho en Blender, impreso en 3D en PLA.
  - Son 6 diseños: 5 colores y 1 secreto.
  - Se revela un pulpo por semana. El primero es **1/6 · Violette**. El rojo es el 2/6 y no se debe mostrar todavía.
  - Preventa por mensaje directo de Instagram. Precio de lanzamiento 12,99 € (tachado 14,99 €), 20 piezas, preventa hasta el 20 de enero de 2027.

## 2. Reglas permanentes
1. **No gastar dinero.** Si algo cuesta, parar y avisar.
2. **Privacidad total sobre mi ubicación y mi situación legal.** Nada de eso aparece nunca en vídeos, textos, descripciones ni ganchos. La marca solo dice "RenardLab3D · Metz". Para horarios, usa UTC-6 (hora de Centroamérica).
3. Sin negro en el empaque, salvo la silueta del pulpo secreto.
4. Sin rojo todavía (es la revelación 2/6).
5. Toques de burbujas (pops) en el estilo.
6. No me gustan los sonidos agudos. No uses ladridos ni sonidos de perritos.
7. No repetir el mismo clip.
8. Después de cada cambio: commit y push a la rama. Mensajes con estas dos líneas al final:
   - `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`
   - `Claude-Session: https://claude.ai/code/session_01AQMCNjGQ1RjZg5f4v5YFio`
   - No crear PRs si no lo pido.

## 3. Negocio y temas legales
- **Enzo** (mi novio, francés, estudiante de ingeniería en la misma universidad) registra la micro-entreprise a su nombre.
- Todo el dinero se reinvierte en el negocio y no se retira a cuentas personales hasta que mi situación se regularice.
- Cobro por transferencia bancaria (Revolut), a la cuenta de negocio de Enzo. No uso Vinted: limita vender muchas unidades iguales y Vinted Pro pide SIRET.
- Me preocupa que Enzo quede como dueño legal de todo. Te recomendé un acuerdo escrito de una página:
  - reparto de beneficios;
  - propiedad de la marca, los diseños y la propiedad intelectual: míos;
  - quién es dueño de cada equipo;
  - cláusula de salida.
- Y consultar a mi abogado, a la universidad (estatuto estudiante-emprendedor, PEPITE) y a la Chambre de métiers de Metz.
- **No abrir la preventa** hasta tener SIRET, cuenta de negocio y acuerdo escrito.
- Pendiente (me lo ofreciste): redactar en francés el acuerdo de una página, el mensaje a la universidad y las preguntas para el abogado y la Chambre de métiers.

## 4. Costes (tabla en `costes/prix.html` y `prix.png`)
- Material ≈ 1,82 € (incluye amortizar la impresora de 339 €), trabajo a 14 €/h sin cotizaciones, total ≈ 5,85 €, margen ≈ 9,14 € por pieza.
- Con 40 min de montaje, el margen baja a ≈ 2,14 €.
- Datos de Enzo: 30 min de preparación por plato, impresora A1, kWh a 0,20 €, 10 % de fallos.
- Sin resolver: tiempo de montaje (10 o 40 min), precio del filamento secreto, tiempo de un plato de 6–8 piezas.
- Dije que usaríamos "0.2 en vez de 0.4": aclarar si es boquilla o altura de capa. Mejoras pendientes de la pieza real: anilla en forma de gota, capas de 0,12 mm, costura en la parte de atrás.
- La longitud "7,15 m" del slicer es filamento, no tamaño. No afirmar centímetros hasta medir con regla.

## 5. Lo que ya está hecho (en el repo)
- `pulpos-mystery-box/CONCEPTO.md`: notas del proyecto. `guiones-semana1.md`: guiones de la semana 1, solo con el violeta (lun 1/6 Violette, mar impresión, mié nacimiento, jue tamaño real, vie test de ánimo, sáb caja, dom preventa).
- `diseno/gen_envoltorio.py`: generador del empaque. Fondo amarillo `#FEF3C9`, "Octo" coral `#CD575B` + "Mood" azul `#8DD0F7` (Modak), siluetas de los pulpos no revelados, secreto negro con "?" amarillo.
- `musica-opciones/`: elegido **`jingle_H3_pops_ukelele_108bpm.mp3`**. `logo/`: logo corregido "IMPRESSION 3D".
- `reel-3d/`: anuncio de 10 s con playa 3D en Blender (cámara en movimiento, −14,3 LUFS). Herramientas en `tools/`.
- `reel-serie1/`: vídeo **1/6 · Violette** (8 s). Versión **v2** (`renders/serie-1-violette-v2.mp4`) con el texto "Porte-clés imprimé en 3D" en el primer segundo.
- `reel-proceso/`: **"El nacimiento de Octo"** (estructura blanca → color del cuerpo con boca blanca → colores de labios → ojos negros al final; 13 pops con gotitas blancas; sin rojo).
- `reel-impresion/`: vídeo de impresión en timelapse, 9 s vertical, abre y cierra con el fotograma final real para hacer bucle. Sin música, solo pops.
- Todo el vídeo va en H.264 High 4:2:0 con faststart (con 4:4:4 el móvil daba error "formato no compatible").
- Último commit de proyecto: `334f8e5`.

## 6. Datos de rendimiento
| Vídeo | Plataforma | Resultado |
|---|---|---|
| Nacimiento | Instagram | 363 visitas, Francia 73 %, Bélgica 13,7 %, 0 seguidores |
| Nacimiento | TikTok | 229 visitas, 77 % Francia, la mayoría se va en el segundo 1 |
| 1/6 Violette | Instagram | 167 visitas, **Irán 41 %, Rusia 20 %**, abandono 53,9 %, 0 seguidores |
| 1/6 Violette | TikTok | 715 visitas, Francia ~48 %, Bélgica ~43 %, media 2,4 s, 3,94 % lo ve completo, 0 seguidores |

Hipótesis: los vídeos que dicen qué es el producto (texto en francés, "porte-clés", "impression 3D", Metz, hashtags franceses) llegan a Francia. La animación 3D bonita sin contexto llega a países al azar. El primer segundo de TikTok es el punto débil. Ningún vídeo ha dado seguidores todavía. El comentario y el repost del vídeo del nacimiento fueron de Enzo, no señales orgánicas.

**Test en marcha:** publicar 1/6 v2 en otro día, con la descripción "Porte-clés imprimé en 3D, à Metz", ubicación Metz y 5 hashtags. A las 3–4 h, mirar el país en Instagram. Si Francia pasa del 50 %, el problema era el texto. Si vuelven Irán o Rusia, el problema es el estilo de animación y hay que usar más grabación real.

## 7. Publicación y anuncios
- Un vídeo por día (dos solo si van separados unas 6 h). Mejores horas: 11:00–14:00 UTC-6 (18–21 h en Francia). Segunda franja: 05:00–07:00 UTC-6.
- Programar: Meta Business Suite (necesita página de Facebook vinculada) o TikTok web. Mi versión de la app de Instagram no programa.
- Descripciones: francés, 5 hashtags, por ejemplo #impression3d #portecles #blindbox #boitemystere #metz.
- Anuncios: no recomendados todavía. Exploré el flujo de Boost: público Francia, 18–35, 13 intereses, 3 $/día × 3 días ≈ 9 $, "Définir la durée", "Sans compte publicitaire Facebook". No pagué nada. Esperar a tener preventa y el tema legal listo.
- Quiero escribir a **pop.terror** (marca francesa de blind box) para contarle del proyecto y pedirle consejo. Hay un borrador en francés ya dado.

## 8. Tendencias de diciembre (búsqueda web de hoy; son fuentes de marketing, no datos medidos)
- Listas de regalos y carta a Papá Noel hasta el 15 dic; resumen del año a final de mes; tema "2027" desde el 26.
- Funcionan mejor los vídeos reales con historia que los muy pulidos; detrás de cámaras y "preparo un pedido contigo".
- En blind boxes: unboxing (mejor en Reels que en TikTok) y detalles sorpresa en el empaque. Una fuente apunta que la categoría puede estar enfriándose.
- No puedo ver Instagram, TikTok ni vídeos en general. Solo veo capturas que mando.

## 9. Pendiente
1. Ver cómo salió el test de 1/6 v2.
2. Plan de la **semana 2** (pulpo 2/6): necesito color, fecha de impresión y la pieza real mejorada (filmar vertical, 1080p o más, luz de día). Entonces tú escribes `guiones-semana2.md`.
3. Vídeos de la semana 1 que faltan: tamaño real (con regla), test de ánimo (3D), caja (tubo real o 3D), preventa (solo si lo legal y el pago están listos).
4. Opciones de temporada antes del 25: "un pulpito en tu calcetín de Navidad" o resumen del año con el proceso.
5. Documentos legales en francés (acuerdo con Enzo, mensaje a la universidad, preguntas al abogado).
6. Mejorar la legibilidad del "?" y el solape con la silueta negra en 1/6.
