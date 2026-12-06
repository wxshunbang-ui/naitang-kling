#!/usr/bin/env python3
"""
Broadcast CIE Lab Color-Lock Toolkit (naitang-kling v5.7.0)
Prevents & repairs Google Flow multi-hop i2v AND FFmpeg BT.601/BT.709 green/olive color drift!

Two modes:
  1. Pre-upload source prevention (RECOMMENDED before EVERY Flow i2v chain hop!):
     uv run --with opencv-python-headless --with numpy python3 color_lock_onetake.py image \
       --ref ~/.gemini/config/skills/naitang-kling/assets/奶糖丸子头版.jpg --src end_p3.png --out end_p3_colorlocked.png
     -> Locks end_p3.png back to the PRISTINE Master A photo's exact warm rosy CIE Lab (L*, a*, b*)
        BEFORE uploading to Flow i2v, breaking the xerox green-drift snowball at the root!

  2. Post-sync full-video Master-Anchor temporal color-lock (v5.7.0 TRUE BT.709):
     uv run --with opencv-python-headless --with numpy python3 color_lock_onetake.py video \
       --in synced_1080p.mp4 --out synced_1080p_colorlocked.mp4 \
       --ref-image ~/.gemini/config/skills/naitang-kling/assets/奶糖丸子头版.jpg
     -> Locks EVERY frame from t=0.0s (including P1!) to the pristine Master A photo AND encodes
        using true BT.709 color matrix (`scale=in_range=full:out_range=tv:out_color_matrix=bt709`)!
"""
import argparse, subprocess
from pathlib import Path
import cv2
import numpy as np


def read_exact(stream, n: int) -> bytes:
    buf = stream.read(n)
    if len(buf) == n or not buf:
        return buf
    parts = [buf]
    got = len(buf)
    while got < n:
        chunk = stream.read(n - got)
        if not chunk:
            break
        parts.append(chunk)
        got += len(chunk)
    return b"".join(parts)


def lock_image(ref_path: Path, src_path: Path, out_path: Path) -> None:
    ref = cv2.imread(str(ref_path), cv2.IMREAD_COLOR)
    src = cv2.imread(str(src_path), cv2.IMREAD_COLOR)
    if ref is None or src is None:
        raise FileNotFoundError(f"Failed to read ref={ref_path} or src={src_path}")
    h, w = src.shape[:2]
    # Measure central portrait + warm studio ROI
    y0, y1, x0, x1 = 0, int(h * 0.88), int(w * 0.125), int(w * 0.875)
    ref_lab = cv2.cvtColor(cv2.resize(ref, (w, h))[y0:y1, x0:x1], cv2.COLOR_BGR2LAB).astype(np.float64)
    src_lab_roi = cv2.cvtColor(src[y0:y1, x0:x1], cv2.COLOR_BGR2LAB).astype(np.float64)
    src_lab = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float64)

    rm = ref_lab.reshape(-1, 3).mean(axis=0)
    rs = np.maximum(1.0, ref_lab.reshape(-1, 3).std(axis=0))
    sm = src_lab_roi.reshape(-1, 3).mean(axis=0)
    ss = np.maximum(1.0, src_lab_roi.reshape(-1, 3).std(axis=0))

    gain = np.clip(rs / ss, 0.85, 1.32)
    # 85% L* lock, 100% a* & b* lock
    ch_w = np.array([0.85, 1.0, 1.0])
    g = 1.0 + ch_w * (gain - 1.0)
    b = ch_w * (rm - g * sm)
    for c in range(3):
        src_lab[..., c] = np.clip(src_lab[..., c] * g[c] + b[c], 0.0, 255.0)
    out = cv2.cvtColor(np.round(src_lab).astype(np.uint8), cv2.COLOR_LAB2BGR)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), out)
    print(f"Image color-locked -> {out_path} (ref_lab={rm.round(1)}, src_lab={sm.round(1)})")


