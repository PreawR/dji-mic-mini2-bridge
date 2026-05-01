#!/usr/bin/env python3
"""CLI management tool for DJI Mic Bridge daemon."""
import sys, os, subprocess, json, time
from pathlib import Path

PID_FILE = Path.home() / ".dji_mic_bridge" / "daemon.pid"
LOG_FILE = Path.home() / ".dji_mic_bridge" / "daemon.log"
DAEMON_SCRIPT = Path.home() / "dji_mic_bridge" / "daemon.py"

def cmd_start():
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text().strip())
            os.kill(pid, 0)
            print(f"Daemon already running (PID: {pid})")
            return
        except (OSError, ValueError):
            PID_FILE.unlink(missing_ok=True)
    
    proc = subprocess.Popen(
        [sys.executable, str(DAEMON_SCRIPT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True
    )
    time.sleep(1)
    if proc.poll() is None:
        print(f"Daemon started (PID: {proc.pid})")
    else:
        print("Failed to start daemon. Check log:")
        print(f"  tail -f {LOG_FILE}")

def cmd_stop():
    if not PID_FILE.exists():
        print("Daemon is not running")
        return
    try:
        pid = int(PID_FILE.read_text().strip())
        os.kill(pid, 15)
        time.sleep(0.5)
        print(f"Daemon stopped (PID: {pid})")
    except (OSError, ValueError) as e:
        print(f"Error stopping daemon: {e}")
        PID_FILE.unlink(missing_ok=True)

def cmd_status():
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text().strip())
            os.kill(pid, 0)
            print(f"Status: RUNNING (PID: {pid})")
            return
        except OSError:
            PID_FILE.unlink(missing_ok=True)
    print("Status: STOPPED")

def cmd_logs():
    if LOG_FILE.exists():
        lines = LOG_FILE.read_text().strip().split("\n")
        for line in lines[-50:]:
            print(line)
    else:
        print("No log file found")

def cmd_config():
    config_file = Path.home() / "dji_mic_bridge" / "config.example.json"
    if config_file.exists():
        print(config_file.read_text())
    else:
        print("Config file not found")

def cmd_test():
    print("=== DJI Mic Bridge Self-Test ===")
    
    print("\n[1/4] Python modules...")
    for mod in ["pynput", "requests", "Quartz", "Cocoa"]:
        try:
            __import__(mod); print(f"  OK: {mod}")
        except ImportError:
            print(f"  FAIL: {mod}")
    
    print("\n[2/4] OpenCode API...")
    try:
        from opencode_client import OpenCodeClient
        client = OpenCodeClient()
        if client.activate():
            print("  OK: OpenCode activated")
        else:
            print("  WARN: Could not activate OpenCode")
    except Exception as e:
        print(f"  FAIL: {e}")
    
    print("\n[3/4] Key simulation...")
    try:
        from pynput.keyboard import Key, Controller
        k = Controller()
        k.press(Key.alt_r); k.release(Key.alt_r)
        print("  OK: Right Option key simulated")
    except Exception as e:
        print(f"  FAIL: {e}")
    
    print("\n[4/4] Project files...")
    project_dir = Path.home() / "dji_mic_bridge"
    for f in ["requirements.txt", "config.example.json", "state_machine.py", "opencode_client.py", "key_simulator.py", "daemon.py"]:
        if (project_dir / f).exists():
            print(f"  OK: {f}")
        else:
            print(f"  MISSING: {f}")
    
    print("\n=== Self-test complete ===")

def cmd_help():
    print("Usage: python3 cli.py <command>")
    print()
    print("Commands:")
    print("  start    Start the daemon")
    print("  stop     Stop the daemon")
    print("  status   Show daemon status")
    print("  logs     Show recent logs")
    print("  test     Run self-test")
    print("  config   Show config template")
    print("  help     Show this help")

def main():
    commands = {
        "start": cmd_start, "stop": cmd_stop, "status": cmd_status,
        "logs": cmd_logs, "test": cmd_test, "config": cmd_config, "help": cmd_help
    }
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    commands.get(cmd, cmd_help)()

if __name__ == "__main__":
    main()
