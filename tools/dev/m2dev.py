"""M2DEV yerel geliştirme aracı. Günlük kullanım: ana klasördeki _oyna.bat.

    python tools/dev/m2dev.py oyna       # gerekeni güncelle → sunucuyu aç → hazır olunca istemciyi başlat
    python tools/dev/m2dev.py durum      # neler eksik/eski, hiçbir şeyi değiştirmez
    python tools/dev/m2dev.py durdur     # sunucu çekirdeklerini kapatır (MariaDB açık kalır)
    python tools/dev/m2dev.py guncelle   # yalnız güncelleme adımları (derleme dahil)
    python tools/dev/m2dev.py baslat     # yalnız sunucu

Migration'lar hangi dosyanın uygulandığını kaydetmez; bu araç her migration'ın şemada bıraktığı izi
(PROBES) okuyarak eksikleri bulur. Yeni migration eklenince PROBES'a bir satır eklenmelidir, yoksa
araç durur. Yerel DB'ye yazmadan önce yedek alır ve onay ister.
"""
import argparse
import getpass
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERVER = ROOT / "m2dev-server"
CLIENT = ROOT / "m2dev-client"
MIGRATIONS = ROOT / "sql" / "migrations"
QUESTS = SERVER / "share" / "locale" / "english" / "quest"
BUILD = ROOT / "build-overhaul"
# Ninja build trees (single-config Release); outputs land in <tree>/bin.
SERVER_BUILD, CLIENT_BUILD = BUILD / "ninja-server", BUILD / "ninja-client"
GAME_EXE, DB_EXE = SERVER_BUILD / "bin/game.exe", SERVER_BUILD / "bin/db.exe"
CLIENT_EXE, PACKMAKER_EXE = CLIENT_BUILD / "bin/Metin2_Release.exe", CLIENT_BUILD / "bin/PackMaker.exe"
VS = Path(os.environ.get("M2DEV_VS", r"C:\Program Files\Microsoft Visual Studio\2022\Community"))
SERVER_FLAGS = ["OFFLINE_SHOP_TRANSACTIONS", "AUTO_RECONNECT", "CHANNEL_CHANGE", "INVENTORY_OVERHAUL", "MATERIAL_STORAGE",
                "ACCOUNT_STORAGE", "MAILBOX", "INVENTORY_SORT", "SEAL_VAULT", "EMBLEM_V2", "SKILL_MARKS", "CRAFT_ROUTE",
                "CONTRACTS", "BASE_LOOT", "MASTERY_INSCRIPTION", "DUNGEON_FLOW", "MARKET_HISTORY", "SHOUT_GUARD",
                "ATTR_REFINE", "MEMORIES", "ACHIEVEMENTS", "SEAL_DROPS", "STARTER_FLOW", "EVENT_CALENDAR", "GATHERING", "TITLES", "PARTY_LOOT", "LFG", "WARDROBE", "WAVE_DEFENSE", "TELEGRAPH", "ANCIENT_PORTALS", "RUNE_CIRCLE"]
CLIENT_FLAGS = ["AUTO_RECONNECT", "CHANNEL_CHANGE", "WINDOW_RESIZE", "INPUT_CUSTOMIZATION", "INVENTORY_OVERHAUL",
                "MATERIAL_STORAGE", "ACCOUNT_STORAGE", "MAILBOX", "INVENTORY_SORT", "SEAL_VAULT", "EMBLEM_V2", "SKILL_MARKS",
                "CONTRACTS", "COMBAT_VFX", "DUNGEON_FLOW", "MARKET_HISTORY", "ATTR_REFINE", "MEMORIES", "ACHIEVEMENTS",
                "EVENT_CALENDAR", "GATHERING", "TITLES", "PARTY_LOOT", "LFG", "WARDROBE", "WAVE_DEFENSE", "ANCIENT_PORTALS", "RUNE_CIRCLE"]
