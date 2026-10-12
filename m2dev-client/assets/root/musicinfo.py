METIN2THEMA = "M2BG.mp3"

loginMusic="login_window.mp3"
createMusic="characterselect.mp3"
selectMusic="characterselect.mp3"
fieldMusic=METIN2THEMA

def SaveLastPlayFieldMusic():
	global fieldMusic
	import app
	if getattr(app, "ENABLE_MODERN_UI", False):
		import os
		temporary = "BGM/lastplay.inf.%d.tmp" % os.getpid()
		try:
			with open(temporary, "w", encoding="utf-8") as lastPlayFile:
				lastPlayFile.write(fieldMusic)
				lastPlayFile.flush()
				os.fsync(lastPlayFile.fileno())
			os.replace(temporary, "BGM/lastplay.inf")
			return True
		except OSError:
			try:
				os.remove(temporary)
			except OSError:
				pass
			return False

	try:
		with open("BGM/lastplay.inf", "w") as lastPlayFile:
			lastPlayFile.write(fieldMusic)
	except IOError:
		return


def LoadLastPlayFieldMusic():
	global fieldMusic
	import app

	try:
		with open("BGM/lastplay.inf", "r", encoding="utf-8" if getattr(app, "ENABLE_MODERN_UI", False) else None) as lastPlayFile:
			fieldMusic=lastPlayFile.read()
	except (IOError, UnicodeError):
		return


