#!/bin/bash
# Runs outside EmulationStation, so it can stop it and restart the console.
sudo systemctl reset-failed kidmode 2>/dev/null
sudo systemd-run --unit=kidmode /usr/bin/python3 -I /roms/_kidmode/kidmode.py restore > /roms/_kidmode/launcher.txt 2>&1
sleep 60
