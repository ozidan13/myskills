<#
.SYNOPSIS
    Portable 1-command Windows NVIDIA GPU AI Audio Studio bootstrapper.
    Installs uv, whisper.cpp CUDA 12.4 + ggml-large-v3-turbo-q5_0.bin,
    IAHispano/Applio, and a self-contained Python 3.12 CUDA 12.8 venv
    entirely under <RootDir>\shared\ai-engine with ZERO C: drive bloat.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File shared/engine/setup_ai_studio.ps1 -RootDir G:\work\Mentorship-codehub\VIDEOS
#>
[CmdletBinding()]
param(
    [string]$RootDir = "",
    [switch]$DownloadApplioPrereqs
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($RootDir)) {
    $RootDir = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
} else {
    if (-not (Test-Path $RootDir)) {
        New-Item -ItemType Directory -Path $RootDir -Force | Out-Null
    }
    $RootDir = (Resolve-Path $RootDir).Path
}

$AI_ROOT      = Join-Path $RootDir "shared\ai-engine"
$TOOLS_DIR    = Join-Path $AI_ROOT "tools"
$UV_CACHE     = Join-Path $AI_ROOT "uv_cache"
$PY_DIR       = Join-Path $AI_ROOT "python"
$HF_CACHE     = Join-Path $AI_ROOT "hf_cache"
$TORCH_CACHE  = Join-Path $AI_ROOT "torch_cache"
$TMP_DIR      = Join-Path $AI_ROOT "tmp"
$WHISPER_DIR  = Join-Path $AI_ROOT "whisper-cpp-cuda"
$APPLIO_DIR   = Join-Path $AI_ROOT "applio"
$APPLIO_CFG   = Join-Path $AI_ROOT "applio_config"
$VENV_DIR     = Join-Path $AI_ROOT "venv"
$MODELS_DIR   = Join-Path $RootDir "shared\models"
$VOICES_DIR   = Join-Path $RootDir "shared\voices"

$UV_EXE       = Join-Path $TOOLS_DIR "uv.exe"
$PY_EXE       = Join-Path $VENV_DIR "Scripts\python.exe"
$WHISPER_BIN  = Join-Path $MODELS_DIR "ggml-large-v3-turbo-q5_0.bin"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Local GPU Audio AI Studio Bootstrap" -ForegroundColor Cyan
Write-Host " RootDir : $RootDir" -ForegroundColor Cyan
Write-Host " AI_ROOT : $AI_ROOT" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# 1. Create folder structure and redirect ALL caches off C:
Write-Host "`n[1/6] Creating directory tree & redirecting caches to $AI_ROOT ..." -ForegroundColor Yellow
$dirs = @(
    $AI_ROOT, $TOOLS_DIR, $UV_CACHE, (Join-Path $UV_CACHE "pip"),
    $PY_DIR, $HF_CACHE, (Join-Path $HF_CACHE "hub"),
    $TORCH_CACHE, $TMP_DIR, $WHISPER_DIR, $APPLIO_CFG,
    $MODELS_DIR, $VOICES_DIR
)
foreach ($d in $dirs) {
    if (-not (Test-Path $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
    }
}

$env:UV_CACHE_DIR          = $UV_CACHE
$env:UV_PYTHON_INSTALL_DIR = $PY_DIR
$env:UV_LINK_MODE          = "hardlink"
$env:HF_HOME               = $HF_CACHE
$env:HUGGINGFACE_HUB_CACHE = Join-Path $HF_CACHE "hub"
$env:TORCH_HOME            = $TORCH_CACHE
$env:PIP_CACHE_DIR         = Join-Path $UV_CACHE "pip"
$env:TMP                   = $TMP_DIR
$env:TEMP                  = $TMP_DIR
$env:APPLIO_CONFIG_DIR     = $APPLIO_CFG
$env:APPLIO_LOGS_DIR       = Join-Path $APPLIO_DIR "logs"
$env:PYTHONUTF8            = "1"

function Invoke-CurlDownload {
    param(
        [Parameter(Mandatory = $true)][string]$Url,
        [Parameter(Mandatory = $true)][string]$OutFile
    )
    $partFile = "$OutFile.part"
    if (Test-Path $partFile) { Remove-Item $partFile -Force -ErrorAction SilentlyContinue }
    Write-Host "      Downloading: $Url" -ForegroundColor DarkGray
    & curl.exe -fL --ssl-no-revoke --retry 3 --retry-delay 2 -o $partFile $Url
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $partFile)) {
        throw "curl.exe failed ($LASTEXITCODE) downloading $Url"
    }
    Move-Item -Path $partFile -Destination $OutFile -Force
}

