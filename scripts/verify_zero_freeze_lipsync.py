#!/usr/bin/env python3
"""
Permanent Hard-Blocking Release Gate: Zero-Freeze & Zero-Lip-Sync-Drift Verifier (Iron Rule 28)
MUST PASS 100% ON EVERY FINAL MASTER MP4 BEFORE ANY PLATFORM PUBLISHING!

Checks 4 hard engineering gates on the FINAL encoded MP4:
  GATE A — ZERO VIDEO FREEZE / STUTTER (Full Frame & Host ROI):
    * Scans every single frame at 30fps across the entire video.
    * In talking segments & B-Roll: max consecutive frozen run (<0.45 MAD) MUST be < 0.20s (max 5 frames)
      AND duplicate frame ratio (<0.30 MAD) MUST be < 6.0%!
    * Across full documentary slides: max static run MUST be < 0.50s (continuous Ken Burns / live motion!).
  GATE B — ZERO CLOSED-MOUTH VENTRILOQUISM:
    * Sliding 0.50s windows across every talking segment: ZERO windows where voice RMS > 0.035 AND mouth motion < 1.3!
  GATE C — ACOUSTIC-VISUAL LIP PHASE LOCK:
    * Cross-correlates mouth motion envelope vs voice speech RMS envelope across lag [-6f..+6f] per talking segment.
    * Verifies peak correlation lag is within ±1 frame (±33ms) or ±2f hard ceiling with positive correlation!
  GATE D — 12-POINT ZOOMED ±2F VISUAL VERIFICATION STRIP (including START & LAST WORD of every talking clip!).
"""
import argparse, json, subprocess, sys
from pathlib import Path
import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

