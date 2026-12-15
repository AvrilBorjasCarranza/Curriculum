# Graph Report - Curriculum  (2026-12-15)

## Corpus Check
- 103 files · ~98,052 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: (none) 8, .woff2 8, .stl 2)

## Summary
- 666 nodes · 1050 edges · 47 communities (38 shown, 9 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 44 edges (avg confidence: 0.86)
- Token cost: 270,984 input · 0 output

## Graph Freshness
- Built from commit: `ec7f2a2b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Reel Generators (Python)
- Main composition (reel court, 18.32 s, 1080x1920)
- Voice Editing Tool
- numpy
- Main Reel Composition (RenardLab3D, 50.076s portrait)
- Long Reel Config
- Short Reel Config
- Short Reel npm Scripts
- escena_playa.py
- Proyecto: mystery box de llaveros-pulpo (RenardLab3D)
- Long Reel npm Scripts
- gen_envoltorio.py
- generar_burbujas_v2.py
- fondos_arrecife.py
- Resumen para continuar en otro chat (14 dic 2026)
- Guide Media Loader
- Guiones de la semana 1 (23–29 nov 2026): solo el violeta está revelado
- reel-3d/hyperframes.json
- anim_camara.py
- reel-impresion/hyperframes.json
- reel-proceso/hyperframes.json
- reel-serie1/hyperframes.json
- reels-variantes/hyperframes.json
- scripts
- scripts
- scripts
- scripts
- scripts
- HyperFrames Composition Project
- HyperFrames Composition Project
- HyperFrames Composition Project
- HyperFrames Composition Project
- HyperFrames Composition Project
- Registro de vídeos · OctoMood / RenardLab3D
- Opciones de música (previews de 16 s) — licencias a confirmar en la fuente antes de usar
- montar_camara.sh
- reel-impresion/LEEME.md
- Guía: conectar Instagram a la skill (API oficial, gratis)
- OctoMood · Serie · Episodio 1: el pulpo morado conoce el enojo
- calibrar_color.py
- anim_pulpo.py
- serie_pulpo.py
- gen_short.py

## God Nodes (most connected - your core abstractions)
1. `Proyecto: mystery box de llaveros-pulpo (RenardLab3D)` - 23 edges
2. `Main Reel Composition (RenardLab3D, 50.076s portrait)` - 17 edges
3. `window.__timelines registry` - 16 edges
4. `build()` - 14 edges
5. `build()` - 14 edges
6. `build()` - 14 edges
7. `scene_file()` - 13 edges
8. `build()` - 13 edges
9. `build()` - 13 edges
10. `build()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `SUBS subtitle timings` --semantically_similar_to--> `Captions sub-composition (word-level karaoke captions)`  [INFERRED] [semantically similar]
  reel-renardlab/guia-rodaje/guia-rodaje.html → reel-court/compositions/captions.html
- `HyperFrames Composition Project (reel-court)` --semantically_similar_to--> `HyperFrames Composition Project (reel-renardlab)`  [INFERRED] [semantically similar]
  reel-court/AGENTS.md → reel-renardlab/AGENTS.md
- `Music track music.mp3 (volume 0.18)` --references--> `"Hip-Hop Jazz" by Prospect Of Idiots (CC BY 3.0, Jamendo)`  [AMBIGUOUS]
  reel-court/index.html → reel-renardlab/CREDITS.md
- `PLANS: 9 shot cards (buse, décoller, supports, boîte RÉSERVÉ, DM, logo)` --conceptually_related_to--> `B-roll clips c1–c6 (ours plateau, timelapse, impression, personnages, exclusif)`  [INFERRED]
  reel-renardlab/guia-rodaje/guia-rodaje.html → reel-court/index.html
- `End card: logo, IMPRESSION 3D PERSONNALISÉE · METZ, ÉCRIS-NOUS EN DM` --references--> `Logo RenardLab Impression 3D`  [INFERRED]
  reel-court/index.html → reel-renardlab/CREDITS.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Reel court timed layers on the main timeline** — reel_court_index_main, reel_court_index_main_timeline, reel_court_compositions_captions_captions, reel_court_index_voice, reel_court_index_music, reel_court_index_broll_clips [EXTRACTED 1.00]
- **RenardLab Reel Scene Sequence (S1-S11)** — reel_renardlab_compositions_s1_hook_hookscene, reel_renardlab_compositions_s2_reste_restescene, reel_renardlab_compositions_s3_marque_marquescene, reel_renardlab_compositions_s4_produits_produitsscene, reel_renardlab_compositions_s5_ensemble_ensemblescene, reel_renardlab_compositions_s6_exclu_excluscene, reel_renardlab_compositions_s7_facile_facilescene, reel_renardlab_compositions_s8_noel_noelscene, reel_renardlab_compositions_s9_france_francescene, reel_renardlab_compositions_s10_dm_dmscene, reel_renardlab_compositions_s11_partage_partagescene, reel_renardlab_index_main_composition [EXTRACTED 1.00]
- **Position-Matched Zoom/Reveal Transitions** — reel_renardlab_compositions_s2_reste_orange_flood, reel_renardlab_compositions_s3_marque_object_zoom_out, reel_renardlab_compositions_s7_facile_clip_circle_reveal, reel_renardlab_compositions_s9_france_pin_zoom_transition, reel_renardlab_compositions_s11_partage_clip_circle_reveal [INFERRED 0.85]
- **Hand-rolled Whip Pan Transitions Between Scenes** — reel_renardlab_compositions_s1_hook_whipout, reel_renardlab_compositions_s2_reste_whipin, reel_renardlab_compositions_s1_hook_hookscene, reel_renardlab_compositions_s2_reste_restescene, reel_renardlab_compositions_s4_produits_produitsscene, reel_renardlab_compositions_s5_ensemble_ensemblescene, reel_renardlab_compositions_s8_noel_noelscene, reel_renardlab_compositions_s9_france_francescene [INFERRED 0.85]
- **RenardLab reel sound pipeline: real-sfx placement, earshot verification, credited libraries** — reel_renardlab_credits_real_sfx_skill, reel_renardlab_credits_earshot, reel_renardlab_docs_real_sfx_critique_critique_round_1, reel_renardlab_docs_earshot_critique_earshot_critique, reel_renardlab_sfx_library_credits_credits, reel_renardlab_sfx_library_earshot_credits_credits [INFERRED 0.85]

## Communities (47 total, 9 thin omitted)

### Community 0 - "Reel Generators (Python)"
Cohesion: 0.14
Nodes (19): align(), bulb(), norm(), prelude_for(), proj(), s1(), s10(), s11() (+11 more)

### Community 1 - "Main composition (reel court, 18.32 s, 1080x1920)"
Cohesion: 0.06
Nodes (43): HyperFrames Composition Project (reel-court), HyperFrames skills (/hyperframes, /media-use, /hyperframes-registry), npm run check (lint after changes), Captions sub-composition (word-level karaoke captions), Captions GSAP timeline (window.__timelines['captions']), Emphasised caption words (COPIE, RENARDLAB3D, PERSONNALISÉS, MASCOTTE, CONCURRENT, DM), window.__hyperframes.fitTextFontSize, Pieuvre Blender model card (MODÈLE 3D · CRÉÉ POUR TOI) (+35 more)

### Community 2 - "Voice Editing Tool"
Cohesion: 0.20
Nodes (11): add_pauses(), cut(), env_db(), fade(), quietest(), refine_end(), refine_start(), remove_breaths() (+3 more)

### Community 3 - "numpy"
Cohesion: 0.06
Nodes (68): bass(), blop(), bubble_pop(), build(), celesta(), marimba(), pad(), pluck() (+60 more)

### Community 4 - "Main Reel Composition (RenardLab3D, 50.076s portrait)"
Cohesion: 0.06
Nodes (45): Captions Composition (word-timed French captions), Emphasized Caption Words (.emph yellow, overshoot scale), fitTextFontSize Auto-Sizing (58-92px), Caption Word Pop Animation (back.out scale-in per data-t), Caption Highlight Component, fitFontSize() Canvas Text Fitter, Per-Word Highlight Background Sweep, fireSfx() hf:sfx CustomEvent (whip-cut) (+37 more)

### Community 5 - "Long Reel Config"
Cohesion: 0.18
Nodes (10): authoringSkill, media, autoProxy, paths, assets, blocks, components, registry (+2 more)

### Community 6 - "Short Reel Config"
Cohesion: 0.20
Nodes (9): authoringSkill, media, autoProxy, paths, assets, blocks, components, registry (+1 more)

### Community 8 - "Short Reel npm Scripts"
Cohesion: 0.22
Nodes (8): name, private, scripts, check, dev, publish, render, type

### Community 9 - "escena_playa.py"
Cohesion: 0.12
Nodes (19): build_foam(), build_sand(), build_sea(), cloud(), foam_material(), height(), hexrgb(), perlin() (+11 more)

### Community 10 - "Proyecto: mystery box de llaveros-pulpo (RenardLab3D)"
Cohesion: 0.08
Nodes (23): Actualización (21/11/2026, tarde), Ajustes del anuncio y del paquete (22/11/2026, 2.ª ronda), Anuncio 3D (idea, 22/11/2026), Anuncio con el modelo real (22/11/2026), Borrador del anuncio (22/11/2026) — `reel-3d/`, Caja (referencia: caja «MINI HOLIDAY» del moodboard), Cambio: el pulpo principal pasa de rosa a morado (22/11/2026), Colores finales del envoltorio (21/11/2026, versión vigente) (+15 more)

### Community 11 - "Long Reel npm Scripts"
Cohesion: 0.22
Nodes (8): name, private, scripts, check, dev, publish, render, type

### Community 12 - "gen_envoltorio.py"
Cohesion: 0.19
Nodes (7): compare(), flat(), front(), grad(), octo(), pulpo(), title()

### Community 13 - "generar_burbujas_v2.py"
Cohesion: 0.25
Nodes (11): bass(), blop(), bubble_pop(), build(), celesta(), marimba(), pad(), pluck() (+3 more)

### Community 14 - "fondos_arrecife.py"
Cohesion: 0.08
Nodes (25): anemone(), ball(), blob(), branch_coral(), grow(), bubbles(), cyl(), fan_coral() (+17 more)

### Community 15 - "Resumen para continuar en otro chat (14 dic 2026)"
Cohesion: 0.18
Nodes (10): 1. Quién soy y qué hacemos, 2. Reglas permanentes, 3. Negocio y temas legales, 4. Costes (tabla en `costes/prix.html` y `prix.png`), 5. Lo que ya está hecho (en el repo), 6. Datos de rendimiento, 7. Publicación y anuncios, 8. Tendencias de diciembre (búsqueda web de hoy; son fuentes de marketing, no datos medidos) (+2 more)

### Community 17 - "Guiones de la semana 1 (23–29 nov 2026): solo el violeta está revelado"
Cohesion: 0.20
Nodes (9): Dom 29 · Précommande (8 s), Guiones de la semana 1 (23–29 nov 2026): solo el violeta está revelado, Jue 26 · Tamaño real (6–7 s), Lun 23 · «1/6 · VIOLETTE» (8 s) — se puede hacer ya, Mar 24 · La impresión (8–10 s), Mié 25 · «8 petites boules» (8 s), Notas, Sáb 28 · La boîte (7–8 s) (+1 more)

### Community 18 - "reel-3d/hyperframes.json"
Cohesion: 0.20
Nodes (9): authoringSkill, media, autoProxy, paths, assets, blocks, components, registry (+1 more)

### Community 19 - "anim_camara.py"
Cohesion: 0.24
Nodes (8): apply(), back_out(), clamp01(), elastic_out(), inout(), pose(), scene_mode(), set_cam()

### Community 20 - "reel-impresion/hyperframes.json"
Cohesion: 0.20
Nodes (9): authoringSkill, media, autoProxy, paths, assets, blocks, components, registry (+1 more)

### Community 21 - "reel-proceso/hyperframes.json"
Cohesion: 0.20
Nodes (9): authoringSkill, media, autoProxy, paths, assets, blocks, components, registry (+1 more)

### Community 22 - "reel-serie1/hyperframes.json"
Cohesion: 0.20
Nodes (9): authoringSkill, media, autoProxy, paths, assets, blocks, components, registry (+1 more)

### Community 23 - "reels-variantes/hyperframes.json"
Cohesion: 0.20
Nodes (9): authoringSkill, media, autoProxy, paths, assets, blocks, components, registry (+1 more)

### Community 24 - "scripts"
Cohesion: 0.22
Nodes (8): name, private, scripts, check, dev, publish, render, type

### Community 25 - "scripts"
Cohesion: 0.22
Nodes (8): name, private, scripts, check, dev, publish, render, type

### Community 26 - "scripts"
Cohesion: 0.22
Nodes (8): name, private, scripts, check, dev, publish, render, type

### Community 27 - "scripts"
Cohesion: 0.22
Nodes (8): name, private, scripts, check, dev, publish, render, type

### Community 28 - "scripts"
Cohesion: 0.22
Nodes (8): name, private, scripts, check, dev, publish, render, type

### Community 29 - "HyperFrames Composition Project"
Cohesion: 0.25
Nodes (7): Commands, Documentation, HyperFrames Composition Project, Key Rules, Linting — ALWAYS RUN AFTER CHANGES, Project Structure, Skills — read these first

### Community 30 - "HyperFrames Composition Project"
Cohesion: 0.25
Nodes (7): Commands, Documentation, HyperFrames Composition Project, Key Rules, Linting — ALWAYS RUN AFTER CHANGES, Project Structure, Skills — read these first

### Community 31 - "HyperFrames Composition Project"
Cohesion: 0.25
Nodes (7): Commands, Documentation, HyperFrames Composition Project, Key Rules, Linting — ALWAYS RUN AFTER CHANGES, Project Structure, Skills — read these first

### Community 32 - "HyperFrames Composition Project"
Cohesion: 0.25
Nodes (7): Commands, Documentation, HyperFrames Composition Project, Key Rules, Linting — ALWAYS RUN AFTER CHANGES, Project Structure, Skills — read these first

### Community 33 - "HyperFrames Composition Project"
Cohesion: 0.25
Nodes (7): Commands, Documentation, HyperFrames Composition Project, Key Rules, Linting — ALWAYS RUN AFTER CHANGES, Project Structure, Skills — read these first

### Community 34 - "Registro de vídeos · OctoMood / RenardLab3D"
Cohesion: 0.50
Nodes (3): Estado actual, Registro de vídeos · OctoMood / RenardLab3D, Vídeos

### Community 39 - "Guía: conectar Instagram a la skill (API oficial, gratis)"
Cohesion: 0.20
Nodes (9): Guía: conectar Instagram a la skill (API oficial, gratis), Paso A · Cuenta profesional, Paso B · Cuenta de desarrolladora en Meta, Paso C · Crear la app, Paso D · Hacerte «testeuse» de tu propia app, Paso E · Permisos y token, Paso F · Dármelo de forma segura, Qué puede hacer la app y qué no (+1 more)

### Community 40 - "OctoMood · Serie · Episodio 1: el pulpo morado conoce el enojo"
Cohesion: 0.33
Nodes (5): Guion 1 · «La tour de coquillages» (La torre de conchas) · ~40 s, Guion 2 · «Le miroir» (El espejo) · ~35 s, Guion 3 · «Le petit caillou» (La piedrecita) · ~45 s · aprobado, OctoMood · Serie · Episodio 1: el pulpo morado conoce el enojo, Plan del primer render (clay, sin luz ni color)

### Community 41 - "calibrar_color.py"
Cohesion: 0.27
Nodes (3): hue_of(), median_hue(), unhx()

### Community 42 - "anim_pulpo.py"
Cohesion: 0.31
Nodes (6): apply(), back_out(), clamp01(), elastic_out(), set_pan(), state()

### Community 43 - "serie_pulpo.py"
Cohesion: 0.27
Nodes (4): apply(), clamp01(), set_pan(), state()

## Ambiguous Edges - Review These
- `Music track music.mp3 (volume 0.18)` → `"Hip-Hop Jazz" by Prospect Of Idiots (CC BY 3.0, Jamendo)`  [AMBIGUOUS]
  reel-court/index.html · relation: references

## Knowledge Gaps
- **26 isolated node(s):** `window.__hyperframes.fitTextFontSize`, `seekTo(t)`, `HyperFrames skills (/hyperframes, /media-use, /hyperframes-registry)`, `npm run check (lint after changes)`, `Emphasised caption words (COPIE, RENARDLAB3D, PERSONNALISÉS, MASCOTTE, CONCURRENT, DM)` (+21 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 318 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What connects `window.__hyperframes.fitTextFontSize`, `seekTo(t)`, `HyperFrames skills (/hyperframes, /media-use, /hyperframes-registry)` to the rest of the system?**
  _26 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Reel Generators (Python)` be split into smaller, more focused modules?**
  _Cohesion score 0.13675213675213677 - nodes in this community are weakly interconnected._
- **Should `Main composition (reel court, 18.32 s, 1080x1920)` be split into smaller, more focused modules?**
  _Cohesion score 0.05697278911564626 - nodes in this community are weakly interconnected._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.06238030095759234 - nodes in this community are weakly interconnected._
- **Should `Main Reel Composition (RenardLab3D, 50.076s portrait)` be split into smaller, more focused modules?**
  _Cohesion score 0.05669199298655757 - nodes in this community are weakly interconnected._
- **Should `escena_playa.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11576354679802955 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Music track music.mp3 (volume 0.18)` and `"Hip-Hop Jazz" by Prospect Of Idiots (CC BY 3.0, Jamendo)`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._