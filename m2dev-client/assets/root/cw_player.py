import player

# Paragon Point Constants
PARAGON_POINT0 = 0
PARAGON_POINT1 = 1
PARAGON_POINT2 = 2
PARAGON_POINT3 = 3
PARAGON_POINT4 = 4
PARAGON_POINT5 = 5
PARAGON_POINT6 = 6
PARAGON_POINT7 = 7
PARAGON_POINT8 = 8
PARAGON_POINT9 = 9
PARAGON_POINT10 = 10
PARAGON_POINT11 = 11
PARAGON_POINT12 = 12
PARAGON_POINT13 = 13
PARAGON_POINT14 = 14
PARAGON_POINT15 = 15

PARAGON_SKILL_POINT0 = 100
PARAGON_SKILL_POINT1 = 101
PARAGON_SKILL_POINT2 = 102
PARAGON_SKILL_POINT3 = 103
PARAGON_RESET_POINT = 200

# Cache for Paragon points
_paragon_points = {i: 0 for i in range(16)}
_paragon_skills = {100: 5, 101: 5, 102: 5, 103: 5, 200: 0}

def GetStatus(point_id):
	if point_id in _paragon_skills:
		return _paragon_skills[point_id]
	if point_id in _paragon_points:
		return _paragon_points[point_id]
	try:
		return player.GetStatus(point_id)
	except:
		return 0

def GetRune(rune_id):
	return (0, 0, 0)

# Loot filter state
_loot_filters = []

def ClearLootFilter():
	global _loot_filters
	_loot_filters = []

def AppendLootFilter(attr, min_val, max_val):
	_loot_filters.append((attr, min_val, max_val))

def LootFilterPacket():
	pass

# Forward everything from standard player module
for _attr in dir(player):
	if not _attr.startswith("__") and _attr not in globals():
		try:
			globals()[_attr] = getattr(player, _attr)
		except:
			pass