# 2. Download uv if missing
Write-Host "`n[2/6] Checking uv package manager ..." -ForegroundColor Yellow
if (-not (Test-Path $UV_EXE)) {
    $uvZip = Join-Path $TMP_DIR "uv-x86_64-pc-windows-msvc.zip"
    Invoke-CurlDownload -Url "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip" -OutFile $uvZip
    Expand-Archive -Path $uvZip -DestinationPath $TOOLS_DIR -Force
    Remove-Item $uvZip -Force -ErrorAction SilentlyContinue
    if (-not (Test-Path $UV_EXE)) {
        $foundUv = Get-ChildItem -Path $TOOLS_DIR -Recurse -Filter "uv.exe" | Select-Object -First 1
        if ($foundUv) {
            Copy-Item (Join-Path $foundUv.DirectoryName "*.exe") $TOOLS_DIR -Force
        }
    }
    if (-not (Test-Path $UV_EXE)) {
        throw "uv.exe could not be located after extraction under $TOOLS_DIR"
    }
    Write-Host "      Installed uv: $UV_EXE" -ForegroundColor Green
} else {
    Write-Host "      Already present: $UV_EXE" -ForegroundColor Green
}

# 3. Download Whisper GGML model if missing
Write-Host "`n[3/6] Checking Whisper model (ggml-large-v3-turbo-q5_0.bin) ..." -ForegroundColor Yellow
if (-not (Test-Path $WHISPER_BIN) -or ((Get-Item $WHISPER_BIN).Length -lt 100MB)) {
    Invoke-CurlDownload `
        -Url "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin" `
        -OutFile $WHISPER_BIN
    Write-Host "      Downloaded model: $WHISPER_BIN" -ForegroundColor Green
} else {
    $mb = [math]::Round((Get-Item $WHISPER_BIN).Length / 1MB, 1)
    Write-Host "      Already present: $WHISPER_BIN ($mb MB)" -ForegroundColor Green
}

# 4. Download whisper.cpp Windows CUDA 12.4 release if missing
Write-Host "`n[4/6] Checking whisper.cpp Windows CUDA 12.4 release ..." -ForegroundColor Yellow
$whisperCli = Get-ChildItem -Path $WHISPER_DIR -Recurse -Filter "whisper-cli.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $whisperCli) {
    $assetUrls = @()
    try {
        $relJson = & curl.exe -fsSL --ssl-no-revoke -H "User-Agent: ai-studio-bootstrap" "https://api.github.com/repos/ggml-org/whisper.cpp/releases/latest"
        if ($LASTEXITCODE -eq 0 -and $relJson) {
            $rel = $relJson | ConvertFrom-Json
            $binAsset = $rel.assets | Where-Object { $_.name -match "whisper-cublas-12\.4.*x64\.zip$" } | Select-Object -First 1
            $cuAsset  = $rel.assets | Where-Object { $_.name -match "^cublas-12\.4.*x64\.zip$" } | Select-Object -First 1
            if ($binAsset) { $assetUrls += $binAsset.browser_download_url }
            if ($cuAsset)  { $assetUrls += $cuAsset.browser_download_url }
        }
    } catch {
        Write-Host "      GitHub API lookup skipped ($($_.Exception.Message)); using direct release URLs." -ForegroundColor DarkYellow
    }

    if ($assetUrls.Count -eq 0) {
        $assetUrls = @(
            "https://github.com/ggml-org/whisper.cpp/releases/latest/download/whisper-cublas-12.4.0-bin-x64.zip",
            "https://github.com/ggml-org/whisper.cpp/releases/latest/download/cublas-12.4.0-x64.zip"
        )
    }

    foreach ($u in $assetUrls) {
        $zipName = Split-Path $u -Leaf
        $zipPath = Join-Path $TMP_DIR $zipName
        try {
            Invoke-CurlDownload -Url $u -OutFile $zipPath
            Expand-Archive -Path $zipPath -DestinationPath $WHISPER_DIR -Force
            Remove-Item $zipPath -Force -ErrorAction SilentlyContinue
        } catch {
            if ($zipName -match "^cublas-") {
                Write-Host "      Optional cuBLAS bundle unavailable ($zipName); continuing." -ForegroundColor DarkYellow
            } else {
                throw
            }
        }
    }
    $whisperCli = Get-ChildItem -Path $WHISPER_DIR -Recurse -Filter "whisper-cli.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $whisperCli) {
        throw "whisper-cli.exe not found after extracting whisper.cpp under $WHISPER_DIR"
    }
    Write-Host "      Installed whisper.cpp CUDA: $($whisperCli.FullName)" -ForegroundColor Green
} else {
    Write-Host "      Already present: $($whisperCli.FullName)" -ForegroundColor Green
}

