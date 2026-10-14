"""Item refine budget (016) on the migration runner's empty disposable DB only."""
import subprocess

def check_attr_refine(sql):
    item=2000006001
    step=f"INSERT INTO player.item_refine_budget(item_id,used) VALUES({item},1) ON DUPLICATE KEY UPDATE used=LEAST(used+1,10);"
    for _ in range(12):
        sql(step)
    assert sql(f"SELECT used FROM player.item_refine_budget WHERE item_id={item};")=="10"   # never above the budget
    try:
        sql(f"INSERT INTO player.item_refine_budget(item_id,used) VALUES({item+1},11);")
    except subprocess.CalledProcessError:
        pass
    else:
        raise RuntimeError("budget above 10 accepted")
    sql(f"DELETE FROM player.item_refine_budget WHERE item_id IN({item},{item+1});")
    print('Attribute refine budget: capped increments and schema checks passed',flush=True)
