#!/bin/bash
# Deja lista la compilación en un contenedor nuevo. Uso: source android/preparar.sh CARPETA_FUERA_DEL_REPO clave-firma-esquivias.zip
# Baja las herramientas de Android (120 MB) y exporta SDK, CLAVE y PASE. El zip de la clave lo tiene el usuario: nunca va al repo, que es público, ni se enseña.
_d=$(realpath -m "$1"); _z=$(realpath "$2"); mkdir -p "$_d/bt" "$_d/plat" "$_d/clave"; _u=https://dl.google.com/android/repository
[ -d "$_d/bt/android-14" ] || { curl -fsSo "$_d/bt.zip" $_u/build-tools_r34-linux.zip && unzip -q "$_d/bt.zip" -d "$_d/bt"; rm -f "$_d/bt.zip"; }
[ -d "$_d/plat/android-34" ] || { curl -fsSo "$_d/pl.zip" $_u/platform-34-ext7_r03.zip && unzip -q "$_d/pl.zip" -d "$_d/plat"; rm -f "$_d/pl.zip"; }
python3 -I - "$_z" "$_d/clave" <<'P'
import sys,zipfile,os
z=zipfile.ZipFile(sys.argv[1])
for n in z.namelist():
    q=os.path.join(sys.argv[2],'esquivias.jks' if n.endswith('.jks') else 'pase.txt');open(q,'wb').write(z.read(n));os.chmod(q,0o600)
P
export SDK=$_d CLAVE=$_d/clave/esquivias.jks PASE=$(tr -d '\r\n' < "$_d/clave/pase.txt")
ls "$SDK/bt/android-14/apksigner" "$SDK/plat/"android-34*/android.jar "$CLAVE"
