#!/bin/bash
# Genera la APK. Uso: SDK=/ruta/sdk CLAVE=/ruta/esquivias.jks PASE=... android/compilar.sh salida.apk versión
# SDK/plat/android-34/android.jar y SDK/bt/android-14 (build-tools 34). La clave de firma NO va en el repo.
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd); OUT=$(realpath -m "$1"); V=${2:-1}; B=$SDK/bt/android-14; J=$SDK/plat/android-34/android.jar
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir -p "$T/assets/juego" "$T/cls" "$T/gen"
cp "$R/data.json" "$R"/android/fuentes/* "$R/android/three.min.js" "$T/assets/juego/"
python3 - "$R/index.html" "$T/assets/juego/index.html" <<'P'
import re,sys
t=open(sys.argv[1]).read()
def r(p,b):
    global t
    t,n=re.subn(p,b,t);assert n==1,(p,n)
r(r'<script src="https://cdnjs[^"]+three\.min\.js"></script>','<script src="three.min.js"></script>')
r(r'<link rel="preconnect"[^>]+>\n?','')
r(r'<link href="https://fonts\.googleapis[^>]+>','<link href="fuentes.css" rel="stylesheet">')
r(r'<link rel="manifest"[^>]+>\n?','')
open(sys.argv[2],'w').write(t)
P
"$B/aapt2" compile --dir "$R/android/res" -o "$T/res.zip"
"$B/aapt2" link -o "$T/a.apk" -I "$J" --manifest "$R/android/AndroidManifest.xml" --java "$T/gen" -A "$T/assets" --min-sdk-version 28 --target-sdk-version 34 --version-code "$V" --version-name "1.$V" "$T/res.zip"
javac -nowarn --release 11 -classpath "$J" -d "$T/cls" "$R"/android/src/es/esquivias/juego/*.java $(find "$T/gen" -name '*.java')
"$B/d8" --release --lib "$J" --min-api 28 --output "$T" $(find "$T/cls" -name '*.class')
(cd "$T" && zip -qj a.apk classes.dex)
"$B/zipalign" -f -p 4 "$T/a.apk" "$T/b.apk"
"$B/apksigner" sign --ks "$CLAVE" --ks-pass env:PASE --out "$OUT" "$T/b.apk"
"$B/apksigner" verify --verbose "$OUT" | head -4; ls -la "$OUT"
