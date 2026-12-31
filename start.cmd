@echo off
setlocal
cd /d "%~dp0"
if not exist config.py (
  echo [mtproxy] config.py not found.
  echo [mtproxy] Copy config.example.py to config.py and edit USERS / PORT / TLS_DOMAIN first.
  exit /b 1
)
if exist mtprotoproxy.exe (
  mtprotoproxy.exe config.py
) else (
  python mtprotoproxy.py config.py
)
