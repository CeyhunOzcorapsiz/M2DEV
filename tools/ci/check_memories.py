"""Account memories (017) on the migration runner's empty disposable DB only."""
import subprocess

def check_memories(sql):
    aid=2000007001
    unlock=lambda m,t:sql(f"INSERT INTO player.account_memory(account_id,memory_id,tier,unlocked_at) VALUES({aid},{m},{t},1) ON DUPLICATE KEY UPDATE tier=GREATEST(tier,{t});")
    unlock(4,1); unlock(4,1); unlock(4,3); unlock(4,1)   # replay and lower tier never downgrade
    assert sql(f"SELECT tier FROM player.account_memory WHERE account_id={aid} AND memory_id=4;")=="3"
    for m,t in ((16,1),(1,0),(1,4)):
        try:sql(f"INSERT INTO player.account_memory(account_id,memory_id,tier) VALUES({aid},{m},{t});")
        except subprocess.CalledProcessError:continue
        raise RuntimeError(f"invalid memory row accepted {m} {t}")
    sql(f"DELETE FROM player.account_memory WHERE account_id={aid};")
    print('Memories: tier only rises, idempotent unlock and schema checks passed',flush=True)
