"""Exercise migration 018's real transaction on the disposable CI DB."""
import subprocess
from concurrent.futures import ThreadPoolExecutor

def check_starter_reward(sql):
    aid,pid=2000018001,2000018001
    try:
        sql(f"INSERT INTO account.account(id,login) VALUES({aid},'ci_starter');"
            f"INSERT INTO player.player(id,account_id,name,gold,level,playtime) VALUES({pid},{aid},'ci_start_one',0,1,0),({pid+1},{aid},'ci_start_alt',0,1,0);")
        assert sql(f"CALL player.m2dev_claim_starter({aid},{pid});")=='1'
        assert sql(f"CALL player.m2dev_claim_starter({aid},{pid+1});")=='0'
        assert sql(f"SELECT gold FROM player.player WHERE id={pid};")=='700000'
        assert sql(f"SELECT gold FROM player.player WHERE id={pid+1};")=='0'
        assert sql(f"SELECT amount FROM player.material_storage_balance WHERE account_id={aid} AND vnum=59000;")=='150'
        # Character deletion never resets the account's entitlement.
        sql(f"DELETE FROM player.player WHERE id={pid};")
        assert sql(f"CALL player.m2dev_claim_starter({aid},{pid+1});")=='0'
        # A failed gold write must roll back both ledger and material credit.
        other=aid+10
        sql(f"INSERT INTO account.account(id,login) VALUES({other},'ci_starter_fail');"
            f"INSERT INTO player.player(id,account_id,name,gold,level,playtime) VALUES({pid+10},{other},'ci_start_fail',1999999999,1,0);")
        try:
            sql(f"CALL player.m2dev_claim_starter({other},{pid+10});")
            raise AssertionError('Gold limit failure accepted')
        except subprocess.CalledProcessError:
            pass
        assert sql(f"SELECT COUNT(*) FROM player.account_starter_reward WHERE account_id={other};")=='0'
        assert sql(f"SELECT COUNT(*) FROM player.material_storage_balance WHERE account_id={other};")=='0'
        # A material write failure after UPDATE gold must also roll everything back.
        sql(f"UPDATE player.player SET gold=0 WHERE id={pid+10};"
            f"INSERT INTO player.material_storage_balance VALUES({other},59000,4294967295);")
        try:
            sql(f"CALL player.m2dev_claim_starter({other},{pid+10});")
            raise AssertionError('Material overflow accepted')
        except subprocess.CalledProcessError:
            pass
        assert sql(f"SELECT gold FROM player.player WHERE id={pid+10};")=='0'
        assert sql(f"SELECT COUNT(*) FROM player.account_starter_reward WHERE account_id={other};")=='0'
        # Ownership failure cannot reserve somebody else's award.
        try:
            sql(f"CALL player.m2dev_claim_starter({other},{pid+1});")
            raise AssertionError('Foreign character accepted')
        except subprocess.CalledProcessError:
            pass
        sql(f"DELETE FROM player.material_storage_balance WHERE account_id={other};")
        assert sql(f"CALL player.m2dev_claim_starter({other},{pid+10});")=='1'
        # Separate DB connections race for the same account, with two characters.
        race=aid+20
        sql(f"INSERT INTO account.account(id,login) VALUES({race},'ci_starter_race');"
            f"INSERT INTO player.player(id,account_id,name,gold,level,playtime) VALUES({pid+20},{race},'ci_race_one',0,1,0),({pid+21},{race},'ci_race_two',0,1,0);")
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda p:sql(f'CALL player.m2dev_claim_starter({race},{p});'),(pid+20,pid+21)))
        assert sorted(results)==['0','1'], results
        assert sql(f'SELECT SUM(gold) FROM player.player WHERE account_id={race};')=='700000'
        assert sql(f'SELECT amount FROM player.material_storage_balance WHERE account_id={race} AND vnum=59000;')=='150'
    finally:
        ids=f'{aid},{aid+10},{aid+20}'
        sql(f"DELETE FROM player.account_starter_reward WHERE account_id IN({ids});"
            f"DELETE FROM player.material_storage_balance WHERE account_id IN({ids});"
            f"DELETE FROM player.material_storage_account WHERE account_id IN({ids});"
            f"DELETE FROM player.player WHERE id IN({pid},{pid+1},{pid+10},{pid+20},{pid+21});"
            f"DELETE FROM account.account WHERE id IN({ids});")
    print('Starter: account replay/alt/delete, SQL rollback, overflow and ownership passed')
