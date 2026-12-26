@echo off
cd /d "%~dp0"
py -3.12 -c "import soundfile, vieneu, edge_tts"
if errorlevel 1 py -3.12 -m pip install vieneu edge-tts
py -3.12 doc_van_ban.py
pause
