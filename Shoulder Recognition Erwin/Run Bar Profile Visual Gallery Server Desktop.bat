@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Start Bar Profile Visual Gallery.ps1" -PC Desktop %*
if errorlevel 1 pause
