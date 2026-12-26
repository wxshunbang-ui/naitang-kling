#!/usr/bin/env python3
"""
EP120 Master Builder (DeepSeek Search API Image Search) — IRON RULE 42 + IRON RULE 43 (WIRED Dark-Tech Covers!)
"""
import json
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
from faster_whisper import WhisperModel

ROOT = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip")
sys.path.insert(0, str(ROOT))

from shared.zero_freeze_lipsync import sync_talking_segment, smooth_broll_60fps
from shared.verify_zero_freeze_lipsync import verify_master

EP = ROOT / "ep120_deepseek_search_api_image"
RAW = EP / "clips/raw"
SYNCED = EP / "clips/synced"
PARTS = EP / "overlay/_parts"
QC = EP / "qc"
OUT = EP / "output"
for d in (SYNCED, PARTS, QC, OUT):
    d.mkdir(parents=True, exist_ok=True)

ANCHOR = EP / "assets/anchor_1080p_master.jpg"
VO_WAV = EP / "audio/vo_master_48k.wav"
MIX_WAV = EP / "audio/ep120_mix_master.wav"
RGBA_MOV = EP / "overlay/ep120_editorial_rgba.mov"
META = json.loads((EP / "overlay/timeline_meta.json").read_text(encoding="utf-8"))
AUDIT = json.loads((EP / "clips/slot_match_audit.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
VO_WORDS = [{"w": x["char"], "s": float(x["start"]), "e": float(x["end"])} for x in LOCKED]

MASTER_16X9 = OUT / "总裁的奶糖_EP120_DeepSeek支持以图搜图_16x9终版.mp4"
MASTER_XHS_9X16 = OUT / "ep120_xhs_9x16_vertical.mp4"

# Measured precisely on ep120_deepseek_search_api_image/qc/anchor_grid.jpg
FULL_FACE_BOX = [880, 150, 1040, 345]
FULL_MOUTH_BOX = [920, 265, 995, 312]

PIP_CROP = (770, 75, 380, 380)
PIP_SIZE = 340
PIP_X, PIP_Y = 1680 - PIP_SIZE // 2, 420 - PIP_SIZE // 2
S = PIP_SIZE / 380.0
PIP_FACE_BOX = [
    PIP_X + int((FULL_FACE_BOX[0] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_FACE_BOX[1] - PIP_CROP[1]) * S),
    PIP_X + int((FULL_FACE_BOX[2] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_FACE_BOX[3] - PIP_CROP[1]) * S),
]
PIP_MOUTH_BOX = [
    PIP_X + int((FULL_MOUTH_BOX[0] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_MOUTH_BOX[1] - PIP_CROP[1]) * S),
    PIP_X + int((FULL_MOUTH_BOX[2] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_MOUTH_BOX[3] - PIP_CROP[1]) * S),
]


def lab_color_lock(src_mp4: Path, dst_mp4: Path, anchor_jpg: Path, weight: float = 0.36, sharpen: bool = True):
    anc = cv2.imread(str(anchor_jpg))
    anc_lab = cv2.cvtColor(anc, cv2.COLOR_BGR2LAB).astype(np.float32)
    a_mean = np.mean(anc_lab.reshape(-1, 3), axis=0)
    a_std = np.std(anc_lab.reshape(-1, 3), axis=0) + 1e-5

    cap = cv2.VideoCapture(str(src_mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frames = []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(fr)
    cap.release()
    assert frames, f"Empty video {src_mp4}"

    sample_idx = np.linspace(0, len(frames) - 1, min(5, len(frames)), dtype=int)
    s_labs = [cv2.cvtColor(frames[i], cv2.COLOR_BGR2LAB).astype(np.float32).reshape(-1, 3) for i in sample_idx]
    s_all = np.concatenate(s_labs, axis=0)
    s_mean = np.mean(s_all, axis=0)
    s_std = np.std(s_all, axis=0) + 1e-5

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", f"{fps:.3f}", "-i", "-",
    ]
    if sharpen:
        cmd += ["-vf", "unsharp=5:5:0.25:5:5:0.0"]
    cmd += [
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        str(dst_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in frames:
        lab = cv2.cvtColor(fr, cv2.COLOR_BGR2LAB).astype(np.float32)
        matched = (lab - s_mean) * (a_std / s_std) + a_mean
        blended = np.clip((1.0 - weight) * lab + weight * matched, 0, 255).astype(np.uint8)
        proc.stdin.write(cv2.cvtColor(blended, cv2.COLOR_LAB2BGR).tobytes())
    proc.stdin.close()
    assert proc.wait() == 0


def make_pip_canvas(src_mp4: Path, dst_mp4: Path, n_frames: int):
    cx, cy, cw, ch = PIP_CROP
    vf = (
        f"color=c=0x0b101b:s=1920x1080:r=30:d={n_frames/30.0:.4f}[bg];"
        f"[0:v]crop={cw}:{ch}:{cx}:{cy},scale={PIP_SIZE}:{PIP_SIZE}:flags=lanczos,unsharp=5:5:0.20[fg];"
        f"[bg][fg]overlay={PIP_X}:{PIP_Y}:shortest=1,setsar=1"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(src_mp4),
        "-filter_complex", vf, "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ])


def enforce_exact_frames(src_mp4: Path, dst_mp4: Path, n_frames: int):
    vf = f"tpad=stop_mode=clone:stop_duration=1,trim=start_frame=0:end_frame={n_frames},setpts=PTS-STARTPTS,fps=30,scale=1920:1080,setsar=1"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(src_mp4),
        "-vf", vf, "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ])


def make_dark_canvas(dst_mp4: Path, n_frames: int):
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", f"color=c=0x0b101b:s=1920x1080:r=30:d={n_frames/30.0:.4f}",
        "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ])


def main():
    fps = 30
    total_frames = int(META["total_frames"])
    segs = dict(META["segments"])
    ordered = ["talk1", "talk2a", "talk2b", "cinema_m1", "cinema_m2", "proof_gallery", "talk5a", "talk5b"]
    talking_names = ["talk1", "talk2a", "talk2b", "talk5a", "talk5b"]

    bounds = {}
    cur_f = 0
    for idx, name in enumerate(ordered):
        t0, t1 = segs[name]
        f0 = cur_f
        f1 = total_frames if idx == len(ordered) - 1 else int(round(t1 * fps))
        bounds[name] = (f0, f1, f1 - f0, t0, t1)
        cur_f = f1

    for tn in talking_names:
        assert tn in AUDIT and AUDIT[tn]["ok"], f"HARD STOP: {tn} failed slot_match_audit.json!"

    sync_cache = QC / "ep120_sync_reports.json"
    sync_reports = json.loads(sync_cache.read_text()) if sync_cache.exists() else {}
    wm = None
    part_files = []

    for name in ordered:
        f0, f1, nf, t0, t1 = bounds[name]
        part_mp4 = PARTS / f"{name}.mp4"
        print(f"\n>>> SEGMENT {name}: frames [{f0}..{f1}) ({nf}f, {t0:.3f}s..{t1:.3f}s)")
        if part_mp4.exists() and part_mp4.stat().st_size > 10000 and (name not in talking_names or name in sync_reports):
            print(f"  [CACHED] Reusing {part_mp4.name}")
            part_files.append(part_mp4)
            continue

        if name in talking_names:
            if wm is None:
                wm = WhisperModel("small", device="cpu", compute_type="int8")
            src_clip = RAW / AUDIT[name]["clip"]
            raw_sync = SYNCED / f"{name}_synced.mp4"
            locked = SYNCED / f"{name}_locked.mp4"
            rep = sync_talking_segment(
                src_mp4=src_clip, vo_whisper_words=VO_WORDS, vo_wav_path=VO_WAV,
                vo_t0=t0, vo_t1=t1, out_mp4=raw_sync, whisper_model=wm,
                mouth_box=tuple(FULL_MOUTH_BOX),
                zoom=1.0, cx=0.50, cy=0.50, out_fps=fps,
                enforce_raw_gate=True,
                lead_ms_override={"talk2b": -230.0, "talk5b": -150.0}.get(name),
            )
            sync_reports[name] = rep
            lab_color_lock(raw_sync, locked, ANCHOR, weight=0.36, sharpen=True)
            if name in ("talk2a", "talk2b"):
                make_pip_canvas(locked, part_mp4, nf)
            else:
                enforce_exact_frames(locked, part_mp4, nf)

        elif name in ("cinema_m1", "cinema_m2"):
            broll_src = RAW / AUDIT[name]["clip"]
            tmp_b = SYNCED / f"{name}_smooth.mp4"
            smooth_broll_60fps(broll_src, tmp_b, target_dur=nf / fps, out_fps=fps)
            enforce_exact_frames(tmp_b, part_mp4, nf)

        elif name == "proof_gallery":
            make_dark_canvas(part_mp4, nf)

        part_files.append(part_mp4)

    sync_cache.write_text(json.dumps(sync_reports, ensure_ascii=False, indent=2), encoding="utf-8")

    concat_txt = PARTS / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in part_files) + "\n")
    base_mp4 = EP / "overlay/_base_timeline.mp4"
    print("\n=== CONCATENATING BASE TIMELINE ===")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
        str(base_mp4)
    ])

    print("=== COMPOSITING RGBA EDITORIAL OVERLAY + MIXED AUDIO -> 16:9 MASTER ===")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(base_mp4),
        "-i", str(RGBA_MOV),
        "-i", str(MIX_WAV),
        "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high", "-level", "4.2",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(MASTER_16X9)
    ])
    print(f"16:9 MASTER READY: {MASTER_16X9} ({MASTER_16X9.stat().st_size/1e6:.2f} MB)")

    print("=== BUILDING 9:16 VERTICAL MASTER FOR XIAOHONGSHU ===")
    fc_9x16 = (
        "[0:v]split=2[bg][fg];"
        "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=36:4,eq=brightness=-0.10:saturation=1.10[bgb];"
        "[fg]scale=1080:-2:flags=lanczos[fgm];"
        "[bgb][fgm]overlay=0:(H-h)/2,format=yuv420p[v]"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(MASTER_16X9),
        "-filter_complex", fc_9x16, "-map", "[v]", "-map", "0:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "copy",
        "-movflags", "+faststart", str(MASTER_XHS_9X16)
    ])
    print(f"9:16 XHS READY: {MASTER_XHS_9X16} ({MASTER_XHS_9X16.stat().st_size/1e6:.2f} MB)")

    print("\n=== RUNNING ZERO-BYPASS MASTER VERIFIER ===")
    talking_cfg = []
    for name in talking_names:
        f0, f1, _, _, _ = bounds[name]
        ws = sync_reports[name]["warp_stats"]
        is_pip = name in ("talk2a", "talk2b")
        talking_cfg.append({
            "name": name,
            "start": round(f0 / fps, 3),
            "end": round(f1 / fps, 3),
            "mouth_box": PIP_MOUTH_BOX if is_pip else FULL_MOUTH_BOX,
            "face_box": PIP_FACE_BOX if is_pip else FULL_FACE_BOX,
            "coverage": ws["coverage"],
            "median_word_err_ms": ws["median_word_err_ms"],
            "p95_word_err_ms": ws["p95_word_err_ms"],
        })
    broll_cfg = [
        {"name": "cinema_m1", "start": round(bounds["cinema_m1"][0] / fps, 3), "end": round(bounds["cinema_m1"][1] / fps, 3)},
        {"name": "cinema_m2", "start": round(bounds["cinema_m2"][0] / fps, 3), "end": round(bounds["cinema_m2"][1] / fps, 3)},
    ]
    ver = verify_master(
        master_mp4=MASTER_16X9, vo_wav=VO_WAV,
        talking_segs=talking_cfg, broll_segs=broll_cfg,
        out_json=QC / "zero_freeze_verify_report.json",
        out_strip_jpg=QC / "lip_5f_onset_strip.jpg",
    )
    print(json.dumps(ver, ensure_ascii=False, indent=2))
    assert ver["passed"], f"MASTER VERIFIER FAILED: {ver['failures']}"

    print("=== GENERATING QC GRIDS & DUAL-EAR AUDIO CLIPS ===")
    dur = float(META["duration"])
    ts_list = np.linspace(0.4, max(0.8, dur - 0.4), 16)
    thumbs = []
    for i, ts in enumerate(ts_list):
        p = QC / f"_g_{i:02d}.jpg"
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(MASTER_16X9), "-vframes", "1", "-vf", "scale=480:270", str(p)])
        thumbs.append(cv2.imread(str(p)))
        p.unlink(missing_ok=True)
    rows = [np.hstack(thumbs[r*4:(r+1)*4]) for r in range(4)]
    cv2.imwrite(str(QC / "final_16x9_16grid.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])

    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(MASTER_16X9), "-t", "15", "-vn", "-ac", "2", "-ar", "48000", str(QC / "final_mp4_head15s.wav")])
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", "15", "-i", str(MASTER_16X9), "-t", "15", "-vn", "-ac", "2", "-ar", "48000", str(QC / "final_mp4_mid15s.wav")])
    print("ALL EP120 MASTER + ZERO-BYPASS + QC ARTIFACTS READY!")


if __name__ == "__main__":
    main()
