"""Item refine budget (016) on the migration runner's empty disposable DB only."""
import subprocess
from pathlib import Path
import re

def check_attr_refine(sql):
    item=2000006001
    # Exercise the exact SQL strings used by the production callbacks, including the
    # successful empty-row branch and a failed compare-and-swap after a competing write.
    source=(Path(__file__).resolve().parents[2]/'m2dev-server-src/src/game/char_attr_refine.cpp').read_text(encoding='utf-8')
    insert=re.search(r'"(INSERT INTO player\.item_refine_budget \(item_id,used\)[^"]+)"',source).group(1)
    reserve=re.search(r'"(UPDATE player\.item_refine_budget SET used=used\+1[^"]+)"',source).group(1)
    refund=re.search(r'"(UPDATE player\.item_refine_budget SET used=used-1[^"]+)"',source).group(1)
    def affected(statement):
        return sql(statement+'; SELECT ROW_COUNT();')
    assert affected(insert%item)=='1'
    assert affected(reserve%(item,1))=='1'
    assert sql(f'SELECT used FROM player.item_refine_budget WHERE item_id={item};')=='2'
    assert affected(reserve%(item,1))=='0'  # stale read cannot reserve another attempt
    try:
        sql(insert%item+';')
    except subprocess.CalledProcessError:
        pass
    else:
        raise RuntimeError('duplicate first-use INSERT must fail')
    assert sql(f'SELECT used FROM player.item_refine_budget WHERE item_id={item};')=='2'
    assert affected(refund%(item,10))=='1'
    assert affected(refund%(item,10))=='1'
    assert affected(refund%(item,10))=='0'  # never underflow an empty budget
    sql(f'DELETE FROM player.item_refine_budget WHERE item_id={item};')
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
    print('Attribute refine budget: production INSERT/CAS/refund, stale writer, duplicate INSERT and schema checks passed',flush=True)
