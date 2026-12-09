# One-Command Multi-Voice Trainer for Applio RVC v2 (8 GB VRAM Safe, Zero C: Bloat)
# Example:
#   powershell -ExecutionPolicy Bypass -File shared\engine\train_voice_twin.ps1 -VoiceName ahmed -Primary raw\ahmed_vid.mp4
param(
    [Parameter(Mandatory = $true)]
    [string]$VoiceName,
    [Parameter(Mandatory = $true)]
    [string]$Primary,
    [string]$Secondary = "",
    [string]$RootDir = "G:\work\Mentorship-codehub\VIDEOS",
    [int]$SampleRate = 40000,
    [int]$Epochs = 150,
    [int]$BatchSize = 4,
    [double]$TargetMinutes = 13.5,
    [switch]$KeepTrainingLogs
)

$ErrorActionPreference = "Continue"
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

$voice = $VoiceName.Trim().ToLower() -replace "\s+", "_"
$modelName = "${voice}_rvc_v2"
$aiRoot = Join-Path $RootDir "shared\ai-engine"
$applioDir = Join-Path $aiRoot "applio"
$py = Join-Path $aiRoot "venv\Scripts\python.exe"
$voicesDir = Join-Path $RootDir "shared\voices"
$datasetDir = Join-Path $voicesDir "${voice}_dataset"
$exportDir = Join-Path $voicesDir $modelName

if (-not (Test-Path $py)) {
    Write-Error "AI Python venv not found at $py. Run shared\engine\setup_ai_studio.ps1 first."
    exit 1
}

$env:HF_HOME = Join-Path $aiRoot "hf_cache"
$env:HUGGINGFACE_HUB_CACHE = Join-Path $aiRoot "hf_cache\hub"
$env:TORCH_HOME = Join-Path $aiRoot "torch_cache"
$env:TMP = Join-Path $aiRoot "tmp"
$env:TEMP = Join-Path $aiRoot "tmp"
$env:APPLIO_CONFIG_DIR = Join-Path $aiRoot "applio_config"
$env:APPLIO_LOGS_DIR = Join-Path $applioDir "logs"
$env:PYTHONUTF8 = "1"

New-Item -ItemType Directory -Force -Path $env:APPLIO_CONFIG_DIR,$env:APPLIO_LOGS_DIR,$exportDir | Out-Null

Write-Output "=== [1/4] CURATING CLEAN ZERO-AFFTDN DATASET FOR '$voice' ==="
$prepArgs = @(
    (Join-Path $RootDir "shared\engine\prepare_voice_dataset.py"),
    "--voice-name", $voice,
    "--root", $RootDir,
    "--primary", $Primary,
    "--sr", "$SampleRate",
    "--target-minutes", "$TargetMinutes"
)
if ($Secondary -ne "") { $prepArgs += @("--secondary", $Secondary) }
& $py @prepArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Push-Location $applioDir
try {
    Write-Output "=== [2/4] PREPROCESS ($SampleRate Hz) ==="
    & $py core.py preprocess --model-name $modelName --dataset-path $datasetDir --sample-rate $SampleRate --cpu-cores 4 --cut-preprocess Automatic
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Output "=== [3/4] EXTRACT RMVPE PITCH + CONTENTVEC EMBEDDINGS (GPU 0) ==="
    & $py core.py extract --model-name $modelName --sample-rate $SampleRate --f0-method rmvpe --cpu-cores 4 --gpu 0 --embedder-model contentvec
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Output "=== [4/4] TRAIN RVC v2 ($Epochs epochs, batch $BatchSize, GPU 0) + BUILD FAISS INDEX ==="
    & $py core.py train --model-name $modelName --save-every-epoch 25 --total-epoch $Epochs --sample-rate $SampleRate --batch-size $BatchSize --gpu 0 --pretrained --save-only-latest --save-every-weights --index-algorithm Auto
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

$logDir = Join-Path $applioDir "logs\$modelName"
$pth = Get-ChildItem $logDir -Filter "${modelName}_*e_*s.pth" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$idx = Get-ChildItem $logDir -Filter "*.index" | Sort-Object LastWriteTime -Descending | Select-Object -First 1

if (-not $pth) {
    Write-Error "No trained .pth generator weight found in $logDir"
    exit 1
}

Copy-Item $pth.FullName (Join-Path $exportDir "${voice}.pth") -Force
if ($idx) { Copy-Item $idx.FullName (Join-Path $exportDir "${voice}.index") -Force }

if (-not $KeepTrainingLogs) {
    Remove-Item (Join-Path $logDir "D_*.pth") -Force -ErrorAction SilentlyContinue
    Remove-Item (Join-Path $logDir "G_*.pth") -Force -ErrorAction SilentlyContinue
}

Write-Output "`n=== VOICE TWIN READY: '$voice' ==="
Get-ChildItem $exportDir | Select-Object Name,@{N='MB';E={[math]::Round($_.Length/1MB,2)}} | Format-Table -AutoSize
Write-Output "Use immediately with: shared\engine\clone_voice.cmd --voice $voice --source raw\your_audio.mp3"
