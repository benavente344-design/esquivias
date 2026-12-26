# MAP.md

## 1. Stack y comandos

Juego 3D del pueblo de Esquivias. Se entrega solo como APK de Android; el navegador se usa únicamente para las pruebas. HTML, CSS y JavaScript en un solo archivo, con three.js r128 desde CDN. Sin framework, sin gestor de paquetes y sin servidor propio.

| Tarea | Comando |
|---|---|
| dev | `python3 -m http.server` y abrir `http://localhost:8000` |
| build (web) | No hay: se sirve `index.html` tal cual |
| build (APK) | `SDK=… CLAVE=… PASE=… android/compilar.sh salida.apk N` (N sube en cada entrega) |
| Localizar por tema | `python3 herramientas/ver.py -m policia sonido` (solo esas líneas de este mapa) |
| Leer código | `python3 herramientas/ver.py NOMBRE` · `-u` usos · `-s` secciones · `-l A B` líneas |
| Probar | `herramientas/pruebas/probar.sh [carpeta] @zona` |
| Agentes: copia, comprobar, juntar, APK | `python3 herramientas/taller.py` |
| Entregar (pruebas, misiones, fotos y APK) | `python3 herramientas/taller.py entrega N salida.apk` |
| Compilar en un contenedor nuevo | `source android/preparar.sh CARPETA ZIP_DE_LA_CLAVE` |
| Cuánto gastan la sesión y los agentes | `python3 herramientas/gasto.py [N]` |
| Regenerar el mapa | `python3 herramientas/escalar_mapa.py herramientas/mapa_real.json data.json .75` |
| Oír el juego sin altavoz | En la carpeta de `instrumenta.py`: `OUT=x.raw node …/pruebas/nav.js i …/pruebas/grabar.js`, luego `chasquidos.py x.raw` |

`index.html` tiene unas 7.400 líneas, alguna de 90.000 letras: léelo solo con `ver.py`.

## 2. Estructura

```
index.html      el juego completo: <style>, interfaz y un único <script>
data.json       mapa a escala de juego (75 %), GENERADO: no se edita a mano
herramientas/   mapa_real.json: mapa a tamaño real, el que se edita (OpenStreetMap y comercios)
                alturas.py: plantas y altura de cada casa medidas por el LiDAR del IGN (ya aplicado a mapa_real.json: b[3]=altura, b[4]=casa de la que se partió)
                aleros.py, colineales.py: alero en m (b[3]) y plantas coherentes (b[0]) desde el LiDAR; quita puntos en mitad de muro recto (ya aplicados)
                auditoria/: compara altura dibujada y LiDAR (aud.sh; rutas fijas a /tmp/esq/alturas, ajustarlas) y triángulos por material (atr.js)
                escalar_mapa.py: lo reduce y crea data.json; las gasolineras y el hotel no encogen
                sentidos.json: sentido real de cada calle y su fuente, el que se edita; sentidos_aplica.py MAPA --quita lo pasa al mapa; sentidos_red.py mira que nadie quede atrapado; sentidos_{ign,esri,flechas}.py y r10_geo.py sacan los datos
                recortar_casas.py: quita de la calzada las casas (ya aplicado a mapa_real.json)
                ver.py (leer código), taller.py (copias, comprobación, fusión, APK), pruebas/
.claude/        skills/esquivias (flujo de trabajo), agents/ (constructor y revisor)
manifest.webmanifest, icono-*.png   instalación desde el navegador
android/        app: compilar.sh, MainActivity.java (WebView a pantalla completa), fuentes y three.js locales
README.md       presentación y cómo jugar en local
CLAUDE.md       normas de trabajo en el repo
MAP.md          este mapa
graphify-out/   grafo generado; puede estar desfasado, no editar a mano
```

`data.json`: `names` · `roads` [tipo, nombre, puntos] · `b` edificios [plantas, tipo, anillos] · `land` [uso, anillos] · `pois` [nombre, x, z] · `shops` [nombre, x, z, tipo, estilo del rótulo] · `k` escala · `z` zonas que no encogen [x, z, radio, dx, dz]

## 3. Módulos

Todo está en `index.html`. La columna «Buscar» lleva texto literal para `grep`; no hay números de línea porque cambian en cada edición.

### Base y mundo

