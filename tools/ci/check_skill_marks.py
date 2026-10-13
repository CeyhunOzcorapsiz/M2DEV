"""Hüner Damgaları table (014) on the migration runner's empty disposable DB only."""
import subprocess

def check_skill_marks(sql):
    pid=2000004001
    def fails(statement):
        try:sql(statement)
        except subprocess.CalledProcessError:return True
        return False
    upsert=lambda skill,choices:sql(f"INSERT INTO player.player_skill_mark(player_id,skill_vnum,choices,updated_at) VALUES({pid},{skill},{choices},1) "
                                    "ON DUPLICATE KEY UPDATE choices=VALUES(choices),updated_at=VALUES(updated_at);")
    upsert(1,0b100110)   # stage0=B stage1=A stage2=B
    upsert(1,0b100110)   # replayed write is idempotent
    upsert(2,0b01)
    assert sql(f"SELECT skill_vnum,choices FROM player.player_skill_mark WHERE player_id={pid} ORDER BY skill_vnum;")=="1\t38\n2\t1"
    upsert(2,0b1001)     # changing a choice overwrites the row
    assert sql(f"SELECT choices FROM player.player_skill_mark WHERE player_id={pid} AND skill_vnum=2;")=="9"
    # A stage value of 3, bits above stage 3, skill 0 and player 0 are rejected by the schema.
    for skill,choices,player in ((3,0b11,pid),(3,0b110000+0b11000000,pid),(0,1,pid),(3,1,0)):
        assert fails(f"INSERT INTO player.player_skill_mark(player_id,skill_vnum,choices) VALUES({player},{skill},{choices});"),(skill,choices,player)
    sql(f"DELETE FROM player.player_skill_mark WHERE player_id={pid};")
    print('Skill marks: idempotent upsert, overwrite and schema checks passed',flush=True)
