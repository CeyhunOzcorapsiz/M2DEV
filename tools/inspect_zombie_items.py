import struct

DECOMP_PROTO = r"c:\Users\Ceyhun\Desktop\M2DEV\Celestial_extracted\item_proto_decompressed.bin"
with open(DECOMP_PROTO, "rb") as f:
    fourcc = f.read(4)
    elems, ver, stride = struct.unpack("<III", f.read(12))
    raw_data = f.read()

print(f"Total items: {elems}, stride: {stride}")
for i in range(elems):
    chunk = raw_data[i * stride : (i + 1) * stride]
    vnum = struct.unpack_from("<I", chunk, 0)[0]
    raw_loc = chunk[33:57].split(b"\x00")[0].decode("latin-1", "replace").lower()
    if "zombie" in raw_loc or "truhe" in raw_loc:
        print(f"Vnum: {vnum}, Loc: {raw_loc}")
