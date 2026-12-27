#!/usr/bin/env python3
"""
EP154 Master Builder (端粒到端粒T2T联盟构建最高质量二倍体人类基因组HG002，首次无缝拼齐父母双套染色体并新增超9亿个DNA碱基对，入选《科技日报》2026年国际十大科技新闻 — Style 2 VOGUE Morning Hot-Air Balloons Rising Over Valley Terrace)
- Iron Rule 49–54: EP147 Three-Plane Living Bokeh Parallax tech with Morning Rising Hot-Air Balloons + Zero '总裁们！' opener + 10ms acoustic onset lock + Gate F first-2s micro-audit + 480x480 face_closeup_check.mp4
- Measured on qc/anchor_calm_grid.jpg (1920x1080): FULL_FACE_BOX=[842, 210, 1070, 472], lip center (956, 392), PIP_CROP=(766, 110, 380, 380)
"""
import json
import re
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

from shared.zero_freeze_lipsync import sync_talking_segment, smooth_broll_60fps, norm_py, expand_words_to_syls
from shared.verify_zero_freeze_lipsync import verify_master

EP = ROOT / "ep154_first_diploid_human_genome_hg002"
RAW = EP / "clips/raw"
SYNCED = EP / "clips/synced"
PARTS = EP / "overlay/_parts"
QC = EP / "qc"
OUT = EP / "output"
for d in (SYNCED, PARTS, QC, OUT):
    d.mkdir(parents=True, exist_ok=True)

ANCHOR = EP / "assets/ep154_balloons_valley_anchor_1080p.jpg"
VO_WAV = EP / "audio/vo_master_48k.wav"
MIX_WAV = EP / "audio/ep154_mix_master.wav"
RGBA_MOV = EP / "overlay/ep154_editorial_rgba.mov"
META = json.loads((EP / "overlay/timeline_meta.json").read_text(encoding="utf-8"))
SEG_META = json.loads((EP / "audio/segments_meta.json").read_text(encoding="utf-8"))
LOCKED = json.loads((EP / "audio/vo_words_locked.json").read_text(encoding="utf-8"))
VO_WORDS = [{"w": x["char"], "s": float(x["start"]), "e": float(x["end"])} for x in LOCKED]

MASTER_16X9 = OUT / "总裁的奶糖_EP154_新增超9亿碱基对最高质量二倍体人类基因组构建完成首次拼齐父母双套染色体入选十大科技新闻_16x9终版.mp4"

FULL_FACE_BOX = [842, 210, 1070, 472]
PIP_CROP = (766, 110, 380, 380)
PIP_SIZE = 340
PIP_X, PIP_Y = 1680 - PIP_SIZE // 2, 420 - PIP_SIZE // 2
S = PIP_SIZE / 380.0
PIP_FACE_BOX = [
    PIP_X + int((FULL_FACE_BOX[0] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_FACE_BOX[1] - PIP_CROP[1]) * S),
    PIP_X + int((FULL_FACE_BOX[2] - PIP_CROP[0]) * S),
    PIP_Y + int((FULL_FACE_BOX[3] - PIP_CROP[1]) * S),
]

LEAD_OVERRIDES = {"talk2a": -45.0, "talk2b": 30.0, "talk5a": 100.0, "talk5b": 66.7}
BOX_OVERRIDES = {
    "talk2a": [934, 360, 1006, 392],
    "talk2b": [920, 366, 992, 414],
    "talk5a": [920, 374, 992, 422],
    "talk5b": [920, 370, 992, 418],
}