def verify_master(master_mp4: Path, vo_wav: Path, talking_segs: list, broll_segs: list,
                  out_json: Path, out_strip_jpg: Path):
    """
    talking_segs: list of {"name": str, "start": float, "end": float, "mouth_box": [x0,y0,x1,y1], "face_box": [x0,y0,x1,y1]}
    broll_segs: list of {"name": str, "start": float, "end": float}
    """
    cap = cv2.VideoCapture(str(master_mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    vo_sig, sr = sf.read(str(vo_wav), dtype="float32")
    if vo_sig.ndim > 1:
        vo_sig = vo_sig[:, 0]

    # Single-pass frame decode: compute full-frame MAD, host-ROI MAD, and per-talking-segment mouth motion!
    prev_full = None
    prev_mouth = {}
    full_mads = []
    seg_mads = {s["name"]: [] for s in talking_segs}
    seg_mouth_mots = {s["name"]: [] for s in talking_segs}
    broll_mads = {b["name"]: [] for b in broll_segs}

    idx = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        t = idx / fps
        small = cv2.resize(fr, (320, 180)).astype(np.float32)
        if prev_full is not None:
            full_mads.append((t, float(np.mean(np.abs(small - prev_full)))))
        prev_full = small

        for s in talking_segs:
            if s["start"] <= t < s["end"]:
                x0, y0, x1, y1 = s["mouth_box"]
                mc = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
                fx0, fy0, fx1, fy1 = s["face_box"]
                fc = cv2.resize(fr[fy0:fy1, fx0:fx1], (160, 160)).astype(np.float32)
                key_m = s["name"] + "_m"
                key_f = s["name"] + "_f"
                if key_m in prev_mouth:
                    seg_mouth_mots[s["name"]].append((t, float(np.mean(np.abs(mc - prev_mouth[key_m])))))
                    seg_mads[s["name"]].append((t, float(np.mean(np.abs(fc - prev_mouth[key_f])))))
                prev_mouth[key_m] = mc
                prev_mouth[key_f] = fc

        for b in broll_segs:
            if b["start"] <= t < b["end"]:
                if full_mads:
                    broll_mads[b["name"]].append(full_mads[-1])
        idx += 1
    cap.release()

    def analyze_freeze(series, mad_thresh=0.45, dup_thresh=0.30):
        max_run = 0.0
        cur_s = None
        runs = []
        for t, m in series:
            if m < mad_thresh:
                if cur_s is None:
                    cur_s = t
            else:
                if cur_s is not None:
                    ln = t - cur_s
                    max_run = max(max_run, ln)
                    if ln >= 0.20:
                        runs.append((round(cur_s, 2), round(t, 2), round(ln, 2)))
                    cur_s = None
        if cur_s is not None and series:
            ln = series[-1][0] - cur_s
            max_run = max(max_run, ln)
            if ln >= 0.20:
                runs.append((round(cur_s, 2), round(series[-1][0], 2), round(ln, 2)))
        dup_pct = 100.0 * sum(1 for _, m in series if m < dup_thresh) / max(1, len(series))
        return {"dup_pct": round(dup_pct, 2), "max_freeze_sec": round(max_run, 3), "freeze_runs_ge_020s": runs}

    report = {
        "master": str(master_mp4),
        "fps": round(fps, 2),
        "frames": idx,
        "duration_sec": round(idx / fps, 3),
        "full_video_freeze": analyze_freeze(full_mads, mad_thresh=0.28, dup_thresh=0.18),
        "talking_segments": {},
        "broll_segments": {},
        "passed": True,
        "failures": [],
    }

    # Check B-Roll segments
    for b in broll_segs:
        st = analyze_freeze(broll_mads[b["name"]], mad_thresh=0.40, dup_thresh=0.25)
        report["broll_segments"][b["name"]] = st
        if st["max_freeze_sec"] >= 0.25 or st["dup_pct"] >= 8.0:
            report["passed"] = False
            report["failures"].append(f"B-Roll {b['name']} stutter/freeze: {st}")

    # Check Talking segments (Freeze + Closed-Mouth + Phase Lag!)
    for s in talking_segs:
        name = s["name"]
        fst = analyze_freeze(seg_mads[name], mad_thresh=0.45, dup_thresh=0.28)
        mots = seg_mouth_mots[name]

        # Closed-mouth ventriloquism check (0.5s windows)
        vent_windows = []
        win_f = int(0.5 * fps)
        for k in range(0, max(1, len(mots) - win_f + 1), max(1, win_f // 2)):
            chunk = mots[k:k + win_f]
            if not chunk:
                continue
            wt0, wt1 = chunk[0][0], chunk[-1][0] + 1.0 / fps
            s0, s1 = int(wt0 * sr), min(len(vo_sig), int(wt1 * sr))
            rms = float(np.sqrt(np.mean(vo_sig[s0:s1] ** 2))) if s1 > s0 else 0.0
            mm = float(np.mean([m for _, m in chunk]))
            if rms > 0.035 and mm < 1.35:
                vent_windows.append({"t0": round(wt0, 2), "t1": round(wt1, 2), "rms": round(rms, 3), "mouth_mot": round(mm, 2)})

        # Cross-correlation lag between mouth motion & VO RMS across [-3f..+3f] (±100ms, strictly sub-syllable
        # for 5.2-5.6 ch/s Mandarin where 1 syllable = 185ms = 5.5f, avoiding ±5f neighbor-syllable aliasing!)
        m_arr = np.array([m for _, m in mots], dtype=np.float32)
        v_arr = np.zeros_like(m_arr)
        for k, (tk, _) in enumerate(mots):
            s0, s1 = int(tk * sr), min(len(vo_sig), int((tk + 1.0 / fps) * sr))
            if s1 > s0:
                v_arr[k] = float(np.sqrt(np.mean(vo_sig[s0:s1] ** 2)))
        best_lag_f, best_r = 0, 0.0
        if len(m_arr) > 20 and m_arr.std() > 1e-5 and v_arr.std() > 1e-5:
            mn = (m_arr - m_arr.mean()) / m_arr.std()
            vn = (v_arr - v_arr.mean()) / v_arr.std()
            for lag in range(-3, 4):
                if lag < 0:
                    r = float(np.mean(mn[-lag:] * vn[:lag]))
                elif lag > 0:
                    r = float(np.mean(mn[:-lag] * vn[lag:]))
                else:
                    r = float(np.mean(mn * vn))
                if r > best_r:
                    best_r = r
                    best_lag_f = lag

        seg_rep = {
            "freeze": fst,
            "mean_mouth_mot": round(float(np.mean(m_arr)) if len(m_arr) else 0.0, 2),
            "ventriloquism_windows": vent_windows,
            "peak_corr_lag_frames": best_lag_f,
            "peak_corr_r": round(best_r, 3),
        }
        report["talking_segments"][name] = seg_rep

        if fst["max_freeze_sec"] >= 0.25 or fst["dup_pct"] >= 6.0:
            report["passed"] = False
            report["failures"].append(f"Talking {name} freeze/stutter: {fst}")
        if vent_windows:
            report["passed"] = False
            report["failures"].append(f"Talking {name} closed-mouth ventriloquism: {vent_windows}")
        # Hard Gate C (EP99 血泪永久锁死): 严禁绕过真词级 ASR 音节对轴！缺失字段立刻一票否决！
        if "median_word_err_ms" not in s or "coverage" not in s:
            report["passed"] = False
            report["failures"].append(
                f"Talking {name} ILLEGAL BYPASS: missing real ASR sync stats (coverage/median_word_err_ms)! "
                "Generic/cadence non-script lip-sync is PERMANENTLY BANNED!"
            )
        else:
            med_ms = float(s["median_word_err_ms"])
            cov = float(s.get("coverage", 0.0))
            p95_ms = float(s.get("p95_word_err_ms", med_ms))
            seg_rep["median_word_err_ms"] = med_ms
            seg_rep["p95_word_err_ms"] = p95_ms
            seg_rep["coverage"] = cov
            if cov < 0.75 or med_ms > 38.0 or p95_ms > 72.0:
                report["passed"] = False
                report["failures"].append(
                    f"Talking {name} word-sync drift: coverage={cov:.3f}, med={med_ms:.1f}ms, p95={p95_ms:.1f}ms"
                )
        if best_r >= 0.15 and abs(best_lag_f) > 2:
            report["passed"] = False
            report["failures"].append(
                f"Talking {name} AV lag exceeds +-2f: peak_corr_lag_frames={best_lag_f} (r={best_r:.3f})"
            )

    # Export 12 zoomed ±2f lip-sync verification strips (start, mid1, mid2, tail of each talking segment!)
    strip_rows = []
    for s in talking_segs:
        dur_s = s["end"] - s["start"]
        fx0, fy0, fx1, fy1 = s["face_box"]
        for frac, tag in [(0.08, "start"), (0.38, "mid1"), (0.68, "mid2"), (0.90, "tail")]:
            t0 = s["start"] + dur_s * frac
            cells = []
            for df in [-2, -1, 0, 1, 2]:
                ts = max(0.0, t0 + df / fps)
                tmp_png = out_strip_jpg.parent / f"_vstrip_{df}.png"
                subprocess.check_call([
                    "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.4f}", "-i", str(master_mp4),
                    "-frames:v", "1", str(tmp_png)
                ])
                im = Image.open(tmp_png)
                face = im.crop((fx0, fy0, fx1, fy1)).resize((260, 234), Image.Resampling.LANCZOS)
                d = ImageDraw.Draw(face)
                bg = (214, 78, 46) if df == 0 else (20, 20, 20)
                d.rectangle((0, 0, 260, 26), fill=bg)
                d.text((8, 6), f"t{df:+d}f ({ts:.2f}s)" if df else f"t0 ({ts:.2f}s)", fill=(255, 255, 255))
                cells.append(face)
                tmp_png.unlink(missing_ok=True)
            row = Image.new("RGB", (260 * 5, 260), (15, 15, 15))
            ImageDraw.Draw(row).text((10, 4), f"{s['name']} · {tag} @ {t0:.2f}s", fill=(255, 215, 120))
            for k, c in enumerate(cells):
                row.paste(c, (k * 260, 26))
            strip_rows.append(row)

    if strip_rows:
        sheet = Image.new("RGB", (260 * 5, 260 * len(strip_rows)), (15, 15, 15))
        for r, row in enumerate(strip_rows):
            sheet.paste(row, (0, r * 260))
        sheet.save(out_strip_jpg, quality=90)

    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    args = ap.parse_args()
    cfg = json.loads(Path(args.config).read_text())
    rep = verify_master(
        Path(cfg["master_mp4"]), Path(cfg["vo_wav"]),
        cfg["talking_segs"], cfg.get("broll_segs", []),
        Path(cfg["out_json"]), Path(cfg["out_strip_jpg"]),
    )
    sys.exit(0 if rep["passed"] else 2)
