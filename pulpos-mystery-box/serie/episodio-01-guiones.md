# OctoMood · Serie · Episodio 1: el pulpo morado conoce el enojo

**Reglas de la serie**
- El color es la emoción. El pulpo morado (el normal) puede volverse cualquier color o emoción. Los demás tienen solo la suya: el rojo siempre está enojado.
- Sin nombres, sin voces. Todo se entiende por lenguaje corporal y expresiones sencillas.
- Sin publicidad dentro del vídeo. Lo comercial va en la descripción.
- Escenario: un arrecife de coral bajo el agua, casi estático (solo algas y burbujas se mueven, despacio).
- **Los pulpos de la serie no llevan la anilla del llavero.**
- **Nunca llevan cejas.** La emoción se expresa con la forma de los ojos (el rojo: ojos rasgados en diagonal, símbolo 💢 en la frente y boca ovalada aplastada, como su modelo original).
- Colores de los renders reales: morado cuerpo ≈ #9875E8, labios ≈ #C34864; rojo cuerpo ≈ #E96459, labios ≈ #DE779E. Ojos negros brillantes.
- **Los tentáculos siempre mantienen su base redonda: no se estiran ni se deforman.** **El cuerpo se hace con metaballs:** una metaball grande = cuerpo y 8 pequeñas = tentáculos. Para animar solo se MUEVEN las metaballs pequeñas (siguen redondas y se funden solas con el cuerpo); nunca se doblan ni se estiran (`cuerpo_metaball()` y `tentaculo()` en `fondos_arrecife.py`). Al LEVANTAR una bolita, gira alrededor de la cabeza a la MISMA distancia que en reposo: lo que está fuera en reposo siempre queda fuera (un poco más de la mitad de la bolita, ~59 %), nunca pasa por delante de los ojos ni de la boca (se aparta de la cara) y **nunca sube por encima de la boca** (la parte de arriba de la bolita llega como mucho a la altura de la boca; `MANO_MAX`). **Excepción: al SALUDAR** el brazo del costado sube un poco más que en otros gestos, entre la boca y los ojos (`TOPE_SALUDO`), siempre por el lado y sin tapar la cara; el vaivén es SOLO de arriba abajo y suave (no se mueve de lado mientras saluda). **Qué tentáculo usar:** los de los costados (`COSTADOS`) para saludar o mover los brazos hacia los lados; los dos delanteros (`DELANTEROS`) para cruzar los brazos. Prueba: `serie/practicas/tentaculos_metaball.png`.
- **Boca: siempre dos labios con una pequeña abertura en medio** (como los modelos originales), mismo grosor en todo el contorno (labios carnosos: 1,25 × el grosor del anillo del modelo); formas: abierta, o, sonrisa, seria, triste (`boca()` en `fondos_arrecife.py`). Muestra: `serie/practicas/bocas_formas.png`.
- **Serie para NIÑOS: las expresiones cambian DESPACIO y son MUY OBVIAS** (ojos, boca y cuerpo exagerados), con tiempo para ver bien la cara antes y después de cada cambio.
- **Los OJOS dicen lo que sienten (los dos pulpos):** redondos = tranquilo · rasgados = enojado · más grandes = sorpresa · apretados = dolor · cerrados = respira/se calma. Se cambia «parpadeando hacia la emoción». El rojo también puede tener ojos redondos: después de que le quiten la piedrecita ya no está tan enojado (sigue con su color y su 💢).
- **Parpadean** (cierre rápido de 3 fotogramas, 2 cerrado, apertura de 4; el párpado baja desde arriba) y **el morado casi siempre lleva la boca cerrada**; la abre solo en momentos concretos (reír, sorpresa).
- **Las emociones se descubren.** Un pulpo no muestra una emoción (p. ej. sonreír) hasta que la ha descubierto en la historia; por defecto la boca es neutra (`seria`). La sonrisa solo aparece cuando el guion lo pide.
- **Cambio de emoción del morado:** el color de TODO el cuerpo cambia a la vez en un degradado suave (nunca una ola de arriba abajo ni de abajo arriba). Los ojos «parpadean hacia la emoción»: cierra los suyos y abre los del modelo de esa emoción (p. ej. los rasgados del rojo). Orden: primero cambia la CARA (ojos y boca) con el cuerpo aún de su color, y DESPUÉS cambia el color; el símbolo de la emoción sale al final. Práctica: `serie/practicas/enojo_morado.mp4`.
- La piedrecita del guion 3 es **gris**.
- El modelo del rojo (`serie/modelos/Pulpo_Enojado.stl`) NO está en git (el repo es público): si la máquina cambia hay que volver a subirlo; sin él, las escenas se hacen solo con el morado.
- Antes de hacer un vídeo completo se practican animaciones sueltas (`serie/tools/practica_*.py`).
- **Tentáculos solo un poco más cortos** que en el llavero (−5 % de alto, −3 % de ancho), siempre hacia fuera y nunca metidos bajo el cuerpo, para poder cruzarlos y moverlos. Se hace en el script; el modelo no se toca.
- **4 cámaras clave** (`--cam=` en `fondos_arrecife.py`):
  - `morado`: plano del pulpo morado (50 % del cuadro, 40 mm).
  - `rojo`: plano del pulpo rojo (40 mm).
  - `dos`: los dos juntos (32 mm).
  - `detalle`: pequeños detalles importantes, a ras de arena (85 mm, f/2, enfoque en el objeto; en el guion 3, la piedrecita).