MARIADB_BIN = Path(os.environ.get("M2DEV_MARIADB_BIN", r"C:\Program Files\MariaDB 13.0\bin"))
MARIADB_DATA = os.environ.get("M2DEV_MARIADB_DATA", "C:/Program Files/MariaDB 13.0/data")
BACKUP_DIR = os.environ.get("M2DEV_BACKUP_DIR", r"C:\m2dev-yedek")
PORT = int(os.environ.get("M2DEV_DB_PORT", "3306"))
# Client asset folders whose packs are rebuilt when a file inside is newer than the .pck.
PACK_FOLDERS = ("root", "uiscript", "locale", "ETC", "icon", "item", "OutdoorHub")

# migration number -> SQL that returns a positive count once that migration is in the schema.
# "rerun-safe" migrations (pure UPDATE / DROP+CREATE PROCEDURE) are treated as applied once the
# next migration's mark exists; otherwise running them again is harmless.
def _col(schema, table, column):
    return ("SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='%s' AND TABLE_NAME='%s' "
            "AND COLUMN_NAME='%s'" % (schema, table, column))

def _table(schema, table):
    return "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='%s' AND TABLE_NAME='%s'" % (schema, table)

PROBES = {
    1: _col("player", "player", "level") + " AND DATA_TYPE='smallint'",
    2: _col("player", "player", "mastery_level"),
    3: _table("player", "offline_shop"),
    4: _col("player", "offline_shop_item", "attr_type6"),
    5: _table("player", "offline_shop_operation"),          # rerun-safe: marked by 006
    6: _table("player", "offline_shop_operation"),
    7: _col("account", "account", "retired_007_marriage_fast_expire"),
    8: _table("player", "inventory_layout"),
    9: _table("player", "material_storage_balance"),
    10: _table("player", "account_storage_item"),
    11: _table("player", "mailbox_message"),                # rerun-safe: marked by 012
    12: _table("player", "mailbox_message"),
    13: _table("player", "ds_conversion_log"),
    14: _table("player", "player_skill_mark"),
    15: _table("player", "market_price_history"),
    16: _table("player", "item_refine_budget"),
    17: _table("player", "account_memory"),
    18: _table("player", "account_starter_reward"),
    19: _table("player", "account_appearance"),
}
RERUN_SAFE = {5, 11}  # leave no mark of their own; the post-apply check is skipped for these


def say(text):
    print("\033[1;32m> " + text + "\033[0m", flush=True)


def warn(text):
    print("\033[1;33m! " + text + "\033[0m", flush=True)


def fail(text):
    print("\033[1;31mX " + text + "\033[0m", flush=True)
    sys.exit(1)


def port_open(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def mariadb(args, **kw):
    cmd = [str(MARIADB_BIN / "mariadb.exe"), "--no-defaults", "--protocol=TCP", "--host=127.0.0.1",
           "--port=%d" % PORT, "--user=root"] + args
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def query(sql):
    r = mariadb(["-N", "-B", "-e", sql])
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    return r.stdout.strip()


def ensure_db():
    if not port_open(PORT):
        say("MariaDB başlatılıyor (port %d)..." % PORT)
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        subprocess.Popen([str(MARIADB_BIN / "mariadbd.exe"), "--datadir=" + MARIADB_DATA, "--port=%d" % PORT, "--console"],
                         creationflags=flags)
        for _ in range(30):
            if port_open(PORT):
                break
            time.sleep(1)
        else:
            fail("MariaDB 30 saniyede açılmadı; açılan pencerede hatayı kontrol et.")
    # Password: none, MYSQL_PWD, or asked once and passed to child processes via MYSQL_PWD.
    if mariadb(["-e", "SELECT 1"]).returncode != 0:
        os.environ["MYSQL_PWD"] = getpass.getpass("MariaDB root şifresi: ")
        r = mariadb(["-e", "SELECT 1"])
        if r.returncode != 0:
            fail("DB'ye bağlanılamadı: " + r.stderr.strip())


def migration_files():
    files = sorted(p for p in MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))
    unknown = [p.name for p in files if int(p.name[:3]) not in PROBES]
    if unknown:
        fail("Bu migration'lar için tools/dev/m2dev.py PROBES satırı yok: " + ", ".join(unknown))
    return files


