"""M2DEV operasyon araçları (Revizyon 11, plan §10). Ücretli servis gerektirmez; yalnız MariaDB istemcisi.

Komutlar:
  backup        Tutarlı (--single-transaction) dump + SHA-256 + tablo satır sayıları manifesti, saklama süresi.
  restore-drill Bir yedeği BOŞ ve loopback'teki ayrı bir instance'a geri yükler, manifestle karşılaştırır, süreyi ölçer.
  health        Port, DB bağlantısı ve syserr hata hızı; alarm için çıkış kodu (0 sağlıklı, 1 uyarı, 2 kritik).
  economy       Günlük yang giriş/çıkış (log.money_log), yang dağılımı (en zengin %1 payı), Mühür Tozu ve posta özetleri.
  audit         GM komutları (riskli olanlar ayrı), ticaretle yeni hesaplara büyük yang akışı (RMT işareti), hile logları.

Şifre komut satırına yazılmaz: MariaDB istemcisi MYSQL_PWD ortam değişkenini okur.
"""
import argparse
import datetime
import gzip
import hashlib
import ipaddress
import json
import os
import pathlib
import socket
import subprocess
import sys
import time

DATABASES = ("account", "common", "log", "player")


def client_command(args, database=None, binary="mariadb"):
    exe = args.client if binary == "mariadb" else args.dump
    cmd = [exe, "--no-defaults", "--protocol=TCP", f"--host={args.host}", f"--port={args.port}", f"--user={args.user}",
           "--default-character-set=utf8mb4"]
    if binary == "mariadb":
        cmd += ["--batch", "--skip-column-names", "--binary-mode"]
    if database:
        cmd.append(database)
    return cmd


