"""Validate the real TR/EN catalogue, without claiming live operations are tested."""
import re
from pathlib import Path
root=Path(__file__).resolve().parents[3]
source=(root/'rokin2-unity/Assets/Scripts/Localization/LocalizationManager.cs').read_text(encoding='utf-8-sig')
rows=re.findall(r'AddString\("([^"\\]+)",\s*"([^"\\]*)",\s*"([^"\\]*)"\)',source)
assert rows, 'No production localization entries parsed'
keys=set()
for key,tr,en in rows:
    assert key.casefold() not in keys, key
    keys.add(key.casefold())
    assert tr.strip() and en.strip(), key
    assert re.findall(r'\{(\d+)',tr)==re.findall(r'\{(\d+)',en), key
print(f'Actual localization catalogue: {len(rows)} unique TR/EN pairs and matching placeholders')
print('Signed patch/path tests run in the .NET CI job. Live CDN, economy alerts and backup restore are not tested here.')
