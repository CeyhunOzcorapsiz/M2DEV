"""Execute the production read SQL against the disposable migration database."""
import re
from pathlib import Path
def check_info(sql):
    root=Path(__file__).resolve().parents[2]
    source=(root/'m2dev-server-src/src/db/OfflineShopSearch.cpp').read_text(encoding='utf-8')
    body=source.split('void MyInfo(',1)[1].split('void InfoResult(',1)[0]
    expression=body.split('const std::string query =',1)[1].split('CDBManager::instance()',1)[0]
    before,after=expression.split('std::to_string(request.player)',1)
    prefix=''.join(re.findall(r'"([^"\n]*)"',before))
    suffix=''.join(re.findall(r'"([^"\n]*)"',after))
    owners='2000000201,2000000202,2000000203'
    sql("INSERT INTO player.offline_shop(owner_id,owner_name,shop_name,earned_gold,duration_sec,created_at) VALUES "
        "(2000000201,'ci','ci_name',1099511627776,30,4294967295),"
        "(2000000202,'ci','ledger',50,30,1000),"
        "(2000000203,'ci','expired',0,30,999);")
    sql("INSERT INTO player.offline_shop_item(owner_id,pos,vnum,count,price) VALUES "
        "(2000000201,0,11299,2,2000000000),(2000000203,0,11299,1,123);")
    def query(owner,now):
        return sql(f'SET timestamp={now};'+prefix+str(owner)+suffix+';')
    try:
        # MariaDB 10.11 clamps SET timestamp beyond signed-32-bit seconds.
        # Exercise wide storage/arithmetic using a supported frozen DB clock.
        parts=query(2000000201,2147483647).split('\t')
        if parts[:3]!=['ci_name','1099511627776','2147483678'] or parts[4:]!=['11299','2','2000000000']:
            raise RuntimeError('Own-shop wide gold/date/item query regression: '+repr(parts))
        if query(2000000202,1029)!='ledger\t50\t1\tNULL\tNULL\tNULL\tNULL':
            raise RuntimeError('Own-shop ledger LEFT JOIN regression')
        if query(2000000202,1031)!='ledger\t50\t0\tNULL\tNULL\tNULL\tNULL':
            raise RuntimeError('Expired ledger produced unsigned subtraction underflow')
        if query(2000000203,1029).split('\t')[2]!='0':
            raise RuntimeError('Expired item remainder did not reach zero')
        if query(2000000299,1029):
            raise RuntimeError('Missing shop returned another player data')
    finally:
        sql(f'DELETE FROM player.offline_shop_item WHERE owner_id IN ({owners});'
            f'DELETE FROM player.offline_shop WHERE owner_id IN ({owners});')
    print('Own-shop production SQL wide values, empty ledger, expiry and owner isolation passed',flush=True)
