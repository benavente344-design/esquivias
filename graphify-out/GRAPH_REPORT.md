# Graph Report - esquivias  (2026-12-20)

## Corpus Check
- Corpus is ~5,914 words - fits in a single context window. You may not need a graph.

## Summary
- 85 nodes · 144 edges · 7 communities
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.82)
- Token cost: 171,328 input · 0 output

## Community Hubs (Navigation)
- Jugabilidad y policía
- Mundo, luces y vegetación
- Coches, tráfico y rutas
- Mapa real y edificios
- Render y rendimiento
- HUD, audio y controles
- Radio procedural

## God Nodes (most connected - your core abstractions)
1. `update(dt) - game simulation step` - 11 edges
2. `main(D) - game bootstrap` - 10 edges
3. `render(dt) - camera, lights, beams, HUD` - 9 edges
4. `Map data (data.json: roads, buildings, land, pois, shops, names)` - 8 edges
5. `insideB() - point-in-building test` - 8 edges
6. `reset() - populate world, place player at Plaza Mayor` - 7 edges
7. `say() - on-screen message queue` - 7 edges
8. `resize()` - 7 edges
9. `pointOn() - position along road edge` - 6 edges
10. `tone()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `load() - streamed data.json loader` --calls--> `main(D) - game bootstrap`  [EXTRACTED]
  index.html → index.html  _Bridges community 3 → community 4_
- `main(D) - game bootstrap` --calls--> `initAudio() - WebAudio engine/tyre/wind/siren synthesis`  [EXTRACTED]
  index.html → index.html  _Bridges community 4 → community 5_
- `main(D) - game bootstrap` --calls--> `loop() - requestAnimationFrame loop with substeps`  [EXTRACTED]
  index.html → index.html  _Bridges community 4 → community 0_
- `main(D) - game bootstrap` --calls--> `reset() - populate world, place player at Plaza Mayor`  [EXTRACTED]
  index.html → index.html  _Bridges community 4 → community 2_
- `Road graph (nodes, edges)` --shares_data_with--> `Map data (data.json: roads, buildings, land, pois, shops, names)`  [EXTRACTED]
  index.html → index.html  _Bridges community 3 → community 2_

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Wanted / police chase loop** — index_crime, index_spawnpolice, index_policeai, index_busted, index_audiotick [INFERRED 0.85]
- **Per-frame render pipeline** — index_render, index_daynight, index_lx, index_frame, index_post, index_drawhud [EXTRACTED 1.00]
- **Procedural WebAudio radio** — index_stations, index_radioinit, index_radiostep, index_motif, index_radiotick, index_drawradio [EXTRACTED 1.00]

## Communities (7 total, 0 thin omitted)

### Community 0 - "Jugabilidad y policía"
Cohesion: 0.19
Nodes (19): action() - enter/exit/steal car, audioTick() - engine RPM/gear, siren, birds, busted() - arrest handling, collide() - wall collision & bounds, crime() - wanted level increase, drive() - car physics, failMission(), horn() (+11 more)

### Community 1 - "Mundo, luces y vegetación"
Cohesion: 0.20
Nodes (15): camBlocked() - camera occlusion, dayNight() - time-of-day lighting keyframes, GRASS - instanced grass recycled around player, insideB() - point-in-building test, instTrees() - olive/park/cypress tree placement, LX - per-pixel lamp/headlight lights & shadow cascades, nearRoad() - road proximity via segment grid, render(dt) - camera, lights, beams, HUD (+7 more)

### Community 2 - "Coches, tráfico y rutas"
Cohesion: 0.21
Nodes (14): carMesh() - full car model (GTI, police), loftGeo() - lofted car body geometry, mkCar(), MODELS - hatch/sedan/van station profiles, nearestNode(), path() - Dijkstra shortest path on road graph, pedMesh() - pedestrian model, pointOn() - position along road edge (+6 more)

### Community 3 - "Mapa real y edificios"
Cohesion: 0.18
Nodes (11): Building extrusion from footprints, detPatch() - shader patch helper for built-in materials, Ground canvas texture (fields, olives, roads, landuse), hipRoof() - pitched roof generator, load() - streamed data.json loader, makeFacade() - window/balcony facade texture, Map data (data.json: roads, buildings, land, pois, shops, names), OpenStreetMap / Overture Maps open data (+3 more)

### Community 4 - "Render y rendimiento"
Cohesion: 0.25
Nodes (9): checkRot() - portrait pause, drs() - dynamic resolution scaling for 60fps, frame() - render dispatch (post or direct), goFull(), main(D) - game bootstrap, POST - bloom, sun shafts, ACES tonemap, grade, resize(), three.js r128 (CDN) (+1 more)

### Community 5 - "HUD, audio y controles"
Cohesion: 0.25
Nodes (6): clock(), drawHUD() - money, stars, minimap, speed, initAudio() - WebAudio engine/tyre/wind/siren synthesis, Keyboard/touch input map (K, KM), RM minimap canvas, radioNext()

### Community 6 - "Radio procedural"
Cohesion: 0.40
Nodes (4): motif() - melody generator, radioStep() - procedural music sequencer, radioTick(), STATIONS - procedural radio stations

## Knowledge Gaps
- **14 isolated node(s):** `three.js r128 (CDN)`, `OpenStreetMap / Overture Maps open data`, `detPatch() - shader patch helper for built-in materials`, `Procedural textures (NZ noise, GDT ground detail, asphalt, sidewalk, paint)`, `ribbon() / flatGeo() - flat road geometry builders` (+9 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 19 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `main(D) - game bootstrap` connect `Render y rendimiento` to `Jugabilidad y policía`, `Coches, tráfico y rutas`, `Mapa real y edificios`, `HUD, audio y controles`?**
  _High betweenness centrality (0.222) - this node is a cross-community bridge._
- **What connects `three.js r128 (CDN)`, `OpenStreetMap / Overture Maps open data`, `detPatch() - shader patch helper for built-in materials` to the rest of the system?**
  _14 weakly-connected nodes found - possible missing edges._
- **Why does `render(dt) - camera, lights, beams, HUD` connect `Mundo, luces y vegetación` to `Jugabilidad y policía`, `Render y rendimiento`, `HUD, audio y controles`?**
  _High betweenness centrality (0.190) - this node is a cross-community bridge._
- **Why does `Map data (data.json: roads, buildings, land, pois, shops, names)` connect `Mapa real y edificios` to `Mundo, luces y vegetación`, `Coches, tráfico y rutas`?**
  _High betweenness centrality (0.174) - this node is a cross-community bridge._