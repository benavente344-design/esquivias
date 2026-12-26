# Encargos cortos
Al agente se le da: carpeta y número. Lee solo su línea y lo común. Una casilla por encargo; se marca al juntarlo.

**Común:** una sola función aislada en su propio bloque `// ---------- nombre`, con el gancho justo en `update`/`drawHUD`; guardar en `S` o en `localStorage` (prefijo `esq`) sin romper partidas viejas; ajustes en el menú (`UI`, `#gar`); misiones intactas; nada por fotograma si no se usa; dibujar solo cerca. Acabar en unas 30 órdenes. Informe de 10 líneas.

## APK 17: como es de verdad
- [x] 1 locales · [x] 2 callejero · [x] 3 coches y motos · [x] 4 muñeco y vecinos · [x] 5 fichas de edificios
- [x] 6 Callejero aplicado, con relieve nuevo.
- [x] 7 Edificios: aplicar las diferencias de `herramientas/edificios.json`. Anclas: `RFC`, `estilo`, `TEJ`.
- [x] 8 (el solape en (-500,-52) sigue: dos ideas probadas y descartadas) Tráfico y policía: solapes en (-500,-52), persecución creíble. Anclas: `npcStep`, `npcPa`, `polParte`.

## APK 18: coche
- [x] 10 (entra en la 17) Gasolina (gasto lento, quitable, repostar en gasolineras reales), averías y pinchazos leves, reparar en taller real o garaje. En misión no se avería ni se queda seco. Anclas: `MTR`, `crashCars`, `GP`, `D.shops`.
- [x] 14 (entra en la 17; falta medir tiempos con la máquina libre) Luces, noche y lluvia. Anclas: `WX`, `polParte`, faros.

## APK 19: jugar
- [x] 20 (entra en la 17) Logros y récords, fantasma de la mejor vuelta. Ya hay retos con medalla: `GP`, `chStart`.
- [x] 21 (entra en la 17) Dificultad a elegir. Ancla: `UI`.
- [x] 22 (entra en la 17) Comprar casa y garajes. Anclas: `#gar`, `GP`, `save`.
- [x] 23 Mapa grande, GPS y menús. Anclas: `mapDraw`, `gpsRoute`.
- [x] 24 Avisos del centro de la pantalla que se pisan: consejo de policía, «Estilo +50 €», «SALTO…» y «Hacer misión» sobre el cartel del local. Una cola, un sitio cada uno.

## APK 20: vehículos (uno cada vez)
- [x] 30 furgoneta · [x] 31 tractor · [x] 32 quad · [x] 33 bici · [x] 34 autobús. Anclas: `CB`, `CBART`, `cbGeo`, `cbLejos`, `carDyn`; quad y bici, `MOTO_DEF`.

## APK 21: pueblo vivo
- [x] 40 Gente según la hora y animales · [x] 41 Feria, verbena y fuegos · [x] 42 Partido de fútbol
- [x] 43 Estaciones y vendimia · [x] 44 Mobiliario de calle real · [x] 45 Sonido ambiente · [x] 46 (solo cubiertas; alturas y parcelas ya encajaban) Polígono y campo

## APK 22: interiores
- [x] 50 Entrar en pocos bares y tiendas y comprar; el interior solo existe al entrar. Lo que no tenga foto es inventado: decir cuáles.

## Ronda de remates (sale en la APK 19)
- [x] 60 Tráfico: solape en el cruce del polígono (-500,-52), rincones donde un coche se queda ~8 s, el autobús roza la casa de (206,43).
- [x] 61 Locales lejos de su punto de Google: Parador Ruta Quijote 32 m, Magon Aceros 20, Sentidos Logopedia 20, MG-Clean 18, Subzero 17,6, El Quijote 16, Luma Automatismos 16, DOS x DOS 13.
- [x] 62 Tirón al aparecer verbena o vendimia y primera entrada en un local; velocímetro sobre el coche; ver con pruebas los logros de derrape, combo, huida, taxi, caballito y salto.
- [x] 64 Ahorramas: fachada y rótulo al oeste (P.º Galatea), según Google; revisar El Corte Chino, mismo edificio, y los locales a más de 10 m con hueco claro.
- [x] 63 Revisión general con fotos del pueblo por zonas y arreglo de lo que salga.

## Borox y calco con foto aérea (pedido el 26-12-2026)
Fuentes: ortofoto PNOA del IGN (`https://www.ign.es/wms-inspire/pnoa-ma`, capa `OI.OrthoimageCoverage`, WMS 1.3.0), OSM, relieve del IGN en ArcGrid, y Google Maps solo para consultar (`google.js`). Ninguna imagen se incrusta en el juego. Sin inventar: lo que no se sepa se deja neutro y se apunta.
**Contrato de Borox:** un solo mundo con las mismas coordenadas (centro de Borox en (1846,2935) del juego), datos aparte en `borox.json` con las mismas claves que `data.json`, generado desde `herramientas/borox_real.json` (escala real de `mapa_real.json`, el juego a 0,75). Se carga y se dibuja solo al acercarse; en Esquivias no puede costar fluidez ni memoria apreciable.
- [x] 70 Datos de Borox: calles con sentido y ancho, edificios con altura, usos del suelo, relieve, locales comprobados, carretera Esquivias-Borox.
- [x] (hecho a falta de medir en el móvil) 78 **Lo primero: 50 fps en el OPPO.** Medido en su móvil el 26-12-2026 (calidad medio, escena al 50 %, 1193x543): 36 fps, 1 % peor 18, manda la gráfica; nítido 20 fps, al 70 % 28; lógica 2-3 ms, dibujo 9-15 ms.
- [ ] 79 Plaza de España peatonal por dentro, con pivotes; solo residentes (lo dice el usuario). Excepción: el lado pegado al bar Casino sí es calzada abierta. Va con el 72.
- [ ] 71 Motor de la segunda zona: terreno ampliado, carretera, carga por cercanía, tráfico, choque, mapa grande y GPS.
- [ ] 72 Esquivias calcado: todo el término contra la ortofoto (edificios que faltan o sobran, calles, aparcamientos, arbolado, parcelas, solares).
- [ ] 73 Sonido de motor y manejo de los coches.
- [ ] 74 Diseño de los coches. Leer antes las skills `threejs-materials-lighting` y `shader-programming`.
- [ ] 75 Muñecos: cuerpo, cara, ropa, andar, correr, girar y subir al coche. Leer antes `physics-tuning` y `threejs-materials-lighting`.
- [ ] 76 Fachadas y edificios singulares de Borox (iglesia, ayuntamiento, plaza…) y sus locales.
- [ ] 77 Revisión final de los dos pueblos y fluidez contra la 19. Con la lista de `performance-optimization`.

**Antes de cada APK:** un agente de fluidez (contra la anterior) y un revisor.

**Descartado por el usuario (26-12-2026), no hacer:** objetos escondidos nuevos (las páginas del Quijote que ya hay se quedan), modo foto y repetición, mandos para zurdos, vista desde dentro del coche.
