"""Mailbox claims on the migration runner's empty disposable DB only."""
from concurrent.futures import ThreadPoolExecutor
import subprocess

def check_mailbox(sql):
    aid,pid,other,foreign=2000002001,2000002001,2000002002,2000002003
    mid,vnum=2000002001,2000002001
    def call(nonce,mail=mid,actor=pid,cell=0,account=aid,size=2):
        return sql(f"CALL player.m2dev_mail_claim({account},{actor},UNHEX('{nonce:032X}'),{mail},{size},{cell});")
    def status(result):return result.split('\t')[0]
    def fails(statement):
        try:sql(statement)
        except subprocess.CalledProcessError:return
        raise RuntimeError('Expected guarded SQL rejection')
    def mail(identity,owner=pid,kind=1):
        sql(f"INSERT INTO player.mailbox_message(id,owner_id,count,vnum,socket0,socket3,attrtype0,attrvalue0,kind,created_at) "
            f"VALUES({identity},{owner},1,{vnum},4294967295,12345,7,-123,{kind},1700000000);")
    sql('CALL player.m2dev_set_inventory_pages(4);')
    sql(f"INSERT INTO player.player(id,account_id,name) VALUES({pid},{aid},'ci_mail'),({other},{aid},'ci_mail_alt'),({foreign},{foreign},'ci_mail_foreign'); "
        f"INSERT INTO player.item_proto(vnum,name,locale_name,type,size) VALUES({vnum},'ci_mail_bow','ci_mail_bow',1,2);")
    mail(mid)
    # Atomic claim keeps the original ID, every SQL socket and bonus; the mail row is consumed.
    first=call(1);assert status(first)=='0',first
    assert sql(f'SELECT id,owner_id,`window`,pos,count,socket0,socket3,attrtype0,attrvalue0,ownership_revision FROM player.item WHERE id={mid};')==\
        f'{mid}\t{pid}\tINVENTORY\t0\t1\t4294967295\t12345\t7\t-123\t1'
    assert sql(f'SELECT COUNT(*) FROM player.mailbox_message WHERE id={mid};')=='0'
    # Lost response: the same nonce replays the immutable receipt; a different request with it is refused.
    assert call(1)==first and status(call(1,cell=30))=='2'
    sql(f'UPDATE player.item SET attrvalue0=-42 WHERE id={mid};')
    assert call(1)==first
    # A mailed ID can never be (re)written into the live table by a stale save or replay.
    mail(mid+1)
    for verb in ('INSERT','REPLACE'):
        fails(f'{verb} INTO player.item(id,owner_id,vnum,count) VALUES({mid+1},{pid},{vnum},1);')
    # Mail is per character: another character of the same account and a foreign account get nothing.
    assert status(call(2,mail=mid+1,actor=other,cell=30))=='5'
    assert status(call(3,mail=mid+1,actor=foreign,account=foreign,cell=30))=='5'
    assert status(call(11,mail=mid+1,actor=foreign,account=aid,cell=30))=='3'
    # Same character on two connections: exactly one delivery.
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda spec:call(*spec),((4,mid+1,pid,30),(5,mid+1,pid,31))))
    assert sorted(map(status,results))==['0','5'],results
    assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={mid+1};')=='1'
    # Destination: any occupied cell of the 2-cell target, wrong size and page crossing are refused.
    mail(mid+2)
    sql(f"INSERT INTO player.item(id,owner_id,`window`,pos,count,vnum) VALUES({mid+50},{pid},'INVENTORY',65,1,{vnum});")
    assert status(call(6,mail=mid+2,cell=60))=='4'
    assert status(call(7,mail=mid+2,cell=70))=='4'
    assert status(call(8,mail=mid+2,cell=80,size=1))=='3'
    fails(f"CALL player.m2dev_mail_claim({aid},{pid},UNHEX('{9:032X}'),{mid+2},2,40);")
    assert sql(f'SELECT COUNT(*) FROM player.mailbox_message WHERE id={mid+2};')=='1'
    # An exception after the mail row is consumed restores the mail and creates no item.
    sql("CREATE TRIGGER player.ci_mail_delivery_fail AFTER INSERT ON player.item FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ci mailbox injected failure';")
    try:
        try:call(10,mail=mid+2,cell=90)
        except subprocess.CalledProcessError:pass
        else:raise RuntimeError('Injected delivery failure ignored')
        assert sql(f'SELECT COUNT(*) FROM player.item WHERE id={mid+2};')=='0'
        assert sql(f'SELECT socket3,attrvalue0 FROM player.mailbox_message WHERE id={mid+2};')=='12345\t-123'
    finally:sql('DROP TRIGGER player.ci_mail_delivery_fail;')
    # The producer INSERT never accepts an ID that is still live.
    producer=(f"INSERT INTO player.mailbox_message(id,owner_id,`window`,pos,count,vnum,kind,created_at) "
              f"SELECT {mid},p.id,'INVENTORY',0,1,{vnum},1,1 FROM player.player p WHERE p.name='ci_mail' "
              f"AND NOT EXISTS(SELECT 1 FROM player.item WHERE id={mid}) LIMIT 1; SELECT ROW_COUNT();")
    assert sql(producer).splitlines()[-1]=='0'
    assert sql(f'SELECT COUNT(*) FROM player.mailbox_message WHERE id={mid};')=='0'
    # Boot allocation stays above mail rows and receipts after live rows disappear.
    sql(f'DELETE FROM player.item WHERE id IN({mid},{mid+1},{mid+50});')
    bounds=f'BETWEEN {mid} AND {mid+1000}'
    high_water=(f'SELECT MAX(id) FROM (SELECT MAX(id) AS id FROM player.item WHERE id {bounds} UNION ALL '
                f'SELECT MAX(id) FROM player.mailbox_message WHERE id {bounds} UNION ALL '
                f'SELECT MAX(id) FROM player.mailbox_operation WHERE id {bounds}) mail_ids;')
    assert int(sql(high_water))==mid+2
    sql(f'DELETE FROM player.mailbox_message WHERE owner_id IN({pid},{other}); DELETE FROM player.mailbox_operation WHERE account_id IN({aid},{foreign}); '
        f'DELETE FROM player.item WHERE owner_id IN({pid},{other}); DELETE FROM player.player WHERE id IN({pid},{other},{foreign}); '
        f'DELETE FROM player.item_proto WHERE vnum={vnum}; DELETE FROM player.material_storage_account WHERE account_id IN({aid},{foreign});')
    sql('CALL player.m2dev_set_inventory_pages(2);')
    print('Mailbox: original ID/sockets/bonuses, immutable replay, guarded stale INSERT/REPLACE, per-character ownership, two-connection race, '
          'multi-cell/size/page guards, InnoDB rollback, producer live-ID guard and ID high-water passed',flush=True)