| Módulo | Buscar | Qué hace | Dependencias clave |
|---|---|---|---|
| Carga | `async function load`, `async function main`, `const paso`, `const barra` | Descarga el mapa y construye el mundo por partes con barra | `data.json` |
| Escala | `const MK=`, `WP=` | `MK` = escala; `WP(x,z)` pasa metros reales a juego | `D.k`, `D.z` |
| Relieve | `---------- relieve real`, `function hAt`; `herramientas/relieve_datos.py` y luego `relieve.py` | Altura del terreno (alturas al 75 %, `EV`), malla del IGN a 6 m (se regenera, no se edita) | Shader `terr` |
| Campos reales | `CAMP`, `CAMP_T`; `herramientas/campos.py` (foto PNOA y SIGPAC) | Suelo, parcelas, surcos y árboles reales; clave `campos` de `mapa_real.json` | `D.campos` |
| Asiento en cuesta | `gndGeo` (suelo), `nTr`/`rdFit` (calzadas), `LVF`, `fachH(x,z,nx,nz)`, `nvUp` (casas niveladas) | Toda pieza nueva pegada a una fachada usa `fachH` y `nvUp` | `hAt` |
| Rejilla de calles | `---------- road segment grid`, `function nearRoad` | Responde si un punto está en calzada | `D.roads` |
| Suelo y campos | `---------- ground texture` | Pinta el suelo del mapa | `D.land` |
| Calles | `---------- roads`, `---------- road graph` | Asfalto y grafo para el tráfico | `D.roads` |
| Aceras y señales | `---------- calzada:` | Marcas viales (`enCalz` evita pintar en otra calzada), bordillos, señales y mobiliario | Grafo de calles |
| Calzada ceñida a fachadas y firme | `pinCalc`, `PINF`, `pinH`, `pinAt`, `firme()`, `asM`/`cobM` (acera pintada donde `al>hw`), `detPatch` 'pint' | Ancho por metro, asfalto y pintura gastada | `grid`, `roadStrip` (`o.pf`) |
| Aceras y soleras | claves `ac` (baldosa) y `ah` (hormigón) de `data.json`, `wkLate`, `limpia()` (quita bordillos de los cruces) | La acera llega hasta la fachada; las genera `escalar_mapa.py` | `D.b`, `D.roads` |
| Rotondas y accesos | `GLO`, `ISF` (isletas), `e.rm` (ramal), `enE`/`CZ`/`STO` (cebras y stops reales), `STR` (árboles de calle), `__cab` (cables) | Marcas y mobiliario según la foto aérea | `edges` |
| Sentido único de las calles | `pasa`, `nextE`, `dirOw`, `contra`; `herramientas/sentidos_osm.py` | Tráfico, señales 7/8 y flechas según OpenStreetMap (4º campo de `roads`). `e.uno` = una sola fila; se corrige en `sentidos.json`, nunca a mano | `edges[].ow` |
| Entorno de carretera | `__rur`, `OBR` (zanjas) | Cunetas, postes, pacas | `edges` |
| Casas | `---------- buildings`, `function bldg`, `function roofLife` | Muros y tejados | `D.b` |
| Tejados y estilo de cada casa | `RFC` (1 letra por índice de `D.b`, de la foto aérea), `roofPoly`, `estilo`, `TEJ` | Teja, plana o nave según la realidad | Orden de `D.b` |
| Piel de las casas | `gabW` (hastiales), `LISU` (zona lisa del muro), `bocaT` (bocas de teja), `pielM`, `HTOP`, `TAP` (muros ocultos) | Fachadas de cerca; en `cPos` el azul 0 está reservado a las bocas de teja | `bldg`, `aoPatch` |
| Alturas y fachadas | En `bldg`: `nP`, `FRT` (frente de casa retirada), `PRT` (segundo frente); `wdS.cam` en `winDo`; pendiente en `hipRoof`; `boxT` de 5 cm o menos dibuja solo la cara | Si cambian contornos o tejados, repetir auditoría y `aleros.py` | `bldg` |
| Puertas y cota de fachada | En `bldg`: `C` (vano a vano), `CP` (portales de la casa), `hs`; color con `colP(kk)`, `kk=zk+16*HK` | Si cambias `colP`, `MADERA` o `COCHE`, cambia la misma cuenta en `aoPatch` (`dP`, `vDO`, `vGA`) | `bldg`, `winDo` |
| Recercados y teja | `RECM`/`recP` (color de recercado por casa), alfa .94 en la textura de fachada, `vRE` en `aoPatch`, shader `rm` del tejado | `winDo` y `aoPatch` hacen la misma cuenta: si cambias `RECM` o `recP`, cambia las dos; los tonos base #c9a48c y #cbb7a4 van a la vez en la textura y en `rT` | `aoPatch`, `winDo` |
| Huecos y naves | `hueco()` (JS) = `hD()` (GLSL), `CARP`, `HK` | Sorteo común de puertas, cocheras, persianas y rejas: si cambias uno, cambia el otro. `CARP` = atlas de carpintería compartido; en naves `HK` 0-31 = chapa, parte baja y franja (bloque `nvU`), `HK+32` = portal acristalado de bloque | `aoPatch`, `winDo` |
| Rejas, medianeras y tapias | `fM` (rejas en el shader, 'forja'), `medS`, `KIND.cerca`, `CER`; `campos.a.j` en `mapa_real.json` | Rejas a medida, medianeras sin ventanas, tapias que cierran huecos y árboles de patio | Casas |
| Piel de cada casa | `HK`/`pielDe` (zócalo*4+edad, viaja en la v de la textura y la lee `aoPatch`), `estilo`, `SD` en `winDo` | Zócalo, suciedad, cercos, persianas y cornisas distintos por casa; coches del desguace en `chat` | `bldg`, `wallQ`, `gabW` |
| Patios y piscinas | `POOL`, `PIS`, `KIND.patio`, `__fm` | Se ocultan de lejos | `solares` |
| Ventanas y balcones | `function winDet`, `function winDo`, `function winTick` | Detalle de fachadas, construido al acercarse | Casas |
| Polígonos | `---------- poligonos industriales` | Naves y parcelas | `D.b` |
| Naves de cerca | `NVW`, `cellQ`/`TQ`, `SOL`, `CPR`; `GATE`/`gateAt` (portones y puertas: no poner nada delante) | Portones, muelles, patio y parcela | `D.b` |
| Vegetación y farolas | `---------- trees`, `---------- vegetation`, `---------- street lamps` | Árboles, plantas y luces de calle | Rejilla de calles |
| Edificios singulares | `---------- ayuntamiento y monumentos`, `---------- edificios singulares`, `---------- Hotel Hidalgo` | Iglesia, ayuntamiento, convento, hotel… | `POI`, `window.__mon` |
| Plaza Mayor | `// monumento al Quijote en el centro` | Estatua, verjas, bancos, bolardos | `POI`, `D.land` (plaza) |
| Gasolineras y supermercados | `---------- gasolineras y supermercados` | Ballenoil, Repsol, Ahorramas, Dia | `POI`, `SHOPS` |
| Dónde hay peatones | `function edgeHu`, `function pedReloc`, `NW=isMobile` | Gente solo con viviendas cerca; cantidad total | `D.b`, `edges` |
| Coches aparcados a mano | `window.__park` | Aparcamientos del hotel | `lifeSpawn` |
| Tiendas y bares | `---------- real shops`, `SHST` (estilos), `SHAT` (atlas), `window.__shp`, `---------- bares:`, `const calz`, `placeBar` (clientes; prueba `gente_bar`) | Locales y terrazas, nunca en calzada | `D.shops`, rejilla |
| Locales reales | `herramientas/locales.json` (decisión, dirección y fuente de cada uno); `sh('local','nombre')` enlaza misiones | En `shops` solo van los confirmados; nave sin local, solo número | `D.shops` |
| Google Maps como referencia | `herramientas/google.js` (`buscar`, `mapa X Z`, `sitio`) | Locales, calles, sentidos y fotos, ya en coordenadas del juego; Street View no llega desde la nube | Locales, sentidos |
| Fichas de edificios reales | `herramientas/edificios.json` | Fachada, rótulo, coordenada, fuente y diferencia con el juego de 32 edificios; vacío = no hay foto | Edificios singulares |
| Edificios públicos según foto | `OWN`/`OWNS` con claves `cem` y `biblio`; texturas `tIes`, `tBib`, `tTol(q)`; `teja()` cubiertas sueltas | Cementerio, biblioteca, instituto, ayuntamiento, iglesia (cuerpo bajo y verja en la rama `iglesia`) y convento; cipreses en `instTrees` | `fachadas` |
| Locales y callejero reales | `herramientas/locales.json`, `herramientas/mapa_real.json` | Contrastados con Google Maps en dic. 2026; `google.js` da coordenadas de `mapa_real.json` y `data.json` va a 0,75. Nombres de calle según Google y CartoCiudad, que mandan sobre OSM; una calle del sur del polígono y dos caminos salen de la foto aérea. Relieve: `relieve_datos.py CARPETA` y `MALLA=CARPETA taller.py mapa -r` (scipy, shapely) | `names`, `roads`, `shops` |
| Borox (datos) | `borox.json` (juego, 0,75) ← `herramientas/borox_real.json` ← `herramientas/borox_datos.py ENTRADAS SALIDA` | OSM, Overture, IGN y ortofoto. Entradas en `herramientas/borox/`: copiarlas a una carpeta de trabajo y `xz -d *.xz` antes. Marco propio (`MF`): `aJ` de `google.js` falla allí ~33 m. Claves propias: `terr` (433×433 a 6 m, centro 1650,2490), `campos`, `arboles`, `aparc`, `pois`; `dudosos` y `singulares` solo en el real. Retoques a mano: `MAN`, `SOBRA`, `CASAS`, `LIDAR`, `DEP`. Comprobar con `herramientas/borox/chk.py` | `alturas.py`, `escalar_mapa.py`, `relieve.py` |
| Servicios y campas | `SRV`/`srvAction` (cajero, farmacia, estanco), `CAMPA`, `SPEC`, `ambul` | Se usan con el botón de acción | `SHOPS` |
| Solares | `---------- solares del pueblo`, `function hoja` (hojas y cañizo en piezas de color liso) | Huertos, obras y aparcamientos | Rejilla de calles |
| Paseos, parques y piscina | `const PQ=` (`PQ.S` superficies, `PQ.TR` árboles, `PQ.F` farolas) | Paseo, merendero, piscina, pistas y parques, en metros reales | `WP`, `instTrees` |
| Colisiones | `---------- collision`, `function collide` | Choque contra muros | `grid` |

