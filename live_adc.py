
import socket
import time
import subprocess
from pathlib import Path

# Locate PlatformIO compiler tools
nm = (
    Path.home()
    / ".platformio/packages/toolchain-gccarmnoneeabi"
    / "bin/arm-none-eabi-nm.exe"
)

elf = ".pio/build/bluepill_f103c8/firmware.elf"

# Find ADC variable address automatically
symbols = subprocess.check_output(
    [str(nm), elf], text=True
)

address = None

for line in symbols.splitlines():
    parts = line.split()

    if len(parts) == 3 and parts[2] == "adcValue":
        address = int(parts[0], 16)
        break

if address is None:
    raise RuntimeError("ADC variable not found")

print(f"ADC RAM address: {hex(address)}")

# Connect to OpenOCD
sock = socket.create_connection(
    ("127.0.0.1", 6666), timeout=5
)

def read_adc():
    command = f"read_memory {hex(address)} 32 1"
    sock.sendall(command.encode() + b"\x1a")

    response = b""

    while b"\x1a" not in response:
        data = sock.recv(4096)

        if not data:
            raise ConnectionError("OpenOCD disconnected")

        response += data

    value = response.split(b"\x1a")[0]
    return int(value.decode().strip(), 0)

print("LIVE STM32 ADC MONITOR")
print("Press Ctrl+C to stop\n")

try:
    while True:
        adc = read_adc()

        voltage = adc * 3.3 / 4095
        percentage = adc * 100 / 4095

        bar = "#" * min(40, int(percentage / 2.5))

        print(
            f"\rADC: {adc:4d} | "
            f"Voltage: {voltage:.3f} V | "
            f"Position: {percentage:6.2f}% | "
            f"[{bar:40s}]",
            end="",
            flush=True
        )

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nMonitoring stopped.")

finally:
    sock.close()
