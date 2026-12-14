import argparse
import struct
import sys
import time
import serial

DEFAULT_BAUD = 1_000_000


def send_frame(ser: serial.Serial, cmd: int, payload: bytes) -> bytes:
    frame = struct.pack(">BBH", 0xAA, cmd, len(payload)) + payload
    ser.reset_input_buffer()
    ser.write(frame)
    return ser.read(4)


def run_tests(port: str, baud: int) -> bool:
    print(f"Connecting to Cmod A7-35T on {port} @ {baud:,} baud...")
    with serial.Serial(port, baud, timeout=0.2) as ser:
        time.sleep(0.05)

        tests = [
            ("LED Reset (CMD 0x03)", 0x03, b"\x00", b"\x55\x00\x00\x00"),
            ("Clean Scan (CMD 0x01)", 0x01, b"GET /index.html HTTP/1.1", b"\x55\x00\x00\x00"),
            ("DROPME Hit (CMD 0x01)", 0x01, b"GET /api?cmd=DROPME HTTP/1.1", b"\x55\xff\x01\x01"),
            ("EICAR Hit (CMD 0x02)", 0x02, b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR", b"\x55\xff\x02\x02"),
        ]

        for idx, (label, cmd, payload, expected) in enumerate(tests, start=1):
            resp = send_frame(ser, cmd, payload)
            status = "PASS" if resp == expected else "FAIL"
            print(f"[{idx}] {label:<24} -> {resp.hex(' ') or '<timeout>'} (Expected: {expected.hex(' ')}) [{status}]")
            if resp != expected:
                return False

    print("\nALL HARDWARE BITSTREAM TESTS PASSED (Verify Cmod A7 RGB LED = Red)")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UART smoke test for tirtouga-tail FPGA bitstream")
    parser.add_argument("--port", default="COM4", help="Serial port (e.g. COM4 on Windows or /dev/ttyUSB1 on Linux)")
    parser.add_argument("--baud", type=int, default=DEFAULT_BAUD, help="UART baud rate (default: 1000000)")
    args = parser.parse_args()

    ok = run_tests(args.port, args.baud)
    sys.exit(0 if ok else 1)
