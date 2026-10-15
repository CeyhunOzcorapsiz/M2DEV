"""Exercise migration 018's real transaction on the disposable CI DB."""
import subprocess
from concurrent.futures import ThreadPoolExecutor


def check_starter_reward(sql):
    aid=pid=2000018001
    ids=','.join(str(aid+n) for n in (0,10,20,30,40,50,60,70))
    def create(offset,level=1,playtime=0,gold=0):
        a=aid+offset;p=pid+offset
        sql(f"INSERT INTO account.account(id,login) VALUES({a},'ci_st_{offset}');"
            f"INSERT INTO player.player(id,account_id,name,gold,level,playtime) VALUES({p},{a},'ci_start_{offset}',{gold},{level},{playtime});")
        return a,p
    def assert_empty(a):
        assert sql(f'SELECT player_id,yang,dust FROM player.account_starter_reward WHERE account_id={a};')=='0\t0\t0'
        assert sql(f'SELECT COUNT(*) FROM player.material_storage_balance WHERE account_id={a};')=='0'
    try:
        create(0)
        sql(f"INSERT INTO player.player(id,account_id,name,gold,level,playtime) VALUES({pid+1},{aid},'ci_start_alt',0,1,0);")
        assert sql(f'CALL player.m2dev_claim_starter({aid},{pid});')=='1'
        assert sql(f'CALL player.m2dev_claim_starter({aid},{pid+1});')=='0'
        assert sql(f'SELECT gold FROM player.player WHERE id={pid};')=='700000'
        assert sql(f'SELECT gold FROM player.player WHERE id={pid+1};')=='0'
        assert sql(f'SELECT amount FROM player.material_storage_balance WHERE account_id={aid} AND vnum=59000;')=='150'
        sql(f'DELETE FROM player.player WHERE id={pid};')
        assert sql(f'CALL player.m2dev_claim_starter({aid},{pid+1});')=='0'
        # Real SQL failure before gold change rolls back reservation and all rewards.
        other,p=create(10)
        sql(f"DELIMITER $$\nCREATE TRIGGER player.ci_starter_sql_failure BEFORE UPDATE ON player.player FOR EACH ROW BEGIN IF NEW.id={p} AND NEW.gold<>OLD.gold THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='CI injected starter SQL failure'; END IF; END$$\nDELIMITER ;\n")
        try:
            sql(f'CALL player.m2dev_claim_starter({other},{p});')
            raise AssertionError('SQL write failure accepted')
        except subprocess.CalledProcessError:
            pass
        finally:
            sql('DROP TRIGGER player.ci_starter_sql_failure;')
        assert sql(f'SELECT gold FROM player.player WHERE id={p};')=='0'
        assert sql(f'SELECT COUNT(*) FROM player.account_starter_reward WHERE account_id={other};')=='0'
        # Real SQL overflow after gold update rolls gold and ledger back, then retry works.
        sql(f'INSERT INTO player.material_storage_balance VALUES({other},59000,4294967295);')
        try:
            sql(f'CALL player.m2dev_claim_starter({other},{p});')
            raise AssertionError('Material overflow accepted')
        except subprocess.CalledProcessError:
            pass
        assert sql(f'SELECT gold FROM player.player WHERE id={p};')=='0'
        assert sql(f'SELECT COUNT(*) FROM player.account_starter_reward WHERE account_id={other};')=='0'
        sql(f'DELETE FROM player.material_storage_balance WHERE account_id={other};')
        assert sql(f'CALL player.m2dev_claim_starter({other},{p});')=='1'
        # Both clients can load, only one account reward is granted.
        race,p=create(20)
        sql(f"INSERT INTO player.player(id,account_id,name,gold,level,playtime) VALUES({p+1},{race},'ci_race_two',0,1,0);")
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda char:sql(f'CALL player.m2dev_claim_starter({race},{char});'),(p,p+1)))
        assert sorted(results)==['0','1'],results
        assert sql(f'SELECT SUM(gold) FROM player.player WHERE account_id={race};')=='700000'
        assert sql(f'SELECT amount FROM player.material_storage_balance WHERE account_id={race} AND vnum=59000;')=='150'
        # GM level/import, prior playtime and capped gold are ineligible, not login errors.
        for offset,level,playtime,gold in ((30,75,0,0),(40,1,1,0),(50,1,0,1999999999)):
            a,p=create(offset,level,playtime,gold)
            assert sql(f'CALL player.m2dev_claim_starter({a},{p});')=='0'
            assert_empty(a)
            assert sql(f'SELECT gold FROM player.player WHERE id={p};')==str(gold)
            sql(f'UPDATE player.player SET level=1,playtime=0,gold=0 WHERE id={p};')
            assert sql(f'CALL player.m2dev_claim_starter({a},{p});')=='0'
            assert sql(f'SELECT gold FROM player.player WHERE id={p};')=='0'
        # Invalid ownership retires only the requesting account, grants nothing and remains loadable.
        a,p=create(60)
        assert sql(f'CALL player.m2dev_claim_starter({a},{pid+1});')=='0'
        assert_empty(a)
        assert sql(f'CALL player.m2dev_claim_starter({a},{p});')=='0'
        a,p=create(70)
        assert sql(f'CALL player.m2dev_claim_starter({a},NULL);')=='0'
        assert_empty(a)
        assert sql('CALL player.m2dev_claim_starter(0,0);')=='0'
    finally:
        sql('DROP TRIGGER IF EXISTS player.ci_starter_sql_failure;')
        sql(f'DELETE FROM player.account_starter_reward WHERE account_id IN({ids});'
            f'DELETE FROM player.material_storage_balance WHERE account_id IN({ids});'
            f'DELETE FROM player.material_storage_account WHERE account_id IN({ids});'
            f'DELETE FROM player.player WHERE account_id IN({ids});'
            f'DELETE FROM account.account WHERE id IN({ids});')
    print('Starter: once/race/replay, real SQL rollback/retry and ineligible login SELECT 0 passed')
