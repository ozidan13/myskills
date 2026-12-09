@echo off
setlocal
for %%I in ("%~dp0..\..") do set "VIDEOS_ROOT=%%~fI"
set "AI_ROOT=%VIDEOS_ROOT%\shared\ai-engine"
set "HF_HOME=%AI_ROOT%\hf_cache"
set "HUGGINGFACE_HUB_CACHE=%AI_ROOT%\hf_cache\hub"
set "TORCH_HOME=%AI_ROOT%\torch_cache"
set "UV_CACHE_DIR=%AI_ROOT%\uv_cache"
set "UV_PYTHON_INSTALL_DIR=%AI_ROOT%\python"
set "TMP=%AI_ROOT%\tmp"
set "TEMP=%AI_ROOT%\tmp"
set "APPLIO_CONFIG_DIR=%AI_ROOT%\applio_config"
set "APPLIO_LOGS_DIR=%AI_ROOT%\applio\logs"
set "PYTHONUTF8=1"

set "CUDA_PATHS=%AI_ROOT%\tools;%AI_ROOT%\venv\Scripts;%AI_ROOT%\venv\Lib\site-packages\torch\lib;%AI_ROOT%\venv\Lib\site-packages\nvidia\cublas\bin;%AI_ROOT%\venv\Lib\site-packages\nvidia\cudnn\bin;%AI_ROOT%\venv\Lib\site-packages\nvidia\cuda_runtime\bin;%AI_ROOT%\venv\Lib\site-packages\nvidia\cufft\bin"
set "PATH=%CUDA_PATHS%;%PATH%"

"%AI_ROOT%\venv\Scripts\python.exe" "%~dp0clone_voice.py" %*
exit /b %ERRORLEVEL%
