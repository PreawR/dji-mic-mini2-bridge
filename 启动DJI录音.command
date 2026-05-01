#!/bin/bash
pkill -f daemon.py 2>/dev/null
sudo rm -f ~/.dji_mic_bridge/daemon.pid
sudo python3 ~/dji_mic_bridge/daemon.py
