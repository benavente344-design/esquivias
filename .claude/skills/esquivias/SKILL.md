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
4. **Probar.** `W=carpeta $H/pruebas/probar.sh [copia] @zona`: @coche @moto @calles @gente @misiones @fluidez @sonido @mapa @tactil; lo que va bien sale en una palabra (`TODO=1` lo enseña). `@todo` no hace falta: lo pasa `entrega`.
   - `SOLO=uva,fuga … piloto` juega misiones enteras (tandas de 10); `nan` busca roturas.
   - `L='[[x,z,ángulo]]'` o `S=5,30,55` con `fotos` deja una hoja: mirar la hoja, no las fotos sueltas.
   - `VEH=gti,naked OUT=f … motores` graba cada vehículo; `node $H/pruebas/pasos.js` mide si patinan los pies.
   - `@fluidez`: comparar con la versión anterior, alternando.
5. **Agentes.** Solo para trabajos grandes e independientes; lo pequeño sale más barato directo.
   - La cola está en `.claude/encargos.md` (número, objetivo y anclas): basta con mandar «carpeta X, encargo N».
   - `$H/taller.py nuevo coches mapa` crea las copias en `$ESQ_W`; lanzar `esquivias-constructor` con zona, objetivo y carpeta (las normas ya las lleva), y `esquivias-revisor` para buscar fallos.
   - Encargo corto (10 líneas) y de una sola zona: dos agentes de 45 pasos gastan mucho menos que uno de 120. Usar siempre los tipos propios: arrancan con unas 10.000 fichas y uno general con 60.000.
   - Al recibir un informe: juntar, probar y guardar en una o dos órdenes. No repetir las pruebas que ya trae; todo junto lo prueba `entrega`.
   - Máximo 3-4 a la vez: nueve agotaron el límite de uso. Solo uno cambia el mapa. Si se corta, retomar el mismo agente: su `PROGRESO.md` dice por dónde iba.
   - Si el tipo no está disponible en la sesión, usar un agente general y mandarle leer `.claude/agents/esquivias-constructor.md`.
   - `$H/taller.py junta CARPETA…` suma las copias, comprueba y enseña los choques resumidos.
6. **Entregar solo la APK** (la versión de navegador ya no se actualiza). `T=carpeta $H/taller.py entrega N salida.apk` en segundo plano (5 min) hace todo: pruebas, misiones con repetición de las que fallen, fotos de día y noche, APK y firma. Mirar las dos hojas, git, enviar y decir qué no se ha podido comprobar (fluidez en el móvil, cómo suena).
7. **Conversación nueva** para cada encargo grande: una larga arranca cada tramo con 110.000 fichas y cada orden las relee.
8. **Contenedor nuevo:** la clave de firma no está en el repo; pedir al usuario que adjunte `clave-firma-esquivias.zip` cuando toque la APK y `source android/preparar.sh CARPETA ZIP` (carpeta fuera del repo). Sin esa clave la APK no se instala encima de la anterior: no crear otra. Última entregada: APK 20.
9. **Skills de juegos** (de gamedev-skills/awesome-gamedev-agent-skills, commit 2edd54a, Apache 2.0), en `.claude/skills/`: `performance-optimization`, `threejs-materials-lighting`, `threejs-scene-setup`, `shader-programming`, `physics-tuning`, `audio-design`. Leer solo la que toque; los agentes, con `Read` de su `SKILL.md`. Ojo: las de three.js son para r187 y el juego usa **r128** (nombres, luces, color y sombras cambian), y muchos ejemplos son de Godot o Unity: vale la técnica, no el código. Si chocan con esta skill, manda esta.
