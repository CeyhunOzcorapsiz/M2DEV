"""Remove retired reward rows without changing legacy text encoding.

Runtime remains authoritative for stale DB shops/drop tables and event flags.
Only affected groups are reindexed: the production reader stops at an index gap.
"""
from pathlib import Path
import argparse
import re

ROOT=Path(__file__).resolve().parents[2]

def policy_vnums():
    header=(ROOT/'m2dev-server-src/src/game/retired_content_policy.h').read_text(encoding='utf-8')
    ranges=re.findall(r'\{(\d+), (\d+)\}',header)
    return {n for a,b in ranges for n in range(int(a),int(b)+1)}

def aliases():
    result={}
    for line in (ROOT/'m2dev-server/share/conf/item_proto.txt').read_bytes().splitlines():
        columns=line.split(b'\t')
        if len(columns)>1 and columns[0].isdigit():result[columns[1]]=int(columns[0])
    return result

def item_row(line,names):
    m=re.match(rb'^(\s*)(\d+)(\s+)(.*)',line)
    if not m:return None
    rest=m[4].rstrip(b'\r\n')
    parts=rest.split()
    if not parts:return None
    if parts[0].isdigit():return m,int(parts[0])
    for name,vnum in names.items():
        if rest.startswith(name) and len(rest)>len(name) and rest[len(name)] in b' \t':return m,vnum
    return m,None # gold/EXP/mob and attribute tokens are not item aliases

def prune(data,retired,names):
    lines=data.splitlines(keepends=True)
    output=[];group=[];inside=False;removed=[];group_name=''
    for line in lines:
        if not inside and line.strip().lower().startswith(b'group'):
            inside=True;group=[line];group_name=line.strip().decode('latin1');continue
        if not inside:output.append(line);continue
        group.append(line)
        if line.strip()!=b'}':continue
        is_attr=any(re.match(rb'\s*type\s+attr\s*$',x,re.I) for x in group)
        rows=[item_row(x,names) if not is_attr else None for x in group]
        changed=any(row and row[1] in retired for row in rows)
        index=0
        for source,row in zip(group,rows):
            if changed and row:
                if row[1] in retired:removed.append((group_name,row[1]));continue
                index+=1
                # Preserve all bytes except the numeric row index.
                source=source[:row[0].start(2)]+str(index).encode()+source[row[0].end(2):]
            output.append(source)
        group=[];inside=False
    if inside:raise ValueError('Unclosed source group')
    return b''.join(output),removed

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--write',action='store_true');args=parser.parse_args()
    names=dict(sorted(aliases().items(),key=lambda pair:-len(pair[0])))
    file=ROOT/'m2dev-server/share/locale/english/special_item_group.txt'
    clean,removed=prune(file.read_bytes(),policy_vnums(),names)
    if args.write:file.write_bytes(clean)
    elif removed:raise SystemExit(f'Retired reward rows still present: {removed}')
    print(f'Special reward source rows removed: {len(removed)}')
    for name,vnum in removed:print(name,vnum)
if __name__=='__main__':main()
