@echo off
setlocal
set "AI_ROOT=G:\work\Mentorship-codehub\VIDEOS\shared\ai-engine"
set "PYTHONUTF8=1"
set "PATH=%AI_ROOT%\whisper-cpp-cuda;%AI_ROOT%\venv\Scripts;%PATH%"
"%AI_ROOT%\venv\Scripts\python.exe" "G:\work\Mentorship-codehub\VIDEOS\shared\engine\transcribe_gpu.py" %*
exit /b %ERRORLEVEL%
