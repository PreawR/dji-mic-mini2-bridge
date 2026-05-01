#!/usr/bin/env python3
"""OpenCode client - activate + send via AppleScript/system events."""
import subprocess, logging, time

log = logging.getLogger(__name__)

class OpenCodeClient:
    def __init__(self, base_url: str = "", token: str = None):
        pass

    def activate(self) -> bool:
        try:
            subprocess.run(["open", "-a", "OpenCode"], check=True, timeout=5)
            time.sleep(0.3)
            self._press_key_code(37, cmd=True)
            return True
        except Exception:
            return False

    def focus_input(self) -> bool:
        return self._press_key_code(37, cmd=True)

    def send_message(self) -> bool:
        return self._press_key_code(36)

    def cancel_input(self) -> bool:
        return self._press_key_code(53)

    def _press_key_code(self, code: int, cmd: bool = False) -> bool:
        try:
            script = f'key code {code}'
            if cmd:
                script += ' using command down'
            subprocess.run(
                ["osascript", "-e",
                 f'tell application "System Events" to {script}'],
                timeout=3
            )
            return True
        except Exception:
            return False
