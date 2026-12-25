#!/bin/bash
# uso: probar.sh [CARPETA_DEL_JUEGO] prueba…   Sintaxis + copia instrumentada + pruebas de dos en dos; lo que va bien sale en una palabra (TODO=1 enseña todo); detalle en $W/NOMBRE.log
# zonas: @coche @moto @calles @gente @misiones @fluidez @sonido @mapa @tactil @todo
# W=carpeta de trabajo (def. /tmp/esq)  N=líneas  V=… SOLO=… pasan a la prueba
H=$(cd "$(dirname "$0")" && pwd); D=$H/../..; [ -f "$1/index.html" ] && { D=$1; shift; }; D=$(cd "$D" && pwd); W=${W:-/tmp/esq}; mkdir -p "$W"
python3 - "$D/index.html" "$W/_s.js" <<'P' && node --check "$W/_s.js" || exit 1
import re,sys
open(sys.argv[2],'w').write('\n;\n'.join(re.findall(r'<script>(.*?)</script>',open(sys.argv[1]).read(),re.S)))
P
python3 "$H/instrumenta.py" "$D" "$W/i" || exit 1; cd "$W"; export H W N
[ -f "$H/three.min.js" ] || (cd "$H" && npm pack three@0.128.0 --silent >/dev/null && tar xzf three-0.128.0.tgz package/build/three.min.js && mv package/build/three.min.js .)
Z=(); for a in "$@"; do case $a in
 @coche) Z+=(coche cuestas);; @moto) Z+=(moto caballito);; @calles) Z+=(trafico sentidos);; @gente) Z+=(gente_fuera gente_bar entrar_salir);; @misiones) Z+=(puntos_mision piloto);;
 @fluidez) Z+=(triangulos tiempos basura);; @sonido) Z+=(audio);; @mapa) Z+=(sentidos gente_fuera puntos_mision fotos);; @tactil) Z+=(camara_dedo);;
 @todo) Z+=(nan coche cuestas moto caballito trafico sentidos gente_fuera gente_bar entrar_salir puntos_mision camara_dedo audio triangulos tiempos basura);; *) Z+=("$a");; esac; done; set -- "${Z[@]}"
[ $# -gt 0 ] && printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'timeout 110 node "$H/nav.js" "$W/i" "$H/{}.js" > "$W/{}.log" 2>&1; python3 "$H/resumen.py" {} $? "$W/{}.log"'
exit 0
