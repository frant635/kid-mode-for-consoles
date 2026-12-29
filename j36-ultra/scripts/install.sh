#!/bin/bash
# Installs or updates kid mode with the official adb. Usage: CONSOLE=ip ./scripts/install.sh [covers folder]
set -e; cd "$(dirname "$0")/.."; : "${CONSOLE:?set it to the console IP address}"
adb connect "$CONSOLE:5555"; A="adb -s $CONSOLE:5555"; D=/sdcard/Android/data/com.xugame.gameconsole/files; F=$D/retroarch.cfg
$A install -r out/KidMode.apk
$A shell pm grant peque.kid android.permission.WRITE_SECURE_SETTINGS
if [ -n "$1" ]; then $A shell mkdir -p /sdcard/ModoKid; $A push "$1/." /sdcard/ModoKid/; fi
# Writes saves every second to a known folder. The first run keeps a copy: retroarch.cfg.original
$A shell "if [ -f $F ]; then [ -f $F.original ] || cat $F > $F.original; S=saves; [ -d $D/partidas ] && S=partidas; mkdir -p $D/\$S; grep -vE '^(autosave_interval|savefile_directory|savefiles_in_content_dir) ' $F > $F.n; echo 'autosave_interval = \"1\"' >> $F.n; echo 'savefile_directory = \"/storage/emulated/0/Android/data/com.xugame.gameconsole/files/'\$S'\"' >> $F.n; echo 'savefiles_in_content_dir = \"false\"' >> $F.n; cat $F.n > $F; rm $F.n; else echo 'MISSING: open any game once from the original menu, then run this again'; fi"
$A shell "settings put secure enabled_accessibility_services peque.kid/peque.kid.Guardia; settings put secure accessibility_enabled 1; input keyevent 3"
echo 'On the console choose "Kid mode", then "Always".'