- **Acabado mate** en cuerpo, boca y símbolo (ojos con un brillo pequeño).
- **Bocas: siempre un círculo de curva (Bezier circle) con grosor (bevel) y densidad**; la forma (redonda en el morado, ovalada en el rojo) y la animación se hacen moviendo sus puntos de control, nunca deformando la malla.
- **Los pulpos conservan el color de sus renders originales con cualquier luz**, con el **cuerpo un poco más vivo (+18 % de saturación, `BODY_SAT`)**; labios y ojos exactos al original. Se calibra con `serie/tools/calibrar_color.py <fondo>` (guarda `colores_calibrados.json`). Gestión de color «Standard»; lo que se suaviza es el fondo, no los pulpos.
- Colores suaves para Instagram/TikTok: el fondo con tonos apagados, sin saturar.
- Fondo elegido: **5 = combinación del 2 y el 3** (rocas y corales con rayos de luz + algas y anémonas). Foto: `serie/fondos/fondo5.png`.
- El rojo **no** infla las mejillas (no es su diseño original). Excepción: el «intento 2» del guion 2.
- Sonido: ukelele suave y pops. El enojo suena grave y suave (burbujeo grave, *plof* en la arena), nunca agudo.

---

## Guion 1 · «La tour de coquillages» (La torre de conchas) · ~40 s

**0–3 s · Gancho.** Plano cerrado: el morado nada saltando entre corales y deja burbujas que hacen *pop*. Texto: «OctoMood · Épisode 1».
**3–8 s.** Ve en la arena una torre de conchas perfecta y se acerca, curioso: inclina el cuerpo, ojos muy abiertos.
**8–12 s.** Al dar un salto de alegría, roza la torre con un tentáculo. Las conchas caen despacio, flotando hacia la arena. Silencio. Una sola burbuja hace *pop*.
**12–17 s.** Detrás de un coral aparece el rojo: ceño fruncido (su cara de siempre), tentáculos cruzados, cuerpo un poco encogido y tenso. Golpea la arena con un tentáculo (*plof* grave) y se levanta una nubecita de arena.
**17–22 s.** El morado no entiende. Ladea el cuerpo y un «?» de burbujas flota encima. Lo imita: frunce el ceño, cruza los tentáculos… y **se vuelve rojo poco a poco**, de abajo arriba.
**22–27 s.** Ya rojo, siente el enojo: tiembla, burbujas pequeñas y rápidas le salen de arriba, se le tensa el cuerpo. Se mira los tentáculos, sorprendido.
**27–33 s.** Respira hondo (se hincha y se deshincha despacio), vuelve a ser morado y empieza a recoger conchas para levantar la torre. El rojo sigue enojado, pero descruza los tentáculos y le pasa una concha.
**33–40 s · Final sin frase.** El rojo coloca él mismo la última concha en la cima. Se queda mirándola, serio. Una burbujita sube a su lado y hace *pop*. El morado sonríe. Plano que se abre al arrecife. Texto: «OctoMood».

> Si quieres una frase final, opciones: «Parfois, il suffit de réparer.» · «Et si on recommençait ?» · Sin frase (recomendado: el gesto del rojo colocando la concha ya lo dice).

---

## Guion 2 · «Le miroir» (El espejo) · ~35 s

