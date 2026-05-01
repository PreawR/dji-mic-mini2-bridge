#!/usr/bin/env python3
"""Integration test suite - requires DJI Mic connected."""
import time, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "dji_mic_bridge"))

def test_imports():
    from opencode_client import OpenCodeClient
    from key_simulator import ShandianshuoController
    from state_machine import DJIBridgeStateMachine, State
    from usb_listener import DJIMicListener
    print("OK: All modules imported")

def test_state_machine():
    from state_machine import DJIBridgeStateMachine, State
    
    class MockClient:
        def activate(self): return True
        def focus_input(self): return True
        def send_message(self): print("  [mock] send_message"); return True
        def cancel_input(self): print("  [mock] cancel_input"); return True
    
    class MockShandianshuo:
        def __init__(self): self.recording = False
        def start_recording(self): self.recording = True; return True
        def stop_recording(self): self.recording = False; return True
    
    sm = DJIBridgeStateMachine(MockClient(), MockShandianshuo(), {"debounce_ms": 100, "auto_stop_seconds": 30})
    
    assert sm.state == State.IDLE
    sm.handle_button_a("press")
    assert sm.state == State.RECORDING
    sm.handle_button_a("press")
    assert sm.state == State.WAITING_SEND
    sm.handle_button_b("press")
    assert sm.state == State.IDLE
    print("OK: State machine transitions correct")

def test_key_simulator():
    from key_simulator import ShandianshuoController
    c = ShandianshuoController()
    assert not c.is_recording
    c.start_recording()
    assert c.is_recording
    c.stop_recording()
    assert not c.is_recording
    print("OK: Key simulator state tracking correct")

def main():
    print("=== Integration Tests ===\n")
    for name, fn in [("Imports", test_imports), ("State Machine", test_state_machine), ("Key Sim", test_key_simulator)]:
        try:
            fn()
        except Exception as e:
            print(f"FAIL: {name} - {e}")
    print("\n=== Done ===")

if __name__ == "__main__":
    main()
