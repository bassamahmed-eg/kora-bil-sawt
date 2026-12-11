@echo off
setlocal
cd /d "%~dp0"
set "LOG=%~dp0start-log.txt"
set "PYW=%~dp0runtime\pythonw.exe"
set "GAME=%~dp0kora.py"
>>"%LOG%" echo [%DATE% %TIME%] launcher start in %~dp0
if not exist "%PYW%" goto nopy
if not exist "%GAME%" goto nogame
if not exist "%~dp0runtime\python312.zip" goto nolib
"%PYW%" "%GAME%" >>"%LOG%" 2>&1
if errorlevel 1 goto failed
exit /b 0

:nopy
>>"%LOG%" echo ERROR missing runtime\pythonw.exe
goto show

:nogame
>>"%LOG%" echo ERROR missing kora.py
goto show

:nolib
>>"%LOG%" echo ERROR missing runtime\python312.zip
goto show

:failed
>>"%LOG%" echo ERROR the game exited with an error, see the lines above
goto show

:show
start "" notepad "%LOG%"
exit /b 1
