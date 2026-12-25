---
name: esquivias
description: Trabajar en el juego Esquivias gastando poco - localizar código, cambiarlo, probarlo, repartirlo entre agentes y entregarlo. Usar al empezar cualquier tarea sobre index.html, data.json o la APK.
---
# Trabajar en Esquivias sin malgastar
`index.html` pesa 1,3 MB con líneas de hasta 90.000 letras: leerlo entero o hacer `grep` sin cortar gasta más que el propio cambio. H=`herramientas`.

**Qué cuesta de verdad:** cada paso relee la conversación entera. Gasto = pasos × tamaño. Pocas órdenes, juntas y con salida corta; `$H/gasto.py` dice cuánto llevan esta sesión y sus agentes.

1. **Localizar.** `$H/ver.py -m TEMA` (líneas de MAP.md) → `$H/ver.py NOMBRE` (definición justa; `-u` usos, `-s` secciones).
2. **Cambiar.** Guion de Python con reemplazos exactos que falle si el texto no aparece una sola vez. Mapa: editar `$H/mapa_real.json` y `taller.py mapa`.
3. **Comprobar.** `$H/taller.py comprueba`: sintaxis y nombres sin definir, en segundos.
4. **Probar.** `W=carpeta $H/pruebas/probar.sh [copia] @zona`: @coche @moto @calles @gente @misiones @fluidez @sonido @mapa @tactil; `@todo` una sola vez antes de entregar, en dos tandas si pasa del tiempo.
   - `SOLO=uva,fuga … piloto` juega misiones enteras (tandas de 10); `nan` busca roturas.
   - `L='[[x,z,ángulo]]'` o `S=5,30,55` con `fotos` deja una hoja: mirar la hoja, no las fotos sueltas.
   - `VEH=gti,naked OUT=f … motores` graba cada vehículo; `node $H/pruebas/pasos.js` mide si patinan los pies.
   - `@fluidez`: comparar con la versión anterior, alternando.
5. **Agentes.** Solo para trabajos grandes e independientes; lo pequeño sale más barato directo.
   - `$H/taller.py nuevo coches mapa` crea las copias en `$ESQ_W`; lanzar `esquivias-constructor` con zona, objetivo y carpeta (las normas ya las lleva), y `esquivias-revisor` para buscar fallos.
   - Encargo corto (10 líneas) y de una sola zona: dos agentes de 45 pasos gastan mucho menos que uno de 120. Usar siempre los tipos propios: arrancan con unas 10.000 fichas y uno general con 60.000.
   - Al recibir un informe: juntar, probar y guardar en una o dos órdenes. No repetir las pruebas que ya trae; `@todo` y las misiones, una vez, con todo junto.
   - Máximo 3-4 a la vez: nueve agotaron el límite de uso. Solo uno cambia el mapa. Si se corta, retomar el mismo agente: su `PROGRESO.md` dice por dónde iba.
   - Si el tipo no está disponible en la sesión, usar un agente general y mandarle leer `.claude/agents/esquivias-constructor.md`.
   - `$H/taller.py junta CARPETA…` suma las copias, comprueba y enseña los choques resumidos.
6. **Entregar solo la APK** (la versión de navegador ya no se actualiza). Varios cambios en una APK: `taller.py apk N salida.apk` compila y prueba. Actualizar `MAP.md`, git, y decir qué no se ha podido comprobar (fluidez en el móvil, cómo suena).
