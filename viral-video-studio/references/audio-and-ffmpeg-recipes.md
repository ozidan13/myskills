# Audio Mastering & Windows FFmpeg Production Recipes

Battle-tested recipes verified on Windows + FFmpeg + NVIDIA RTX (`h264_nvenc`).

---

## 1. Original-Voice Audio Restoration Chain (Zero `afftdn`)

**Why no `afftdn`?** FFmpeg's spectral denoiser (`afftdn`) aggressively smears vocal harmonics and makes natural human voices sound watery, hollow, and robotic. Heavy stacked EQ and re-encoding already-compressed audio compound the damage.

Always extract audio directly from the **raw source video** using this transparent broadcast polish chain:

```text
highpass=f=65,equalizer=f=240:t=q:w=1.2:g=-1.0,equalizer=f=3200:t=q:w=1.2:g=1.2,acompressor=threshold=-20dB:ratio=2.0:attack=15:release=120:makeup=1,loudnorm=I=-15:TP=-1.2:LRA=11,alimiter=limit=0.88:level=disabled:attack=5:release=50
```

- `highpass=f=65`: Removes desk/AC sub-rumble without thinning male vocals.
- `equalizer=f=240:g=-1.0`: Gentle `-1 dB` warmth cleanup (never `-3 dB` or harsh notches).
- `equalizer=f=3200:g=1.2`: Subtle `+1.2 dB` speech clarity/intelligibility boost.
- `acompressor=ratio=2.0`: Smooth volume leveling across quiet and loud sections without pumping.
- `loudnorm=I=-15:TP=-1.2:LRA=11`: Broadcast/YouTube/Reels consistent loudness target.
- `alimiter=limit=0.88:level=disabled`: Hard true-peak ceiling at `-1.1 dB`. **Critical**: always set `level=disabled`, otherwise `alimiter` adds auto-makeup gain and causes `0 dB` clipping!
- Always wrap speech cuts with `afade=t=in:st=0:d=0.025` and `afade=t=out:st=<dur-0.03>:d=0.03` to prevent cut clicks.
- Encode AAC at `256k`, `44100 Hz`, stereo (`-ar 44100 -ac 2`).

### Mixing Subtle SFX Under Voice
Keep voice 100% dominant by mixing SFX at `volume=0.18`–`0.24` (`-14` to `-18 dB` below voice) with `amix=...:duration=first:normalize=0`, followed by `alimiter=limit=0.88:level=disabled`.

---

## 2. Clean Rounded Logo Badge (`logo.png`) + Persistence Fix

Create a clean rounded white-pill PNG with transparent corners once per project:

```bash
# 96x96 badge for 16:9 Master (116x116 for 9:16 Shorts)
ffmpeg -y -v error -i logo.png \
  -vf "scale=84:84:force_original_aspect_ratio=decrease,pad=96:96:(ow-iw)/2:(oh-ih)/2:white,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lte(pow(max(0,abs(X-48)-30),2)+pow(max(0,abs(Y-48)-30),2),324),232,0)'" \
  logo_badge_master.png
```

**Critical FFmpeg Overlay Gotcha**: When overlaying a single static PNG onto a video, **always pass `-loop 1 -i logo_badge.png` and `overlay=...:shortest=1`**. Without `-loop 1`, FFmpeg drops the PNG overlay late in long videos or concat streams.

---

## 3. Windows FFmpeg, PowerShell & `libass` Gotchas

1. **Refresh PATH in PowerShell sessions**:
   ```powershell
   $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
   ```
2. **Avoid PowerShell false exit-code 1 on `ffmpeg` stderr**: Run via Node `execFileSync('ffmpeg', args)` (best — zero shell quoting bugs!) or `cmd /c "ffmpeg ... 2>nul"`.
3. **ASS subtitle paths on Windows**: Drive colons (`g:\...`) break FFmpeg's `ass=` filter parser. Always set `{ cwd: workDir }` in `execFileSync` and pass **relative forward-slash paths**:
   ```text
   ass=v2/subs/short_01.ass:fontsdir=fonts
   ```
4. **`drawtext` Fontconfig error on Windows**: Always specify explicit relative `fontfile=fonts/Cairo-Bold.ttf` with `cwd: workDir`; never omit `fontfile=`.
5. **Arabic + English Bilingual RTL in `libass`**: `libass` defaults to LTR base paragraph direction, flipping `!`, `؟`, `:`, and mixed English tech terms (`Node.js`, `React`). Wrap every Arabic or mixed Arabic+English ASS `Dialogue` string in Unicode Right-to-Left Embedding:
   ```js
   const rtl = (s) => `\u202B${s}\u202C`;
   ```
6. **Concat SAR mismatch**: Always normalize every visual clip with `fps=30,setsar=1,format=yuv420p` before lossless `-f concat -c copy`.
7. **Screen Capture Hygiene**:
   - Crop top Chrome tabs/bookmarks (`y=110`) and bottom Windows taskbar (`h=922` out of `1080`) and upscale cleanly to `1920x1080`.
   - Cover bottom-right "Activate Windows" watermark cleanly with `drawbox=x=1560:y=990:w=360:h=90:color=0x0b101d@0.94:t=fill`.
   - Add dynamic punch-in zoom presets (`crop=1720:900:100:115,scale=1920:1080` and `crop=1620:850:150:120,scale=1920:1080`) on important slides/UI walkthrough moments to keep visual energy alive.

---

## 4. Fast GPU Encoding Architecture (`h264_nvenc`)

- **Pre-normalize once**: Convert all B-roll, 3D scenes, and memes once into a unified `1920x1080 @ 30fps` NVENC cache (`-c:v h264_nvenc -preset p4 -cq 18 -r 30 -pix_fmt yuv420p`).
- **Chapter-by-chapter assembly**: Render the Master one chapter at a time (each chapter finishes in 10–40s on RTX GPU), delete per-chapter temp chunks immediately after each chapter finishes, then assemble the entire Master instantaneously via `-f concat -safe 0 -i list.txt -c copy -movflags +faststart`.
- **Fallback**: If no NVIDIA GPU is detected (`ffmpeg -encoders` lacks `h264_nvenc`), substitute `-c:v libx264 -preset fast -crf 19`.
