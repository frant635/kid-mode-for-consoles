#!/bin/bash
# Full test with the real buttons (sendevent): "input keyevent" skips the button filter. Usage: CONSOLE=ip ./scripts/test.sh
cd "$(dirname "$0")/.."; H="${CONSOLE:?set it to the console IP address}"; A="python3 -I adb/miniadb.py $H"; mkdir -p out
EV=$($A 'getevent -p' | awk '/add device/{d=$NF} /mtk-kpd/{print d}' | tr -d '\r'); echo "buttons on $EV"; [ -n "$EV" ] || exit 1
F='dumpsys window windows | grep mCurrentFocus'
dn(){ echo "sendevent $EV 1 $1 1; sendevent $EV 0 0 0;"; }; up(){ echo "sendevent $EV 1 $1 0; sendevent $EV 0 0 0;"; }; t(){ echo "$(dn $1) sleep 1; $(up $1)"; }
# real key codes (Vendor_2454_Product_6500.kl): 9=A 30=right 34=start 33=select 35=mode 317/318=L3/R3 2/4=L1/R1
$A "input keyevent 224; input keyevent 3; sleep 4; echo COVERS; $F; $(t 9) sleep 9; echo GAME1; $F"; python3 -I adb/screenshot.py $H out/1.png
$A "$(t 35) sleep 1; echo MODE; $F; $(dn 34) $(dn 33) sleep 1; $(up 33) $(up 34) sleep 1; echo START_SELECT; $F; $(dn 33) $(dn 34) sleep 1; $(up 34) $(up 33) sleep 1; echo SELECT_START; $F; $(dn 317) $(dn 318) sleep 1; $(up 317) $(up 318) sleep 1; echo L3R3; $F; $(t 34) sleep 1; echo START_SHORT; $F"; python3 -I adb/screenshot.py $H out/2.png
$A "$(dn 34) sleep 3; $(up 34) sleep 1; echo START_LONG; $F"; python3 -I adb/screenshot.py $H out/3.png
$A "sleep 3; $(t 30) $(t 9) sleep 9; echo GAME2; $F"; python3 -I adb/screenshot.py $H out/4.png
$A "$(dn 34) sleep 3; $(up 34) sleep 5; echo END; $F; ps | grep xugame; settings get secure enabled_accessibility_services; grep autosave /sdcard/Android/data/com.xugame.gameconsole/files/retroarch.cfg; cat /sys/class/power_supply/battery/batt_vol"