### Vehículos y gente

| Módulo | Buscar | Qué hace | Dependencias clave |
|---|---|---|---|
| Coches | `---------- car models`, `CB` (medidas), `CBART` (dibujo), `cbGeo`, `cbFar`, `CLOD` (salto de detalle), `cpaint`, `function mkCar` | Modelos y creación | `mat` |
| Coches: detalle | `cbLejos` (malla única de lejos y aparcados en fila), `cbHueco`/`cbPuerta`/`cbAbre`/`entPuerta` (puerta; `CB.px` solo existe tras `cbHueco`), `cbIn` (interior) | Uniformes `cSt` volante, `cMu` barro, `cDr` puerta, `cW2` agua. `rst.y` -20 = pieza suelta, -40 = cabina | Coches |
| Coches: lejos, luces y último usado | `cbLejos(id,f)` (f=1 mínima, aparcados a >56 m; `PKS.im` primera mitad normal, segunda mínima sin sombra), `cbFar` (media distancia), `motoLuz` (freno e intermitentes de moto), `polParte`/`polAbre` (rótulo de la puerta de patrulla), `miCoche`/`ultC` (preferir el último vehículo) | | Coches |
| Vegetación y sombras baratas | `GRASS.tick` (matas por cámara, en `frame()`), `vgLeaves`/`vgCanopy` (copa antes que hojas), `OCC.fil`/`OCC.hid` (orden de cerca a lejos), `m.sP` en `shSplit` (figura de sombra de la gente), `cubeT` | El reflejo espera a las sombras | Fluidez |
| Física | `const PHY`, `PHM`, `function crashCars`, `function satCars`, `function skidStep`, `function pkTick`, `function prpTick` | Carácter de cada vehículo, choques y objetos sueltos | Colisiones |
| Motor | `const MTR`, `mCar`, `mStep` | Rpm, marcha, turbo y retención en `c.eg`; lo usan la física y el sonido (en motos, solo el sonido) | `PHY` |
| Motor y manejo: ajuste | `fas` en `engCalc` (alinea capas; no en monocilíndricos), `PHY.br`, `R` en `carK`, retención en `carDyn`, filtro de `c.steer` en `driveP` | Se mide con `herramientas/pruebas/`: `ficha.js` (0-100, frenada, giro), `sonda.js` (a distintos fps), `tunel.js`, `bots.js` | `ENG`, `PHY` |
| Física del coche | `carDyn` (ruedas y agarre), `carK` (ejes), `SUS`/`susp`/`whG` (suspensión), `vC`/`vR` (círculos de choque) | Solo coches; la moto va por `motoRide`. `PHY` = cifras reales ×1,33 (mapa al 75 %); `c.abF` ABS o bloqueo; `nPeg` recula si queda clavado; `kI` inercia en choques; `PRW`/`PRB` peso y rebote de objetos | `hAt`, `CB` |
| Coche: peso y luces | `aR`/`aP` en `susp` (topes suaves), `bL*.56` en `carDyn` (freno de mano), `bz` (luz de freno), `cbC+=cB*` (su brillo), `WS` (huellas), agua con `WX.wet` | La prueba `coche` no mide morro ni balanceo: hay que llamar a `__sync` | `PHY` |
| Gasolina, averías y taller | `GAS`, `gasTick`, `gasAct`, `gasHUD`, `gasRompe`, `#gsb` | `c.tkG` depósito 0-1, `c.avK` 1 rueda y 2 motor; `GAS.p` multiplica la aceleración en `driveP`; se guarda en `S.tk` y `esqgas`; con `gpBusy()` no cuenta | `D.shops`, `__gas`, `stAction`, `drawHUD1` |
| Logros, récords y fantasma | `LG`, `LGA` (lista), `lgTick`, `lgMenu`, `lgRec` (3 mejores marcas), `lgRun`/`lgFin` (fantasma) | Guarda en `S.lg`, `esqfan` (vueltas) y `esqfang` (ajuste) | `GP`, `chStart`, `save` |
| Dificultad, casa y cocheras | `DFL`/`DF`, `calmT()`, `jb(n)` (pagos), clave `esqdif`; `CASA`, `S.cs={o,sp,h}`, `casaPlz` (plazas), `casaTick` (ofertas), `casaMenu` (pestaña 7 de `#gar`), `casaSale` (aparecer al cargar) | Con `RICO=1` se abren por nivel, no por precio | `RICO`, `save` |
| Mapa grande, GPS y maniobras | `MPF`, `mapPts`, `mpI`/`mpT`, `mapPon`, `mapLista`, `gpsPr`, `L.J`, `GM`/`gmT`/`gmHUD`, clave `esqmpf` | Filtros con icono, calles y sentidos al acercar, buscador por lista, ruta previa y cartel de próximo giro | `mapDraw`, `gpsRoute`, `gpsAim`, `drawHUD1` |
| Avisos en pantalla | `avisos()`, `avH(alto,ancho)`, `avQ`, `avI`, `AV` (antes de `drawHUD1`) | Reparte alturas; un aviso nuevo pide hueco con `avH` (-999 = no cabe, espera), nunca una altura fija. Prueba: `hoja_av.js` | `drawHUD1`, `gpHUD`, `styHUD` |
| Autobús | `AGD.bus`, mallas `agBu`/`buLu`; `recorrido del autobús`: `BUS`, `busRuta`, `busSig`, `busPara`, `busTick`; giros en `npcPt`/`npcStep` con `c.bus`; garaje `busMal` | Bucle inventado por calles anchas, parada en (253,21); uno como mucho | `AGD`, tráfico |
| Interiores de locales (5) | bloque `interiores`: `INS` (`INS.L` locales, horas y productos; `entra`, `sale`, `tick`, `view`, `aviso`); `S.en` energía, `S.bid` bidón, `S.lk` ropa y pelo | Escena propia que solo existe dentro; mallas a y=0 (el sombreador ya suma el terreno). Inventados: Pan Luismi, Subzero y DIA | `action`, `update`, `render` |
| Estaciones, vendimia, fiestas y partido | bloque `estaciones, vendimia, fiestas y partido` (antes de `window.__au`), `ESU`, `ESM`, `esTick` | Fecha del móvil o botón «Estación» en Ajustes > Imagen; se crean al acercarse. Figura única `ESFIG`/`esCuerpo`, ropa `esViste`, fuegos `ESFU`, sonido `ESS`/`esSon`, remolque `esVend`; un material nuevo se añade a la preparación justo antes de `window.__estf`. Prueba: `__estf.pon('otoño'/'fiestas'/'partido')` | `ground`, `GRASS`, `vegMat` |
| Tractor y quad | `---------- tractor y quad`, `AGD`, `agMesh`, `agSync` | Modelos, luces, conductor y tractores aparcados en el campo | `PHY` (`dirt`), `SUS`, `ENG`, `GPC`, `PKT.campo`, `__park` |
| Bici | `---------- bici`, `MOTO_DEF.bici` (`pie:1`), `biRueda`, `biCuadro`, `biHorq`, `biBiela`, `biPedal` | Modelo y pedaleo (`PDA` en `mrkPose`). Tractor: empuje en cuesta en `driveP`; `fq` en `AGD` = x del brillo del faro | `mrkPose`, `driveP` |
| Animales | `---------- animales`, `ANI`, `aniTick` (gancho en `pedsDraw`), `aniSitio`, `aniPerro` | Palomas, gatos, perro suelto y cigüeña planeando; solo cerca. La Y de las mallas va sobre el suelo: el shader ya suma el relieve | `hCands`, `calz`, `HM.G.dogB` |
| Cubiertas de naves, marquesinas y muebles con dato | `TCC`/`TCR` (color de ortofoto por índice de `D.b`), `Mq`, `PQ.M` | Marquesinas solo en paradas reales; muebles con dato antes de `return{S,kb,corta`; 5.º valor de `PQ.M` = fundir en el cubo vecino | `D.b` |
| Policía: aparecer, rodear y buscar | `polSitio`, `polVuelve`, `polRodea`, `c.bq` en `policeAI`, `GP.vis`; esquina de frente: `esqLibre`, `c.esq` en `driveP` | Persecución y atasco del jugador | `gpsRoute`, `gpLOS` |
| Fachadas de foto (hostal, Ávalos, mural de Tule, ermita, Ahorramas, DIA) | tras `lado`/`put`: `lado(927,12)`, `lado(2892,8)`, `lado(1682,10)`; ermita en `chapel` k===1; Ahorramas y El Corte Chino en el bloque `AHORRAMAS`, todo a P.º Galatea (oeste), sin aparcamiento al este; el Chino es el frente oeste de `D.b[1974]` | `window.__hf[nombre]={px,pz,nx,nz}` quita el escaparate y la placa genéricos de ese local | `herramientas/edificios.json` |
| Frente de los locales, empalmes de camino y choque del cementerio | `LCR`, `LCF` (puerta elegida a mano, en coordenadas del juego: coge la pared de 3 m o más de alto a menos de 3 m; `__hf` manda sobre él; al mover uno, mirar si arrastra a los vecinos), `LCI` (estilo de rótulo alto), `lcFij`, `LCR.fr` (todos los frentes), `LZ` (zonas sin vallas ni acopios); `JN.tie` (final de calle del que sale un camino); `cSg` (choque sin altura del cementerio) | Reserva cada frente antes de levantar naves y parcelas: ahí no sale portón, bolardo, árbol ni armario | `GATE` |
| Faros, marcha atrás y abrigo | `LX`: `cn` (corte de cruce), `sl` (cuesta), `rvOn`/`RVL` (marcha atrás en `near`), `flarePut(day)`; `L.w` en `hLook` | Haz de cruce suave, destello y suelo alumbrado al ir atrás; segunda ropa para todos | `hAt`, `cbMat` (`cR`), `hAbr` |
| Mobiliario a pie y abrigo | `MOB`, `mobIni`, `mobil`, `mobEn`, `hAbr`, `hRopa` | Farolas, papeleras, bolardos, bancos y terrazas frenan a jugador y vecinos, no a coches; un mueble nuevo se apunta en `mobIni`. `hAbr` decide el abrigo y `p.llu` marca a quien dejó la terraza por lluvia. Prueba suelta: `muebles` | `LAMPS`, `__furn`, `SHOPS`, `lifeTick` |
| Coche: tacto | `D.ky` (giro por la fuerza que falta), `sfK`/`bL` (agarre y freno por suelo), `cc` (mando en coche; `cv`, moto y a pie), `cam.la` (anticipo de cámara), `Q.o` (golpe de badén por rueda) | `window.__pista` es la explanada de la prueba `coche` | Física del coche |
| Mandos del coche | `UI.s` (sensibilidad), `palanca`, `gra` (gas y freno graduables), `cam.rv` (cámara atrás), `pon`/`velX` (botones grandes), `rampH` (caballones) | El coche solo gira por la mano del jugador: no volver a poner ayudas al volante ni alineado con la calle | `carDyn` |
| Marchas y volúmenes | `engOf`, `EQV`, `MAN`/`MRQ` (manual), `VOL`, `SND.am`, `tacho` | Mismo cambio para física y sonido; se guardan en `esqman` y `esqvol`; prueba `pruebas/motores.js` | `MTR` |
| Golpes en la chapa | `function golpe`, `function golpeTick` | Abolladuras, faros rotos y reparación, por shader | Física, taller |
| Suspensión | `const SUS=`, `function whG`, `function susp` | Muelle por rueda, balanceo y cabeceo (solo cerca de la cámara) | Física, rejilla de calles |
| Vehículo rígido | `RIG`, `rigFit`, `rigSet`, `rigBlob`, `rigY`, `pkPose`, `pkMat`; prueba `cuestas` | La altura del vehículo ya lleva el terreno +1024 como marca (y>512: ni shader ni recorte lo suman otra vez). Campo nuevo de coche: también en `Coche()` | `hAt`, `project_vertex` |
| Maniobras | `giro en J`, `c.bo=`, `c.ld` | Giro en J, trompos, quemada y agarre según la carga, dentro de `driveP` | Física |
| Motos | `---------- motos:`, `function motoWh`, `motoTq`, `motoLand`, `motoSus`, `mrkPose`, `motoRide` (giro, agarre, derrape), `motoPit`, `motoHit`, `motoThrow`, `motoRemount`, `MOTO_DEF`, `---------- circuito de motocross`, `camMoto` (cámara), `MOTO_DEF` (`rr` inercia al tumbar, `tg` radio de giro, `eb` retención, `rc` deportiva) | Caballito por fuerzas (empuje contra peso, cuerpo del piloto), horquilla, postura, caídas y circuito; cifras con `pruebas/moto_banco.js` | Física |
| Motos: ajuste | `MOTO_DEF` (`ent` entrada al giro, `sl` tumbada según velocidad), `driveP` `emp`/`emn` (empuje si se atasca), `camMoto` + `camFree` | Se mide con `pruebas/dedo.js` (variables en su cabecera) | Motos |
| Avisos en pantalla | `BAN` (cartel), `msgs`, `dlgHUD`, CSS `#gpq` | Todo cabe entre el panel izquierdo y el minimapa. Se mira con `pruebas/avisos.js` (av1-3.png) | HUD |
| Tráfico | `---- trafico:`, `function trafQueue`, `function trafReloc` | Coches del pueblo y colas | Grafo de calles |
| Cruces del tráfico | `CRJ`/`crjInit` (cruces agrupados, `e.ci`), `crjLinea` (línea de espera), `crjOcupa` (0 libre, 1 ocupado, 2 parado) | Turno por cruce (`c.tk`), salir despacio (`c.cr`); `gtiHome` deja 14 m a los cruces | `edges` |
| Montajes de temporada y materiales de locales | `esVendG`/`esFiestaG`/`esPartidoG` en la cola `esCo`, gasta `esTaja(ms)`; `INS.mats()` | `q.ok` montado, `q.fuera` retirado; `ES.pon` lo monta de golpe para pruebas. Velocímetro: `velX` | `ES`, `INS` |
| Árboles de invierno y suelo bajo la acera | `leafTex` (mitad alta = ramas de invierno; `esB.x>.5` suma .5 a la uv), `sueloBajo` (baja el terreno que asoma por la acera, tras `wkLate`) | Quien muestree `lfT` usa solo la mitad baja | `WK` |
| Aparcados en la calle | `PKS`, `pkInit`, `pksTick`, `pkNear` | Instanciados; reales a menos de 20 m | `edges`, `gateAt` |
| Policía | `function policeAI`, `---- policía:` | Persecución y huida | `wanted` |
| Persecución | `PTR`, `pfAim`, `policeAI`; `npcOnc`/`c.ov` (adelantar) | La policía va por las calles o por tu rastro | `edges` |
| Personas | `---------- gente:`, `---------- cuerpos de superficie`, `---- actividades` | Cuerpos, andares y vida en la calle | Rejilla de calles |
| Personas: andar | `hAnim` (pies fijos en `A.F`), `hBody`, `hLook`, `hRopa`; prueba `pruebas/pasos.js` | Todo campo nuevo de `A` se inicia en `pedMesh` | `hAt` |
| Protagonista a pie | rama a pie de `update`: `P.sp` velocidad, `P.va` dirección real, `P.tw` giro, `P.gs` pendiente, `P.wl`/`P.wa` deslizar por muro | Poses y sonido de pasos en `hAnim` | `hAt` |
| Pies del jugador | `hAnim`, `F[18]`/`F[19]` | Cota de bordillo por pie, solo con `L.me`; la cuesta la pone el shader por vértice: no sumar `hAt` | `nearRoad`, `pinAt` |
| Vecinos: conducta y aspecto | `pedGiro` (tope de giro), `pedHueco` (separación en grupo), `pedSep` (lado, fuera u otro lado), `pedLejos` (el grupo se recoge entero, en `lifeTick`) | Pies clavados hasta 32 m (`near` en `hAnim`). `hLook`: `jv` adolescente, `md` 45-60 años, paletas `H_TO` mayores y `H_TK` niños | `hAnim`, `pedPlan` |
| Mandos que se sueltan y avisos | `SUE`/`suelta()`, `GP.hb`, `crashClank` | Todo mando que se mantiene pulsado se apunta en `SUE` y se suelta al perder el foco o abrir el menú. `GP.hb`: altura libre bajo la ayuda; los avisos van por debajo. El golpe baja `SND.em` y sale por `SND.lim` | Mandos, sonido |
| Monumentos y remates de calle | `OWN` 'torre' (La Torrecilla, `D.b` 2157), `__bus` (busto), `JN.fin`, `CBK`, `CAMP` | `JN.fin`: finales de calle rectos; `CBK`: adoquín recortado bajo el asfalto; `CAMP`: suelo sin sombras de casas. En `asphJ5` no comparar `hw` con un semiancho exacto (5, 2.9): salen puntos negros | Mapa, calles |
| Isletas, bocas al campo, Reintentar | `W[c][2]`, `boca(p)`, `lado(i,3)`, `#gpb` | Isletas con menos de 1,7 m de borde a centro, sin franjas. Ramal de menos de 9 m que muere en el campo, sin acera. Ventana lateral de San Roque: lado sin confirmar. `#gpb` táctil: arriba, junto a Radio | Mapa, pantalla |
| Tráfico, grúa y faros | `npcStep` (`hM` morro guía, `hB` eje trasero), `npcPa` (punto del carril más adelante), `c.fO`/`c.fT` (apartarse del bordillo), `estPide`/`estTick` (recados, uno por calle), `c.fS` (turno 0-5 para mirar el bordillo), `gtiTick`/`velo`, `flarePut` | Los parados más de 20 s son recados. Grúa del Golf en 25-37 s. Halos en un dibujo: los Points no suman `hAt`, se usa la matriz del coche y se resta `RIG` | Coches, luces |
| Edificios singulares: pocos dibujos | `SM` (material por textura), `una()` (textura por tipo), `sign()`/`signs()` (un lienzo y una malla para todos los rótulos), `mF` | Una cubierta nueva lleva su color en los vértices, no en el material. Vallas `mF` en piezas de 900 m | Edificios, fluidez |
| Firme sin pintar dos veces | `depthFunc:2`, `OCC.cluG` | Asfalto, adoquín y acera: `cluG` invierte sus triángulos (el asfalto, `renderOrder` 3, por altura sobre el terreno) para no pintar los cruces varias veces. Un firme nuevo a la misma cota debe llevarlo y pasar por `cluG` con más de una celda; si no, gana otra capa | Calles, fluidez |
| Personas: cara y ropa | `L.fm` (hLook, cara propia, texels 59-60 de `HM.bt`; libres 235 y 244-255), `G.gor`/`L.cf` (gorra de paño), `L.gc` (gafas), `L.hv` (volumen de pelo), `HM.own/owi/owt` | Los colores y rasgos solo se escriben al cambiar de dueño o ropa, con repaso cada 16 imágenes | `hAnim` |
| Personas: luz y tonel | Luz directa Lambert recortada a 0 en `LX` (con MSAA salía negativa: puntos negros); normal del cuello en `hSkinMats`; tonel de bar `barrilG`/`barrilM` (3 piezas lisas con `mat()` para que se junten), `placeBar` reserva su hueco | | `hSkinMats` |
| Vida por horas | `tramo`, `HGEN`/`HTER`, `vidaW`, `pedEdad`, `pedBanco`, `pedCorro`, `pedMira` | Cuánta gente, dónde y qué hace según hora y lluvia; reacciones | `hour`, `SHOPS`, `HCOL`, `BNK` |
| Fluidez: sin basura | `Coche`/`aparc`/`moldeP`, `domar`, `pointIn`, `plano`, `casas` (Path2D), `UM.v3v`/`v3c`/`a4` | Campo nuevo de coche, persona o tramo: añadirlo a su molde (NaN si es número). En bucles, `pointIn(q,…)` en vez de `pointOn` | `mkCar`, `npcStep`, `hAnim` |
| Historias, menú y mapa grande | `HIS`, `HKM`, `mapDraw`, `UI`, `#gar`, `#edt` | Misiones por tipo (go/tick/li/tg/hud/end), diálogos `DLG`, botón de acción `#gpa`, menú por pestañas, mapa con filtro, botones a medida | misiones, `gpMis`, `drawHUD1`, controles |
| Pasos de peatones y gente | `e.zb` (se llena al pintar la cebra), `pedPlan`, `pedBord`, `pedCross` | Solo se cruza por paso pintado | `cebra` |
| Perros por raza | `H_RZ` (talla, ancho, pata), `hDog` | Tamaño y forma | `hLook` |

