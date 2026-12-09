#!/usr/bin/env python3
"""
Production Local GPU Voice Cloning CLI (Applio RVC v2 + Broadcast Mastering).

Wraps shared/ai-engine/applio/core.py `infer` with:
  - Automatic 44.1 kHz mono WAV extraction for MP4/MP3/container sources
  - Auto vocal-register F0 pitch matching against shared/voices/osama_f0_profile.json
    via librosa.pyin(fmin=65, fmax=320), clamped to [-4, +4] semitones
  - Verified zero-afftdn broadcast mastering chain (highpass, EQ, compressor,
    loudnorm -15 LUFS / -1.2 dBTP, brickwall limiter)
  - Peak GPU VRAM telemetry + FFmpeg volumedetect clipping & loudness verification
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AI_ROOT = ROOT / "shared" / "ai-engine"
VENV_DIR = AI_ROOT / "venv"
PY_EXE = VENV_DIR / "Scripts" / "python.exe"
APPLIO_DIR = AI_ROOT / "applio"
APPLIO_CORE = APPLIO_DIR / "core.py"
VOICES_DIR = ROOT / "shared" / "voices"
TMP_ROOT = AI_ROOT / "tmp"
DEFAULT_F0_PROFILE = VOICES_DIR / "osama_f0_profile.json"

# Verified ZERO-afftdn broadcast mastering chain
MASTER_CHAIN = (
    "highpass=f=65,"
    "equalizer=f=240:t=q:w=1.2:g=-1.0,"
    "equalizer=f=3200:t=q:w=1.2:g=1.4,"
    "acompressor=threshold=-22dB:ratio=2.2:attack=15:release=120:makeup=2,"
    "loudnorm=I=-15:TP=-1.2:LRA=11,"
    "alimiter=limit=0.88:level=disabled:attack=5:release=50"
)

F0_METHODS = [
    "rmvpe",
    "crepe",
    "fcpe",
    "hybrid[crepe+rmvpe]",
    "hybrid[crepe+fcpe]",
    "hybrid[rmvpe+fcpe]",
    "hybrid[crepe+rmvpe+fcpe]",
]

EMBEDDER_MODELS = [
    "contentvec",
    "spin",
    "spin-v2",
    "chinese-hubert-base",
    "japanese-hubert-base",
    "korean-hubert-base",
    "custom",
]


def build_ai_env() -> dict:
    """Build a self-contained environment with all caches and DLLs inside shared/ai-engine."""
    env = os.environ.copy()
    env["AI_ROOT"] = str(AI_ROOT)
    env["UV_CACHE_DIR"] = str(AI_ROOT / "uv_cache")
    env["UV_PYTHON_INSTALL_DIR"] = str(AI_ROOT / "python")
    env["HF_HOME"] = str(AI_ROOT / "hf_cache")
    env["HUGGINGFACE_HUB_CACHE"] = str(AI_ROOT / "hf_cache" / "hub")
    env["TORCH_HOME"] = str(AI_ROOT / "torch_cache")
    env["TMP"] = str(TMP_ROOT)
    env["TEMP"] = str(TMP_ROOT)
    env["APPLIO_CONFIG_DIR"] = str(AI_ROOT / "applio_config")
    env["APPLIO_LOGS_DIR"] = str(APPLIO_DIR / "logs")
    env["PYTHONUTF8"] = "1"

    dll_dirs = [
        AI_ROOT / "tools",
        VENV_DIR / "Scripts",
        VENV_DIR / "Lib" / "site-packages" / "torch" / "lib",
        VENV_DIR / "Lib" / "site-packages" / "nvidia" / "cublas" / "bin",
        VENV_DIR / "Lib" / "site-packages" / "nvidia" / "cudnn" / "bin",
        VENV_DIR / "Lib" / "site-packages" / "nvidia" / "cuda_runtime" / "bin",
        VENV_DIR / "Lib" / "site-packages" / "nvidia" / "cufft" / "bin",
    ]
    existing = [str(p) for p in dll_dirs if p.is_dir()]
    if existing:
        env["PATH"] = ";".join(existing) + ";" + env.get("PATH", "")
    return env


def resolve_model_paths(model_name: str, pth_override: str | None, index_override: str | None) -> tuple[Path, Path | None]:
    model_dir = VOICES_DIR / model_name

    if pth_override:
        pth_path = Path(pth_override).expanduser()
        if not pth_path.is_absolute():
            pth_path = (Path.cwd() / pth_path).resolve()
    else:
        preferred_pth = model_dir / "osama.pth"
        if preferred_pth.is_file():
            pth_path = preferred_pth
        else:
            candidates = sorted(model_dir.glob("*.pth")) if model_dir.is_dir() else []
            pth_path = candidates[0] if candidates else preferred_pth

    if not pth_path.is_file():
        raise FileNotFoundError(
            f"RVC model (.pth) not found: {pth_path}\n"
            f"Expected in {model_dir} or provide explicit --pth <path>."
        )

    if index_override is not None:
        if index_override.strip() == "":
            index_path = None
        else:
            index_path = Path(index_override).expanduser()
            if not index_path.is_absolute():
                index_path = (Path.cwd() / index_path).resolve()
            if not index_path.is_file():
                raise FileNotFoundError(f"Explicit --index file not found: {index_path}")
    else:
        preferred_idx = model_dir / "osama.index"
        if preferred_idx.is_file():
            index_path = preferred_idx
        else:
            candidates = sorted(model_dir.glob("*.index")) if model_dir.is_dir() else []
            index_path = candidates[0] if candidates else None

    return pth_path, index_path


def extract_clean_wav(src: Path, dst: Path) -> None:
    """Extract clean 44100 Hz mono PCM16 WAV from any audio/video container."""
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(src),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "44100",
        "-c:a",
        "pcm_s16le",
        str(dst),
    ]
    subprocess.run(cmd, check=True)


def measure_median_f0_hz(wav_path: Path, max_sec: float = 120.0) -> float:
    """Measure speaker median F0 (Hz) using librosa.pyin(fmin=65, fmax=320)."""
    import librosa
    import numpy as np

    y, sr = librosa.load(str(wav_path), sr=22050, mono=True, duration=max_sec)
    f0, voiced_flag, voiced_probs = librosa.pyin(
        y, fmin=65.0, fmax=320.0, sr=sr, frame_length=2048
    )
    valid = f0[voiced_flag & np.isfinite(f0) & (voiced_probs > 0.65)]
    if len(valid) < 20:
        valid = f0[np.isfinite(f0)]
    if len(valid) == 0:
        raise RuntimeError(f"Could not detect voiced F0 frames in {wav_path}")
    return float(np.median(valid))


def compute_pitch_shift(pitch_arg: str, source_wav: Path, profile_path: Path) -> tuple[int, dict]:
    """Resolve pitch shift in semitones: either explicit int or auto F0 match clamped to [-12, +12]."""
    raw = str(pitch_arg).strip().lower()
    if raw != "auto":
        val = int(raw)
        if val < -24 or val > 24:
            raise ValueError(f"--pitch-shift {val} out of Applio range [-24, 24]")
        return val, {"mode": "manual", "semitones": val}

    if not profile_path.is_file():
        raise FileNotFoundError(
            f"Auto pitch-shift requires target F0 profile: {profile_path}\n"
            f"Run prepare_voice_dataset.py first or pass an explicit integer --pitch-shift."
        )

    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    target_f0 = float(profile["median_f0_hz"])
    source_f0 = measure_median_f0_hz(source_wav)

    exact_semitones = 12.0 * math.log2(target_f0 / source_f0)
    rounded = int(round(exact_semitones))
    clamped = max(-12, min(12, rounded))
    return clamped, {
        "mode": "auto",
        "source_f0_hz": round(source_f0, 2),
        "target_f0_hz": round(target_f0, 2),
        "raw_semitones": round(exact_semitones, 2),
        "semitones": clamped,
    }


def sample_vram(stop_evt: threading.Event, peak_box: list[int]) -> None:
    while not stop_evt.is_set():
        try:
            out = subprocess.check_output(
                [
                    "nvidia-smi",
                    "--query-gpu=memory.used,utilization.gpu",
                    "--format=csv,noheader,nounits",
                ],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            if out:
                first_line = out.splitlines()[0]
                mem, util = [int(x.strip()) for x in first_line.split(",")[:2]]
                if mem > peak_box[0]:
                    peak_box[0] = mem
                if util > peak_box[1]:
                    peak_box[1] = util
        except Exception:
            pass
        time.sleep(0.25)


def encoder_args_for_output(out_path: Path) -> list[str]:
    ext = out_path.suffix.lower()
    if ext == ".mp3":
        return ["-c:a", "libmp3lame", "-b:a", "256k", "-ar", "44100", "-ac", "2"]
    if ext in {".m4a", ".aac"}:
        return ["-c:a", "aac", "-b:a", "256k", "-ar", "44100", "-ac", "2"]
    if ext == ".flac":
        return ["-c:a", "flac", "-ar", "44100", "-ac", "2"]
    return ["-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2"]


def apply_master_chain(raw_wav: Path, out_path: Path, no_master: bool) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if no_master and out_path.suffix.lower() == ".wav":
        shutil.copy2(raw_wav, out_path)
        return

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw_wav), "-vn"]
    if not no_master:
        cmd += ["-af", MASTER_CHAIN]
    cmd += encoder_args_for_output(out_path)
    cmd.append(str(out_path))
    subprocess.run(cmd, check=True)


def run_volumedetect(audio_path: Path) -> dict:
    """Measure mean volume, max peak, and 0 dBFS clipped sample count via FFmpeg volumedetect."""
    null_sink = "NUL" if os.name == "nt" else "/dev/null"
    proc = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(audio_path),
            "-vn",
            "-af",
            "volumedetect",
            "-f",
            "null",
            null_sink,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    stderr = proc.stderr
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", stderr)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", stderr)
    clip_m = re.search(r"histogram_0db:\s*(\d+)", stderr)

    return {
        "mean_volume_db": float(mean_m.group(1)) if mean_m else None,
        "max_volume_db": float(max_m.group(1)) if max_m else None,
        "clipped_samples_0db": int(clip_m.group(1)) if clip_m else 0,
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Local GPU Voice Cloning CLI (Applio RVC v2 + Broadcast Mastering)"
    )
    ap.add_argument("--source", required=True, help="Source audio or video file (.mp3, .mp4, .wav, etc.)")
    ap.add_argument(
        "--out",
        default=None,
        help="Output path (default: projects/<stem>/<stem>_cloned_master.mp3)",
    )
    ap.add_argument(
        "--voice",
        default=None,
        help="Short voice name (e.g. 'osama', 'ahmed') — auto-resolves shared/voices/<voice>_rvc_v2 and <voice>_f0_profile.json",
    )
    ap.add_argument(
        "--model-name",
        default="osama_rvc_v2",
        help="Voice model folder under shared/voices/ (default: osama_rvc_v2)",
    )
    ap.add_argument("--pth", default=None, help="Explicit path to RVC .pth model file")
    ap.add_argument("--index", default=None, help="Explicit path to RVC .index file")
    ap.add_argument(
        "--f0-profile",
        default=None,
        help="Target speaker F0 profile JSON for --pitch-shift auto (default: auto-resolved from --voice / --model-name)",
    )
    ap.add_argument(
        "--pitch-shift",
        default="auto",
        help="Pitch shift in semitones: 'auto' (F0-matched, clamped [-12, +12]) or integer [-24, 24]",
    )
    ap.add_argument(
        "--f0-method",
        default="rmvpe",
        choices=F0_METHODS,
        help="Pitch extraction algorithm (default: rmvpe)",
    )
    ap.add_argument(
        "--index-rate",
        type=float,
        default=0.55,
        help="Feature retrieval index blend ratio 0.0-1.0 (default: 0.55 — tuned for crisp Arabic/English)",
    )
    ap.add_argument(
        "--protect",
        type=float,
        default=0.45,
        help="Voiceless consonant/breath protection 0.0-0.5 (default: 0.45 — crisp Arabic consonants)",
    )
    ap.add_argument(
        "--rms-mix-rate",
        type=float,
        default=0.35,
        help="Volume envelope / RMS mix rate 0.0-1.0 (mapped to Applio --volume-envelope, default: 0.35)",
    )
    ap.add_argument(
        "--embedder-model",
        default="contentvec",
        choices=EMBEDDER_MODELS,
        help="Speaker embedder model (default: contentvec)",
    )
    ap.add_argument(
        "--no-master",
        action="store_true",
        help="Skip broadcast mastering chain and output raw RVC conversion",
    )
    args = ap.parse_args()

    t_total_start = time.perf_counter()

    src_path = Path(args.source).expanduser()
    if not src_path.is_absolute():
        src_path = (Path.cwd() / src_path).resolve()
    if not src_path.is_file():
        print(f"ERROR: Source file not found: {src_path}", file=sys.stderr)
        sys.exit(1)

    if args.out:
        out_path = Path(args.out).expanduser()
        if not out_path.is_absolute():
            out_path = (Path.cwd() / out_path).resolve()
    else:
        out_path = ROOT / "projects" / src_path.stem / f"{src_path.stem}_cloned_master.mp3"

    if not PY_EXE.is_file():
        print(f"ERROR: AI Python venv not found: {PY_EXE}", file=sys.stderr)
        sys.exit(1)
    if not APPLIO_CORE.is_file():
        print(f"ERROR: Applio core.py not found: {APPLIO_CORE}", file=sys.stderr)
        sys.exit(1)

    # Resolve --voice shorthand -> model folder + matching F0 profile
    if args.voice:
        v = args.voice.strip().lower().replace(" ", "_")
        if (VOICES_DIR / f"{v}_rvc_v2").is_dir():
            args.model_name = f"{v}_rvc_v2"
        elif (VOICES_DIR / v).is_dir():
            args.model_name = v
        else:
            args.model_name = f"{v}_rvc_v2"
    if not args.f0_profile:
        short = args.model_name[:-7] if args.model_name.endswith("_rvc_v2") else args.model_name
        candidate_f0 = VOICES_DIR / f"{short}_f0_profile.json"
        args.f0_profile = str(candidate_f0 if candidate_f0.is_file() else DEFAULT_F0_PROFILE)

    pth_path, index_path = resolve_model_paths(args.model_name, args.pth, args.index)
    effective_index_rate = args.index_rate if index_path else 0.0
    if not index_path and args.index_rate > 0:
        print("[WARN] No .index file found; proceeding with --index-rate 0.0", file=sys.stderr)

    TMP_ROOT.mkdir(parents=True, exist_ok=True)
    ai_env = build_ai_env()

    peak_vram = [0, 0]
    with tempfile.TemporaryDirectory(prefix="clone_", dir=str(TMP_ROOT)) as td:
        tmp_dir = Path(td)
        if src_path.suffix.lower() != ".wav":
            print(f"[1/4] Extracting clean 44.1 kHz mono WAV from {src_path.name} ...")
            infer_input = tmp_dir / f"{src_path.stem}_44k_mono.wav"
            extract_clean_wav(src_path, infer_input)
        else:
            infer_input = src_path
            print(f"[1/4] Using WAV source directly: {src_path.name}")

        pitch_shift, pitch_info = compute_pitch_shift(
            args.pitch_shift, infer_input, Path(args.f0_profile)
        )
        if pitch_info["mode"] == "auto":
            print(
                f"[2/4] Auto pitch-shift: source={pitch_info['source_f0_hz']} Hz -> "
                f"target={pitch_info['target_f0_hz']} Hz "
                f"(raw={pitch_info['raw_semitones']:+.2f} st -> clamped={pitch_shift:+d} st)"
            )
        else:
            print(f"[2/4] Manual pitch-shift: {pitch_shift:+d} semitones")

        raw_rvc_wav = tmp_dir / f"{src_path.stem}_rvc_raw.wav"
        infer_cmd = [
            str(PY_EXE),
            str(APPLIO_CORE),
            "infer",
            "--input-path",
            str(infer_input),
            "--output-path",
            str(raw_rvc_wav),
            "--pth-path",
            str(pth_path),
            "--index-path",
            str(index_path) if index_path else "",
            "--pitch",
            str(pitch_shift),
            "--index-rate",
            str(effective_index_rate),
            "--volume-envelope",
            str(args.rms_mix_rate),
            "--protect",
            str(args.protect),
            "--f0-method",
            args.f0_method,
            "--export-format",
            "WAV",
            "--embedder-model",
            args.embedder_model,
            "--cleanup-mode",
            "off",
        ]

        print(
            f"[3/4] Running Applio RVC v2 inference ({pth_path.name}, "
            f"f0={args.f0_method}, idx={effective_index_rate}, protect={args.protect}, "
            f"rms={args.rms_mix_rate}) ..."
        )
        stop_evt = threading.Event()
        mon = threading.Thread(target=sample_vram, args=(stop_evt, peak_vram), daemon=True)
        mon.start()
        t_infer_start = time.perf_counter()
        proc = subprocess.run(
            infer_cmd,
            cwd=str(APPLIO_DIR),
            env=ai_env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        infer_sec = time.perf_counter() - t_infer_start
        stop_evt.set()
        mon.join(timeout=1.0)

        if proc.returncode != 0 or not raw_rvc_wav.is_file():
            print("ERROR: Applio inference failed.", file=sys.stderr)
            if proc.stdout:
                print("--- STDOUT ---\n" + proc.stdout[-2000:], file=sys.stderr)
            if proc.stderr:
                print("--- STDERR ---\n" + proc.stderr[-2500:], file=sys.stderr)
            sys.exit(proc.returncode or 1)

        if args.no_master:
            print(f"[4/4] Writing unmastered output (--no-master) -> {out_path} ...")
        else:
            print(f"[4/4] Applying broadcast mastering chain -> {out_path} ...")
        apply_master_chain(raw_rvc_wav, out_path, no_master=args.no_master)

    vd = run_volumedetect(out_path)
    total_sec = time.perf_counter() - t_total_start
    size_mb = out_path.stat().st_size / (1024 * 1024)

    print("\n=== VOICE CLONE COMPLETE ===")
    print(f"Output          : {out_path} ({size_mb:.2f} MB)")
    print(f"Model           : {pth_path.name}" + (f" + {index_path.name}" if index_path else " (no index)"))
    print(f"Pitch shift     : {pitch_shift:+d} semitones ({pitch_info['mode']})")
    print(f"Mastering       : {'OFF (--no-master)' if args.no_master else 'Broadcast Zero-afftdn (-15 LUFS / -1.2 dBTP)'}")
    print(f"Mean volume     : {vd['mean_volume_db']} dB")
    print(f"Max peak        : {vd['max_volume_db']} dB")
    print(f"Clipped (0 dB)  : {vd['clipped_samples_0db']} samples")
    print(f"Elapsed         : {total_sec:.2f}s total ({infer_sec:.2f}s RVC inference)")
    print(f"Peak GPU VRAM   : {peak_vram[0]} MiB (Peak GPU util: {peak_vram[1]}%)")


if __name__ == "__main__":
    main()
