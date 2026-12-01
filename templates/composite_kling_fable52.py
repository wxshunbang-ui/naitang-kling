#!/usr/bin/env python3
"""
Portable Multi-Core 1080p Compositor for 「奶糖可灵商业版 4.1」(naitang-kling v4.1).
Cross-platform (macOS / Linux / Windows), zero hardcoded user paths.
Includes automatic pre-flight subtitle-vs-audio sync guard (blocks shifted/merged cues before rendering).

Usage:
  uv run --with playwright --with pillow --with numpy python3 composite_kling_fable52.py \
    --kling epXX_kling_avatar_1080p.mp4 \
    --audio epXX_leda_raw.wav \
    --html epXX_motion_overlay.html \
    --subs epXX_subs.json \
    --out epXX_final_1080p.mp4 \
    --workers 4

subs.json format:
{
  "html_duration": 42.0,
  "shrink_start": 2.0,
  "shrink_end": 2.5,
  "anchors": [[0.0, 0.0], [2.0, 2.0], [2.5, 2.5], [48.65, 42.0]],
  "subtitles": [
    {"start": 0.02, "end": 1.72, "text": "最低价就能中标？", "highlight": ["最低价", "中标"]}
  ]
}
"""
import argparse
import importlib.util
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

W, H = 1920, 1080
FPS = 30
CX, CY, DIAM = 1580, 500, 460


def find_chrome_executable() -> str | None:
    """Auto-detect system Chrome/Chromium across macOS, Linux, and Windows; returns None to use Playwright bundled Chromium."""
    env_chrome = os.environ.get("CHROME_PATH")
    if env_chrome and os.path.isfile(env_chrome):
        return env_chrome

    sys_name = platform.system()
    candidates = []
    if sys_name == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        ]
    elif sys_name == "Windows":
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ]
    else:
        for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
            found = shutil.which(name)
            if found:
                candidates.append(found)

    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return None


def probe_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        path,
    ]).decode().strip()
    return float(out)


def map_time(t: float, anchors: list[list[float]], html_dur: float) -> float:
    if not anchors:
        return min(html_dur - 0.01, t)
    if t <= anchors[0][0]:
        return float(anchors[0][1])
    for i in range(len(anchors) - 1):
        t0, a0 = anchors[i]
        t1, a1 = anchors[i + 1]
        if t <= t1:
            if t1 == t0:
                return float(a1)
            return float(a0 + (t - t0) * (a1 - a0) / (t1 - t0))
    return float(html_dur - 0.01)


def prepare_studio_audio(raw_wav: str, mix_wav: str, duration: float) -> None:
    """Broadcast -14 LUFS warm voice polish + ultra-subtle -46dB pink studio room tone."""
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", raw_wav,
        "-f", "lavfi", "-i", f"anoisesrc=color=pink:sample_rate=44100:amplitude=0.0045:duration={duration:.3f}",
        "-filter_complex",
        f"[0:a]aresample=44100,highpass=f=75,acompressor=threshold=-18dB:ratio=2.0:attack=15:release=120,"
        f"loudnorm=I=-14:TP=-1.5:LRA=9,apad=whole_dur={duration:.3f}[voice];"
        f"[1:a]lowpass=f=1100,volume=0.8[room];"
        f"[voice][room]amix=inputs=2:duration=first:dropout_transition=0,afade=t=out:st={max(0.1, duration-0.25):.3f}:d=0.25[aout]",
        "-map", "[aout]", "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", mix_wav,
    ]
    subprocess.run(cmd, check=True)
    print(f"Prepared studio audio ({duration:.2f}s): {mix_wav}", flush=True)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def make_rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return m


