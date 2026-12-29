#!/bin/bash
# Se ejecuta aparte de EmulationStation para poder cerrarlo y reiniciar.
sudo systemctl reset-failed peque 2>/dev/null
sudo systemd-run --unit=peque /usr/bin/python3 -I /roms/_peque/peque.py restaurar > /roms/_peque/lanzador.txt 2>&1
sleep 60