### Juego y sonido

| Módulo | Buscar | Qué hace | Dependencias clave |
|---|---|---|---|
| Misiones | `const MISSIONS`, `function misStart`, `function missionTick` | Lista y lógica | `POI`, `S` |
| Ofrecer encargos | `const ofrecer`, `function ofAcepta`, `#gpo` | Botón «Hacer misión»: nada empieza sin pulsarlo | Misiones, retos, carreras |
| Ruta al objetivo | `gpsRoute`, `gpsAim`, `GPS` | Línea en el minimapa, flecha y tiempo de las misiones según el recorrido real | `nodes`, `drawHUD1` |
| Recolocar vehículo | `recoloca`, `rcTick`, tecla V | Botón al quedarse atascado y en el menú | `edges` |
| Dinero | `const RICO` | Sin límite mientras se prueba; `RICO=0` devuelve los precios. Usa `puede(n)` y `paga(n)` | `S` |
| Progreso y garaje | `---------- jugabilidad: fama`, `const GP=`, `function chStart` | Niveles, garaje, retos y sucesos | `S`, misiones |
| Actividades | `---------- taxi`, `---------- robo de coches`, `---------- carreras callejeras`, `---------- retos de la peña motera` | Trabajos y carreras | Coches, `S` |
| Acción | `---------- acción:`, `---------- acrobacias`, `---------- puntos de derrape` | Nitro, saltos y combos | Física |
| Sonido | `const ENG`, `cook` y `wkRun` (hilo aparte), `hornTick`, `STP` (pasos), `window.__isCob` (adoquín), `function hitBufs`, `function initAudio`, `function audioTick`, `function soundAmb`, `function ambOut`, `---------- sound: extras`, `r6` (Deportiva 600), `SND.nzg`/`nzf` (soplido), `SND.irg` (irregularidad), `tiA` (tirón), `vox` (tope de voces) | Motores, tráfico, eco, pueblo y golpes | WebAudio |
| Radio | `const STATIONS`, `function radioStep` | Música generada | Sonido |

