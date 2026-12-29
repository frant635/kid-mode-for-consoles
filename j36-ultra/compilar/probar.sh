# Prueba completa: botones reales (sendevent), porque "input keyevent" no pasa por el filtro del modo kid
cd "$(dirname "$0")/.."; H="${CONSOLA:?pon la IP de la consola}"; A="python3 -I adb/miniadb.py $H"; mkdir -p salida
EV=$($A 'getevent -p' | awk '/add device/{d=$NF} /mtk-kpd/{print d}' | tr -d '\r'); echo "botones en $EV"; [ -n "$EV" ] || exit 1
F='dumpsys window windows | grep mCurrentFocus'
dn(){ echo "sendevent $EV 1 $1 1; sendevent $EV 0 0 0;"; }; up(){ echo "sendevent $EV 1 $1 0; sendevent $EV 0 0 0;"; }; t(){ echo "$(dn $1) sleep 1; $(up $1)"; }
# codigos reales (Vendor_2454_Product_6500.kl): 9=A 30=derecha 34=start 33=select 35=mode 317/318=L3/R3 2/4=L1/R1
$A "input keyevent 224; input keyevent 3; sleep 4; echo INICIO; $F; $(t 9) sleep 9; echo JUEGO1; $F"; python3 -I adb/foto.py $H salida/1.png
$A "$(t 35) sleep 1; echo MODE; $F; $(dn 34) $(dn 33) sleep 1; $(up 33) $(up 34) sleep 1; echo START_SELECT; $F; $(dn 33) $(dn 34) sleep 1; $(up 34) $(up 33) sleep 1; echo SELECT_START; $F; $(dn 317) $(dn 318) sleep 1; $(up 317) $(up 318) sleep 1; echo L3R3; $F; $(t 34) sleep 1; echo START_CORTO; $F"; python3 -I adb/foto.py $H salida/2.png
$A "$(dn 34) sleep 3; $(up 34) sleep 1; echo START_LARGO; $F"; python3 -I adb/foto.py $H salida/3.png
$A "sleep 3; $(t 30) $(t 9) sleep 9; echo JUEGO2; $F"; python3 -I adb/foto.py $H salida/4.png
$A "$(dn 34) sleep 3; $(up 34) sleep 5; echo FIN; $F; ps | grep xugame; settings get secure enabled_accessibility_services; grep autosave /sdcard/Android/data/com.xugame.gameconsole/files/retroarch.cfg; cat /sys/class/power_supply/battery/batt_vol"
