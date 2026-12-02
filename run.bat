@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="test" (
    python -m unittest discover -s tests -v
) else (
    python -m src.assembler %*
)
exit /b %errorlevel%
