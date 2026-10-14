@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Tek komut: sunucuyu durdur, derle, kopyala, quest derle, istemciyi paketle, yedek al ve eksik migration uygula.
python tools\dev\m2dev.py guncelle %*
pause
