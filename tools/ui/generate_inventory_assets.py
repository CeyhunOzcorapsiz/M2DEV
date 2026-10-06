"""Native inventory geometry. No existing item icon is modified."""
import json
from pathlib import Path
import struct
from generate_modern_buttons import rgb, texture

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern"

def main():
    tokens = json.loads((ROOT / "docs/design/modern-ui-tokens.json").read_text())
    OUTPUT.mkdir(parents=True, exist_ok=True)
    border = rgb(tokens["buttons"]["secondary"]["default"]["border"])
    slot = texture(32, 32, 3, rgb(tokens["surface"]["input"]), border)
    (OUTPUT / "slot_base.tga").write_bytes(slot)
    width, height = 155, 187
    fill = rgb(tokens["surface"]["panel"])
    data = bytearray((fill[2], fill[1], fill[0], 255) * (width * height))
    slots = [(39,37,32,64),(39,2,32,32),(39,145,32,32),(75,67,32,32),
             (3,3,32,96),(114,67,32,32),(114,35,32,32),(2,145,32,32),
             (75,145,32,32),(114,2,32,32),(75,35,32,32),(39,106,32,32)]
    for x, y, w, h in slots:
        pixels = texture(w, h, 3, rgb(tokens["surface"]["input"]), border)[18:]
        for row in range(h):
            for col in range(w):
                source = (row * w + col) * 4
                target = ((y + 3 + row) * width + x + 3 + col) * 4
                alpha = pixels[source + 3] / 255
                for channel in range(3):
                    data[target + channel] = round(pixels[source + channel] * alpha + data[target + channel] * (1 - alpha))
    header = struct.pack("<BBBHHBHHHHBB",0,0,2,0,0,0,0,0,width,height,32,0x28)
    (OUTPUT / "equipment_base.tga").write_bytes(header + data)
    for size, width in (("inventory",78),("equipment",32)):
        for state in ("default","hover","pressed"):
            role = "primary" if state == "pressed" else "secondary"
            colors = tokens["buttons"][role][state]
            (OUTPUT / (size + "_tab_" + state + ".tga")).write_bytes(texture(width,19,3,rgb(colors["fill"]),rgb(colors["border"])))
    for state in ("default","hover","pressed"):
        colors = tokens["buttons"]["danger"][state]
        data = bytearray(texture(18,18,3,rgb(colors["fill"]),rgb(colors["border"])))
        for i in range(5,13):
            for x in (i,17-i):
                at=18+(i*18+x)*4
                data[at:at+4]=bytes((227,237,242,255))
        (OUTPUT / ("close_" + state + ".tga")).write_bytes(data)
    print("Generated 11 inventory/equipment/title textures.")

if __name__ == "__main__":
    main()
