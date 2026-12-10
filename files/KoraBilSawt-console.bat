@echo off
setlocal
cd /d "%~dp0"
set "LOG=%~dp0start-log.txt"
set "PY=%~dp0runtime\python.exe"
set "GAME=%~dp0kora.py"
echo [%DATE% %TIME%] console launcher in %~dp0
if not exist "%PY%" goto nopy
if not exist "%GAME%" goto nogame
echo.
echo Running the checks...
"%PY%" "%GAME%" --diag
echo.
echo Starting the game. Leave this window open.
"%PY%" "%GAME%"
echo.
echo The game exited. If something went wrong, the reason is above and in start-log.txt
pause
exit /b 0

:nopy
echo ERROR: runtime\python.exe is missing.
pause
exit /b 1

:nogame
echo ERROR: kora.py is missing.
pause
exit /b 1
