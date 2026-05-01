#!/usr/bin/env python3
"""Right Option key simulation via osascript (works under sudo)."""
import subprocess, time

class ShandianshuoController:
    def __init__(self):
        self.is_recording = False

    def toggle_recording(self) -> bool:
        subprocess.run(["osascript", "-e",
            'tell application "System Events" to key code 61'],
            timeout=3)
        self.is_recording = not self.is_recording
        return self.is_recording

    def start_recording(self) -> bool:
        if not self.is_recording:
            return self.toggle_recording()
        return self.is_recording

    def stop_recording(self) -> bool:
        if self.is_recording:
            return self.toggle_recording()
        return self.is_recording
