#!/usr/bin/env python3
"""
Curate a pristine, zero-afftdn vocal dataset from raw/ recordings for ANY named voice
(e.g., --voice-name osama, --voice-name ahmed) for Applio RVC v2 training + measure the
speaker's true median F0 (Hz) vocal register profile.
"""
import argparse
import json
import subprocess
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

DEFAULT_ROOT = Path(r"G:\work\Mentorship-codehub\VIDEOS")


def run_ffmpeg_extract(src: Path, dst: Path, start: float = None, dur: float = None, sr: int = 40000, trim_silence: bool = True):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(src)]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    af_parts = ["highpass=f=65", "loudnorm=I=-18:TP=-1.5:LRA=11"]
    if trim_silence:
        af_parts.append(
            "silenceremove=start_periods=1:start_silence=0.20:start_threshold=-42dB:"
            "stop_periods=-1:stop_silence=0.35:stop_threshold=-42dB"
        )
    cmd += [
        "-vn",
        "-af",
        ",".join(af_parts),
        "-ac",
        "1",
        "-ar",
        str(sr),
        "-c:a",
        "pcm_s16le",
        str(dst),
    ]
    subprocess.run(cmd, check=True)


def normalize_peak(audio: np.ndarray, target_db: float = -1.5) -> np.ndarray:
    peak = float(np.max(np.abs(audio))) if len(audio) else 0.0
    if peak < 1e-6:
        return audio
    target_lin = 10 ** (target_db / 20.0)
    return (audio * (target_lin / peak)).astype(np.float32)


def measure_f0_hz(wav_path: Path, max_sec: float = 180.0) -> dict:
    y, sr = librosa.load(str(wav_path), sr=22050, mono=True, duration=max_sec)
    f0, voiced_flag, voiced_probs = librosa.pyin(
        y, fmin=65.0, fmax=320.0, sr=sr, frame_length=2048
    )
    valid = f0[voiced_flag & np.isfinite(f0) & (voiced_probs > 0.65)]
    if len(valid) < 20:
        valid = f0[np.isfinite(f0)]
    if len(valid) == 0:
        raise RuntimeError(f"Could not extract voiced F0 from {wav_path}")
    return {
        "source": str(wav_path),
        "voiced_frames": int(len(valid)),
        "median_f0_hz": round(float(np.median(valid)), 2),
        "mean_f0_hz": round(float(np.mean(valid)), 2),
        "p25_f0_hz": round(float(np.percentile(valid, 25)), 2),
        "p75_f0_hz": round(float(np.percentile(valid, 75)), 2),
    }


def slice_clean_wav(wav_path: Path, out_dir: Path, prefix: str, sr: int = 40000, chunk_sec: float = 9.0, max_total_sec: float = 600.0) -> float:
    audio, file_sr = sf.read(str(wav_path), dtype="float32")
    if file_sr != sr:
        audio = librosa.resample(audio, orig_sr=file_sr, target_sr=sr)
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)

    chunk_samples = int(chunk_sec * sr)
    kept_sec = 0.0
    idx = 0
    for start in range(0, len(audio), chunk_samples):
        if kept_sec >= max_total_sec:
            break
        seg = audio[start : start + chunk_samples]
        if len(seg) < int(3.0 * sr):
            continue
        rms = float(np.sqrt(np.mean(seg ** 2)))
        rms_db = 20.0 * np.log10(max(rms, 1e-9))
        if rms_db < -34.0:
            continue
        clip_ratio = float(np.mean(np.abs(seg) >= 0.995))
        if clip_ratio > 0.005:
            continue
        seg = normalize_peak(seg, target_db=-1.5)
        out_file = out_dir / f"{prefix}_{idx:03d}.wav"
        sf.write(str(out_file), seg, sr, subtype="PCM_16")
        kept_sec += len(seg) / sr
        idx += 1
    return kept_sec