def render_chunk(cfg: dict) -> str:
    worker_id = cfg["worker_id"]
    f_start = cfg["f_start"]
    f_end = cfg["f_end"]
    seg_path = cfg["seg_path"]
    kling_mp4 = cfg["kling_mp4"]
    html_uri = cfg["html_uri"]
    anchors = cfg["anchors"]
    html_dur = cfg["html_dur"]
    fable_subs = cfg["fable_subs"]
    t_shrink_start = cfg["shrink_start"]
    t_shrink_end = cfg["shrink_end"]
    chrome_exe = cfg["chrome_exe"]

    t_start = f_start / FPS
    n_chunk = f_end - f_start

    cmd_in = [
        "ffmpeg", "-v", "error",
        "-ss", f"{t_start:.4f}",
        "-i", kling_mp4,
        "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS},noise=alls=2:allf=t+u",
        "-frames:v", str(n_chunk),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    p_in = subprocess.Popen(cmd_in, stdout=subprocess.PIPE)
    raw = p_in.stdout.read()
    p_in.wait()
    fsz = W * H * 3
    n_avail = len(raw) // fsz
    if n_avail == 0:
        raise RuntimeError(f"Worker {worker_id}: decoded 0 frames from {kling_mp4} at t={t_start}")
    frames = np.frombuffer(raw[:n_avail * fsz], dtype=np.uint8).reshape((n_avail, H, W, 3))

    pip_mask = make_rounded_mask(DIAM, DIAM, DIAM // 2)
    crop_half = 390
    crop_box = (960 - crop_half, 465 - crop_half, 960 + crop_half, 465 + crop_half)

    with sync_playwright() as p:
        launch_kw = {"headless": True, "args": ["--disable-gpu", "--no-sandbox"]}
        if chrome_exe:
            launch_kw["executable_path"] = chrome_exe
        browser = p.chromium.launch(**launch_kw)
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto(html_uri, wait_until="load")
        page.wait_for_function("window.__ready === true", timeout=15000)
        if fable_subs:
            page.evaluate("s => window.setSubtitles(s)", fable_subs)

        cmd_out = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
            seg_path,
        ]
        proc = subprocess.Popen(cmd_out, stdin=subprocess.PIPE)

        for local_i in range(n_chunk):
            fi = f_start + local_i
            t = fi / FPS
            t_anim = map_time(t, anchors, html_dur)
            page.evaluate("t => window.setTime(t)", t_anim)
            png_bytes = page.screenshot(omit_background=True, type="png")
            overlay = Image.open(io.BytesIO(png_bytes)).convert("RGBA")

            v_idx = min(local_i, n_avail - 1)
            av_im = Image.fromarray(frames[v_idx])

            if t < t_shrink_start:
                base_im = av_im.convert("RGBA")
                base_im.alpha_composite(overlay)
                out_rgb = base_im.convert("RGB")
            elif t < t_shrink_end:
                k = ease_out_cubic((t - t_shrink_start) / max(0.01, t_shrink_end - t_shrink_start))
                x0 = int(0 + (CX - DIAM // 2) * k)
                y0 = int(0 + (CY - DIAM // 2) * k)
                bw = int(W + (DIAM - W) * k)
                bh = int(H + (DIAM - H) * k)
                rad = int((min(bw, bh) // 2) * k)
                sx0 = int(crop_box[0] * k)
                sy0 = int(crop_box[1] * k)
                sx1 = int(W + (crop_box[2] - W) * k)
                sy1 = int(H + (crop_box[3] - H) * k)
                piece = av_im.crop((sx0, sy0, sx1, sy1)).resize((bw, bh), Image.Resampling.LANCZOS)
                mask = make_rounded_mask(bw, bh, max(1, rad))

                base_im = Image.new("RGBA", (W, H), (11, 16, 29, 255))
                base_im.paste(piece.convert("RGBA"), (x0, y0), mask)
                base_im.alpha_composite(overlay)
                out_rgb = base_im.convert("RGB")
            else:
                base_im = Image.new("RGBA", (W, H), (11, 16, 29, 255))
                piece = av_im.crop(crop_box).resize((DIAM, DIAM), Image.Resampling.LANCZOS).convert("RGBA")
                base_im.paste(piece, (CX - DIAM // 2, CY - DIAM // 2), pip_mask)
                base_im.alpha_composite(overlay)
                out_rgb = base_im.convert("RGB")

            proc.stdin.write(out_rgb.tobytes())
            if local_i % 100 == 0:
                print(f"[W{worker_id}] {local_i}/{n_chunk} (t={t:.1f}s -> t_anim={t_anim:.1f}s)", flush=True)

        proc.stdin.close()
        proc.wait()
        browser.close()
        if proc.returncode != 0:
            raise RuntimeError(f"Worker {worker_id} ffmpeg failed")
    return seg_path


def run_preflight_subtitle_guard(audio_path: str, sub_cfg: dict) -> None:
    """Load ../scripts/align_and_verify_subs.py and block rendering on hard subtitle-audio desync."""
    guard_path = Path(__file__).resolve().parent.parent / "scripts" / "align_and_verify_subs.py"
    if not guard_path.is_file():
        print(f"[WARN] Pre-flight subtitle guard not found at {guard_path}; skipping.", flush=True)
        return
    spec = importlib.util.spec_from_file_location("align_and_verify_subs", str(guard_path))
    if spec is None or spec.loader is None:
        return
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    errs, warns, stats = mod.validate_subtitles_against_audio(audio_path, sub_cfg)
    print(
        f"[Pre-Flight Sync Guard] audio={stats['audio_dur']}s | subs={stats['n_subs']} | "
        f"bursts={stats['n_bursts']} | median_rate={stats['median_rate']} 字/秒",
        flush=True,
    )
    for w in warns:
        print(f"  [WARN] {w}", flush=True)
    if errs:
        for e in errs:
            print(f"  [FAIL] {e}", flush=True)
        print(
            "\n[BLOCKED] Pre-flight subtitle-audio sync guard aborted rendering to prevent desync!\n"
            "Fix timestamps with:\n"
            f"  uv run --with faster-whisper python3 {guard_path} align --audio <WAV> --subs <SUBS> --out <SUBS>\n"
            "Or pass --force-skip-sub-check only if you have manually auditioned every cue.",
            file=sys.stderr,
            flush=True,
        )
        sys.exit(2)
    print("[Pre-Flight Sync Guard] PASS — zero subtitle-audio sync anomalies.", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Naitang-Kling v4.1 Multi-Core 1080p Compositor")
    ap.add_argument("--kling", required=True, help="Path to Kling VIP 1080p watermark-free Avatar MP4")
    ap.add_argument("--audio", required=True, help="Path to Gemini Leda raw WAV")
    ap.add_argument("--html", required=True, help="Path to 1920x1080 motion overlay HTML")
    ap.add_argument("--subs", required=True, help="Path to subs/timeline JSON config")
    ap.add_argument("--out", required=True, help="Output 1080p MP4 path")
    ap.add_argument("--duration", type=float, default=0.0, help="Override total duration (default: audio + 0.57s)")
    ap.add_argument("--workers", type=int, default=4, help="Parallel Chrome+FFmpeg workers (default: 4)")
    ap.add_argument("--force-skip-sub-check", action="store_true", help="Bypass pre-flight subtitle-audio sync guard")
    args = ap.parse_args()

    kling_path = str(Path(args.kling).resolve())
    audio_path = str(Path(args.audio).resolve())
    html_uri = Path(args.html).resolve().as_uri()
    out_path = str(Path(args.out).resolve())
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    with open(args.subs, "r", encoding="utf-8") as f:
        sub_cfg = json.load(f)

    if not args.force_skip_sub_check:
        run_preflight_subtitle_guard(audio_path, sub_cfg)

    audio_dur = probe_duration(audio_path)
    duration = args.duration if args.duration > 0 else round(audio_dur + 0.57, 2)
    n_frames = int(round(duration * FPS))
    html_dur = float(sub_cfg.get("html_duration", 42.0))
    shrink_start = float(sub_cfg.get("shrink_start", 2.0))
    shrink_end = float(sub_cfg.get("shrink_end", 2.5))
    anchors = sub_cfg.get("anchors") or [[0.0, 0.0], [shrink_start, shrink_start], [shrink_end, shrink_end], [duration, html_dur]]

    fable_subs = []
    for item in sub_cfg.get("subtitles", []):
        fable_subs.append({
            "start": round(map_time(float(item["start"]), anchors, html_dur), 3),
            "end": round(map_time(float(item["end"]), anchors, html_dur), 3),
            "text": item["text"],
            "highlight": item.get("highlight", []),
        })

    chrome_exe = find_chrome_executable()
    print(f"Chrome executable: {chrome_exe or 'Playwright bundled Chromium'}", flush=True)

    with tempfile.TemporaryDirectory(prefix="naitang_comp_") as tmpdir:
        mix_wav = os.path.join(tmpdir, "studio_mix.wav")
        prepare_studio_audio(audio_path, mix_wav, duration)

        workers = max(1, min(args.workers, os.cpu_count() or 4))
        step = (n_frames + workers - 1) // workers
        jobs = []
        for i in range(workers):
            f_start = i * step
            f_end = min(n_frames, (i + 1) * step)
            if f_start >= f_end:
                continue
            jobs.append({
                "worker_id": i,
                "f_start": f_start,
                "f_end": f_end,
                "seg_path": os.path.join(tmpdir, f"seg_{i}.mp4"),
                "kling_mp4": kling_path,
                "html_uri": html_uri,
                "anchors": anchors,
                "html_dur": html_dur,
                "fable_subs": fable_subs,
                "shrink_start": shrink_start,
                "shrink_end": shrink_end,
                "chrome_exe": chrome_exe,
            })

        print(f"Launching {len(jobs)} parallel 1080p workers for {n_frames} frames ({duration:.2f}s)...", flush=True)
        with ProcessPoolExecutor(max_workers=len(jobs)) as ex:
            segs = list(ex.map(render_chunk, jobs))

        concat_txt = os.path.join(tmpdir, "concat.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            for s in segs:
                escaped = s.replace("'", "'\\''")
                f.write(f"file '{escaped}'\n")

        cmd_mux = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-i", mix_wav,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", "-shortest",
            out_path,
        ]
        subprocess.run(cmd_mux, check=True)
        size_mb = round(os.path.getsize(out_path) / 1024 / 1024, 2)
        print(f"SUCCESS: {out_path} ({size_mb} MB, {duration:.2f}s)", flush=True)


if __name__ == "__main__":
    main()
