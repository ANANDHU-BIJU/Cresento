"""Cresento D500 USB test. Run: python d500_test.py COM5
Requires pyserial. Reads LDS19-format packets without sending commands.
Packet reference: LD19 Development Manual V2.5, section 3.
"""
import argparse
import struct
import time

HEADER = b"\x54\x2c"
SIZE = 47


def crc8(data):
    value = 0
    for byte in data:
        value ^= byte
        for _ in range(8):
            value = ((value << 1) ^ (0x4D if value & 128 else 0)) & 255
    return value


class Scan:
    def __init__(self):
        self.buf = bytearray()
        self.good = self.bad = self.zeros = self.speed_sum = self.received = 0
        self.prev_angle = self.first_crossing = self.last_crossing = None
        self.crossings = 0

    def feed(self, chunk, now):
        self.received += len(chunk)
        self.buf.extend(chunk)
        while True:
            index = self.buf.find(HEADER)
            if index < 0:
                # Preserve a possible split header.
                self.buf[:] = self.buf[-1:] if self.buf.endswith(HEADER[:1]) else b""
                return
            del self.buf[:index]
            if len(self.buf) < SIZE:
                return
            packet = self.buf[:SIZE]
            if crc8(packet[:-1]) != packet[-1]:
                self.bad += 1
                del self.buf[:1]
                continue
            del self.buf[:SIZE]
            speed, angle = struct.unpack_from("<HH", packet, 2)
            if self.prev_angle is not None and self.prev_angle - angle > 18000:
                if self.first_crossing is None:
                    self.first_crossing = now
                self.last_crossing = now
                self.crossings += 1
            self.prev_angle = angle
            self.good += 1
            self.speed_sum += speed
            self.zeros += sum(d == 0 for d, _ in struct.iter_unpack("<HB", packet[6:42]))

    def result(self, seconds):
        print(f"\nD500 summary ({seconds:.1f} s)")
        print(f"Bytes received: {self.received} | CRC-valid packets: {self.good}")
        print(f"CRC failures on candidate packets: {self.bad}")
        if not self.good:
            if self.received:
                print("Bytes arrived but no valid LDS19 packets. Check the port and viewer settings.")
            else:
                print("No data. Check the USB adapter, power and selected COM port.")
            return 1
        points = self.good * 12
        print(f"Points per second (including zeros): {points / seconds:.0f}")
        print(f"Zero distances: {self.zeros}/{points} ({100*self.zeros/points:.2f}%)")
        print(f"Mean sensor-reported rotation: {self.speed_sum / (360*self.good):.2f} Hz")
        if self.crossings >= 2 and self.last_crossing > self.first_crossing:
            hz = (self.crossings - 1) / (self.last_crossing - self.first_crossing)
            print(f"Observed scan rate from angle wraps: {hz:.2f} Hz")
        else:
            print("Too few angle wraps to estimate scan rate.")
        print("Zero distances are missing returns. CRC checks cannot count packets lost entirely.")
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", nargs="?", default="COM5")
    parser.add_argument("--seconds", type=int, default=10, choices=range(1, 601), metavar="1-600")
    args = parser.parse_args()
    try:
        import serial
        from serial.tools import list_ports
    except ImportError:
        print("Install pyserial with: python -m pip install pyserial")
        return 1
    scan = Scan()
    try:
        with serial.Serial(args.port, 230400, timeout=0.1) as port:
            print(f"Reading {args.port} at 230400 baud for {args.seconds} s ...", flush=True)
            port.reset_input_buffer()
            start = time.monotonic()
            elapsed = 0
            mark = 1
            while elapsed < args.seconds:
                data = port.read(256)
                elapsed = time.monotonic() - start
                scan.feed(data, elapsed)
                if elapsed >= mark:
                    print(f"{mark:3}s | good packets: {scan.good} | CRC failures: {scan.bad}", flush=True)
                    mark = int(elapsed) + 1
    except (OSError, serial.SerialException) as err:
        print(f"Serial error on {args.port}: {err}")
        print("Close LDROBOT and all serial monitors, then check the port.")
        print("Available ports:", ", ".join(p.device for p in list_ports.comports()) or "none")
        return 1
    return scan.result(elapsed)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nStopped.")
