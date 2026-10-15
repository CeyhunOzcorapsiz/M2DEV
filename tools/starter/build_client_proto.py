"""Regenerate only shipped en/tr item protos with the real DumpProto tool.

DumpProto also builds mob data as an intermediate dependency; no generated
mob_proto is copied to the client or staged. All intermediates stay in build/.
"""
import argparse
import hashlib
import re
from generate_bound_starter import MAPPING
from pathlib import Path
import shutil
import struct
import subprocess

ROOT=Path(__file__).resolve().parents[2]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dump',required=True,type=Path)
    args=parser.parse_args()
    scratch=ROOT/'build/starter-proto-review'
    scratch.mkdir(parents=True,exist_ok=True)
    conf=ROOT/'m2dev-server/share/conf'
    for pattern in ('item_proto*.txt','item_names*.txt','mob_proto*.txt','mob_names*.txt'):
        for path in conf.glob(pattern):shutil.copy2(path,scratch/path.name)
    result=subprocess.run([str(args.dump.resolve())],cwd=scratch,capture_output=True,timeout=120)
    (scratch/'DumpProto.stdout.log').write_bytes(result.stdout)
    (scratch/'DumpProto.stderr.log').write_bytes(result.stderr)
    result.check_returncode()
    loaded={int(v) for v in re.findall(rb'ITEM #(\d+)\b',result.stdout)}
    assert set(MAPPING.values())<=loaded, sorted(set(MAPPING.values())-loaded)
    counts=[]
    for language in ('en','tr'):
        output=scratch/f'locale/{language}/item_proto'
        if language=='en' and not output.exists(): output=scratch/'item_proto'
        raw=output.read_bytes()
        magic,version,stride,count,size=struct.unpack_from('<5I',raw)
        assert magic==0x5850494D and version==1 and stride>0 and count>0 and size==len(raw)-20, (language,magic,version,stride,count,size)
        counts.append(count)
        target=ROOT/f'm2dev-client/assets/locale/locale/{language}/item_proto'
        target.write_bytes(raw)
        print(f'{language}: {count} records, stride {stride}, sha256 {hashlib.sha256(raw).hexdigest()}')
    assert counts[0]==counts[1]
    print('Only en/tr item_proto distributed; mob_proto remains an intermediate in build/')
if __name__=='__main__':main()
