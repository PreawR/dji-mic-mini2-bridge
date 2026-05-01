#!/usr/bin/env python3
"""Edge case and error handling tests."""
import time, sys, os, signal, logging
from pathlib import Path

sys.path.insert(0, str(Path.home() / "dji_mic_bridge"))
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def test_debounce():
    from state_machine import DJIBridgeStateMachine, State
    class MockClient:
        def activate(self): return True
        def focus_input(self): return True
        def send_message(self): return True
        def cancel_input(self): return True
    class MockShandianshuo:
        def __init__(self): self.r = 0
        def start_recording(self): self.r += 1; return True
        def stop_recording(self): self.r += 1; return True
    ctrl = MockShandianshuo()
    sm = DJIBridgeStateMachine(MockClient(), ctrl, {"debounce_ms": 2000, "auto_stop_seconds": 30})
    sm.handle_button_a("press")
    sm.handle_button_a("press")
    sm.handle_button_a("press")
    assert sm.state == State.RECORDING
    assert ctrl.r == 1, f"Expected 1 recording start, got {ctrl.r}"
    print("OK: Debounce prevents duplicate triggers")

def test_double_start():
    from state_machine import DJIBridgeStateMachine, State
    class MockClient:
        def activate(self): return True
        def focus_input(self): return True
        def send_message(self): return True
        def cancel_input(self): return True
    class MockShandianshuo:
        def __init__(self): self.recording = False
        def start_recording(self): self.recording = True; return True
        def stop_recording(self): self.recording = False; return True
    sm = DJIBridgeStateMachine(MockClient(), MockShandianshuo(), {"debounce_ms": 0, "auto_stop_seconds": 30})
    sm.handle_button_a("press")  # Start
    sm.handle_button_a("press")  # Stop -> WAITING_SEND
    sm.handle_button_a("press")  # Should be ignored (not IDLE)
    assert sm.state == State.WAITING_SEND
    print("OK: Button A ignored in WAITING_SEND state")

def test_cancel_during_recording():
    from state_machine import DJIBridgeStateMachine, State
    called_cancel = []
    class MockClient:
        def activate(self): return True
        def focus_input(self): return True
        def send_message(self): return True
        def cancel_input(self): called_cancel.append(1); return True
    class MockShandianshuo:
        def __init__(self): self.recording = False
        def start_recording(self): self.recording = True; return True
        def stop_recording(self): self.recording = False; return True
    sm = DJIBridgeStateMachine(MockClient(), MockShandianshuo(), {"debounce_ms": 0, "auto_stop_seconds": 30})
    sm.handle_button_a("press")  # -> RECORDING
    sm.handle_button_b("press")  # -> cancel -> IDLE
    assert sm.state == State.IDLE
    assert len(called_cancel) == 1
    print("OK: Cancel during recording works")

def test_openode_activate_failure():
    from state_machine import DJIBridgeStateMachine, State
    class FailingClient:
        def activate(self): return False
        def focus_input(self): return True
        def send_message(self): return True
        def cancel_input(self): return True
    class MockShandianshuo:
        def __init__(self): self.recording = False
        def start_recording(self): self.recording = True; return True
        def stop_recording(self): self.recording = False; return True
    sm = DJIBridgeStateMachine(FailingClient(), MockShandianshuo(), {"debounce_ms": 0, "auto_stop_seconds": 30})
    sm.handle_button_a("press")
    assert sm.state == State.IDLE, f"Should stay IDLE on failure, got {sm.state}"
    print("OK: Stays IDLE when OpenCode activation fails")

def test_auto_stop():
    from state_machine import DJIBridgeStateMachine, State
    class MockClient:
        def activate(self): return True
        def focus_input(self): return True
        def send_message(self): return True
        def cancel_input(self): return True
    class MockShandianshuo:
        def __init__(self): self.recording = False
        def start_recording(self): self.recording = True; return True
        def stop_recording(self): self.recording = False; return True
    sm = DJIBridgeStateMachine(MockClient(), MockShandianshuo(), {"debounce_ms": 0, "auto_stop_seconds": 1})
    sm.handle_button_a("press")
    assert sm.state == State.RECORDING
    time.sleep(1.5)
    assert sm.state == State.WAITING_SEND, f"Should auto-stop, got {sm.state}"
    print("OK: Auto-stop after timeout works")

def main():
    print("=== Edge Case Tests ===\n")
    for fn in [test_debounce, test_double_start, test_cancel_during_recording,
               test_openode_activate_failure, test_auto_stop]:
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"FAIL: {e}")
    print("\n=== Done ===")

if __name__ == "__main__":
    main()
