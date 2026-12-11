"""Analyze BPM, least-squares beat grid phase, and 3-band drum transients."""

import argparse
import json
import numpy as np
import librosa
from scipy.signal import butter, sosfilt


def band_onset_strength(y: np.ndarray, sr: int, lo_hz: float, hi_hz: float):
    nyq = sr * 0.5
    hi = min(hi_hz, nyq * 0.95)
    if lo_hz >= hi:
        env = librosa.onset.onset_strength(y=y, sr=sr)
    else:
        sos = butter(4, [lo_hz, hi], btype="bandpass", fs=sr, output="sos")
        filtered = sosfilt(sos, y)
        env = librosa.onset.onset_strength(y=filtered, sr=sr)
    times = librosa.times_like(env, sr=sr)
    return env, times


def analyze(audio_path: str, fps: float = 30.0) -> dict:
    y, sr = librosa.load(audio_path, sr=None, mono=True)
    _, y_perc = librosa.effects.hpss(y)
    duration = float(librosa.get_duration(y=y, sr=sr))

    tempo_raw, beats = librosa.beat.beat_track(y=y_perc, sr=sr, tightness=400, units="time")
    if len(beats) >= 2:
        idx = np.arange(len(beats))
        A = np.vstack([idx, np.ones_like(idx)]).T
        (period_s, t0_s), *_ = np.linalg.lstsq(A, beats, rcond=None)
        residual_ms = float(np.abs(beats - (t0_s + idx * period_s)).max() * 1000.0)
        bpm = float(60.0 / period_s) if period_s > 0 else float(np.atleast_1d(tempo_raw)[0])
    else:
        period_s = 0.5
        t0_s = 0.0
        residual_ms = 0.0
        bpm = float(np.atleast_1d(tempo_raw)[0]) if len(np.atleast_1d(tempo_raw)) else 120.0

    kick_env, times = band_onset_strength(y_perc, sr, 40, 160)
    snare_env, _ = band_onset_strength(y_perc, sr, 1000, 3000)

    beat_events = []
    if period_s > 0:
        n_beats = int((duration - t0_s) / period_s) + 1
        for b in range(max(0, n_beats)):
            t = t0_s + b * period_s
            if 0.0 <= t <= duration:
                k_idx = int(np.argmin(np.abs(times - t)))
                beat_events.append({
                    "beat": b,
                    "time_s": round(float(t), 4),
                    "frame": int(round(t * fps)),
                    "kick_strength": round(float(kick_env[k_idx]), 3),
                    "snare_strength": round(float(snare_env[k_idx]), 3),
                })

    return {
        "file": audio_path,
        "sample_rate": int(sr),
        "duration_s": round(duration, 3),
        "bpm": round(bpm, 2),
        "t0_s": round(float(t0_s), 4),
        "beat_period_s": round(float(period_s), 5),
        "max_residual_ms": round(residual_ms, 2),
        "fps": fps,
        "beats": beat_events,
    }


def main():
    parser = argparse.ArgumentParser(description="Analyze audio BPM & beat transients with librosa")
    parser.add_argument("audio", help="Path to MP3/WAV/FLAC file")
    parser.add_argument("--fps", type=float, default=30.0, help="Target video FPS for frame mapping")
    args = parser.parse_args()
    print(json.dumps(analyze(args.audio, args.fps), indent=2))


if __name__ == "__main__":
    main()
