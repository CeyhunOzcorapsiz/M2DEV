@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem Sunucu çekirdeklerini kapatır. MariaDB açık kalır.
python tools\dev\m2dev.py durdur
pause