def sql(args, statement, database=None):
    data = statement.encode("utf-8") if isinstance(statement, str) else statement
    out = subprocess.run(client_command(args, database), input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    return out.stdout.decode("utf-8", "replace").strip()


def is_loopback(host):
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host.lower() == "localhost"


def table_counts(args):
    """Exact row counts per table (COUNT(*), not the estimate in information_schema)."""
    counts = {}
    for db in DATABASES:
        tables = sql(args, f"SELECT table_name FROM information_schema.tables WHERE table_schema='{db}' AND table_type='BASE TABLE' ORDER BY table_name;")
        for table in filter(None, tables.splitlines()):
            counts[f"{db}.{table}"] = int(sql(args, f"SELECT COUNT(*) FROM `{db}`.`{table}`;") or 0)
    return counts


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_backup(args):
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = pathlib.Path(args.out) / stamp
    target.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    manifest = {"created_utc": stamp, "host": args.host, "port": args.port, "files": {}, "rows": table_counts(args)}
    for db in DATABASES:
        path = target / f"{db}.sql.gz"
        # --single-transaction gives one consistent InnoDB snapshot per database without locking players out.
        dump = client_command(args, binary="dump") + ["--single-transaction", "--routines", "--triggers", "--events",
                                                       "--hex-blob", "--databases", db]
        with gzip.open(path, "wb", compresslevel=6) as out:
            proc = subprocess.Popen(dump, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for chunk in iter(lambda: proc.stdout.read(1 << 20), b""):
                out.write(chunk)
            err = proc.stderr.read().decode("utf-8", "replace")
            if proc.wait() != 0:
                raise RuntimeError(f"dump of {db} failed: {err.strip()}")
        manifest["files"][path.name] = {"sha256": sha256(path), "bytes": path.stat().st_size}
    manifest["seconds"] = round(time.monotonic() - started, 1)
    (target / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True), encoding="utf-8")
    # Retention: keep the newest N backups; never touches anything that is not a backup folder with a manifest.
    folders = sorted(p for p in pathlib.Path(args.out).iterdir() if p.is_dir() and (p / "manifest.json").is_file())
    for old in folders[:-args.keep] if args.keep > 0 else []:
        for f in old.iterdir():
            f.unlink()
        old.rmdir()
    print(f"backup {target} in {manifest['seconds']} s, {sum(manifest['rows'].values())} rows")
    return 0


def cmd_restore_drill(args):
    if not is_loopback(args.host):
        raise SystemExit("restore-drill only targets a loopback, disposable instance")
    source = pathlib.Path(args.backup)
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    names = ",".join(f"'{d}'" for d in DATABASES)
    if sql(args, f"SELECT COUNT(*) FROM information_schema.tables WHERE table_schema IN ({names});") != "0":
        raise SystemExit("refusing: the target instance already has game tables; use an empty one")
    started = time.monotonic()
    for name, meta in manifest["files"].items():
        path = source / name
        if sha256(path) != meta["sha256"]:
            raise SystemExit(f"checksum mismatch: {name}")
        # Stream the decompressed dump: passing the GzipFile as stdin would hand the raw .gz bytes to the client.
        proc = subprocess.Popen(client_command(args), stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        with gzip.open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                proc.stdin.write(chunk)
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise SystemExit(f"restore of {name} failed: {err.strip()}")
    seconds = round(time.monotonic() - started, 1)
    restored = table_counts(args)
    diff = {t: (n, restored.get(t)) for t, n in manifest["rows"].items() if restored.get(t) != n}
    report = {"backup": manifest["created_utc"], "restore_seconds": seconds, "tables": len(restored), "mismatches": diff}
    print(json.dumps(report, indent=1, sort_keys=True))
    return 1 if diff else 0


def cmd_health(args):
    level, problems = 0, []
    for port in args.ports:
        with socket.socket() as s:
            s.settimeout(2)
            if s.connect_ex(("127.0.0.1", port)) != 0:
                level, problems = 2, problems + [f"port {port} kapalı"]
    try:
        sql(args, "SELECT 1;")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        level, problems = 2, problems + [f"DB bağlantısı yok: {e}"]
    for path in args.syserr:
        p = pathlib.Path(path)
        if not p.is_file():
            continue
        recent = [line for line in p.read_text(encoding="utf-8", errors="replace").splitlines()[-args.tail:] if line.strip()]
        if len(recent) >= args.syserr_critical:
            level, problems = 2, problems + [f"{p.name}: son {args.tail} satırda {len(recent)} hata"]
        elif len(recent) >= args.syserr_warning:
            level, problems = max(level, 1), problems + [f"{p.name}: {len(recent)} hata"]
    print(json.dumps({"level": ["ok", "warning", "critical"][level], "problems": problems}, ensure_ascii=False))
    return level


def cmd_economy(args):
    day = args.day or (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    flows = sql(args, "SELECT type, SUM(GREATEST(gold,0)), SUM(LEAST(gold,0)), COUNT(*) FROM log.money_log "
                      f"WHERE time >= '{day}' AND time < '{day}' + INTERVAL 1 DAY GROUP BY type ORDER BY type;")
    report = {"day": day, "flows": {}, "faucet": 0, "sink": 0}
    for line in filter(None, flows.splitlines()):
        kind, plus, minus, n = line.split("\t")
        report["flows"][kind] = {"in": int(plus or 0), "out": int(minus or 0), "entries": int(n)}
        report["faucet"] += int(plus or 0)
        report["sink"] += int(minus or 0)
    golds = [int(v) for v in sql(args, "SELECT gold FROM player.player WHERE gold > 0 ORDER BY gold DESC;").split() if v]
    total = sum(golds)
    top = golds[:max(1, len(golds) // 100)] if golds else []
    report["yang_total"] = total
    report["players_with_yang"] = len(golds)
    report["top1_percent_share"] = round(sum(top) / total, 4) if total else 0.0
    try:
        report["seal_dust_in_storage"] = int(sql(args, "SELECT COALESCE(SUM(amount),0) FROM player.material_storage_balance WHERE vnum=59000;") or 0)
    except subprocess.CalledProcessError:
        report["seal_dust_in_storage"] = None
    try:
        report["mail_waiting"] = int(sql(args, "SELECT COUNT(*) FROM player.mailbox_message;") or 0)
    except subprocess.CalledProcessError:
        report["mail_waiting"] = None
    # Inflation alarm (plan §10): a day whose faucet exceeds the sink by more than the threshold.
    net = report["faucet"] + report["sink"]
    report["net"] = net
    report["alarm"] = bool(total and net > total * args.inflation_threshold)
    print(json.dumps(report, indent=1, ensure_ascii=False, sort_keys=True))
    return 1 if report["alarm"] else 0


RISKY_GM = ("/i ", "/item", "/give", "/mail_item", "/set", "/gold", "/advance", "/purge", "/state", "/reload")


def cmd_audit(args):
    """Read-only daily audit for GMs (plan §10, K21 §6). Flags never punish by themselves."""
    day = args.day or (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    window = f"'{day}' AND '{day}' + INTERVAL 1 DAY"
    report = {"day": day, "gm_commands": {}, "risky_gm_commands": [], "trade_flags": [], "hack_logs": {}}
    try:
        for line in filter(None, sql(args, f"SELECT username, command FROM log.command_log WHERE date BETWEEN {window} ORDER BY id;").splitlines()):
            user, _, command = line.partition("\t")
            report["gm_commands"][user] = report["gm_commands"].get(user, 0) + 1
            if command.lower().startswith(RISKY_GM):
                report["risky_gm_commands"].append({"gm": user, "command": command[:120]})
    except subprocess.CalledProcessError:
        report["gm_commands"] = None
    # Yang received through trades, joined with the receiving account's age.
    rows = sql(args, "SELECT l.who, SUM(l.what), COUNT(*), MIN(TIMESTAMPDIFF(DAY, a.create_time, l.time)) "
                     "FROM log.log l LEFT JOIN player.player p ON p.id = l.who LEFT JOIN account.account a ON a.id = p.account_id "
                     f"WHERE l.how = 'EXCHANGE_GOLD_TAKE' AND l.time BETWEEN {window} GROUP BY l.who;")
    for line in filter(None, rows.splitlines()):
        pid, total, trades, age = (line.split("\t") + ["", "", "", ""])[:4]
        total, trades = int(total or 0), int(trades or 0)
        age = int(age) if age not in ("", "NULL") else None
        young = age is not None and age < args.young_days
        if total >= args.trade_big or (young and total >= args.trade_young):
            report["trade_flags"].append({"pid": int(pid), "received": total, "trades": trades, "account_age_days": age,
                                          "reason": "new account" if young and total >= args.trade_young else "large total"})
    for table in ("speed_hack", "hack_log"):
        try:
            report["hack_logs"][table] = int(sql(args, f"SELECT COUNT(*) FROM log.{table} WHERE time BETWEEN {window};") or 0)
        except subprocess.CalledProcessError:
            report["hack_logs"][table] = None
    print(json.dumps(report, indent=1, ensure_ascii=False, sort_keys=True))
    return 1 if report["trade_flags"] or report["risky_gm_commands"] else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--client", default="mariadb")
    ap.add_argument("--dump", default="mariadb-dump")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=3306)
    ap.add_argument("--user", default="root")
    sub = ap.add_subparsers(dest="command", required=True)
    b = sub.add_parser("backup"); b.add_argument("--out", required=True); b.add_argument("--keep", type=int, default=14)
    r = sub.add_parser("restore-drill"); r.add_argument("--backup", required=True)
    h = sub.add_parser("health")
    h.add_argument("--ports", type=int, nargs="*", default=[])
    h.add_argument("--syserr", nargs="*", default=[])
    h.add_argument("--tail", type=int, default=500)
    h.add_argument("--syserr-warning", type=int, default=50)
    h.add_argument("--syserr-critical", type=int, default=200)
    e = sub.add_parser("economy"); e.add_argument("--day"); e.add_argument("--inflation-threshold", type=float, default=0.02)
    a = sub.add_parser("audit"); a.add_argument("--day")
    a.add_argument("--young-days", type=int, default=7)
    a.add_argument("--trade-young", type=int, default=10_000_000)
    a.add_argument("--trade-big", type=int, default=200_000_000)
    args = ap.parse_args()
    return {"backup": cmd_backup, "restore-drill": cmd_restore_drill, "health": cmd_health, "economy": cmd_economy, "audit": cmd_audit}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