### Imagen, tiempo e interfaz

| Módulo | Buscar | Qué hace | Dependencias clave |
|---|---|---|---|
| Tiempo | `---------- tiempo:`, `const WX` | Lluvia, tormenta y niebla | Física, sonido, luces |
| Día y noche | `---------- day / night`, `skyU` | Sol, luna y color del cielo | `hour` |
| Luces y sombras | `---------- luces:`, `const LX` | Sombras, faros y resolución dinámica | Calidad |
| Sombras en móvil | `const SC=` (capa cercana de 52 m, doble búfer que se rehace a trozos), `FA` (capa lejana de 210 m), `lmSh`/`lmFS` (shader), `blobCar` (contacto) | `castShadow`/`receiveShadow` de cada malla | `sun`, `frame` |
| Efectos y reflejos | `---------- post-processing`, `function updCube` | Color, brillo y reflejos de carrocería | Calidad |
| Calidad | `let GFX`, `let LITE`, `const lk`, `const gfxLbl` | Modos bajo, medio, alto y ultra | `localStorage` |
| Rendimiento | `---------- rendimiento:`, `const FAR`, `function farTick`, `class FA`, `function slim` | Trocea mallas, recorta por distancia y ahorra memoria | Calidad |
| Prueba de rendimiento | `PRUE` (`#prb`, `window.__prb`) | Recorrido fijo de 5 tramos en Ajustes > Imagen; tarjeta con fps, ms, GPU y ajuste recomendado (`rec`, `usa`) | `loop`, `gpsRoute`, `LX.esc`, `WX` |
| Cámara en coche | `camCar`, `camFree` | Anticipa la curva y no entra en casas | `render` |
| Fluidez: ocultación | `OCC` (no dibuja lo tapado; `OCC.clu` celdas, `OCC.lot` copias, `OCC.off=true` para comparar), `GEM(material)`, `WRM` (se preparan en la carga) | Si se abren o quitan los muros de una casa: `HTOP.delete(anillo)`, o seguirá tapando | `D.b` |
| Fluidez: orden y precarga | `setOpaqueSort`/`DR` (orden de dibujo: terreno al final), `PRE` (sube texturas y mallas antes de verlas), `warm` (compila en la carga), «menos llamadas a la gráfica» tras crear `ren` | Usar siempre `ren.getContext()`, no el prototipo de WebGL | `lateLod` |
| Fluidez: gráfica | `mkPOST` (retoque a tamaño de escena, `mid`, y copia al lienzo con nitidez ≤ 0,85), `PX` (interruptores), `drs` (ensaya 2 muestras antes de quitar nitidez), `PRUE.G/des/raf` (desglose «Qué cuesta cada cosa») | En el móvil manda la gráfica: contar píxeles y pases, no triángulos | `LX` |
| Fluidez: lista corta | `VC`, `s.tag`, `asphJ6`, `cobI6` | Durante el dibujo `scene.children` es una lista corta de visibles: no leerla ni cambiarla en `onBeforeRender`/`onAfterRender` de mallas. `s.tag` = distancia máxima de un rótulo. Asfalto y adoquín: ramas firme o acera. Las sombras no se redibujan en todas las imágenes: contar llamadas con media de 24 | `frame`, `asM` |
| Girar la cámara | `const ORB`, `function orbTick` | Arrastrar por la pantalla; vuelve sola al conducir | `cam.b`, `cam.h` |
| Controles | `---------- input`, `const KM`, `function action` | Teclado y táctil | `K` |
| Marcador y pantalla completa | `function drawHUD`, `function goFull`, `function exitFull` | HUD, minimapa y pantalla completa | `<div id="frame">` |