**0–3 s · Gancho.** El rojo aparece de golpe en primer plano, enojado, mirando a cámara. Un *pop* grave. Texto: «OctoMood · Épisode 1».
**3–7 s.** El morado entra nadando por un lado, saluda con un tentáculo y sonríe. El rojo le da la espalda.
**7–20 s · Tres intentos de imitación:**
- **Intento 1:** el rojo cruza los tentáculos. El morado los cruza también, se hace un nudo y cae de lado sobre la arena. *Pop*.
- **Intento 2:** el rojo infla las mejillas (solo aquí). El morado las infla de más, sube flotando como un globo y vuelve a bajar despacio. *Pop pop*.
- **Intento 3:** el rojo pisa fuerte (*plof*, nube de arena). El morado pisa fuerte… y esta vez **se vuelve rojo**.
**20–25 s.** El morado, ya rojo, se queda quieto, sorprendido, mirándose. Le salen burbujas rápidas de arriba. Se gira: ahora los dos son rojos y tienen la misma cara. Se miran.
**25–30 s.** El morado respira hondo y suelta una burbuja grande y lenta que lo calma. Vuelve a ser morado y le ofrece la burbuja al rojo. El rojo la mira… y la explota con un tentáculo, *pop*. Sigue enojado, pero ya no le da la espalda.
**30–35 s · Final sin frase.** Los dos sentados en una roca mirando el arrecife. El rojo cruza los tentáculos. El morado, a su lado, también. Esta vez no se cae. Texto: «OctoMood».

> Si quieres una frase final, opciones: «Pour comprendre, je deviens toi.» · «Même couleur, même cœur.» · Sin frase (recomendado: el final repite el intento 1 bien hecho y cierra el chiste).

---

## Guion 3 · «Le petit caillou» (La piedrecita) · ~45 s · aprobado

**0–3 s · Gancho.** Primer plano del rojo caminando COJO por la arena (no a la pata coja: apoya poco el tentáculo que le duele y hace una mueca en cada paso), muy enojado. Un «!» sobre su cabeza. Texto: «Pourquoi il est fâché ?».
**3–10 s.** El morado lo ve e intenta animarlo con lo que conoce: sonríe, baila, hace burbujas. El rojo le da la espalda y se enoja más.
**10–15 s.** El morado piensa: una bombillita de burbuja aparece encima. Decide **volverse como él** para entenderlo y se vuelve rojo.
**15–25 s.** Ya rojo, imita su forma de caminar cojeando y descubre que pisar duele. Mira debajo de un tentáculo: una **piedrecita** pegada. Mira al rojo y entiende que a él le pasa lo mismo.
**25–33 s.** Vuelve a ser morado, se acerca despacio y le quita la piedrecita al rojo con cuidado. *Pop* suave.
**33–40 s.** El rojo sigue enojado (es su forma de ser), pero deja de cojear. Mira al morado y le da un toquecito con un tentáculo: su «gracias».
**40–45 s.** Los dos se alejan juntos por la arena del arrecife dejando huellas. Texto: «Derrière la colère, il y a souvent une raison.»

### Plan del primer render (clay, sin luz ni color)
- Blender, 1080×1920, 30 fps, Workbench en gris (sin materiales ni iluminación final), solo para revisar cámara, ritmo y poses.
- Modelos: pulpo normal (`OctoSmoot.stl`, sin anilla) y pulpo enojado (pendiente de que Avril lo suba; de momento, ojos del normal recortados en diagonal).
- Fondo: pendiente de elegir entre las 4 fotos de `serie/fondos/` (script `serie/tools/fondos_arrecife.py`).

## Cabecera de la serie (intro) · DEFINITIVA (diseño de Avril)
- Imagen: `intro/intro_ep01.png` (2000×1414, horizontal). Fondo lavanda `#E2CBF6`; «Octo» rosa `#F995CC` y «Mood» azul claro `#B9E5FC` en letras burbuja con **borde blanco**; debajo «Episode 1 / Le petit caillou» en amarillo crema `#FEF2C9` con borde dorado oscuro.
- En el vídeo vertical (1080×1920) va centrada sobre el mismo lavanda. Los intentos en 3D (`tools/intro_titulo.py`, `tools/intro_cabecera.py`) quedan solo como práctica.


### Storyboard en fotos (guion 3)
- Método de Avril: primero FOTOS de los momentos importantes unidas por fundidos (`tools/storyboard_ep01.py` + `tools/montar_storyboard.py`), para arreglar la historia; después el vídeo fluido.
- Vídeo: `practicas/storyboard_ep01_guion3.mp4` (cabecera + 17 fotos, 3 s cada una, nota en español arriba solo para revisar).
