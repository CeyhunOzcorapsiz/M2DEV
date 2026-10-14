@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem MariaDB kapalıysa açar; eksik migration veya eski binary varsa başlatmaz ve _guncelle.bat ister.
python tools\dev\m2dev.py baslat
pause