## 4. Flujos críticos

Todos se procesan en `index.html`.

- **Arranque:** `async function load` → descarga `data.json` → `main(D)` → `requestAnimationFrame(loop)`.
- **Fotograma:** `function loop` → `function update` (simulación) → `function audioTick` → `function render`.
- **Jugar:** botón `playBtn` → `initAudio` y `goFull` → `running=true`.
- **Conducir:** `K` (entrada) → `update` → física con `PHY`/`PHM` → `collide` y `crashCars`.
- **Misión:** `misStart` → `missionTick` → recompensa → `save`.
- **Estado global:** `P` (jugador), `cars`, `peds`, `S` (partida), `mission`, `wanted`, `hour` y `WX`.
- **Guardado:** `function save` escribe `S` en `esq3d` de `localStorage`; los gráficos usan `esqgfx`, `esqmed`, `esqultra`, `esqres`, `esqnit` y `esqpost`.
- **Fluidez:** `drs()` decide la nitidez por ensayos (`__drs.s` escala; `LX.fij(s)` la fija; guardado `esqnit`); `update(dt,dw)`: `dt` solo jugador, `dw` resto del pueblo una vez por imagen (0 = no toca); `TRON` cuenta causas de tirón; `PRUE.dos/lim` dicen si manda procesador o gráfica; en `OCC`, `atan2` da un orden de -2 a 2, no radianes.
- **Dibujo:** `HALOS.put` = halos de farola en un dibujo; `qz` en `LX.frame` = luces a 8 bits; `estreno()` = primer dibujo de cada programa en la carga; r128 no rellena `a.program`: usar `ren.properties.get(m).currentProgram`. **Tráfico:** `c.pas` = desempate de npc (en el molde `Coche`); rozar a un 'free' con rel<0,9 no pone `hitT`.
- **API, base de datos e inicio de sesión:** no hay.