def pending_migrations():
    pending = []
    for path in migration_files():
        if int(query(PROBES[int(path.name[:3])]) or 0) == 0:
            pending.append(path)
    return pending


def newest(path, pattern="*"):
    times = [p.stat().st_mtime for p in Path(path).rglob(pattern) if p.is_file()]
    return max(times) if times else 0


def stale_binaries():
    pairs = [(GAME_EXE, SERVER / "share/bin/game.exe"), (DB_EXE, SERVER / "share/bin/db.exe"),
             (CLIENT_EXE, CLIENT / "Metin2_Release.exe")]
    return [(src, dst) for src, dst in pairs if src.exists() and (not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime)]


def stale_packs():
    out = []
    for name in PACK_FOLDERS:
        folder, pack = CLIENT / "assets" / name, CLIENT / "pack" / (name + ".pck")
        if folder.is_dir() and (not pack.exists() or newest(folder) > pack.stat().st_mtime):
            out.append(name)
    return out


def quests_stale():
    obj = QUESTS / "object"
    return not obj.exists() or max(newest(QUESTS, "*.quest"), (QUESTS / "locale_list").stat().st_mtime,
                                   (QUESTS / "quest_functions").stat().st_mtime) > obj.stat().st_mtime


def cmd_durum(_args):
    say("Durum (hiçbir şey değiştirilmez)")
    print("  MariaDB %d: %s" % (PORT, "açık" if port_open(PORT) else "kapalı"))
    if port_open(PORT):
        ensure_db()
        pending = pending_migrations()
        print("  Eksik migration: " + (", ".join(p.name for p in pending) if pending else "yok"))
        print("  Envanter düzeni: DB %d sayfa, sunucu %d sayfa" % (db_pages(), build_pages()))
    print("  Eski binary: " + (", ".join(d.name for _, d in stale_binaries()) or "yok"))
    print("  Quest derlemesi: " + ("gerekli" if quests_stale() else "güncel"))
    print("  Yeniden paketlenecek: " + (", ".join(stale_packs()) or "yok"))
    if not GAME_EXE.exists():
        warn("build-overhaul yok: _oyna.bat önce derler.")
    return 0


def stop_server():
    say("Sunucu durduruluyor...")
    if (SERVER / "pids.json").exists():
        subprocess.run([sys.executable, "stop.py"], cwd=SERVER, capture_output=True)
    for image in ("channel*", "game_auth*", "db.exe"):
        subprocess.run(["taskkill", "/F", "/IM", image], capture_output=True)


