#!/usr/bin/env python3
"""
GPU-Accelerated Local Whisper Transcription CLI (whisper.cpp CUDA 12.4)
Reuses shared/models/ggml-large-v3-turbo-q5_0.bin on NVIDIA CUDA with automatic
FFmpeg 16 kHz WAV extraction, SRT + JSON export, VRAM telemetry, and CPU fallback.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(r"G:\work\Mentorship-codehub\VIDEOS")
DEFAULT_MODEL = ROOT / "shared" / "models" / "ggml-large-v3-turbo-q5_0.bin"
WHISPER_DIR = ROOT / "shared" / "ai-engine" / "whisper-cpp-cuda"


def find_whisper_cli() -> Path:
    candidates = list(WHISPER_DIR.rglob("whisper-cli.exe"))
    if not candidates:
        raise FileNotFoundError(
            f"whisper-cli.exe not found under {WHISPER_DIR}. Run setup_ai_studio.ps1 first."
        )
    return candidates[0]


def probe_duration(media_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        text=True,
    ).strip()
    return float(out)


def sample_vram(stop_evt: threading.Event, peak_box: list):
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
                mem, util = [int(x.strip()) for x in out.split(",")[:2]]
                if mem > peak_box[0]:
                    peak_box[0] = mem
                if util > peak_box[1]:
                    peak_box[1] = util
        except Exception:
            pass
        time.sleep(0.25)


def extract_16k_wav(src: Path, dst: Path):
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
        "16000",
        "-c:a",
        "pcm_s16le",
        str(dst),
    ]
    subprocess.run(cmd, check=True)


def parse_srt_to_segments(srt_path: Path) -> list:
    if not srt_path.exists():
        return []
    text = srt_path.read_text(encoding="utf-8", errors="replace").strip()
    blocks = re.split(r"\r?\n\r?\n+", text)
    segs = []
    ts_re = re.compile(
        r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)"
    )
    for b in blocks:
        lines = [ln.strip() for ln in b.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        m = ts_re.search(lines[1] if len(lines) >= 3 else lines[0])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000.0
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000.0
        body = " ".join(lines[2:] if len(lines) >= 3 else lines[1:]).strip()
        segs.append({"start": round(start, 3), "end": round(end, 3), "text": body})
    return segs


def main():
    ap = argparse.ArgumentParser(description="GPU Whisper Transcription (whisper.cpp CUDA)")
    ap.add_argument("input", help="Input audio or video file")
    ap.add_argument("--out-dir", default=None, help="Output directory (default: projects/<stem>)")
    ap.add_argument("--out-prefix", default="transcript", help="Output filename prefix (default: transcript)")
    ap.add_argument("--model", default=str(DEFAULT_MODEL), help="Path to ggml whisper .bin model")
    ap.add_argument("--language", default="ar", help="Language code (default: ar)")
    ap.add_argument("--prompt", default="", help="Optional initial prompt for bilingual tech terms")
    ap.add_argument("--beam-size", type=int, default=5, help="Beam size (default: 5)")
    ap.add_argument("--threads", type=int, default=4, help="CPU threads (default: 4)")
    ap.add_argument("--cpu", action="store_true", help="Force CPU execution (no GPU)")
    args = ap.parse_args()

    src = Path(args.input)
    if not src.is_absolute():
        src = (Path.cwd() / src).resolve()
    if not src.exists():
        print(f"ERROR: Input file not found: {src}", file=sys.stderr)
        sys.exit(1)

    model = Path(args.model)
    if not model.exists():
        print(f"ERROR: Whisper model not found: {model}", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.out_dir) if args.out_dir else (ROOT / "projects" / src.stem)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_base = out_dir / args.out_prefix

    whisper_cli = find_whisper_cli()
    dur = probe_duration(src)

    with tempfile.TemporaryDirectory(dir=str(ROOT / "shared" / "ai-engine" / "tmp")) as td:
        wav_path = Path(td) / "input_16k.wav"
        t0_ext = time.perf_counter()
        extract_16k_wav(src, wav_path)
        ext_sec = time.perf_counter() - t0_ext

        cmd = [
            str(whisper_cli),
            "-m",
            str(model),
            "-f",
            str(wav_path),
            "-l",
            args.language,
            "-t",
            str(args.threads),
            "-bs",
            str(args.beam_size),
            "-osrt",
            "-otxt",
            "-of",
            str(out_base),
        ]
        if args.prompt:
            cmd += ["--prompt", args.prompt]
        if args.cpu:
            cmd += ["-ng"]

        env = os.environ.copy()
        env["PATH"] = f"{whisper_cli.parent};{env.get('PATH', '')}"

        peak = [0, 0]
        stop_evt = threading.Event()
        mon = threading.Thread(target=sample_vram, args=(stop_evt, peak), daemon=True)
        mon.start()
        t0 = time.perf_counter()
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        elapsed = time.perf_counter() - t0
        stop_evt.set()
        mon.join(timeout=1.0)

        if proc.returncode != 0:
            print(proc.stdout[-1000:], file=sys.stderr)
            print(proc.stderr[-1500:], file=sys.stderr)
            sys.exit(proc.returncode)

    srt_path = Path(f"{out_base}.srt")
    segs = parse_srt_to_segments(srt_path)
    rtf = elapsed / dur if dur > 0 else 0.0
    speedx = dur / elapsed if elapsed > 0 else 0.0

    meta = {
        "input": str(src),
        "model": str(model),
        "device": "cpu" if args.cpu else "cuda",
        "duration_sec": round(dur, 3),
        "extract_wav_sec": round(ext_sec, 3),
        "transcribe_sec": round(elapsed, 3),
        "speed_x_realtime": round(speedx, 2),
        "rtf": round(rtf, 4),
        "peak_vram_mib": peak[0],
        "peak_gpu_util_pct": peak[1],
        "segment_count": len(segs),
        "segments": segs,
    }
    json_path = Path(f"{out_base}.json")
    json_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"[OK] {'CPU' if args.cpu else 'GPU CUDA'} transcribed {dur:.2f}s in {elapsed:.2f}s "
        f"({speedx:.1f}x realtime) | Peak VRAM: {peak[0]} MiB | Segments: {len(segs)}"
    )
    print(f"     SRT : {srt_path}")
    print(f"     JSON: {json_path}")


if __name__ == "__main__":
    main()
