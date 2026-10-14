@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Hiçbir şeyi değiştirmez: DB, migration, binary, quest ve paket durumunu gösterir.
python tools\dev\m2dev.py durum
pause
