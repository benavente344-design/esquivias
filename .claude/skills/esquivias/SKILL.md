---
name: esquivias
description: Trabajar en el juego Esquivias gastando poco - localizar código, cambiarlo, probarlo y entregarlo. Usar al empezar cualquier tarea sobre index.html, data.json o la APK.
---
# Trabajar en Esquivias sin malgastar
`index.html` pesa ~1 MB con líneas de miles de letras: leerlo entero o hacer `grep` sin cortar gasta más que el propio cambio.

1. **Localizar.** `MAP.md` da nombres; `python3 herramientas/ver.py NOMBRE` da la definición justa; `-u NOMBRE` los usos; `-s` los bloques. Nunca `cat` del archivo.
2. **Cambiar.** Guion de Python con reemplazos exactos que falle si el texto no aparece una sola vez. Mapa: editar `herramientas/mapa_real.json` y regenerar `data.json` (ver MAP.md).
3. **Probar.** `herramientas/pruebas/probar.sh [carpeta] prueba…` hace sintaxis, copia instrumentada y pruebas de dos en dos, con salida corta. Elegir solo las de la zona tocada; la tanda completa, una vez antes de entregar.

| Zona | Pruebas |
|---|---|
| Coche | `coche` |
| Moto | `moto` `caballito` |
| Tráfico y calles | `trafico` `sentidos` |
| Gente | `gente_fuera` `entrar_salir` |
| Misiones | `puntos_mision`; `SOLO=uva,fuga piloto` |
| Rendimiento | `triangulos` `tiempos` `basura` (comparar con la versión anterior, alternando) |
| Sonido | `audio` |
| Roturas | `nan` |
| Imagen | `V='[["nombre",hora,x,z]]' ver_conduciendo`; `V='[["nombre",x,y,z,mirax,miraz,hora]]' ver_camara`; juntar con `hoja.py salida.jpg foto…` y mirar una sola hoja |

4. **Agentes.** Solo para trabajos grandes e independientes, cada uno con su copia y su zona. Un cambio pequeño sale más barato hecho directamente. Las normas comunes, en un archivo; no repetirlas en cada encargo. Con varios a la vez las medidas de tiempo no valen y las pruebas pueden pasarse de los 110 s: repetirlas al acabar.
5. **Entregar.** Juntar varios cambios en una sola APK, no una por cambio. Actualizar `MAP.md`, guardar en git, y avisar de lo que no se ha podido comprobar (fluidez en el móvil, cómo suena).
