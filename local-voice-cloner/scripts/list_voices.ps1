# List all trained local RVC v2 voices & F0 profiles available in shared/voices/
param([string]$RootDir = "G:\work\Mentorship-codehub\VIDEOS")

$voicesDir = Join-Path $RootDir "shared\voices"
if (-not (Test-Path $voicesDir)) {
    Write-Output "No voices directory found at $voicesDir"
    exit 0
}

Write-Output "=== TRAINED LOCAL VOICE TWINS ($voicesDir) ==="
$found = 0
Get-ChildItem $voicesDir -Directory | Where-Object { $_.Name -notlike "*_dataset" } | ForEach-Object {
    $pth = Get-ChildItem $_.FullName -Filter "*.pth" | Select-Object -First 1
    if ($pth) {
        $found++
        $idx = Get-ChildItem $_.FullName -Filter "*.index" | Select-Object -First 1
        $shortName = $_.Name -replace "_rvc_v2$", ""
        $f0File = Join-Path $voicesDir "${shortName}_f0_profile.json"
        $f0Str = "N/A"
        if (Test-Path $f0File) {
            $json = Get-Content $f0File -Raw | ConvertFrom-Json
            $f0Str = "$($json.median_f0_hz) Hz"
        }
        [pscustomobject]@{
            Voice      = $shortName
            Folder     = $_.Name
            Model_MB   = [math]::Round($pth.Length / 1MB, 1)
            Index_MB   = if ($idx) { [math]::Round($idx.Length / 1MB, 1) } else { 0 }
            Median_F0  = $f0Str
            Portable   = $_.FullName
        }
    }
} | Format-Table -AutoSize

if ($found -eq 0) {
    Write-Output "No trained .pth voice twins found yet. Train one with shared\engine\train_voice_twin.ps1"
}
