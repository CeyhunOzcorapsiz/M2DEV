@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Tek tık: gerekiyorsa derler/günceller, DB değişikliği varsa önce yedek alıp onay ister,
rem sunucuyu açar, hazır olmasını bekler ve oyunu başlatır.
python tools\dev\m2dev.py oyna %*
if errorlevel 1 pause
