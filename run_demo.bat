@echo off
title VeriSight AI v2.2 - Forensic Platform
cd /d "%~dp0"

echo ======================================================================
echo           VeriSight AI v2.2 - Neural Forensic Platform
echo ======================================================================
echo Starting local engine on http://localhost:8000 and generating public HTTPS link...
echo.

if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe run_demo.py
) else (
    python run_demo.py
)

pause