def build():
    """Incremental Ninja build of game/db and the client, all overhaul flags ON.

    Ninja rebuilds only what changed (a no-change run takes seconds), stdafx.h is precompiled, and
    CMake re-configures by itself when a CMakeLists.txt changes. The VS developer environment
    (vcvars64) is loaded once for both trees.
    """
    say("Derleniyor (yalnız değişen dosyalar)...")
    cmake = VS / "Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
    ninja = VS / "Common7/IDE/CommonExtensions/Microsoft/CMake/Ninja"
    vcvars = VS / "VC/Auxiliary/Build/vcvars64.bat"
    for tool in (cmake, ninja / "ninja.exe", vcvars):
        if not tool.exists():
            fail("Visual Studio 2022 aracı bulunamadı: %s (M2DEV_VS ile yolu ver)" % tool)
    lines = ["@echo off",
             'set "PATH=C:\\Program Files (x86)\\Microsoft Visual Studio\\Installer;%PATH%"',
             'call "%s" >nul || exit /b 10' % vcvars,
             'set "PATH=%s;%%PATH%%"' % ninja]
    stamps = []
    for src, tree, flags, targets in (("m2dev-server-src", SERVER_BUILD, SERVER_FLAGS, "game db"),
                                      ("m2dev-client-src", CLIENT_BUILD, CLIENT_FLAGS, "UserInterface PackMaker")):
        options = " ".join("-DENABLE_%s=ON" % f for f in flags)
        stamp = tree / "m2dev_flags.txt"
        # Configure only for a new tree or a changed flag set; otherwise Ninja handles CMakeLists changes itself.
        if not (tree / "build.ninja").exists() or not stamp.exists() or stamp.read_text() != options:
            lines.append('"%s" -S "%s" -B "%s" -G Ninja -DCMAKE_BUILD_TYPE=Release %s || exit /b 11' % (cmake, ROOT / src, tree, options))
            stamps.append((stamp, options))
        lines.append('"%s" --build "%s" --target %s || exit /b 12' % (cmake, tree, targets))
    script = BUILD / "m2dev_build.cmd"
    BUILD.mkdir(exist_ok=True)
    script.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    started = time.time()
    r = subprocess.run(["cmd", "/c", str(script)], cwd=ROOT)
    if r.returncode != 0:
        fail("Derleme başarısız; yukarıdaki ilk 'error' satırını gönder.")
    for stamp, options in stamps:
        stamp.write_text(options)
    say("Derleme bitti (%d sn)." % (time.time() - started))
    # The old Visual Studio (MSBuild) trees are no longer used; they only take disk space.
    for old in (BUILD / "server", BUILD / "client"):
        if (old / "CMakeCache.txt").exists():
            shutil.rmtree(old, ignore_errors=True)


def install_binaries():
    copied = stale_binaries()
    for src, dst in copied:
        shutil.copy2(src, dst)
        print("  %s -> %s" % (src.name, dst.relative_to(ROOT)))
    if any(dst.parent == SERVER / "share/bin" for _, dst in copied) or not (SERVER / "channels/db/db.exe").exists():
        say("Kanal klasörleri yeni binary'lerle yeniden kuruluyor (install.py)...")
        r = subprocess.run([sys.executable, "install.py"], cwd=SERVER)
        if r.returncode != 0:
            fail("install.py başarısız.")


def compile_quests():
    if not quests_stale():
        return
    say("Quest'ler derleniyor...")
    r = subprocess.run([sys.executable, "make.py"], cwd=QUESTS, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:])
        fail("Quest derlemesi başarısız.")


def repack():
    names = stale_packs()
    if not names:
        return
    maker = PACKMAKER_EXE
    if not maker.exists():
        maker = CLIENT / "assets" / "PackMaker.exe"
    (CLIENT / "pack").mkdir(exist_ok=True)
    for name in names:
        say("Paketleniyor: %s.pck" % name)
        r = subprocess.run([str(maker), "--input", name, "--output", "../pack"], cwd=CLIENT / "assets", capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout[-2000:], r.stderr[-2000:])
            fail("PackMaker %s için başarısız." % name)


def backup():
    say("Yedek alınıyor: %s" % BACKUP_DIR)
    r = subprocess.run([sys.executable, str(ROOT / "tools/ops/m2ops.py"), "--client", str(MARIADB_BIN / "mariadb.exe"),
                        "--dump", str(MARIADB_BIN / "mariadb-dump.exe"), "--port", str(PORT),
                        "backup", "--out", BACKUP_DIR, "--keep", "3"])
    if r.returncode != 0:
        fail("Yedek alınamadı; DB'ye dokunulmadı.")


def build_pages():
    """Inventory pages the built db.exe expects (ENABLE_INVENTORY_OVERHAUL -> 4)."""
    cache = SERVER_BUILD / "CMakeCache.txt"
    if cache.exists() and "ENABLE_INVENTORY_OVERHAUL:BOOL=ON" in cache.read_text(encoding="utf-8", errors="ignore"):
        return 4
    return 2