def lock_video(in_path: Path, out_path: Path, ref_start: float, ref_end: float, ramp_start: float, ramp_end: float, ref_image: Path | None = None) -> None:
    info = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(in_path)
    ]).decode().strip().split(",")
    W, H = int(info[0]), int(info[1])
    num, den = info[2].split("/")
    FPS = round(float(num) / float(den))
    FRAME_BYTES = W * H * 3

    SW, SH = 320, 180
    raw_small = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(in_path),
        "-vf", f"scale={SW}:{SH}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ])
    n_frames = len(raw_small) // (SW * SH * 3)
    small_arr = np.frombuffer(raw_small, dtype=np.uint8).reshape(n_frames, SH, SW, 3)

    means = np.zeros((n_frames, 3), dtype=np.float64)
    stds = np.zeros((n_frames, 3), dtype=np.float64)
    for f in range(n_frames):
        lab = cv2.cvtColor(small_arr[f, 0:160, 40:280, :], cv2.COLOR_RGB2LAB).astype(np.float64)
        means[f] = lab.reshape(-1, 3).mean(axis=0)
        stds[f] = np.maximum(1.0, lab.reshape(-1, 3).std(axis=0))

    if ref_image is not None:
        ref_bgr = cv2.imread(str(ref_image), cv2.IMREAD_COLOR)
        if ref_bgr is None:
            raise FileNotFoundError(f"Failed to read ref_image={ref_image}")
        ref_rgb = cv2.cvtColor(cv2.resize(ref_bgr, (SW, SH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
        ref_lab = cv2.cvtColor(ref_rgb[0:160, 40:280, :], cv2.COLOR_RGB2LAB).astype(np.float64)
        ref_mean = ref_lab.reshape(-1, 3).mean(axis=0)
        ref_std = np.maximum(1.0, ref_lab.reshape(-1, 3).std(axis=0))
        ramp_start = -1.0
        ramp_end = -0.5
    else:
        f0 = max(0, int(ref_start * FPS))
        f1 = min(n_frames, max(f0 + 1, int(ref_end * FPS)))
        ref_mean = np.median(means[f0:f1], axis=0)
        ref_std = np.median(stds[f0:f1], axis=0)

    gx = np.arange(-4, 5, dtype=np.float64)
    kern = np.exp(-0.5 * (gx / 1.5) ** 2)
    kern /= kern.sum()
    sm_means = np.column_stack([np.convolve(np.pad(means[:, c], 4, mode="edge"), kern, mode="valid") for c in range(3)])
    sm_stds = np.column_stack([np.convolve(np.pad(stds[:, c], 4, mode="edge"), kern, mode="valid") for c in range(3)])

    gains = np.ones((n_frames, 3), dtype=np.float32)
    biases = np.zeros((n_frames, 3), dtype=np.float32)
    ramp_dur = max(0.05, ramp_end - ramp_start)
    for f in range(n_frames):
        w = 1.0 if ref_image is not None else float(np.clip((f / FPS - ramp_start) / ramp_dur, 0.0, 1.0))
        ch_w = np.array([0.85 * w, 1.0 * w, 1.0 * w], dtype=np.float64)
        raw_gain = np.clip(ref_std / np.maximum(1.0, sm_stds[f]), 0.85, 1.32)
        g = 1.0 + ch_w * (raw_gain - 1.0)
        gains[f] = g.astype(np.float32)
        biases[f] = (ch_w * (ref_mean - g * sm_means[f])).astype(np.float32)

    tmp_v = out_path.with_suffix(".tmp_v.mp4")
    p_in = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(in_path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=FRAME_BYTES)
    p_out = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p",
        "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(tmp_v)
    ], stdin=subprocess.PIPE, bufsize=FRAME_BYTES)

    for f in range(n_frames):
        buf = read_exact(p_in.stdout, FRAME_BYTES)
        if len(buf) < FRAME_BYTES:
            break
        if ref_image is None and f < int(ramp_start * FPS):
            p_out.stdin.write(buf)
        else:
            img = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
            lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32)
            for c in range(3):
                lab[..., c] = np.clip(lab[..., c] * gains[f, c] + biases[f, c], 0.0, 255.0)
            p_out.stdin.write(cv2.cvtColor(np.round(lab).astype(np.uint8), cv2.COLOR_LAB2RGB).tobytes())

    p_in.stdout.close(); p_in.wait()
    p_out.stdin.close()
    if p_out.wait() != 0:
        raise RuntimeError("Color-lock encode failed")

    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(tmp_v), "-i", str(in_path),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", str(out_path)
    ], check=True)
    tmp_v.unlink(missing_ok=True)
    print(f"Video CIE Lab color-lock complete -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("image")
    pi.add_argument("--ref", required=True)
    pi.add_argument("--src", required=True)
    pi.add_argument("--out", required=True)
    pv = sub.add_parser("video")
    pv.add_argument("--in", dest="inp", required=True)
    pv.add_argument("--out", required=True)
    pv.add_argument("--ref-image", default=None, help="RECOMMENDED v5.7: Pristine master photo (e.g. 奶糖丸子头版.jpg) to lock ALL frames from t=0.0s!")
    pv.add_argument("--ref-start", type=float, default=1.0)
    pv.add_argument("--ref-end", type=float, default=9.5)
    pv.add_argument("--ramp-start", type=float, default=8.5)
    pv.add_argument("--ramp-end", type=float, default=10.5)
    args = ap.parse_args()
    if args.cmd == "image":
        lock_image(Path(args.ref), Path(args.src), Path(args.out))
    else:
        lock_video(Path(args.inp), Path(args.out), args.ref_start, args.ref_end, args.ramp_start, args.ramp_end, Path(args.ref_image) if args.ref_image else None)


if __name__ == "__main__":
    main()
