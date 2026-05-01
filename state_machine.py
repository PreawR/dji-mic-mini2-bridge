#!/usr/bin/env python3
"""State Machine for DJI Mic - Single Button with Double-Press Cancel."""
from enum import Enum, auto
import time, threading, logging

log = logging.getLogger(__name__)

class State(Enum):
    IDLE = auto()
    RECORDING = auto()

class DJIBridgeStateMachine:
    def __init__(self, opencode_client, shandianshuo_ctrl, config):
        self.state = State.IDLE
        self.opencode = opencode_client
        self.shandianshuo = shandianshuo_ctrl
        self.config = config
        self.last_press_time = 0.0
        self.debounce_ms = config.get("debounce_ms", 300)
        self.double_press_ms = config.get("double_press_ms", 800)
        self.auto_stop_sec = config.get("auto_stop_seconds", 30)
        self.auto_stop_timer = None
        self.press_count = 0
        self.lock = threading.Lock()

    def handle_button(self, event_type: str) -> None:
        if event_type != "press":
            return
        
        now = time.time() * 1000
        if now - self.last_press_time < self.debounce_ms:
            return
        self.last_press_time = now

        with self.lock:
            if self.state == State.IDLE:
                self._start_flow()
            elif self.state == State.RECORDING:
                self._stop_and_send()

    def _start_flow(self):
        if not self.opencode.activate():
            log.error("Failed to activate OpenCode")
            return
        self.shandianshuo.start_recording()
        self.state = State.RECORDING
        self._start_auto_stop_timer()
        log.info("Recording started")

    def _stop_and_send(self):
        self.shandianshuo.stop_recording()
        self.state = State.IDLE
        self._cancel_auto_stop_timer()
        log.info("Recording stopped, waiting for transcription...")
        time.sleep(1.5)
        self.opencode.send_message()
        log.info("Sent")

    def _start_auto_stop_timer(self):
        self.auto_stop_timer = threading.Timer(self.auto_stop_sec, self._auto_stop_callback)
        self.auto_stop_timer.daemon = True
        self.auto_stop_timer.start()

    def _auto_stop_callback(self):
        with self.lock:
            if self.state == State.RECORDING:
                log.warning("Auto-stop timeout")
                self._stop_and_send()

    def _cancel_auto_stop_timer(self):
        if self.auto_stop_timer:
            self.auto_stop_timer.cancel()
            self.auto_stop_timer = None
