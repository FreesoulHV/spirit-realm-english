@echo off
rem Spirit Realm - display add-on: double-click to install (game closed).
rem Optional argument: the game folder, if Steam does not find it.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0SpiritRealmEN\install.ps1" %*
echo.
pause
