#!/usr/bin/env python3
"""
EP236 Master Builder — Tencent Dec 31, 2026 All-Hands New Year Letter (Pony Ma Huateng, Martin Lau & Total Office):
All Core Businesses Frontline AI Re-Entrepreneurship, Hy Model Enters Domestic Tier-1 with 100T+ (100万亿+) Daily Token Calls,
28-Year Mission Upgrade from "连接的普惠" to "智能的普惠", Breaking Org Silos for Free Talent/Tech Flow.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

ROOT = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip")
sys.path.insert(0, str(ROOT))

from shared.zero_freeze_lipsync import sync_talking_segment, norm_py, expand_words_to_syls
from shared.verify_zero_freeze_lipsync import verify_master

EP = ROOT / "ep236_breaking_tencent_newyear_letter_100t_tokens_ai_reentrepreneurship"
RAW = EP / "clips/raw"
SYNCED = EP / "clips/synced"
PARTS = EP / "overlay/_parts"
QC = EP / "qc"
OUT = EP / "output"
for d in (RAW, SYNCED, PARTS, QC, OUT):
    d.mkdir(parents=True, exist_ok=True)

ANCHOR = EP / "assets/ep236_shenzhen_bay_terrace_sailboat_anchor_1080p.jpg"
VO_WAV = EP / "audio/vo_master_48k.wav"
MIX_WAV = EP / "audio/ep236_mix_master.wav"
RGBA_MOV = EP / "overlay/ep236_editorial_rgba.mov"
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
VO_WORDS = [{"w": x["char"], "s": float(x["start"]), "e": float(x["end"])} for x in LOCKED]

MASTER_16X9 = OUT / "总裁的奶糖_EP236_腾讯突发跨年全员信官宣全线重新创业日均词元破百万亿拆掉部门高墙_16x9终版.mp4"

# Pixel-measured on qc/_anchor_face_grid.jpg: FULL_FACE_BOX=[876, 248, 1044, 456] (face_width=168px), lip=(960, 414)
FULL_FACE_BOX = [876, 248, 1044, 456]
PIP_CROP = (750, 148, 420, 420)
PIP_SIZE = 340
PIP_X, PIP_Y = 1680 - PIP_SIZE // 2, 420 - PIP_SIZE // 2
S = PIP_SIZE / float(PIP_CROP[2])
PIP_FACE_BOX = [
    PIP_X + int((FULL_FACE_BOX[0] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_FACE_BOX[1] - PIP_CROP[1]) * S),
    PIP_X + int((FULL_FACE_BOX[2] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_FACE_BOX[3] - PIP_CROP[1]) * S),
]

LEAD_OVERRIDES: dict[str, float] = {"talk2a": -5.0}
MOUTH_BOX_OVERRIDES: dict[str, list[int]] = {"talk2a": [918, 397, 990, 433]}
ANCHOR_LIP_XC, ANCHOR_LIP_YC = 960, 414
DEFAULT_LIP_BOX = [ANCHOR_LIP_XC - 36, ANCHOR_LIP_YC - 16, ANCHOR_LIP_XC + 36, ANCHOR_LIP_YC + 16]


def detect_clip_32px_lip_box(src_mp4: Path, fallback: list[int] = DEFAULT_LIP_BOX) -> list[int]:
    cap = cv2.VideoCapture(str(src_mp4))
    xs, ys = [], []
    idx = 0
    rx0, rx1 = ANCHOR_LIP_XC - 44, ANCHOR_LIP_XC + 44
    ry0, ry1 = ANCHOR_LIP_YC - 52, ANCHOR_LIP_YC + 32
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        idx += 1
        if idx % 4 != 1:
            continue
        if fr.shape[1] != 1920 or fr.shape[0] != 1080:
            fr = cv2.resize(fr, (1920, 1080), interpolation=cv2.INTER_LINEAR)
        roi = fr[ry0:ry1, rx0:rx1]
        lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB).astype(np.float32)
        score = lab[..., 1] - 0.30 * np.abs(lab[..., 0] - 135.0)
        thr = np.percentile(score, 94.0)
        yy, xx = np.where(score >= thr)
        if len(xx) >= 10:
            xs.append(rx0 + float(np.median(xx)))
            ys.append(ry0 + float(np.median(yy)))
    cap.release()
    if len(xs) < 4:
        return list(fallback)
    xc = int(round(float(np.median(xs))))
    yc = int(round(float(np.median(ys))))
    return [xc - 36, yc - 16, xc + 36, yc + 16]


def to_pip_box(box1080: list[int]) -> list[int]:
    x0, y0, x1, y1 = box1080
    return [
        PIP_X + int(round((x0 - PIP_CROP[0]) * S)),
        PIP_Y + int(round((y0 - PIP_CROP[1]) * S)),
        PIP_X + int(round((x1 - PIP_CROP[0]) * S)),
        PIP_Y + int(round((y1 - PIP_CROP[1]) * S)),
    ]


def run_slot_match_audit(wm: WhisperModel) -> dict:
    audit_path = EP / "clips/slot_match_audit.json"
    exp_map = {s["name"]: "".join(c for c in s["text"] if "\u4e00" <= c <= "\u9fff") for s in SEG_META["segments"]}
    audit = {}
    for name in ["talk1", "talk2a", "cinema_m1", "talk2b", "cinema_m2", "talk5b"]:
        mp4 = RAW / f"{name}.mp4"
        assert mp4.exists() and mp4.stat().st_size > 100_000, f"Missing raw clip: {mp4}"
        if name.startswith("cinema"):
            audit[name] = {"clip": mp4.name, "ok": True, "type": "real_1080p30_ai_engineering_campus_broll"}
            continue
        tmp16 = QC / f"_aud_{name}.wav"
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ar", "16000", "-ac", "1", str(tmp16)])
        a16, _ = sf.read(str(tmp16), dtype="float32")
        tmp16.unlink(missing_ok=True)
        segs = list(wm.transcribe(a16, language="zh", initial_prompt=exp_map[name], word_timestamps=True, beam_size=5)[0])
        rwords = [{"w": w.word, "s": float(w.start), "e": float(w.end)} for s in segs for w in (s.words or [])]
        asyls = expand_words_to_syls(rwords)
        apys = [x["py"] for x in asyls]
        epys = [norm_py(c) for c in exp_map[name]]
        hit = sum(1 for p in epys if p in set(apys)) / max(1, len(epys))
        if hit < 0.72 or len(asyls) < int(len(epys) * 0.72):
            segs2 = list(wm.transcribe(a16, language="zh", initial_prompt=None, condition_on_previous_text=False, word_timestamps=True, beam_size=5)[0])
            rwords2 = [{"w": w.word, "s": float(w.start), "e": float(w.end)} for s in segs2 for w in (s.words or [])]
            asyls2 = expand_words_to_syls(rwords2)
            apys2 = [x["py"] for x in asyls2]
            hit2 = sum(1 for p in epys if p in set(apys2)) / max(1, len(epys))
            if (len(asyls2) >= int(len(epys) * 0.72) and len(asyls) < int(len(epys) * 0.72)) or hit2 > hit:
                rwords, asyls, apys, hit = rwords2, asyls2, apys2, hit2
        heard_txt = "".join(w["w"] for w in rwords)
        ok = (hit >= 0.72 or (hit >= 0.68 and abs(len(asyls) - len(epys)) <= 1)) and len(asyls) >= int(len(epys) * 0.72)
        audit[name] = {"clip": mp4.name, "ok": bool(ok), "recall": round(hit, 3), "heard": heard_txt, "expected": exp_map[name]}
        print(f"  [AUDIT {name}] ok={ok}, recall={hit*100:.1f}%, heard='{heard_txt}'", flush=True)
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    return audit


def lab_color_lock(src_mp4: Path, dst_mp4: Path, ref_img: Path, weight: float = 0.36, sharpen: bool = True):
    ref = cv2.imread(str(ref_img))
    if ref.shape[1] != 1920 or ref.shape[0] != 1080:
        ref = cv2.resize(ref, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
    x0, y0, x1, y1 = FULL_FACE_BOX
    ref_lab = cv2.cvtColor(ref[y0:y1, x0:x1], cv2.COLOR_BGR2LAB).astype(np.float32)
    rm, rs = ref_lab.mean(axis=(0, 1)), ref_lab.std(axis=(0, 1)) + 1e-5

    cap = cv2.VideoCapture(str(src_mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames, sm, ss = [], [], []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(fr)
        if len(frames) % 5 == 1:
            fl = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2LAB).astype(np.float32)
            sm.append(fl.mean(axis=(0, 1)))
            ss.append(fl.std(axis=(0, 1)))
    cap.release()
    sm_m = np.mean(sm, axis=0)
    ss_m = np.mean(ss, axis=0) + 1e-5

    tmp_mp4 = dst_mp4.with_suffix(".rawlock.mp4")
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", "1920x1080", "-r", f"{fps:.4f}", "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
        str(tmp_mp4)
    ], stdin=subprocess.PIPE)
    for fr in frames:
        lab = cv2.cvtColor(fr, cv2.COLOR_BGR2LAB).astype(np.float32)
        adj = (lab - sm_m) * (rs / ss_m) + rm
        blended = np.clip((1.0 - weight) * lab + weight * adj, 0, 255).astype(np.uint8)
        proc.stdin.write(cv2.cvtColor(blended, cv2.COLOR_LAB2BGR).tobytes())
    proc.stdin.close()
    proc.wait()
    if sharpen:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(tmp_mp4),
            "-vf", "unsharp=5:5:0.14:5:5:0.0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
            str(dst_mp4)
        ])
        tmp_mp4.unlink(missing_ok=True)
    else:
        tmp_mp4.replace(dst_mp4)


def enforce_exact_frames(src_mp4: Path, dst_mp4: Path, n_frames: int):
    cap = cv2.VideoCapture(str(src_mp4))
    frames = []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if fr.shape[1] != 1920 or fr.shape[0] != 1080:
            fr = cv2.resize(fr, (1920, 1080), interpolation=cv2.INTER_LINEAR)
        frames.append(fr)
    cap.release()
    assert frames, f"Empty video {src_mp4}"
    if len(frames) < n_frames:
        cycle = frames + (frames[-2:0:-1] if len(frames) > 2 else frames)
        out_frames = [cycle[i % len(cycle)] for i in range(n_frames)]
    else:
        out_frames = frames[:n_frames]
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", "1920x1080", "-r", "30", "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ], stdin=subprocess.PIPE)
    for fr in out_frames:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()


def make_pip_canvas(src_mp4: Path, dst_mp4: Path, n_frames: int):
    cx0, cy0, cw, ch = PIP_CROP
    cap = cv2.VideoCapture(str(src_mp4))
    frames = []
    while len(frames) < n_frames:
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(fr)
    cap.release()
    while len(frames) < n_frames:
        frames.append(frames[-1])
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", "1920x1080", "-r", "30", "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ], stdin=subprocess.PIPE)
    bg = np.full((1080, 1920, 3), (38, 12, 24), dtype=np.uint8)
    for i, fr in enumerate(frames[:n_frames]):
        canvas = bg.copy()
        dx = 1.45 * float(np.sin(i * 0.36))
        dy = 1.05 * float(np.cos(i * 0.29))
        M = np.float32([[1.0, 0.0, dx], [0.0, 1.0, dy]])
        sub_crop = fr[max(0, cy0 - 4):cy0 + ch + 4, max(0, cx0 - 4):cx0 + cw + 4]
        shifted = cv2.warpAffine(sub_crop, M, (sub_crop.shape[1], sub_crop.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ox, oy = cx0 - max(0, cx0 - 4), cy0 - max(0, cy0 - 4)
        patch = cv2.resize(shifted[oy:oy + ch, ox:ox + cw], (PIP_SIZE, PIP_SIZE), interpolation=cv2.INTER_AREA)
        canvas[PIP_Y:PIP_Y + PIP_SIZE, PIP_X:PIP_X + PIP_SIZE] = patch
        proc.stdin.write(canvas.tobytes())
    proc.stdin.close()
    proc.wait()


def make_solid_canvas(dst_mp4: Path, n_frames: int):
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", f"color=c=0x140726:s=1920x1080:r=30:d={n_frames/30.0:.4f}",
        "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ])


def main():
    meta = json.loads((EP / "overlay/timeline_meta.json").read_text(encoding="utf-8"))
    fps = 30
    total_frames = int(meta["total_frames"])
    segs = dict(meta["segments"])
    ordered = ["talk1", "talk2a", "cinema_m1", "talk2b", "cinema_m2", "proof_gallery", "talk5b"]
    talking_names = ["talk1", "talk2a", "talk2b", "talk5b"]

    wm = WhisperModel("small", device="cpu", compute_type="int8")
    print("=== RUNNING SLOT MATCH AUDIT ON RAW FLOW CLIPS ===", flush=True)
    audit = run_slot_match_audit(wm)
    for tn in talking_names:
        assert tn in audit and audit[tn]["ok"], f"HARD STOP: {tn} failed slot_match_audit.json! {audit.get(tn)}"

    raw_mouth_boxes, master_mouth_boxes = {}, {}
    for tn in talking_names:
        b1080 = MOUTH_BOX_OVERRIDES.get(tn) or detect_clip_32px_lip_box(RAW / audit[tn]["clip"], DEFAULT_LIP_BOX)
        raw_mouth_boxes[tn] = list(b1080)
        master_mouth_boxes[tn] = to_pip_box(b1080) if tn in ("talk2a", "talk2b") else list(b1080)
        print(f"  [MOUTH BOX {tn}] raw1080={raw_mouth_boxes[tn]} -> master={master_mouth_boxes[tn]}", flush=True)

    bounds, cur_f = {}, 0
    for idx, name in enumerate(ordered):
        t0, t1 = segs[name]
        f0 = cur_f
        f1 = total_frames if idx == len(ordered) - 1 else int(round(t1 * fps))
        bounds[name] = (f0, f1, f1 - f0, t0, t1)
        cur_f = f1

    sync_cache = QC / "ep236_sync_reports.json"
    sync_reports = json.loads(sync_cache.read_text()) if sync_cache.exists() else {}
    part_files = []

    for name in ordered:
        f0, f1, nf, t0, t1 = bounds[name]
        part_mp4 = PARTS / f"{name}.mp4"
        print(f"\n>>> SEGMENT {name}: frames [{f0}..{f1}) ({nf}f, {t0:.3f}s..{t1:.3f}s)", flush=True)
        if part_mp4.exists() and part_mp4.stat().st_size > 10000 and (name not in talking_names or name in sync_reports):
            cap_chk = cv2.VideoCapture(str(part_mp4))
            got_f = int(cap_chk.get(cv2.CAP_PROP_FRAME_COUNT))
            cap_chk.release()
            if got_f == nf:
                print(f"  [CACHED EXACT {nf}f] Reusing {part_mp4.name}", flush=True)
                part_files.append(part_mp4)
                continue

        if name in talking_names:
            src_clip = RAW / audit[name]["clip"]
            raw_sync = SYNCED / f"{name}_synced.mp4"
            locked = SYNCED / f"{name}_locked.mp4"
            rep = sync_talking_segment(
                src_mp4=src_clip, vo_whisper_words=VO_WORDS, vo_wav_path=VO_WAV,
                vo_t0=t0, vo_t1=t1, out_mp4=raw_sync, whisper_model=wm,
                mouth_box=tuple(raw_mouth_boxes[name]),
                zoom=1.0, cx=0.50, cy=0.50, out_fps=fps,
                enforce_raw_gate=True,
                lead_ms_override=LEAD_OVERRIDES.get(name),
            )
            sync_reports[name] = rep
            lab_color_lock(raw_sync, locked, ANCHOR, weight=0.36, sharpen=True)
            if name in ("talk2a", "talk2b"):
                make_pip_canvas(locked, part_mp4, nf)
            else:
                enforce_exact_frames(locked, part_mp4, nf)
        elif name in ("cinema_m1", "cinema_m2"):
            enforce_exact_frames(RAW / audit[name]["clip"], part_mp4, nf)
        elif name == "proof_gallery":
            make_solid_canvas(part_mp4, nf)
        part_files.append(part_mp4)

    sync_cache.write_text(json.dumps(sync_reports, ensure_ascii=False, indent=2), encoding="utf-8")

    concat_txt = PARTS / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in part_files) + "\n")
    base_mp4 = EP / "overlay/_base_timeline.mp4"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
        str(base_mp4)
    ])

    pip_mask_png = PARTS / "_pip_hole_mask.png"
    yy, xx = np.ogrid[:1080, :1920]
    dist = np.sqrt((xx - 1680.0) ** 2 + (yy - 420.0) ** 2)
    mask_u8 = np.clip((dist - 158.0) * 255.0, 0, 255).astype(np.uint8)
    cv2.imwrite(str(pip_mask_png), mask_u8)
    t2a_s, t2a_e = bounds["talk2a"][3], bounds["talk2a"][4]
    t2b_s, t2b_e = bounds["talk2b"][3], bounds["talk2b"][4]
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(base_mp4), "-i", str(RGBA_MOV), "-i", str(MIX_WAV),
        "-loop", "1", "-i", str(pip_mask_png),
        "-filter_complex",
        f"[1:v]format=rgba,split=2[ov_rgb][ov_a0];"
        f"[ov_a0]alphaextract[a_orig];"
        f"[3:v]format=gray[a_hole];"
        f"[a_orig][a_hole]blend=all_mode=darken:shortest=1:enable='between(t,{t2a_s:.3f},{t2a_e:.3f})+between(t,{t2b_s:.3f},{t2b_e:.3f})'[a_fixed];"
        f"[ov_rgb][a_fixed]alphamerge[ov_clean];"
        f"[0:v][ov_clean]overlay=0:0:shortest=1,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "7.5M", "-bufsize", "15M",
        "-profile:v", "high", "-level", "4.2",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(MASTER_16X9)
    ])
    print(f"16:9 MASTER READY: {MASTER_16X9} ({MASTER_16X9.stat().st_size/1e6:.2f} MB)", flush=True)

    talking_cfg = []
    for name in talking_names:
        f0, f1, _, _, _ = bounds[name]
        ws = sync_reports[name]["warp_stats"]
        is_pip = name in ("talk2a", "talk2b")
        talking_cfg.append({
            "name": name,
            "start": max(0.0, round((f0 - 0.01) / fps, 5)),
            "end": round((f1 - 0.01) / fps, 5),
            "mouth_box": master_mouth_boxes[name],
            "face_box": PIP_FACE_BOX if is_pip else FULL_FACE_BOX,
            "coverage": ws["coverage"],
            "median_word_err_ms": ws["median_word_err_ms"],
            "p95_word_err_ms": ws["p95_word_err_ms"],
        })
    broll_cfg = [
        {"name": "cinema_m1", "start": round((bounds["cinema_m1"][0] - 0.01) / fps, 5), "end": round((bounds["cinema_m1"][1] - 0.01) / fps, 5)},
        {"name": "cinema_m2", "start": round((bounds["cinema_m2"][0] - 0.01) / fps, 5), "end": round((bounds["cinema_m2"][1] - 0.01) / fps, 5)},
    ]
    ver = verify_master(
        master_mp4=MASTER_16X9, vo_wav=VO_WAV,
        talking_segs=talking_cfg, broll_segs=broll_cfg,
        out_json=QC / "zero_freeze_verify_report.json",
        out_strip_jpg=QC / "lip_5f_onset_strip.jpg",
    )
    print(json.dumps(ver, ensure_ascii=False, indent=2), flush=True)
    assert ver["passed"], f"MASTER VERIFIER FAILED: {ver['failures']}"

    dur = float(meta["duration"])
    ts_list = np.linspace(0.4, max(0.8, dur - 0.4), 16)
    thumbs = []
    for i, ts in enumerate(ts_list):
        p = QC / f"_g_{i:02d}.jpg"
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(MASTER_16X9), "-vframes", "1", "-vf", "scale=480:270", str(p)])
        thumbs.append(cv2.imread(str(p)))
        p.unlink(missing_ok=True)
    rows = [np.hstack(thumbs[r * 4:(r + 1) * 4]) for r in range(4)]
    cv2.imwrite(str(QC / "final_16x9_16grid.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])

    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(MASTER_16X9),
        "-filter_complex",
        f"[0:v]trim={bounds['cinema_m1'][3]:.2f}:{bounds['cinema_m1'][4]:.2f},setpts=PTS-STARTPTS[b1];"
        f"[0:v]trim={bounds['cinema_m2'][3]:.2f}:{bounds['cinema_m2'][4]:.2f},setpts=PTS-STARTPTS[b2];"
        f"[b1][b2]concat=n=2:v=1:a=0,fps=1,scale=480:270,tile=6x5[out]",
        "-map", "[out]", "-frames:v", "1", str(QC / "broll_1fps_sheet.jpg")
    ])

    t1_e = bounds["talk1"][4]
    t5_s, t5_e = bounds["talk5b"][3], bounds["talk5b"][4]
    cx0, cy0, cw, ch = PIP_CROP
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(MASTER_16X9),
        "-filter_complex",
        f"[0:v]trim=0:{t1_e:.3f},setpts=PTS-STARTPTS,crop={cw}:{ch}:{cx0}:{cy0},scale=480:480[v1];"
        f"[0:a]atrim=0:{t1_e:.3f},asetpts=PTS-STARTPTS[a1];"
        f"[0:v]trim={t2a_s:.3f}:{t2a_e:.3f},setpts=PTS-STARTPTS,crop=260:260:1550:290,scale=480:480[v2];"
        f"[0:a]atrim={t2a_s:.3f}:{t2a_e:.3f},asetpts=PTS-STARTPTS[a2];"
        f"[0:v]trim={t2b_s:.3f}:{t2b_e:.3f},setpts=PTS-STARTPTS,crop=260:260:1550:290,scale=480:480[v3];"
        f"[0:a]atrim={t2b_s:.3f}:{t2b_e:.3f},asetpts=PTS-STARTPTS[a3];"
        f"[0:v]trim={t5_s:.3f}:{t5_e:.3f},setpts=PTS-STARTPTS,crop={cw}:{ch}:{cx0}:{cy0},scale=480:480[v4];"
        f"[0:a]atrim={t5_s:.3f}:{t5_e:.3f},asetpts=PTS-STARTPTS[a4];"
        f"[v1][a1][v2][a2][v3][a3][v4][a4]concat=n=4:v=1:a=1[vo][ao]",
        "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "160k",
        str(QC / "face_closeup_check.mp4")
    ])

    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(MASTER_16X9), "-t", "15", "-vn", "-ac", "2", "-ar", "48000", str(QC / "final_mp4_head15s.wav")])
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", "15", "-i", str(MASTER_16X9), "-t", "15", "-vn", "-ac", "2", "-ar", "48000", str(QC / "final_mp4_mid15s.wav")])

    if "--clean-cache" in sys.argv:
        RGBA_MOV.unlink(missing_ok=True)
        base_mp4.unlink(missing_ok=True)
        shutil.rmtree(PARTS, ignore_errors=True)
        shutil.rmtree(SYNCED, ignore_errors=True)
    print("ALL EP236 MASTER + ZERO-BYPASS + QC ARTIFACTS READY!", flush=True)


if __name__ == "__main__":
    main()
