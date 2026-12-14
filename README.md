# tail-smoke 🐢💨

**Standalone UART Smoke Test & Hardware Verification Harness for `tirtouga-tail` (Digilent Cmod A7-35T)**

`tail-smoke` sends raw `[0xAA][CMD][LEN][PAYLOAD]` frames over 1,000,000-baud USB-UART to verify that your compiled `tirtouga-tail` FPGA bitstream is properly clocked, framing bytes accurately, matching hardware signatures, and driving the onboard Cmod A7-35T LEDs—before hooking up `NFQUEUE`, ICAP, or OPNsense.

---

## Quick Start

### 1. Install Dependency
```bash
pip install -r requirements.txt
```

### 2. Run Against Your Cmod A7-35T
* **Windows** (check *Device Manager → Ports* for the higher-numbered FTDI USB Serial Port):
  ```powershell
  python smoke_test.py --port COM4
  ```
* **Ubuntu / Linux** (FTDI Channel B):
  ```bash
  echo 1 | sudo tee /sys/bus/usb-serial/devices/ttyUSB1/latency_timer
  python3 smoke_test.py --port /dev/ttyUSB1
  ```

---

## What It Verifies

| Step | Frame Sent | Expected FPGA Reply | Expected Cmod A7 LED State |
| :--- | :--- | :--- | :--- |
| **1. Reset** | `CMD 0x03` (`0x00`) | `55 00 00 00` | RGB LED **Green** (`LD1` OFF) |
| **2. Clean HTTP** | `CMD 0x01` (`GET /index.html...`) | `55 00 00 00` | RGB LED stays **Green** |
| **3. `DROPME` Trigger** | `CMD 0x01` (`...cmd=DROPME...`) | `55 ff 01 01` | RGB LED latches **Red** (`LD1` ON) |
| **4. `EICAR` Trigger** | `CMD 0x02` (`...EICAR`) | `55 ff 02 02` | RGB LED stays **Red** (`LD1` ON) |
