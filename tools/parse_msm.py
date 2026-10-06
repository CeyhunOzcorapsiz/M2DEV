import re
import sys

def parse_msm(path):
    with open(path, 'r', encoding='latin-1', errors='replace') as f:
        text = f.read()

    blocks = re.findall(r'Group ShapeData\d+\s*\{([^}]+)\}', text)
    results = []
    for b in blocks:
        idx_match = re.search(r'ShapeIndex\s+(\d+)', b)
        model_match = re.search(r'Model\s+"([^"]+)"', b)
        src_match = re.search(r'SourceSkin\s+"([^"]+)"', b)
        tgt_match = re.search(r'TargetSkin\s+"([^"]+)"', b)
        if idx_match and model_match:
            idx = int(idx_match.group(1))
            model = model_match.group(1)
            src = src_match.group(1) if src_match else ""
            tgt = tgt_match.group(1) if tgt_match else ""
            results.append((idx, model, src, tgt))
    return results

shapes = parse_msm('c:/Users/Ceyhun/Desktop/M2DEV/Celestial_extracted/cewo/warrior_m.msm')
print(f'Total shapes: {len(shapes)}')
for idx, model, src, tgt in shapes:
    if idx >= 100 or idx in [20020, 20021, 20022, 20023, 20040, 20050]:
        print(f'Shape {idx}: Model={model}, TargetSkin={tgt}')