def detect_active_mouth_box_1080p(mp4_path: Path) -> list[int]:
    cap = cv2.VideoCapture(str(mp4_path))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    idxs = np.linspace(int(n * 0.08), max(int(n * 0.08) + 1, int(n * 0.86)), 24, dtype=int)
    cxs, cys = [], []
    rx0, ry0, rx1, ry1 = 905, 364, 1012, 418
    for idx in idxs:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
        ok, fr = cap.read()
        if not ok:
            continue
        if fr.shape[1] != 1920 or fr.shape[0] != 1080:
            fr = cv2.resize(fr, (1920, 1080), interpolation=cv2.INTER_AREA)
        roi = fr[ry0:ry1, rx0:rx1]
        cr = cv2.cvtColor(roi, cv2.COLOR_BGR2YCrCb)[:, :, 1].astype(np.float32)
        thr = np.percentile(cr, 90.0)
        ys, xs = np.where(cr >= thr)
        if len(xs) > 10:
            cxs.append(rx0 + float(np.median(xs)))
            cys.append(ry0 + float(np.median(ys)))
    cap.release()
    mx = int(round(np.median(cxs))) if cxs else 956
    my = min(414, max(376, int(round(np.median(cys))))) if cys else 392
    return [mx - 36, my - 32, mx + 36, my + 32]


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
    exp_map = {s["name"]: re.sub(r"[^\u4e00-\u9fff]", "", s["text"]) for s in SEG_META["segments"]}
    audit = {}
    for name in ["talk1", "talk2a", "talk2b", "cinema_m1", "cinema_m2", "talk5a", "talk5b"]:
        mp4 = RAW / f"{name}.mp4"
        assert mp4.exists() and mp4.stat().st_size > 100_000, f"Missing raw clip: {mp4}"
        if name.startswith("cinema"):
            audit[name] = {"clip": mp4.name, "ok": True, "type": "broll"}
            continue
        tmp16 = QC / f"_aud_{name}.wav"
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-ar", "16000", "-ac", "1", str(tmp16)])
        a16, _ = sf.read(str(tmp16), dtype="float32")
        tmp16.unlink(missing_ok=True)
        segs, _ = wm.transcribe(a16, language="zh", word_timestamps=True, beam_size=5, initial_prompt=exp_map[name])
        rwords = [{"w": w.word, "s": float(w.start), "e": float(w.end)} for s in segs for w in (s.words or [])]
        asyls = expand_words_to_syls(rwords)
        apys = [x["py"] for x in asyls]
        epys = [norm_py(c) for c in exp_map[name]]
        apys_set = set(apys)
        hit = sum(1 for p in epys if p in apys_set) / max(1, len(epys))
        heard_txt = "".join(w["w"] for w in rwords)
        ok = hit >= 0.72 and len(asyls) >= int(len(epys) * 0.72)
        audit[name] = {
            "clip": mp4.name,
            "ok": bool(ok),
            "recall": round(hit, 3),
            "heard": heard_txt,
            "expected": exp_map[name],
        }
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
    frames = []
    sm, ss = [], []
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
    sm = np.mean(sm, axis=0)
    ss = np.mean(ss, axis=0) + 1e-5
    gain = np.clip(1.0 + weight * (rs / ss - 1.0), 0.90, 1.12)
    bias = weight * (rm - sm * gain)

    vf = "unsharp=5:5:0.14:5:5:0.0" if sharpen else "null"
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", f"{fps:.4f}", "-i", "-",
        "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ], stdin=subprocess.PIPE)
    for fr in frames:
        lab = cv2.cvtColor(fr, cv2.COLOR_BGR2LAB).astype(np.float32)
        for c in range(3):
            lab[..., c] = np.clip(lab[..., c] * gain[c] + bias[c], 0, 255)
        out = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)
        proc.stdin.write(out.tobytes())
    proc.stdin.close()
    assert proc.wait() == 0


def enforce_exact_frames(src_mp4: Path, dst_mp4: Path, n_frames: int):
    cap = cv2.VideoCapture(str(src_mp4))
    frames = []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if fr.shape[1] != 1920 or fr.shape[0] != 1080:
            fr = cv2.resize(fr, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
        frames.append(fr)
    cap.release()
    assert frames, f"No frames in {src_mp4}"
    if len(frames) >= n_frames:
        out_frames = frames[:n_frames]
    else:
        idx = np.linspace(0, len(frames) - 1, n_frames)
        out_frames = [frames[int(round(i))] for i in idx]
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ], stdin=subprocess.PIPE)
    for fr in out_frames:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    assert proc.wait() == 0


def make_pip_canvas(src_mp4: Path, dst_mp4: Path, n_frames: int):
    cx, cy, cw, ch = PIP_CROP
    vf = (
        f"[0:v]crop={cw}:{ch}:{cx}:{cy},scale={PIP_SIZE}:{PIP_SIZE}:flags=lanczos[pip];"
        f"color=c=0x15072C:s=1920x1080:r=30[bg];"
        f"[bg][pip]overlay={PIP_X}:{PIP_Y}:shortest=1"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(src_mp4),
        "-vf", vf, "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        str(dst_mp4)
    ])


