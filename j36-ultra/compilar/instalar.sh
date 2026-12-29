#!/bin/bash
# Instala o actualiza el modo kid con el adb oficial. Uso: CONSOLA=ip ./compilar/instalar.sh [carpeta de caratulas]
set -e; cd "$(dirname "$0")/.."; : "${CONSOLA:?pon la IP de la consola}"
adb connect "$CONSOLA:5555"; A="adb -s $CONSOLA:5555"; D=/sdcard/Android/data/com.xugame.gameconsole/files; F=$D/retroarch.cfg
$A install -r salida/ModoKid.apk
$A shell pm grant peque.kid android.permission.WRITE_SECURE_SETTINGS
if [ -n "$1" ]; then $A shell mkdir -p /sdcard/ModoKid; $A push "$1/." /sdcard/ModoKid/; fi
# Guarda las partidas cada segundo y en una carpeta conocida. La primera vez deja una copia: retroarch.cfg.original
$A shell "if [ -f $F ]; then [ -f $F.original ] || cat $F > $F.original; mkdir -p $D/partidas; grep -vE '^(autosave_interval|savefile_directory|savefiles_in_content_dir) ' $F > $F.n; echo 'autosave_interval = \"1\"' >> $F.n; echo 'savefile_directory = \"/storage/emulated/0/Android/data/com.xugame.gameconsole/files/partidas\"' >> $F.n; echo 'savefiles_in_content_dir = \"false\"' >> $F.n; cat $F.n > $F; rm $F.n; else echo 'FALTA: abre un juego una vez desde el menu original y repite este paso'; fi"
$A shell "settings put secure enabled_accessibility_services peque.kid/peque.kid.Guardia; settings put secure accessibility_enabled 1; input keyevent 3"
echo 'En la consola elige "Modo kid" y "Siempre".'
