# Encargos cortos
Al agente se le da: carpeta y número. Lee solo su línea y lo común. Una casilla por encargo; se marca al juntarlo.

**Común:** una sola función aislada en su propio bloque `// ---------- nombre`, con el gancho justo en `update`/`drawHUD`; guardar en `S` o en `localStorage` (prefijo `esq`) sin romper partidas viejas; ajustes en el menú (`UI`, `#gar`); misiones intactas; nada por fotograma si no se usa; dibujar solo cerca. Acabar en unas 30 órdenes. Informe de 10 líneas.

## APK 17: como es de verdad
- [ ] 1 locales · [ ] 2 callejero · [ ] 3 coches y motos · [ ] 4 muñeco y vecinos · [ ] 5 fichas de edificios
- [ ] 6 Aplicar el guion del callejero (único que toca el mapa).
- [ ] 7 Edificios: aplicar las diferencias de `w/edificios.json`. Anclas: `RFC`, `estilo`, `TEJ`.
- [ ] 8 Tráfico y policía: solapes en (-500,-52), persecución creíble. Anclas: `npcStep`, `npcPa`, `polParte`.

## APK 18: coche
- [ ] 10 Gasolina (gasto lento, quitable, repostar en gasolineras reales), averías y pinchazos leves, reparar en taller real o garaje. En misión no se avería ni se queda seco. Anclas: `MTR`, `crashCars`, `GP`, `D.shops`.
- [ ] 11 Vista desde dentro. Anclas: `cbIn`, `camCar`, `ORB`; en moto, a la altura del casco.
- [ ] 12 Coleccionables: ya existen las páginas del Quijote; ampliarlas con contador, pistas en el mapa y premio, no duplicar. Ancla: `---------- taxi`.
- [ ] 13 Modo foto (pausa, cámara libre, guardar) y repetición de los últimos 8 s (memoria fija, sin crear basura). Anclas: `camFree`, `ORB`.
- [ ] 14 Luces, noche y lluvia. Anclas: `WX`, `polParte`, faros.

## APK 19: jugar
- [ ] 20 Logros y récords, fantasma de la mejor vuelta. Ya hay retos con medalla: `GP`, `chStart`.
- [ ] 21 Dificultad y mandos para zurdos. Anclas: `UI`, `#edt`, `palanca`.
- [ ] 22 Comprar casa y garajes. Anclas: `#gar`, `GP`, `save`.
- [ ] 23 Mapa grande, GPS y menús. Anclas: `mapDraw`, `gpsRoute`.

## APK 20: vehículos (uno cada vez)
- [ ] 30 furgoneta · [ ] 31 tractor · [ ] 32 quad · [ ] 33 bici · [ ] 34 autobús. Anclas: `CB`, `CBART`, `cbGeo`, `cbLejos`, `carDyn`; quad y bici, `MOTO_DEF`.

## APK 21: pueblo vivo
- [ ] 40 Gente según la hora y animales · [ ] 41 Feria, verbena y fuegos · [ ] 42 Partido de fútbol
- [ ] 43 Estaciones y vendimia · [ ] 44 Mobiliario de calle real · [ ] 45 Sonido ambiente · [ ] 46 Polígono y campo

## APK 22: interiores
- [ ] 50 Entrar en pocos bares y tiendas y comprar; el interior solo existe al entrar. Lo que no tenga foto es inventado: decir cuáles.

**Antes de cada APK:** un agente de fluidez (contra la anterior) y un revisor.
