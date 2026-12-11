---
name: librosa
description: Analyze music and audio signals in Python with librosa (BPM, beat grid least-squares fitting, 3-band kick/snare/hihat onset detection, harmonic-percussive separation, chroma, MFCCs, mel spectrograms, and audio-to-video frame synchronization). Use when syncing animations (Remotion, Video ShotCraft, Lemo-Opuscar, Manim) to music beats, extracting stems/transients, or analyzing WAV/MP3 audio in Python.
---

# librosa Audio & Beat Analysis

`librosa` provides foundational DSP and Music Information Retrieval (MIR) primitives in Python.

## Execution Environment

Run scripts directly with the installed audio Python (`librosa` + `soundfile` + `scipy` + `numpy`) or `uv`:

```powershell
# Using installed audio environment (or librosa-py wrapper on PATH):
F:\work\.py-audio\.venv\Scripts\python.exe script.py audio.mp3

# Or portable via uv:
uv run --with librosa --with soundfile --with scipy script.py audio.mp3
```

---

## Core Workflows

### 1. Accurate Beat Grid (Least-Squares Linear Fit)

Do **not** blindly trust `beat_track`'s scalar `tempo` alone (it can drift ±2%). Fit `t_i = t0 + i * T` across the tracked beat timestamps, then check `0.5x` / `1x` / `2x` against low-band kick energy:

```python
import numpy as np
import librosa

y, sr = librosa.load("bgm.mp3", sr=None, mono=True)
tempo, beat_times = librosa.beat.beat_track(y=y, sr=sr, tightness=400, units="time")

i = np.arange(len(beat_times))
A = np.vstack([i, np.ones_like(i)]).T
(T, t0), *_ = np.linalg.lstsq(A, beat_times, rcond=None)
bpm = 60.0 / T
residual_ms = np.abs(beat_times - (t0 + i * T)).max() * 1000
print(f"BPM={bpm:.2f}  t0={t0:.4f}s  T={T:.5f}s  max_residual={residual_ms:.1f}ms")
```

Keep all calculations in floating-point **seconds** and convert `frame = round(t * fps)` only at final render/storyboard output.

### 2. Harmonic-Percussive Separation + 3-Band Drum Transients

Thick bass/vocals blur drum attacks. Separate percussion first with `librosa.effects.hpss(y)`, then isolate Kick (`40–160 Hz`), Snare (`150–500 Hz` / `1–3 kHz`), and Hi-Hat (`6–14 kHz`) envelopes via `scipy.signal.butter` + `librosa.onset.onset_strength`.

Run the bundled analyzer script for JSON beat/transient export:

```powershell
librosa-py "<skill-dir>/scripts/analyze_beats.py" track.mp3 --fps 30
```

### 3. Spectral Features, Chroma & Pitch

```python
S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
S_db = librosa.power_to_db(S, ref=np.max)
mfcc = librosa.feature.mfcc(S=S_db, n_mfcc=13)
chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
rms = librosa.feature.rms(y=y)[0]
```

### 4. Quick Checklist
- Convert stereo mixes to mono (`mono=True`) before beat/onset analysis, keeping native `sr=None` when frequency precision matters.
- Verify half-time / double-time ambiguity by scoring kick onset strength at `T` vs `2*T` vs `0.5*T`.
- Verify final rendered video audio cuts against expected beat timestamps with `ffmpeg` audio extraction.
