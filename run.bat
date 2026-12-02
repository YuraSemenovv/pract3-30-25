@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="test" goto tests
if "%~1"=="vm" goto vm
if "%~1"=="asm" goto asm
echo Usage: run.bat test ^| asm SOURCE OUTPUT [--test] ^| vm BINARY DUMP START END
exit /b 2
:tests
python -m unittest discover -s tests -v
exit /b %errorlevel%
:vm
python -m src.interpreter %2 %3 %4 %5
exit /b %errorlevel%
:asm
python -m src.assembler %2 %3 %4
exit /b %errorlevel%