def main():
    ap = argparse.ArgumentParser(description="Curate clean voice dataset + F0 profile for Applio RVC v2")
    ap.add_argument("--voice-name", default="osama", help="Short lowercase voice name (e.g., osama, ahmed)")
    ap.add_argument("--root", default=str(DEFAULT_ROOT), help="Workspace root containing shared/ and raw/")
    ap.add_argument("--primary", required=True, help="Primary clean voice recording (mp4/mp3/wav)")
    ap.add_argument("--secondary", default=None, help="Optional secondary recording to reach target minutes")
    ap.add_argument("--secondary-start", type=float, default=240.0, help="Start offset (s) for secondary source")
    ap.add_argument("--sr", type=int, default=40000, choices=[32000, 40000, 48000], help="Sample rate (default: 40000)")
    ap.add_argument("--target-minutes", type=float, default=13.5, help="Target clean dataset minutes (default: 13.5)")
    args = ap.parse_args()

    voice = args.voice_name.strip().lower().replace(" ", "_")
    root = Path(args.root).resolve()
    voices_dir = root / "shared" / "voices"
    dataset_dir = voices_dir / f"{voice}_dataset"
    tmp_dir = root / "shared" / "ai-engine" / "tmp"

    voices_dir.mkdir(parents=True, exist_ok=True)
    dataset_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for old in dataset_dir.glob("*.wav"):
        old.unlink()

    primary = Path(args.primary)
    if not primary.is_absolute():
        primary = (Path.cwd() / primary).resolve()
    secondary = Path(args.secondary) if args.secondary else None
    if secondary and not secondary.is_absolute():
        secondary = (Path.cwd() / secondary).resolve()

    print(f"[1/4] Extracting clean speech for '{voice}' from primary source: {primary.name} ...")
    p_wav = tmp_dir / f"ds_{voice}_primary.wav"
    run_ffmpeg_extract(primary, p_wav, sr=args.sr, trim_silence=True)

    ref_wav = voices_dir / f"{voice}_ref.wav"
    run_ffmpeg_extract(primary, ref_wav, start=15.0, dur=25.0, sr=44100, trim_silence=False)

    print("[2/4] Measuring speaker median F0 (vocal register profile) ...")
    f0_profile = measure_f0_hz(p_wav, max_sec=180.0)
    f0_profile["voice_name"] = voice
    f0_path = voices_dir / f"{voice}_f0_profile.json"
    f0_path.write_text(json.dumps(f0_profile, indent=2), encoding="utf-8")
    print(
        f"      Median F0: {f0_profile['median_f0_hz']} Hz "
        f"(IQR: {f0_profile['p25_f0_hz']}–{f0_profile['p75_f0_hz']} Hz)"
    )

    target_sec = args.target_minutes * 60.0
    print("[3/4] Slicing & quality-filtering primary dataset ...")
    total_sec = slice_clean_wav(p_wav, dataset_dir, f"{voice}_p", sr=args.sr, max_total_sec=target_sec)
    print(f"      Primary kept: {total_sec / 60.0:.2f} min")

    if secondary and secondary.exists() and total_sec < target_sec:
        need_sec = target_sec - total_sec
        print(f"[4/4] Supplementing {need_sec / 60.0:.2f} min from {secondary.name} ...")
        s_wav = tmp_dir / f"ds_{voice}_secondary.wav"
        run_ffmpeg_extract(secondary, s_wav, start=args.secondary_start, dur=min(900.0, need_sec * 1.4), sr=args.sr, trim_silence=True)
        added = slice_clean_wav(s_wav, dataset_dir, f"{voice}_s", sr=args.sr, max_total_sec=need_sec)
        total_sec += added
        s_wav.unlink(missing_ok=True)
        print(f"      Secondary kept: {added / 60.0:.2f} min")

    p_wav.unlink(missing_ok=True)
    n_files = len(list(dataset_dir.glob("*.wav")))
    print(f"[DONE] Voice '{voice}' dataset ready: {n_files} clean WAV slices totaling {total_sec / 60.0:.2f} min in {dataset_dir}")
    print(f"       F0 profile: {f0_path}")
    print(f"       Ref clip  : {ref_wav}")


if __name__ == "__main__":
    main()