## 5. Convenciones: dónde poner cosas nuevas
- En materiales Lambert no uses `cameraPosition` (three.js no la pasa): `-(viewMatrix[3].xyz*mat3(viewMatrix))`.

- **Código nuevo:** en la sección de su módulo. Si no encaja, abre otra con `// ---------- título ----------`.
- **Misión:** en `MISSIONS`; con reglas propias, añade su `kind` en `---------- jugabilidad: tipos nuevos`.
- **Vehículo:** modelo en `car models` y su carácter en `PHY` o `PHM`.
- **Sonido:** se conecta a `SND.out`; si es corto, usa `sndBurst`, `noiseHit` o `tone`. Ganancia nueva: `gain.value=0` antes de programarla, o chasquea.
- **Emisora:** en `STATIONS` y su rama en `radioStep`.
- **Objeto en la calle:** comprueba antes `calz` o `nearRoad`, e `insideB`.
- **Botón de menú:** dentro de `<div id="top">`.
- **Geometría fija:** créala antes de `requestAnimationFrame(loop)`. Su copia en CPU se borra al subirla: no la leas después.
- **Listas grandes de vértices:** `FA` + `attr` + `slim`, nunca arrays normales; la memoria llegó a impedir la carga en el móvil.
- **Azar:** `hsh` o `Math.random`. No añadas `rnd()` ni `R2()`: llevan semilla y cambiarían el pueblo.
- **Coordenadas fijas:** en metros reales y a través de `WP`; las distancias al centro, por `MK`.
- **Encargo nuevo:** se ofrece con `ofrecer(id, título, detalle, fn)`, no arranca al pisar el punto.
- **Coordenadas:** la lógica es 2D (`x`, `z`); la altura la dan el shader y `hAt`.
- **Carga:** los bucles largos ceden el paso con `await paso()`.
- **Rendimiento:** en móvil manda `LITE`; objetivo de 50 fps en gama media.
- **Textos y comentarios:** en español.
- **App de Android:** detecta `APP` (agente `EsquiviasApp`). La clave de firma no va en el repo, que es público.
- **Sentidos:** una calle de sentido único en la realidad lo es en el juego. Marcas y señales se calculan con `edges[].ow`.
- **Este mapa:** actualízalo al crear, mover o eliminar un módulo o archivo importante.
