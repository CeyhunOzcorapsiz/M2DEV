#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Origins2 Rebirth Proto Extractor
Extracts item_proto.txt, mob_proto.txt, and multilingual name tables from Origins2 packs.
"""

import os
import struct
from Crypto.Cipher import AES
import lz4.block

DEFAULT_KEY = bytes.fromhex('00112233445566778899aabbccddeeff0123456789abcdeffedcba9876543210')

def extract_origins_protos(origins_dir: str = r"C:\Users\Ceyhun\Desktop\Origins2 Rebirth", out_dir: str = "Origins_extracted/protos"):
    os.makedirs(out_dir, exist_ok=True)
    root_pack = os.path.join(origins_dir, "pack", "root")
    locale_pack = os.path.join(origins_dir, "pack", "locale")

    if not os.path.exists(root_pack) or not os.path.exists(locale_pack):
        print(f"[-] Packs not found in {origins_dir}")
        return False

    print(f"[*] Extracting protos from {root_pack}...")

    # Extract from root
    with open(root_pack, 'rb') as f:
        hdr = f.read(32)
        count, index_size = struct.unpack('<QQ', hdr[:16])
        header_iv = hdr[16:32]
        cipher = AES.new(DEFAULT_KEY, AES.MODE_CTR, nonce=b'', initial_value=header_iv)
        index_dec = cipher.decrypt(f.read(index_size - 32))

        # idx 107 is item_proto.txt
        entry107 = index_dec[107*49:108*49]
        h, decomp_sz, comp_sz, data_off, flag = struct.unpack('<QQQQB', entry107[:33])
        file_iv = entry107[33:49]
        f.seek(index_size + data_off)
        enc = f.read(comp_sz)
        dec = AES.new(DEFAULT_KEY, AES.MODE_CTR, nonce=b'', initial_value=file_iv).decrypt(enc)
        item_proto_bytes = lz4.block.decompress(dec, uncompressed_size=decomp_sz)
        item_proto_path = os.path.join(out_dir, "item_proto.txt")
        with open(item_proto_path, 'wb') as out_f:
            out_f.write(item_proto_bytes)
        print(f"[+] Saved {item_proto_path} ({len(item_proto_bytes)} bytes)")

        # idx 119 is mob_proto.txt
        entry119 = index_dec[119*49:120*49]
        h, decomp_sz, comp_sz, data_off, flag = struct.unpack('<QQQQB', entry119[:33])
        file_iv = entry119[33:49]
        f.seek(index_size + data_off)
        enc = f.read(comp_sz)
        dec = AES.new(DEFAULT_KEY, AES.MODE_CTR, nonce=b'', initial_value=file_iv).decrypt(enc)
        mob_proto_bytes = lz4.block.decompress(dec, uncompressed_size=decomp_sz)
        mob_proto_path = os.path.join(out_dir, "mob_proto.txt")
        with open(mob_proto_path, 'wb') as out_f:
            out_f.write(mob_proto_bytes)
        print(f"[+] Saved {mob_proto_path} ({len(mob_proto_bytes)} bytes)")

    # Extract locale files
    print(f"[*] Extracting localization names from {locale_pack}...")
    with open(locale_pack, 'rb') as f:
        hdr = f.read(32)
        count, index_size = struct.unpack('<QQ', hdr[:16])
        header_iv = hdr[16:32]
        cipher = AES.new(DEFAULT_KEY, AES.MODE_CTR, nonce=b'', initial_value=header_iv)
        index_dec = cipher.decrypt(f.read(index_size - 32))

        def extract_entry(idx):
            entry = index_dec[idx*49:(idx+1)*49]
            h, decomp_sz, comp_sz, data_off, flag = struct.unpack('<QQQQB', entry[:33])
            file_iv = entry[33:49]
            f.seek(index_size + data_off)
            enc = f.read(comp_sz)
            dec = AES.new(DEFAULT_KEY, AES.MODE_CTR, nonce=b'', initial_value=file_iv).decrypt(enc)
            return lz4.block.decompress(dec, uncompressed_size=decomp_sz) if flag == 1 else dec

        # English item names (idx 145)
        en_item_names = extract_entry(145)
        with open(os.path.join(out_dir, "item_names_en.txt"), 'wb') as out_f:
            out_f.write(en_item_names)
        print(f"[+] Saved {os.path.join(out_dir, 'item_names_en.txt')}")

        # Turkish item names (idx 636)
        tr_item_names = extract_entry(636)
        with open(os.path.join(out_dir, "item_names_tr.txt"), 'wb') as out_f:
            out_f.write(tr_item_names)
        print(f"[+] Saved {os.path.join(out_dir, 'item_names_tr.txt')}")

    print("[+] All Origins2 reference protos extracted successfully!")
    return True

if __name__ == '__main__':
    extract_origins_protos()
