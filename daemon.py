#!/usr/bin/env python3
"""DJI Mic Bridge Daemon - sudo python3 daemon.py"""
import sys, os, signal, time, logging, threading
from pathlib import Path

sys.path.insert(0, os.path.expanduser("~") + "/Library/Python/3.9/lib/python/site-packages")
import usb.core, usb.util

PID_FILE = Path.home() / ".dji_mic_bridge" / "daemon.pid"
SUDO_UID = int(os.environ.get("SUDO_UID", os.getuid()))
SUDO_GID = int(os.environ.get("SUDO_GID", os.getgid()))

def setup_logging():
    (Path.home() / ".dji_mic_bridge").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(Path.home() / ".dji_mic_bridge" / "daemon.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )

def main():
    setup_logging()
    log = logging.getLogger("daemon")
    
    if PID_FILE.exists():
        try:
            os.kill(int(PID_FILE.read_text().strip()), 0)
            log.error("Already running")
            sys.exit(1)
        except (OSError, ValueError):
            PID_FILE.unlink()
    PID_FILE.write_text(str(os.getpid()))
    
    log.info("=== DJI Mic Bridge ===")
    
    VID, PID, EP = 0x2CA3, 0x4011, 0x82
    
    # Retry USB until found
    while True:
        dev = usb.core.find(idVendor=VID, idProduct=PID)
        if dev is None:
            log.warning("DJI Mic not found, retrying in 3s...")
            time.sleep(3)
            continue
        try:
            dev.set_configuration()
            dev.detach_kernel_driver(0)
            dev.detach_kernel_driver(1)
            usb.util.claim_interface(dev, 0)
            usb.util.claim_interface(dev, 1)
            log.info(f"USB: {dev.product}")
            break
        except Exception as e:
            log.warning(f"Claim failed: {e}, retrying...")
            time.sleep(2)
    
    # Drop to user for key simulation
    os.setegid(SUDO_GID)
    os.seteuid(SUDO_UID)
    
    from opencode_client import OpenCodeClient
    from state_machine import DJIBridgeStateMachine
    from pynput.keyboard import Key, Controller
    
    kbd = Controller()
    
    class PynputShandianshuo:
        def __init__(self):
            self.is_recording = False
        def toggle_recording(self):
            kbd.press(Key.alt_r); time.sleep(0.05); kbd.release(Key.alt_r)
            self.is_recording = not self.is_recording
            return self.is_recording
        def start_recording(self):
            if not self.is_recording: return self.toggle_recording()
            return self.is_recording
        def stop_recording(self):
            if self.is_recording: return self.toggle_recording()
            return self.is_recording
    
    sm = DJIBridgeStateMachine(
        OpenCodeClient(), PynputShandianshuo(),
        {"debounce_ms": 300, "auto_stop_seconds": 30}
    )
    
    def shutdown(signum=None, frame=None):
        log.info("Shutting down")
        PID_FILE.unlink(missing_ok=True)
        sys.exit(0)
    
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
    
    log.info("Ready - press DJI Mic button")
    
    last_event = 0
    not_found_count = 0
    
    try:
        while True:
            try:
                data = dev.read(EP, 3, timeout=500)
            except usb.core.USBTimeoutError:
                continue
            except usb.core.USBError:
                not_found_count += 1
                if not_found_count == 1:
                    log.warning("Device disconnected, reconnecting...")
                time.sleep(2)
                # Reconnect
                try:
                    usb.util.release_interface(dev, 0)
                    usb.util.release_interface(dev, 1)
                except: pass
                dev = usb.core.find(idVendor=VID, idProduct=PID)
                if dev:
                    dev.set_configuration()
                    usb.util.claim_interface(dev, 0)
                    usb.util.claim_interface(dev, 1)
                    log.info("Reconnected")
                    not_found_count = 0
                continue
            
            if len(data) == 3 and data[0] == 0x06 and data[1] == 0x01:
                now = time.time() * 1000
                if now - last_event > 300:
                    last_event = now
                    log.info("Button")
                    threading.Thread(target=sm.handle_button, args=("press",), daemon=True).start()
    except KeyboardInterrupt:
        shutdown()
    finally:
        try: usb.util.release_interface(dev, 0)
        except: pass
        try: usb.util.release_interface(dev, 1)
        except: pass

if __name__ == "__main__":
    main()
