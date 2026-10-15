"""Generate isolated starter variants; normal equipment stays below WORD wear IDs.

Bound cores keep source vnum % 10 for existing emblem role decoding. No existing
prototype is changed. Canonical TXT is loaded by db/ClientManagerBoot.cpp.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEAR = sorted([19,1009,2009,7009,5009,8000,11209,11409,11609,11809,
               12209,12349,12489,12629,13009,15009,14009,16009,17009,
               27003,27006,27112,27115,22000,50052,30178])
MAPPING = {v:60064+i for i,v in enumerate(GEAR)}
MAPPING.update({205000+s*10:1205000+s*10 for s in range(0,16,2)})
REQUIRED = ['ANTI_GIVE','ANTI_SELL','ANTI_MYSHOP','ANTI_SAFEBOX','ANTI_DROP','ANTI_PKDROP']

def extend(path,rows,encoding='utf-8'):
    raw=path.read_bytes(); nl=b'\r\n' if b'\r\n' in raw else b'\n'
    kept=[]
    for line in raw.splitlines():
        token=line.split(b'\t')[0]
        if token.isdigit() and int(token) in MAPPING.values(): continue
        kept.append(line)
    path.write_bytes(nl.join(kept+[r.encode(encoding) for r in rows])+nl)

def main():
    conf=ROOT/'m2dev-server/share/conf'; loc=ROOT/'m2dev-client/assets/locale/locale'
    proto={int(p[0]):p for line in (conf/'item_proto.txt').read_text(encoding='latin1').splitlines()
           if (p:=line.split('\t'))[0].isdigit()}
    rows=[]
    for source,target in MAPPING.items():
        if target in proto and not proto[target][1].startswith('starter_'):
            raise RuntimeError(f'Bound vnum collision: {target}')
        row=proto[source].copy(); row[0]=str(target); row[1]=f'starter_{source}'
        flags=[] if row[5]=='NONE' else [f.strip() for f in row[5].split('|')]
        row[5]=' | '.join(dict.fromkeys(flags+REQUIRED))
        row[9]=row[10]=row[11]=row[12]='0'  # cannot sell/refine into an unbound item
        rows.append('\t'.join(row))
    extend(conf/'item_proto.txt',rows,'latin1')
    for name,prefix in [('item_names.txt','Apprentice '),('item_names_tr.txt','Çırak ')]:
        path=conf/name
        names={int(p[0]):p[1] for line in path.read_text(encoding='utf-8').splitlines()
               if len(p:=line.split('\t'))>1 and p[0].isdigit()}
        extend(path,[f'{dst}\t{prefix}{names[src]}' for src,dst in MAPPING.items()])
    icons={int(p[0]):p for line in (loc/'common/item_list.txt').read_text(encoding='utf-8').splitlines()
           if len(p:=line.split('\t'))>1 and p[0].isdigit()}
    icon_rows=[]
    for src,dst in MAPPING.items():
        icon=icons.get(src) or icons.get(src//10*10)
        if icon is None: raise RuntimeError(f'Missing icon/model {src}')
        icon_rows.append('\t'.join([str(dst)]+icon[1:]))
    extend(loc/'common/item_list.txt',icon_rows)
    for lang,title,description in [('tr','Çırak','Başlangıç eşyası: takas, satış, pazar, depo, yere bırakma ve mühür arındırma kapalı.'),
                                    ('en','Apprentice','Bound starter item: no trade, sale, shop, storage, drop or seal salvage.')]:
        extend(loc/f'{lang}/itemdesc.txt',[f'{dst}\t{title}\t{description}' for dst in MAPPING.values()])
    print(f'Generated {len(MAPPING)} bound starter variants')

if __name__=='__main__': main()
