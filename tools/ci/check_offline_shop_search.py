"""Offline shop query regressions, called only on the disposable migration-test DB."""

import re
from pathlib import Path


def check_search(sql):
    root = Path(__file__).resolve().parents[2]
    source = (root / "m2dev-server-src/src/common/offline_shop_search.h").read_text()
    declaration = source.split("constexpr const char* ActiveSQL =", 1)[1].split(";", 1)[0]
    active = "".join(re.findall(r'"([^"\n]*)"', declaration))
    owners = "2000000101,2000000102,2000000103,2000000104"
    sql("INSERT INTO player.offline_shop "
        "(owner_id,owner_name,shop_name,channel,map_index,duration_sec,created_at) VALUES "
        "(2000000101,'ci_owner','ci active',1,1,30,1000),"
        "(2000000102,'ci_owner','ci boundary',1,1,30,999),"
        "(2000000103,'ci_owner','ci closed',1,1,0,1000),"
        "(2000000104,'ci_owner','ci wide',1,1,30,4294967285);")
    sql("INSERT INTO player.offline_shop_item (owner_id,pos,vnum,count,price) VALUES "
        "(2000000101,0,11299,1,123),(2000000101,1,11399,1,123),"
        "(2000000102,0,11299,1,123),(2000000103,0,11299,1,123),"
        "(2000000104,0,11299,1,123);")

    def query(statement, now=1029):
        return sql(f"SET timestamp={now};" + statement)

    try:
        join = (" FROM player.offline_shop_item i JOIN player.offline_shop s ON s.owner_id=i.owner_id "
                f"WHERE s.owner_id IN ({owners}) AND {active}")
        found = query("SELECT i.owner_id,i.vnum" + join + " AND i.vnum=11299 ORDER BY i.owner_id;")
        if found != "2000000101\t11299\n2000000104\t11299":
            raise RuntimeError(f"Offline shop vnum/expiry search regression: {found!r}")
        # The listing expires after a successful search. The claim must recheck time.
        claim = ("DELETE FROM player.offline_shop_item WHERE owner_id=2000000101 AND vnum=11299 "
                 "AND EXISTS (SELECT 1 FROM player.offline_shop s "
                 f"WHERE s.owner_id=offline_shop_item.owner_id AND {active}); SELECT ROW_COUNT();")
        if query(claim, now=1030) != "0":
            raise RuntimeError("Expired listing was claimed after a valid search")
        if query("SELECT COUNT(*)" + join + ";", now=4294967295) != "1":
            raise RuntimeError("Offline shop expiry overflow regression")
        # Owner close uses an unconditional owner claim: expired goods are reclaimable.
        if sql("DELETE FROM player.offline_shop_item WHERE owner_id=2000000102; SELECT ROW_COUNT();") != "1":
            raise RuntimeError("Owner could not reclaim expired goods")
    finally:
        sql(f"DELETE FROM player.offline_shop_item WHERE owner_id IN ({owners});"
            f"DELETE FROM player.offline_shop WHERE owner_id IN ({owners});")
    print("Offline shop vnum/expiry/owner-return SQL assertions passed", flush=True)
