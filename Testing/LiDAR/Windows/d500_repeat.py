"""D500 timed repeatability check. Run in PowerShell with python d500_repeat.py COM5.
Requires pyserial. Saves five separate revolutions to one CSV in the current folder.
Reads only. Uses LD19 Development Manual section 3 for the packet format.
"""
import csv
import sys
import time
import struct
import statistics
from pathlib import Path
from datetime import datetime

try:
    import serial
except ImportError:
    sys.exit("Run python -m pip install pyserial first.")

SETTLE = 5.0
INTERVAL = 5.0
COUNT = 5


def crc8(data):
    value = 0
    for byte in data:
        value ^= byte
        for _ in range(8):
            value = ((value << 1) ^ (0x4D if value & 128 else 0)) & 255
    return value


def revolutions(port):
    """Discard the initial partial turn, then emit successive angle wraps."""
    pending = bytearray()
    points = []
    last = None
    synced = False
    errors = 0
    deadline = time.monotonic() + 4
    while True:
        if time.monotonic() > deadline:
            raise RuntimeError("No full rotation detected for four seconds. Check the port and USB cable.")
        pending.extend(port.read(256))
        while True:
            i = pending.find(b'\x54\x2c')
            if i < 0:
                pending[:] = pending[-1:] if pending.endswith(b'\x54') else b''
                break
            del pending[:i]
            if len(pending) < 47:
                break
            packet = pending[:47]
            if crc8(packet[:-1]) != packet[-1]:
                errors += 1
                del pending[:1]
                continue
            del pending[:47]
            speed, first = struct.unpack_from('<HH', packet, 2)
            end = struct.unpack_from('<H', packet, 42)[0]
            increment = ((end - first) % 36000) / 11
            for j, (distance, quality) in enumerate(struct.iter_unpack('<HB', packet[6:42])):
                angle = ((first + j * increment) % 36000) / 100
                if last is not None and last - angle > 180:
                    now = time.monotonic()
                    if synced and points:
                        deadline = now + 4
                        yield now, points, errors
                    points = []
                    synced = True
                last = angle
                points.append((angle, distance, quality))


def collect(port, writer):
    print("Keep the LiDAR still. Step clear of the scan now.", flush=True)
    print("First scan in 5 seconds. Five scans will take about 25 seconds in total.", flush=True)
    port.reset_input_buffer()
    due = time.monotonic() + SETTLE
    first_time = None
    count = 0
    forward = []
    for now, points, errors in revolutions(port):
        if now < due:
            continue
        # Ignore turns with a large angular gap, such as a missing block of samples.
        gaps = [b[0] - a[0] for a, b in zip(points, points[1:])]
        if max(gaps + [360 + points[0][0] - points[-1][0]]) > 3 or min(gaps or [0]) < 0:
            if now > due + 4:
                raise RuntimeError("Repeated gaps in the scan. Check the data connection and try again.")
            continue
        if first_time is None:
            first_time = now
        count += 1
        elapsed = now - first_time
        for angle, mm, quality in points:
            writer.writerow([count, f'{elapsed:.3f}', f'{angle:.4f}', mm, quality, errors])
        target = min(points, key=lambda p: min(p[0], 360-p[0]))
        if target[1] > 0:
            forward.append(target[1])
        print(f"Scan {count}/{COUNT} at {elapsed:.2f} s | {len(points)} measurements | "
              f"missing: {sum(pt[1]==0 for pt in points)}", flush=True)
        if count == COUNT:
            break
        due = first_time + count * INTERVAL
    if len(forward) == COUNT:
        print("Nearest to 0 degrees (mm):", *forward)
        print(f"Sample standard deviation at the front: {statistics.stdev(forward):.1f} mm")
    else:
        print("At least one forward reading was missing. Check the CSV for other angles.")
    print(f"CRC failures across the whole run: {errors}")


def main():
    port_name = sys.argv[1] if len(sys.argv) > 1 else 'COM5'
    output = Path.cwd() / datetime.now().strftime("D500_repeat_%Y%m%d_%H%M%S_%f.csv")
    try:
        with serial.Serial(port_name, 230400, timeout=.15) as port:
            with output.open("x", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(['scan','elapsed_s','angle_deg','distance_mm','confidence','crc_failures_so_far'])
                collect(port, writer)
    except (OSError, RuntimeError, serial.SerialException) as exc:
        sys.exit(f"Test incomplete: {exc}\nClose all LiDAR viewers, check the COM port and try again.")
    print("Saved repeatability scans to", output)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Stopped before completion.")
