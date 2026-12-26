@echo off
cd /d "%~dp0"
py -3.12 -c "import gradio, soundfile, vieneu, edge_tts" 2>nul
if errorlevel 1 py -3.12 -m pip install vieneu edge-tts
echo.
echo Gui cho ban dong "Ban cua chi mo", ten dang nhap va mat khau ben duoi.
echo Dung tat cua so nay khi ban dang dung.
echo.
py -3.12 web_doc.py
pause
