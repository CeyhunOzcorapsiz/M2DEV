# -*- coding: utf-8 -*-
"""Saved accounts for the login screen (up to MAX_ACCOUNTS, quick-picked with F1-F4).

Only usernames are kept by default. A password is stored only when the player asks for it, and then
only as Windows DPAPI ciphertext (app.ProtectSecret), which no other Windows user or computer can open.
"""

import json
import os
import time

import app

ACCOUNT_FILE = "config/accounts.json"
OPTIONS_FILE = "config/login.json"
DEFAULT_OPTIONS = {"saveAccount": True, "directEnter": False}
LEGACY_FILE = "config/account.cfg"   # single remembered username of the previous login screen
MAX_ACCOUNTS = 4
ID_LIMIT = 19


def CanProtect():
	return hasattr(app, "ProtectSecret") and hasattr(app, "UnprotectSecret")


def LoadOptions():
	options = dict(DEFAULT_OPTIONS)
	try:
		if os.path.exists(OPTIONS_FILE):
			with open(OPTIONS_FILE, "r", encoding="utf-8") as f:
				data = json.load(f)
			for key in DEFAULT_OPTIONS:
				if isinstance(data.get(key), bool):
					options[key] = data[key]
	except Exception:
		pass
	return options


def SaveOptions(options):
	try:
		if not os.path.exists("config"):
			os.makedirs("config")
		with open(OPTIONS_FILE, "w", encoding="utf-8") as f:
			json.dump(dict((key, bool(options.get(key, value))) for key, value in DEFAULT_OPTIONS.items()), f)
	except Exception:
		pass


def Load():
	"""Saved accounts in slot order: [{"id", "secret", "character", "level", "slot", "used"}]."""
	accounts = []
	try:
		if os.path.exists(ACCOUNT_FILE):
			with open(ACCOUNT_FILE, "r", encoding="utf-8") as f:
				data = json.load(f)
			for entry in data.get("accounts", [])[:MAX_ACCOUNTS]:
				accountId = str(entry.get("id", ""))[:ID_LIMIT]
				if accountId:
					accounts.append({"id": accountId, "secret": str(entry.get("secret", "")),
						"character": str(entry.get("character", ""))[:24], "level": int(entry.get("level", 0) or 0),
						"slot": int(entry.get("slot", -1)), "used": float(entry.get("used", 0) or 0)})
		elif os.path.exists(LEGACY_FILE):
			with open(LEGACY_FILE, "r", encoding="utf-8", errors="ignore") as f:
				legacyId = f.read().strip().split("\t")[0][:ID_LIMIT]   # old files may hold "id\tpassword": drop the rest
			if legacyId:
				accounts.append({"id": legacyId, "secret": "", "character": "", "level": 0, "slot": -1, "used": 0.0})
	except Exception:
		return []
	return accounts


def Save(accounts):
	try:
		if not os.path.exists("config"):
			os.makedirs("config")
		tmp = ACCOUNT_FILE + ".tmp"
		with open(tmp, "w", encoding="utf-8") as f:
			json.dump({"version": 1, "accounts": accounts[:MAX_ACCOUNTS]}, f, ensure_ascii=False, indent=1)
		os.replace(tmp, ACCOUNT_FILE)
		if os.path.exists(LEGACY_FILE):
			os.remove(LEGACY_FILE)   # it could still hold a plain-text password from very old clients
	except Exception:
		pass


def Find(accounts, accountId):
	for index, entry in enumerate(accounts):
		if entry["id"].lower() == accountId.lower():
			return index
	return -1


def Remember(accountId, password, keepPassword):
	"""Stores (or refreshes) an account after a sign-in attempt; slots keep their order for F1-F4."""
	accountId = accountId[:ID_LIMIT]
	accounts = Load()
	secret = ""
	if keepPassword and password and CanProtect():
		secret = app.ProtectSecret(password)
	index = Find(accounts, accountId)
	if index < 0:
		entry = {"id": accountId, "secret": "", "character": "", "level": 0, "slot": -1, "used": 0.0}
		if len(accounts) < MAX_ACCOUNTS:
			accounts.append(entry)
		else:
			oldest = min(range(len(accounts)), key=lambda i: accounts[i]["used"])
			accounts[oldest] = entry
		index = Find(accounts, accountId)
	accounts[index]["secret"] = secret
	accounts[index]["used"] = time.time()
	Save(accounts)
	return accounts


# A sign-in attempt waits here (memory only) until the server accepts it: a mistyped password
# must not replace the saved one.
__pending = None


def SetPending(accountId, password, keepPassword):
	global __pending
	__pending = (accountId, password, keepPassword)


def ClearPending():
	global __pending
	__pending = None


def CommitPending():
	"""Called once the character list arrives, i.e. the account and password were accepted."""
	global __pending
	if __pending:
		accountId, password, keepPassword = __pending
		__pending = None
		Remember(accountId, password, keepPassword)


def Forget(accountId):
	accounts = [entry for entry in Load() if entry["id"].lower() != accountId.lower()]
	Save(accounts)
	return accounts


def Password(entry):
	"""The saved password of an account, or "" when none is stored or it cannot be opened here."""
	if not entry.get("secret") or not CanProtect():
		return ""
	return app.UnprotectSecret(entry["secret"])


def SetCharacter(accountId, slot, name, level):
	"""Selection screen reports the character played last: shown on the account chip and used by
	"enter with last character"."""
	accounts = Load()
	index = Find(accounts, accountId)
	if index < 0:
		return
	accounts[index]["slot"] = int(slot)
	accounts[index]["character"] = name[:24]
	accounts[index]["level"] = int(level)
	Save(accounts)
