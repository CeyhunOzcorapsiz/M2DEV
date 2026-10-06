import urllib.request
import re

url = 'https://cw.xnojustice.dev/assets/index-Ds2tuQff.js'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp:
    js = resp.read().decode('utf-8', 'ignore')

print('JS size:', len(js))
with open(r'c:\Users\Ceyhun\Desktop\M2DEV\Celestial_extracted\cw_guide_app.js', 'w', encoding='utf-8') as f:
    f.write(js)

routes = re.findall(r'path:\s*"([^"]+)"', js)
print('Routes found:', sorted(set(routes)))
