#!/usr/bin/env python3
"""Host-side checks for the live-partition APP-only flash guard.

No serial port, erase, backup or hardware needed:
    python tests/test_flash_safety.py
This exercises both the confirmed 3MB OTA layout and a factory-only watch.
"""
from pathlib import Path
import struct
import sys
import tempfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify_ota0 import LAYOUTS, validate_table, validate_boot_target, validate_firmware

def partition_dump(parts):
    raw = bytearray(b"\xff" * 0x1000)
    for i, (name, (typ, sub, offset, size)) in enumerate(parts.items()):
        if i >= 95:
            raise ValueError("too many partitions")
        label = name.encode("ascii")[:16].ljust(16, b"\x00")
        struct.pack_into("<HBBII16sI", raw, i * 32, 0x50AA, typ, sub,
                         offset, size, label, 0)
    return bytes(raw)

def ota_dump(seq=None, state=2):
    raw = bytearray(b"\xff" * 0x2000)
    if seq is not None:
        record = bytearray(b"\xff" * 32)
        struct.pack_into("<I", record, 0, seq)
        struct.pack_into("<I", record, 24, state)
        struct.pack_into("<I", record, 28,
                         zlib.crc32(record[:4], 0xffffffff) & 0xffffffff)
        raw[0:32] = record
    return bytes(raw)

def rejected(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("unsafe data was accepted")

for key, parts in LAYOUTS.items():
    layout, parsed = validate_table(partition_dump(parts))
    assert layout == key and parsed == parts

factory = {
    "nvs": (1, 2, 0x9000, 0x4000),
    "otadata": (1, 0, 0xD000, 0x2000),
    "phy_init": (1, 1, 0xF000, 0x1000),
    "app0": (0, 0, 0x10000, 0x300000),
    "storage": (1, 0x81, 0x310000, 0xAF0000),
}
layout, parsed = validate_table(partition_dump(factory))
assert layout == "FACTORY_ONLY" and parsed["app0"][2] == 0x10000
# Factory-only selection uses its sole APP; OTA data need not select an OTA slot.

bad = dict(factory)
bad["extra_app"] = (0, 0x10, 0x310000, 0x100000)
rejected(lambda: validate_table(partition_dump(bad)))
bad = dict(factory)
bad["storage"] = (1, 0x81, 0x300000, 0xB00000)  # overlaps app0
rejected(lambda: validate_table(partition_dump(bad)))

assert "ota_0" in validate_boot_target(ota_dump(), 1)
assert "ota_0" in validate_boot_target(ota_dump(2), 1)
assert "ota_0" in validate_boot_target(ota_dump(1), 2)
rejected(lambda: validate_boot_target(ota_dump(2), 2))
rejected(lambda: validate_boot_target(ota_dump(1, state=1), 2))
rejected(lambda: validate_boot_target(bytes(8192), 1))

with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "firmware.bin"
    header = bytearray(64)
    header[0] = 0xE9
    header[1] = 3
    struct.pack_into("<H", header, 12, 9)  # ESP32-S3
    f.write_bytes(header)
    assert validate_firmware(f, 0x300000) == len(header)
    rejected(lambda: validate_firmware(f, 32))
    struct.pack_into("<H", header, 12, 0)
    f.write_bytes(header)
    rejected(lambda: validate_firmware(f, 0x300000))

print("PASS: OTA3MB/OTA4FMB/factory-only layouts, boot-slot selection, APP range and ESP32-S3 image guards")
