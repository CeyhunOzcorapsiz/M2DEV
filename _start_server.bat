@echo off
rem Ensure MariaDB 13 is running on port 3306 before starting the server cores
powershell -Command "if (-not (Get-NetTCPConnection -LocalPort 3306 -ErrorAction SilentlyContinue)) { Start-Process -FilePath 'C:\Program Files\MariaDB 13.0\bin\mariadbd.exe' -ArgumentList '--datadir=\"C:/Program Files/MariaDB 13.0/data\" --port=3306 --console' -WindowStyle Hidden; Start-Sleep -Seconds 3 }"
cd /d "%~dp0m2dev-server"
python start.py 1
pause