# 5. Download IAHispano/Applio + create Python 3.12 venv + install requirements-engine.txt
Write-Host "`n[5/6] Setting up IAHispano/Applio & Python 3.12 CUDA 12.8 venv ..." -ForegroundColor Yellow
if (-not (Test-Path (Join-Path $APPLIO_DIR "core.py"))) {
    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if ($gitCmd) {
        Write-Host "      Cloning IAHispano/Applio via git ..." -ForegroundColor DarkGray
        & git clone --depth 1 "https://github.com/IAHispano/Applio.git" $APPLIO_DIR
        if ($LASTEXITCODE -ne 0) { throw "git clone IAHispano/Applio failed ($LASTEXITCODE)" }
    } else {
        Write-Host "      git not found; downloading Applio main.zip via curl ..." -ForegroundColor DarkGray
        $appZip = Join-Path $TMP_DIR "Applio-main.zip"
        $appExtract = Join-Path $TMP_DIR "applio_extract"
        if (Test-Path $appExtract) { Remove-Item $appExtract -Recurse -Force }
        Invoke-CurlDownload -Url "https://github.com/IAHispano/Applio/archive/refs/heads/main.zip" -OutFile $appZip
        Expand-Archive -Path $appZip -DestinationPath $appExtract -Force
        $inner = Get-ChildItem -Path $appExtract -Directory | Select-Object -First 1
        if (-not $inner) { throw "Failed to locate extracted Applio directory." }
        if (Test-Path $APPLIO_DIR) { Remove-Item $APPLIO_DIR -Recurse -Force }
        Move-Item -Path $inner.FullName -Destination $APPLIO_DIR
        Remove-Item $appZip -Force -ErrorAction SilentlyContinue
        Remove-Item $appExtract -Recurse -Force -ErrorAction SilentlyContinue
    }
    Write-Host "      Applio ready: $APPLIO_DIR" -ForegroundColor Green
} else {
    Write-Host "      Already present: $APPLIO_DIR" -ForegroundColor Green
}

Write-Host "      Ensuring Python 3.12 via uv ..." -ForegroundColor DarkGray
& $UV_EXE python install 3.12
if ($LASTEXITCODE -ne 0) { throw "uv python install 3.12 failed ($LASTEXITCODE)" }

if (-not (Test-Path $PY_EXE)) {
    Write-Host "      Creating venv at $VENV_DIR ..." -ForegroundColor DarkGray
    & $UV_EXE venv --python 3.12 $VENV_DIR
    if ($LASTEXITCODE -ne 0) { throw "uv venv creation failed ($LASTEXITCODE)" }
}

$reqEngine = Join-Path $APPLIO_DIR "requirements-engine.txt"
if (-not (Test-Path $reqEngine)) {
    throw "requirements-engine.txt not found at $reqEngine"
}

Write-Host "      Installing requirements-engine.txt (PyTorch CUDA 12.8) ..." -ForegroundColor DarkGray
& $UV_EXE pip install --python $PY_EXE -r $reqEngine `
    --extra-index-url "https://download.pytorch.org/whl/cu128" `
    --index-strategy unsafe-best-match
if ($LASTEXITCODE -ne 0) {
    throw "uv pip install requirements-engine.txt failed ($LASTEXITCODE)"
}

if ($DownloadApplioPrereqs) {
    Write-Host "      Downloading Applio pretraineds & embedder models ..." -ForegroundColor DarkGray
    Push-Location $APPLIO_DIR
    try {
        & $PY_EXE (Join-Path $APPLIO_DIR "core.py") prerequisites
        if ($LASTEXITCODE -ne 0) { throw "Applio prerequisites failed ($LASTEXITCODE)" }
    } finally {
        Pop-Location
    }
}

# 6. Verify PyTorch CUDA + whisper-cli.exe
Write-Host "`n[6/6] Verifying GPU stack (PyTorch CUDA + whisper-cli.exe) ..." -ForegroundColor Yellow

$cudaDirs = @(
    $TOOLS_DIR,
    (Join-Path $VENV_DIR "Scripts"),
    (Join-Path $VENV_DIR "Lib\site-packages\torch\lib"),
    (Join-Path $VENV_DIR "Lib\site-packages\nvidia\cublas\bin"),
    (Join-Path $VENV_DIR "Lib\site-packages\nvidia\cudnn\bin"),
    (Join-Path $VENV_DIR "Lib\site-packages\nvidia\cuda_runtime\bin"),
    (Join-Path $VENV_DIR "Lib\site-packages\nvidia\cufft\bin"),
    $whisperCli.DirectoryName
) | Where-Object { Test-Path $_ }
$env:Path = ($cudaDirs -join ";") + ";" + $env:Path

$pyCheck = @"
import sys, torch
avail = torch.cuda.is_available()
print(f"PyTorch      : {torch.__version__} (CUDA build: {torch.version.cuda})")
print(f"CUDA avail   : {avail}")
if avail:
    props = torch.cuda.get_device_properties(0)
    print(f"GPU          : {props.name} ({props.total_memory / (1024**3):.2f} GiB VRAM)")
else:
    sys.exit(2)
"@
& $PY_EXE -c $pyCheck
if ($LASTEXITCODE -ne 0) {
    throw "PyTorch CUDA verification failed (exit code $LASTEXITCODE). Check NVIDIA driver / GPU."
}

$wOut = & $whisperCli.FullName --help 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "whisper-cli.exe --help failed (exit code $LASTEXITCODE): $wOut"
}
Write-Host "whisper-cli  : OK ($($whisperCli.FullName))" -ForegroundColor Green

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host " AI Audio Studio Bootstrap COMPLETE!" -ForegroundColor Green
Write-Host " Transcribe  : shared\engine\transcribe_gpu.cmd <media>" -ForegroundColor Green
Write-Host " Clone Voice : shared\engine\clone_voice.cmd --source <media>" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
