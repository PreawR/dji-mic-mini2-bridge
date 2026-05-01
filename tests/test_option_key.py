#!/usr/bin/env python3
"""Test right Option key simulation for Shandianshuo."""
import time, sys

def test_pynput():
    from pynput.keyboard import Key, Controller
    k = Controller()
    for label in ["start", "stop"]:
        print(f"[pynput] Right Option ({label})...")
        k.press(Key.alt_r); time.sleep(0.1); k.release(Key.alt_r)
        time.sleep(3)
    return True

def test_quartz():
    import Quartz
    def press():
        d = Quartz.CGEventCreateKeyboardEvent(None, 0x3D, True)
        Quartz.CGEventSetFlags(d, Quartz.kCGEventFlagMaskAlternate | 0x0008)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, d)
        time.sleep(0.1)
        u = Quartz.CGEventCreateKeyboardEvent(None, 0x3D, False)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, u)
    for label in ["start", "stop"]:
        print(f"[Quartz] Right Option ({label})...")
        press(); time.sleep(3)
    return True

def test_osascript():
    import subprocess
    for label in ["start", "stop"]:
        print(f"[osascript] Right Option ({label})...")
        subprocess.run(["osascript", "-e",
            'tell application "System Events" to key code 61 using option down'],
            timeout=5)
        time.sleep(3)
    return True

if __name__ == "__main__":
    print("=" * 50)
    print(" DJI Mic Bridge - Right Option Key Test")
    print("=" * 50)
    for name, fn in [("pynput", test_pynput), ("Quartz", test_quartz), ("osascript", test_osascript)]:
        try:
            fn(); print(f"OK: {name}\n"); break
        except Exception as e:
            print(f"FAIL: {name} - {e}\n")
    else:
        sys.exit(1)
