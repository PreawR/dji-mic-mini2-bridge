#!/usr/bin/env python3
"""DJI Mic Button Capture - requires sudo due to kernel driver claim."""
import usb.core, usb.util, time, sys

VID, PID = 0x2CA3, 0x4011
ENDPOINT = 0x82

dev = usb.core.find(idVendor=VID, idProduct=PID)
if not dev:
    print("DJI Mic not found. Is receiver connected?")
    sys.exit(1)

dev.set_configuration()
cfg = dev.get_active_configuration()

print(f"Device: {dev.product}")
print(f"Interfaces: {cfg.bNumInterfaces}")

for intf in cfg:
    eptypes = {0: 'CTRL', 1: 'ISO', 2: 'BULK', 3: 'INTR'}
    for ep in intf:
        etype = usb.util.endpoint_type(ep.bmAttributes)
        edir = "IN" if usb.util.endpoint_direction(ep.bEndpointAddress) == usb.util.ENDPOINT_IN else "OUT"
        print(f"  I{intf.bInterfaceNumber} class={intf.bInterfaceClass}: EP 0x{ep.bEndpointAddress:02x} {edir} {eptypes.get(etype, '?')}")

try:
    dev.detach_kernel_driver(0)
    dev.detach_kernel_driver(1)
    usb.util.claim_interface(dev, 0)
    usb.util.claim_interface(dev, 1)
    print("\nInterfaces claimed. Monitoring endpoint 0x82...\n")
except Exception as e:
    print(f"\nClaim error: {e}")
    sys.exit(1)

print("=" * 60)
print("  PRESS DJI MIC BUTTONS NOW!")
print("  Press each button separately, wait 1 second between presses")
print("  Ctrl+C to stop")
print("=" * 60)

start = time.time()
events = []

try:
    while True:
        try:
            data = dev.read(ENDPOINT, 64, timeout=1000)
            ts = time.time() - start
            hex_str = ' '.join(f'{b:02x}' for b in data[:min(len(data), 32)])
            print(f"[{ts:6.1f}s] {len(data):2d}B | {hex_str}")
            events.append((ts, bytes(data)))
        except usb.core.USBTimeoutError:
            pass
except KeyboardInterrupt:
    pass
finally:
    usb.util.release_interface(dev, 0)
    usb.util.release_interface(dev, 1)
    dev.attach_kernel_driver(0)
    dev.attach_kernel_driver(1)

print(f"\nCaptured {len(events)} data packets.")
if events:
    print("\nSummary (first 10):")
    for ts, data in events[:10]:
        hex_str = ' '.join(f'{b:02x}' for b in data[:32])
        print(f"  [{ts:5.1f}s] {len(data)}B: {hex_str}")
