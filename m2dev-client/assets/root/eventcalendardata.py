# -*- coding: utf-8 -*-
"""C4.1 Etkinlik Takvimi: the server's weekly schedule and the bonuses in force.

Nothing here is decided by the client. The server sends its schedule (share/conf/event_calendar.txt),
its clock and the bonuses that apply to this character right now; this module only turns that
snapshot into rows for the window.
"""

WEEKDAY_NAMES = (
	("Pazartesi", "Monday"),
	("Salı", "Tuesday"),
	("Çarşamba", "Wednesday"),
	("Perşembe", "Thursday"),
	("Cuma", "Friday"),
	("Cumartesi", "Saturday"),
	("Pazar", "Sunday"),
)

KIND_EXP, KIND_DROP, KIND_GOLD, KIND_OX = 1, 2, 3, 4
KIND_NAMES = {
	KIND_EXP: ("Tecrübe", "Experience"),
	KIND_DROP: ("Eşya düşme", "Item drop"),
	KIND_GOLD: ("Yang düşme", "Yang drop"),
	KIND_OX: ("Bilgi Yarışması", "Quiz"),
}
SECONDS_PER_DAY = 24 * 60 * 60


def ClockText(minute):
	return "%02d:%02d" % (minute // 60, minute % 60)


def EntryEffect(entry):
	"""What the entry does, for one calendar row."""
	if entry["kind"] == KIND_OX:
		return "%s (en fazla %d kişi)" % (KindName(KIND_OX), entry["value"])
	return "+%d%% %s" % (entry["value"], KindName(entry["kind"]))


def KindName(kind, english=False):
	names = KIND_NAMES.get(kind, ("?", "?"))
	return names[1] if english else names[0]


class Snapshot(object):
	"""One server answer. `receivedAt` is app.GetTime() when it arrived."""

	def __init__(self, serverTime, utcOffsetMin, activeExp, activeDrop, activeGold, rows, receivedAt):
		self.serverTime = int(serverTime)
		self.utcOffsetMin = int(utcOffsetMin)
		self.active = {KIND_EXP: int(activeExp), KIND_DROP: int(activeDrop), KIND_GOLD: int(activeGold)}
		self.receivedAt = float(receivedAt)
		self.entries = []
		for row in rows:
			entryId, weekday, startMin, endMin, kind, value, titleTr, titleEn = row
			self.entries.append({
				"id": int(entryId), "weekday": int(weekday), "start": int(startMin), "end": int(endMin),
				"kind": int(kind), "value": int(value), "titleTr": titleTr, "titleEn": titleEn,
			})
		self.entries.sort(key=lambda e: (e["weekday"], e["start"]))

	def ServerLocal(self, now):
		"""(weekday 0=Monday, minute of day, second) on the server's clock at app time `now`."""
		elapsed = max(0, int(now - self.receivedAt))
		local = self.serverTime + self.utcOffsetMin * 60 + elapsed
		days = local // SECONDS_PER_DAY
		# 1 January 1970 was a Thursday (weekday 3 when Monday is 0).
		weekday = (days + 3) % 7
		secondOfDay = local % SECONDS_PER_DAY
		return int(weekday), int(secondOfDay // 60), int(secondOfDay % 60)

	def EntriesOn(self, weekday):
		return [e for e in self.entries if e["weekday"] == weekday]

	def Running(self, now):
		weekday, minute, _ = self.ServerLocal(now)
		return [e for e in self.entries if e["weekday"] == weekday and e["start"] <= minute < e["end"]]

	def Next(self, now):
		"""The next entry to start within the coming 7 days, with the minutes until it starts."""
		weekday, minute, _ = self.ServerLocal(now)
		best = None
		for e in self.entries:
			delta = (e["weekday"] - weekday) * 1440 + e["start"] - minute
			if delta <= 0:
				delta += 7 * 1440
			if best is None or delta < best[1]:
				best = (e, delta)
		return best

	def ActiveBonus(self, kind):
		return self.active.get(kind, 0)