def db_pages():
    try:
        return int(query("SELECT pages FROM player.inventory_layout WHERE id=1") or 0)
    except RuntimeError:
        return 0


def convert_layout(assume_yes, backed_up):
    """008 installs the 2-page layout; the 4-page build needs the explicit offline conversion."""
    target, current = build_pages(), db_pages()
    if not current or current == target:
        return
    say("Envanter düzeni: DB %d sayfa, derlenen sunucu %d sayfa bekliyor." % (current, target))
    if not assume_yes and input("Yedek alınıp m2dev_set_inventory_pages(%d) çalıştırılacak. Devam? (e/h) " % target).strip().lower() not in ("e", "evet", "y"):
        warn("Envanter dönüşümü atlandı; db çekirdeği bu durumda açılmaz.")
        return
    if not backed_up:
        backup()
    r = mariadb(["-e", "CALL player.m2dev_set_inventory_pages(%d)" % target])
    if r.returncode != 0:
        fail("Envanter dönüşümü yapılamadı (hiçbir satır değişmedi):\n%s\nAyrıntı: docs/reference/INVENTORY_LAYOUT.md" % r.stderr.strip())
    if db_pages() != target:
        fail("Dönüşüm sonrası sayfa sayısı beklenen değil; dur ve kontrol et.")
    say("Envanter %d sayfaya çevrildi." % target)


def migrate(assume_yes):
    """Applies pending migrations; returns True when a backup was taken in this run."""
    ensure_db()
    pending = pending_migrations()
    if not pending:
        say("DB güncel; eksik migration yok.")
        return False
    say("Eksik migration'lar: " + ", ".join(p.name for p in pending))
    if any(p.name.startswith("013_") for p in pending):
        warn("013 ejderha taşlarını kalıcı olarak Mühür Tozu'na çevirir (eski satırlar arşivlenir).")
    if not assume_yes and input("Önce yedek alınacak, sonra bunlar sırayla uygulanacak. Devam? (e/h) ").strip().lower() not in ("e", "evet", "y"):
        warn("Migration atlandı. Sunucu eksik şemayla açılmamalı.")
        return False
    backup()
    for path in pending:
        say("Uygulanıyor: " + path.name)
        with open(path, "rb") as sql:
            # Same client mode as tools/ci/check_migrations.py (DELIMITER blocks, binary literals, utf8mb4).
            r = subprocess.run([str(MARIADB_BIN / "mariadb.exe"), "--no-defaults", "--protocol=TCP", "--host=127.0.0.1",
                                "--port=%d" % PORT, "--user=root", "--batch", "--binary-mode",
                                "--default-character-set=utf8mb4"], stdin=sql, capture_output=True)
        if r.returncode != 0:
            fail("%s hata verdi, kalanlar uygulanmadı:\n%s\nYedek: %s" % (path.name, r.stderr.decode("utf-8", "replace").strip(), BACKUP_DIR))
        if int(path.name[:3]) not in RERUN_SAFE and int(query(PROBES[int(path.name[:3])]) or 0) == 0:
            fail("%s çalıştı ama beklenen iz bulunamadı; dur ve kontrol et." % path.name)
    say("Migration'lar tamam.")
    return True


def cmd_guncelle(args):
    stop_server()
    if not args.derleme_yok:
        build()
    install_binaries()
    compile_quests()
    repack()
    backed_up = migrate(args.evet)
    convert_layout(args.evet, backed_up)
    say("Güncelleme tamam. Oynamak için: _oyna.bat")
    return 0


# Ports opened by "start.py 1": db, auth, channel 1 core 1, channel 99 core 1.
CORE_PORTS = {"db": 9000, "auth": 11000, "kanal 1": 11011, "kanal 99": 11991}
CORE_LOGS = {"db": "channels/db", "auth": "channels/auth", "kanal 1": "channels/channel1/core1", "kanal 99": "channels/channel99/core1"}


