"""Compare compiled production balance data with client display tables.

This is a regression and offline simulator check, not proof of live encounter balance.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--probe',required=True,help='Compiled production_probe executable')
args=parser.parse_args()
data=json.loads(subprocess.run([args.probe],capture_output=True,text=True,check=True).stdout)
client=(ROOT/'rokin2-unity/Assets/Scripts/Game/DungeonBalanceSystem.cs').read_text(encoding='utf-8')
for name,key in [('MonsterDamageBps','damage'),('MonsterTakenBps','taken')]:
    match=re.search(rf'\b{name}\s*=\s*\{{([^}}]+)\}}',client)
    assert match, f'Missing client table {name}'
    values=[int(x.strip()) for x in match[1].split(',') if x.strip()]
    assert values==data[key], (name,values,data[key])
for row in data['drops']:
    assert len(row)==10 and all(0<=x<=10000 for x in row[:8])
    assert 0<=row[8]<=row[9]<=200
assert all(data['damage'][i]>=data['damage'][i-1] for i in (2,3))
assert all(data['taken'][i]<=data['taken'][i-1] for i in (2,3))
# The actual deterministic simulator reads the current emblem catalogue.
sim=subprocess.run([sys.executable,str(ROOT/'tools/emblem_sim.py'),'--check'],capture_output=True,text=True,encoding='utf-8')
if sim.returncode:
    print(sim.stdout);print(sim.stderr);raise SystemExit(sim.returncode)
print('Production C++ scaling/drop/memory checks, C# table sync and emblem_sim --check passed')
print('Offline simulation only; gameplay and live economy remain unverified.')
