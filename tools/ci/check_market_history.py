"""Market price history (015) on the migration runner's empty disposable DB only."""
import subprocess

def check_market_history(sql):
    vnum=2000005001
    def fails(statement):
        try:sql(statement)
        except subprocess.CalledProcessError:return True
        return False
    now="UNIX_TIMESTAMP()"
    sql(f"INSERT INTO player.market_price_history(vnum,`count`,price,sold_at) VALUES"
        f"({vnum},1,100,{now}),({vnum},2,300,{now}),({vnum},1,90,{now}-86400),({vnum},10,5000,{now}-40*86400);")
    # The game query: days ago and unit price, newest first, limited to the window.
    rows=sql(f"SELECT FLOOR(({now}-sold_at)/86400), price DIV `count` FROM player.market_price_history "
             f"WHERE vnum={vnum} AND sold_at>={now}-30*86400 ORDER BY sold_at DESC, id LIMIT 5000;").splitlines()
    assert sorted(rows)==sorted(["0\t100","0\t150","1\t90"]),rows
    for count,price in ((0,10),(201,10),(1,0),(1,-5)):
        assert fails(f"INSERT INTO player.market_price_history(vnum,`count`,price,sold_at) VALUES({vnum},{count},{price},1);"),(count,price)
    assert fails("INSERT INTO player.market_price_history(vnum,`count`,price,sold_at) VALUES(0,1,10,1);")
    sql(f"DELETE FROM player.market_price_history WHERE vnum={vnum};")
    print('Market history: window query, unit price and schema checks passed',flush=True)
