@echo off
cd /d "%~dp0"
rem Skip WindowsApps python stubs (they only open the Microsoft Store).
set "PYW="
for /f "delims=" %%i in ('where pythonw 2^>nul') do (
  if not defined PYW (
    echo %%i | findstr /i /c:"WindowsApps" >nul
    if errorlevel 1 set "PYW=%%i"
  )
)
if defined PYW (
  start "" "%PYW%" main.py
  goto :eof
)
set "PY="
for /f "delims=" %%i in ('where python 2^>nul') do (
  if not defined PY (
    echo %%i | findstr /i /c:"WindowsApps" >nul
    if errorlevel 1 set "PY=%%i"
  )
)
if defined PY (
  start "" "%PY%" main.py
) else (
  start "" python main.py
)
