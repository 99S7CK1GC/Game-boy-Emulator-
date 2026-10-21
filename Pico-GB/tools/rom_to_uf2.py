#!/usr/bin/env python3
"""
Pico-GB ROM to UF2 Converter & Packager
Converts any Game Boy (.gb) ROM into a UF2 file for flashing to RP2040 onboard flash at 0x10100000.
Can also bundle the emulator firmware and the game into a single all-in-one UF2!
"""

import sys
import os
import struct

RP2040_FAMILY_ID = 0xe48bff56
UF2_MAGIC_START0 = 0x0A324655
UF2_MAGIC_START1 = 0x9E5D5157
UF2_MAGIC_END    = 0x0AB16F30
FLASH_TARGET_OFFSET = 0x10100000

def bin_to_uf2(data, target_offset=FLASH_TARGET_OFFSET):
    payload_size = 256
    num_blocks = (len(data) + payload_size - 1) // payload_size
    uf2_bytes = bytearray()
    
    for block_no in range(num_blocks):
        ptr = block_no * payload_size
        chunk = data[ptr:ptr+payload_size]
        chunk_padded = chunk.ljust(payload_size, b'\x00')
        padding = b'\x00' * (476 - payload_size)
        
        block = struct.pack(
            '<IIIIIIII',
            UF2_MAGIC_START0,
            UF2_MAGIC_START1,
            0x00002000, # familyID present
            target_offset + ptr,
            payload_size,
            block_no,
            num_blocks,
            RP2040_FAMILY_ID
        ) + chunk_padded + padding + struct.pack('<I', UF2_MAGIC_END)
        assert len(block) == 512
        uf2_bytes.extend(block)
    return uf2_bytes

def inspect_gb(rom_bytes):
    if len(rom_bytes) < 0x150:
        return None
    title = rom_bytes[0x134:0x143].decode('ascii', errors='ignore').strip('\x00').strip()
    chk = 0
    for b in rom_bytes[0x134:0x14D]:
        chk = (chk - b - 1) & 0xFF
    valid = (chk == rom_bytes[0x14D])
    return {'title': title, 'valid_checksum': valid, 'size_bytes': len(rom_bytes)}

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 rom_to_uf2.py <rom_file.gb> [output.uf2]")
        sys.exit(1)

    rom_path = sys.argv[1]
    if not os.path.isfile(rom_path):
        print(f"Error: ROM file not found: {rom_path}")
        sys.exit(1)

    with open(rom_path, 'rb') as f:
        rom_data = f.read()

    info = inspect_gb(rom_data)
    if not info:
        print("Error: Invalid Game Boy ROM file (too small)")
        sys.exit(1)

    print(f"=== Game Boy ROM Info ===")
    print(f"Title:         {info['title']}")
    print(f"Size:          {info['size_bytes']} bytes ({info['size_bytes'] // 1024} KB)")
    print(f"Checksum:      {'VALID' if info['valid_checksum'] else 'INVALID'}")

    if info['size_bytes'] > 1024 * 1024:
        print("Warning: ROM size exceeds 1MB (max size for 2MB flash RP2040 is 1MB)!")

    # Generate standalone ROM UF2
    base_name = os.path.splitext(os.path.basename(rom_path))[0].replace(" ", "_")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    build_dir = os.path.join(script_dir, "..", "build")

    standalone_uf2_path = os.path.join(build_dir, f"{base_name}_rom.uf2")
    rom_uf2 = bin_to_uf2(rom_data, FLASH_TARGET_OFFSET)
    with open(standalone_uf2_path, 'wb') as f:
        f.write(rom_uf2)
    print(f"\n[1] Standalone ROM UF2 generated: {standalone_uf2_path}")

    # Generate all-in-one combined UF2 if RP2040_GB.uf2 exists
    firmware_uf2_path = os.path.join(build_dir, "RP2040_GB.uf2")
    if os.path.isfile(firmware_uf2_path):
        with open(firmware_uf2_path, 'rb') as f:
            fw_data = f.read()
        combined_path = os.path.join(build_dir, f"Pico_GB_{base_name}_ALL_IN_ONE.uf2")
        with open(combined_path, 'wb') as f:
            f.write(fw_data)
            f.write(rom_uf2)
        print(f"[2] All-in-One UF2 generated:     {combined_path}")
        print("\n--> You can drag & drop the All-in-One UF2 directly onto RPI-RP2!")

if __name__ == "__main__":
    main()