def make_solid_canvas(dst_mp4: Path, n_frames: int):
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", f"color=c=0x15072C:s=1920x1080:r=30:d={n_frames/30.0:.4f}",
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

    wm = WhisperModel("small", device="cpu", compute_type="int8")
    print("=== RUNNING SLOT MATCH AUDIT ON RAW FLOW CLIPS ===", flush=True)
    audit = run_slot_match_audit(wm)
    for tn in talking_names:
        assert tn in audit and audit[tn]["ok"], f"HARD STOP: {tn} failed slot_match_audit.json! {audit.get(tn)}"

    raw_mouth_boxes = {}
    master_mouth_boxes = {}
    for tn in talking_names:
        b1080 = BOX_OVERRIDES.get(tn) or detect_active_mouth_box_1080p(RAW / audit[tn]["clip"])
        raw_mouth_boxes[tn] = b1080
        master_mouth_boxes[tn] = to_pip_box(b1080) if tn in ("talk2a", "talk2b") else b1080
        print(f"  [MOUTH BOX {tn}] raw1080={raw_mouth_boxes[tn]} -> master={master_mouth_boxes[tn]}", flush=True)

    bounds = {}
    cur_f = 0
    for idx, name in enumerate(ordered):
        t0, t1 = segs[name]
        f0 = cur_f
        f1 = total_frames if idx == len(ordered) - 1 else int(round(t1 * fps))
        bounds[name] = (f0, f1, f1 - f0, t0, t1)
        cur_f = f1

    sync_cache = QC / "ep154_sync_reports.json"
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
            broll_src = RAW / audit[name]["clip"]
            tmp_b = SYNCED / f"{name}_smooth.mp4"
            smooth_broll_60fps(broll_src, tmp_b, target_dur=nf / fps, out_fps=fps)
            enforce_exact_frames(tmp_b, part_mp4, nf)

        elif name == "proof_gallery":
            make_solid_canvas(part_mp4, nf)

        part_files.append(part_mp4)

    sync_cache.write_text(json.dumps(sync_reports, ensure_ascii=False, indent=2), encoding="utf-8")

    concat_txt = PARTS / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in part_files) + "\n")
    base_mp4 = EP / "overlay/_base_timeline.mp4"
    print("\n=== CONCATENATING BASE TIMELINE ===", flush=True)
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
        str(base_mp4)
    ])

    print("=== COMPOSITING RGBA EDITORIAL OVERLAY + MIXED AUDIO -> 16:9 MASTER ===", flush=True)
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(base_mp4),
        "-i", str(RGBA_MOV),
        "-i", str(MIX_WAV),
        "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "7.5M", "-bufsize", "15M",
        "-profile:v", "high", "-level", "4.2",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(MASTER_16X9)
    ])
    print(f"16:9 MASTER READY: {MASTER_16X9} ({MASTER_16X9.stat().st_size/1e6:.2f} MB)", flush=True)

    print("\n=== RUNNING ZERO-BYPASS MASTER VERIFIER ===", flush=True)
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

    print("=== GENERATING QC GRIDS, FACE CLOSE-UP MP4 & DUAL-EAR AUDIO CLIPS ===", flush=True)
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

    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-ss", f"{bounds['cinema_m1'][3]:.2f}", "-t", f"{bounds['cinema_m2'][4]-bounds['cinema_m1'][3]:.2f}",
        "-i", str(MASTER_16X9), "-vf", "fps=1,scale=480:270,tile=5x5", "-frames:v", "1", str(QC / "broll_1fps_sheet.jpg")
    ])

    t1_e = bounds["talk1"][4]
    t2_e = bounds["talk2b"][4]
    t5_s = bounds["talk5a"][3]
    t5_e = bounds["talk5b"][4]
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-i", str(MASTER_16X9),
        "-filter_complex",
        f"[0:v]trim=0:{t1_e:.3f},setpts=PTS-STARTPTS,crop=340:340:788:140,scale=480:480[v1];"
        f"[0:a]atrim=0:{t1_e:.3f},asetpts=PTS-STARTPTS[a1];"
        f"[0:v]trim={t1_e:.3f}:{t2_e:.3f},setpts=PTS-STARTPTS,crop=260:260:1550:290,scale=480:480[v2];"
        f"[0:a]atrim={t1_e:.3f}:{t2_e:.3f},asetpts=PTS-STARTPTS[a2];"
        f"[0:v]trim={t5_s:.3f}:{t5_e:.3f},setpts=PTS-STARTPTS,crop=340:340:788:140,scale=480:480[v3];"
        f"[0:a]atrim={t5_s:.3f}:{t5_e:.3f},asetpts=PTS-STARTPTS[a3];"
        f"[v1][a1][v2][a2][v3][a3]concat=n=3:v=1:a=1[vo][ao]",
        "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "160k",
        str(MASTER_16X9.parent.parent / "qc/face_closeup_check.mp4")
    ])

    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(MASTER_16X9), "-t", "15", "-vn", "-ac", "2", "-ar", "48000", str(QC / "final_mp4_head15s.wav")])
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", "15", "-i", str(MASTER_16X9), "-t", "15", "-vn", "-ac", "2", "-ar", "48000", str(QC / "final_mp4_mid15s.wav")])

    if "--clean-cache" in sys.argv:
        RGBA_MOV.unlink(missing_ok=True)
        base_mp4.unlink(missing_ok=True)
        shutil.rmtree(PARTS, ignore_errors=True)
        shutil.rmtree(SYNCED, ignore_errors=True)
    print("ALL EP154 MASTER + ZERO-BYPASS + QC ARTIFACTS READY!", flush=True)


if __name__ == "__main__":
    main()
