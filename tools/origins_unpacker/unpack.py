#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Origins2 Rebirth Pack Archive Unpacker
Usage:
    python unpack.py <pack_path> [output_directory]
Example:
    python unpack.py "C:\Users\Ceyhun\Desktop\Origins2 Rebirth\pack\textureset" Origins_extracted/textureset
"""

import sys
import os
import struct
from Crypto.Cipher import AES
import lz4.block

DEFAULT_KEY = bytes.fromhex('00112233445566778899aabbccddeeff0123456789abcdeffedcba9876543210')

def detect_extension(data: bytes) -> str:
    if len(data) < 4:
        return 'bin'
    magic4 = data[:4]
    if magic4 == b'DDS ':
        return 'dds'
    if magic4 == b'\x89PNG':
        return 'png'
    if data[:3] == b'ID3' or magic4[:2] == b'\xff\xfb':
        return 'mp3'
    if b'Granny Animation 2' in data[:64] or magic4 == b'GA29':
        return 'gr2'
    if magic4.startswith(b'<?xm') or b'<XML' in data[:16]:
        return 'xml'
    if b'subImage' in data[:32]:
        return 'sub'
    if b'ScriptType' in data[:64] or b'import ' in data[:32]:
        return 'py'
    if b'TextureSet' in data[:32]:
        return 'txt'
    if b'VNUM\t' in data[:32] or b'ITEM_VNUM' in data[:32]:
        return 'txt'
    # Check printable ascii/utf-8 text
    try:
        sample = data[:256].decode('utf-8')
        if any(c in sample for c in ['\n', '\r', '\t']) and sum(c.isprintable() or c.isspace() for c in sample) > len(sample) * 0.9:
            return 'txt'
    except Exception:
        pass
    return 'bin'

def unpack_archive(pack_path: str, output_dir: str = None, key: bytes = DEFAULT_KEY):
    if not os.path.exists(pack_path):
        print(f"[-] Error: File not found: {pack_path}")
        return False

    pack_name = os.path.basename(pack_path)
    if not output_dir:
        output_dir = os.path.join("Origins_extracted", pack_name)
    os.makedirs(output_dir, exist_ok=True)

    print(f"[*] Unpacking {pack_path} -> {output_dir}")

    with open(pack_path, 'rb') as f:
        hdr = f.read(32)
        if len(hdr) < 32:
            print(f"[-] Header too short for {pack_path}")
            return False

        count, index_size = struct.unpack('<QQ', hdr[:16])
        header_iv = hdr[16:32]
        print(f"[+] Total entries: {count}, Index size: {index_size} bytes")

        cipher = AES.new(key, AES.MODE_CTR, nonce=b'', initial_value=header_iv)
        index_raw = f.read(index_size - 32)
        index_dec = cipher.decrypt(index_raw)

        success_count = 0
        for i in range(count):
            entry_bytes = index_dec[i*49:(i+1)*49]
            if len(entry_bytes) < 49:
                break
            h, decomp_sz, comp_sz, data_off, flag = struct.unpack('<QQQQB', entry_bytes[:33])
            file_iv = entry_bytes[33:49]

            f.seek(index_size + data_off)
            enc_data = f.read(comp_sz)
            c = AES.new(key, AES.MODE_CTR, nonce=b'', initial_value=file_iv)
            dec_data = c.decrypt(enc_data)

            if flag == 1:
                try:
                    file_bytes = lz4.block.decompress(dec_data, uncompressed_size=decomp_sz)
                except Exception as e:
                    print(f"[-] LZ4 error on entry {i} (hash {hex(h)}): {e}")
                    file_bytes = dec_data
            else:
                file_bytes = dec_data

            ext = detect_extension(file_bytes)
            out_filename = f"{hex(h)[2:].zfill(16)}.{ext}"
            out_path = os.path.join(output_dir, out_filename)
            with open(out_path, 'wb') as out_f:
                out_f.write(file_bytes)
            success_count += 1

        print(f"[+] Extracted {success_count}/{count} files to {output_dir} successfully!")
        return True

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python unpack.py <pack_path> [output_directory]")
        sys.exit(1)
    pack_input = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else None
    unpack_archive(pack_input, out_dir)