def check_ready():
    ensure_db()
    if pending_migrations():
        fail("Eksik migration var; _oyna.bat güncellemeyi yapar.")
    if stale_binaries():
        fail("share/bin'deki binary'ler eski; _oyna.bat güncellemeyi yapar.")
    if db_pages() != build_pages():
        fail("Envanter düzeni uyuşmuyor (DB %d, sunucu %d sayfa); _oyna.bat dönüşümü yapar." % (db_pages(), build_pages()))


def start_server(timeout=120):
    """Starts the cores without console windows and waits until every port listens."""
    started = time.time()
    r = subprocess.run([sys.executable, "start.py", "1", "--headless"], cwd=SERVER, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-1500:])
    say("Sunucu açılıyor; çekirdeklerin hazır olması bekleniyor...")
    waiting = dict(CORE_PORTS)
    while waiting and time.time() - started < timeout:
        for name, port in list(waiting.items()):
            if port_open(port):
                print("  hazır: %s (port %d)" % (name, port))
                del waiting[name]
        if waiting:
            time.sleep(1)
    if waiting:
        for name in waiting:
            warn("%s açılmadı. Son hatalar (%s/syserr.log):" % (name, CORE_LOGS[name]))
            log = SERVER / CORE_LOGS[name] / "syserr.log"
            if log.exists():
                for line in log.read_text(encoding="utf-8", errors="replace").splitlines()[-8:]:
                    print("    " + line[:300])
        stop_server()
        fail("Sunucu hazır olmadı; yukarıdaki satırları gönder.")
    # A core may listen and still be refused by db; only db errors written since this start count.
    time.sleep(5)
    since = time.strftime("[%Y-%m-%d %H:%M:%S", time.localtime(started))
    log = SERVER / "channels/db/syserr.log"
    if log.exists():
        bad = [l for l in log.read_text(encoding="utf-8", errors="replace").splitlines()
               if l[:20] >= since and ("refusing peer" in l or "NO MORE ITEM ID RANGE" in l)]
        if bad:
            warn("db bazı çekirdekleri reddetti:")
            for line in bad[-5:]:
                print("    " + line[:300])
            stop_server()
            fail("Sunucu hazır değil; yukarıdaki satırları gönder.")
    say("Sunucu hazır.")


def launch_client():
    exe = CLIENT / "Metin2_Release.exe"
    if not exe.exists():
        fail("İstemci bulunamadı: " + str(exe))
    say("Oyun açılıyor...")
    subprocess.Popen([str(exe)], cwd=CLIENT)


def cmd_oyna(args):
    stop_server()
    build()
    install_binaries()
    compile_quests()
    repack()
    convert_layout(args.evet, migrate(args.evet))
    check_ready()
    start_server()
    launch_client()
    say("İyi oyunlar. Kapatmak için: _durdur.bat")
    return 0


def cmd_baslat(_args):
    check_ready()
    start_server()
    return 0


def cmd_durdur(_args):
    stop_server()
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="komut", required=True)
    o = sub.add_parser("oyna")
    o.add_argument("--evet", action="store_true", help="DB onaylarını sorma")
    sub.add_parser("derle")
    sub.add_parser("durum")
    g = sub.add_parser("guncelle")
    g.add_argument("--derleme-yok", action="store_true", help="build-overhaul'daki mevcut binary'leri kullan")
    g.add_argument("--evet", action="store_true", help="migration onayını sorma")
    sub.add_parser("baslat")
    sub.add_parser("durdur")
    args = ap.parse_args()
    if os.name == "nt":
        os.system("")  # enable ANSI colours in cmd.exe
    return {"derle": lambda _args: build() or 0, "oyna": cmd_oyna, "durum": cmd_durum, "guncelle": cmd_guncelle, "baslat": cmd_baslat, "durdur": cmd_durdur}[args.komut](args)


if __name__ == "__main__":
    sys.exit(main())
