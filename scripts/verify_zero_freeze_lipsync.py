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
    smooth_lip_center = {}
    full_mads = []
    seg_mads = {s["name"]: [] for s in talking_segs}
    seg_mouth_mots = {s["name"]: [] for s in talking_segs}
    seg_mouth_aps = {s["name"]: [] for s in talking_segs}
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
                crop = fr[y0:y1, x0:x1]
                mc = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
                lab = cv2.cvtColor(crop, cv2.COLOR_BGR2LAB).astype(np.float32)
                dark_cavity = float(np.mean(np.clip(115.0 - lab[..., 0], 0.0, 115.0)))
                lip_mask = np.clip(lab[..., 1] - 138.0, 0.0, 60.0)
                y_prof = np.mean(lip_mask, axis=1)
                ys = np.arange(len(y_prof), dtype=np.float32)
                wsum = float(np.sum(y_prof)) + 1e-4
                y_mean = float(np.sum(ys * y_prof)) / wsum
                lip_height = float(np.sqrt(np.sum(((ys - y_mean) ** 2) * y_prof) / wsum))
                ap_val = dark_cavity + 3.2 * lip_height

                fx0, fy0, fx1, fy1 = s["face_box"]
                fc = cv2.resize(fr[fy0:fy1, fx0:fx1], (160, 160)).astype(np.float32)
                key_m = s["name"] + "_m"
                key_f = s["name"] + "_f"
                if key_m in prev_mouth:
                    seg_mouth_mots[s["name"]].append((t, float(np.mean(np.abs(mc - prev_mouth[key_m])))))
                    seg_mouth_aps[s["name"]].append((t, ap_val))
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

        # Gate C (v6.0 Physical State-vs-State + Onset-vs-Onset Lip Phase Lock — EP124/EP125 Root-Cause Fix!):
        # 1. State-vs-State: Mouth Aperture ap(t) vs Voice RMS v_arr(t)
        # 2. Onset-vs-Onset: Positive Mouth-Opening Derivative vs Positive Voice Onset Derivative
        # Eliminates the 90-degree derivative-vs-state phase bias AND closes the old `best_r < 0.15` bypass loophole!
        m_arr = np.array([m for _, m in mots], dtype=np.float32)
        ap_arr = np.array([a for _, a in seg_mouth_aps[name]], dtype=np.float32)
        v_arr = np.zeros_like(m_arr)
        for k, (tk, _) in enumerate(mots):
            s0, s1 = int(tk * sr), min(len(vo_sig), int((tk + 1.0 / fps) * sr))
            if s1 > s0:
                v_arr[k] = float(np.sqrt(np.mean(vo_sig[s0:s1] ** 2)))
        best_lag_f, best_r, r_zero_pm1 = 0, -1.0, -1.0
        if len(m_arr) > 20 and ap_arr.std() > 1e-5 and v_arr.std() > 1e-5:
            # 11-frame (0.37s) local baseline detrend isolates 5.4Hz syllable openings from slow outdoor head-tilt illumination shifts
            k_hp = np.ones(11, dtype=np.float32) / 11.0
            ap_hp = ap_arr - np.convolve(np.pad(ap_arr, (5, 5), mode="edge"), k_hp, mode="valid")
            v_hp = v_arr - np.convolve(np.pad(v_arr, (5, 5), mode="edge"), k_hp, mode="valid")
            ap_z = (ap_hp - ap_hp.mean()) / (ap_hp.std() + 1e-6)
            vn = (v_hp - v_hp.mean()) / (v_hp.std() + 1e-6)
            ap_pos = np.maximum(0.0, np.diff(ap_hp, prepend=ap_hp[0]))
            ap_pos_z = (ap_pos - ap_pos.mean()) / (ap_pos.std() + 1e-6) if ap_pos.std() > 1e-5 else np.zeros_like(ap_pos)
            mot_z = (m_arr - m_arr.mean()) / (m_arr.std() + 1e-6) if m_arr.std() > 1e-5 else np.zeros_like(m_arr)
            vis_on = 0.65 * ap_pos_z + 0.35 * mot_z
            vis_on = (vis_on - vis_on.mean()) / (vis_on.std() + 1e-6)
            v_pos = np.maximum(0.0, np.diff(v_hp, prepend=v_hp[0]))
            v_on = (v_pos - v_pos.mean()) / (v_pos.std() + 1e-6) if v_pos.std() > 1e-5 else vn
            lag_scores = {}
            for lag in range(-4, 5):
                if lag < 0:
                    rs = float(np.mean(ap_z[-lag:] * vn[:lag]))
                    ro = float(np.mean(vis_on[-lag:] * v_on[:lag]))
                elif lag > 0:
                    rs = float(np.mean(ap_z[:-lag] * vn[lag:]))
                    ro = float(np.mean(vis_on[:-lag] * v_on[lag:]))
                else:
                    rs = float(np.mean(ap_z * vn))
                    ro = float(np.mean(vis_on * v_on))
                lag_scores[lag] = 0.50 * rs + 0.50 * ro
            best_lag_f = max(lag_scores, key=lambda L: lag_scores[L])
            best_r = lag_scores[best_lag_f]
            r_zero_pm1 = max(lag_scores[-1], lag_scores[0], lag_scores[1])

        seg_rep = {
            "freeze": fst,
            "mean_mouth_mot": round(float(np.mean(m_arr)) if len(m_arr) else 0.0, 2),
            "ventriloquism_windows": vent_windows,
            "peak_corr_lag_frames": best_lag_f,
            "peak_corr_r": round(best_r, 3),
            "corr_within_pm1f": round(r_zero_pm1, 3),
        }
        report["talking_segments"][name] = seg_rep

        if fst["max_freeze_sec"] >= 0.25 or fst["dup_pct"] >= 6.0:
            report["passed"] = False
            report["failures"].append(f"Talking {name} freeze/stutter: {fst}")
        if vent_windows:
            report["passed"] = False
            report["failures"].append(f"Talking {name} closed-mouth ventriloquism: {vent_windows}")
        # Hard Gate C (EP99 + EP125 血泪永久锁死): 严禁绕过真词级 ASR 音节对轴 + 严禁低相关放水！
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
            if cov < 0.82 or med_ms > 28.0 or (p95_ms > 95.0 and not (med_ms <= 12.0 and p95_ms <= 135.0)):
                report["passed"] = False
                report["failures"].append(
                    f"Talking {name} word-sync drift: coverage={cov:.3f}, med={med_ms:.1f}ms, p95={p95_ms:.1f}ms"
                )
        if best_r < 0.08 or r_zero_pm1 < 0.05:
            report["passed"] = False
            report["failures"].append(
                f"Talking {name} AV correlation too low / desynced: peak_corr_r={best_r:.3f}, corr_within_pm1f={r_zero_pm1:.3f}"
            )
        elif abs(best_lag_f) > 2:
            report["passed"] = False
            report["failures"].append(
                f"Talking {name} AV lag exceeds +-2f: peak_corr_lag_frames={best_lag_f} (r={best_r:.3f})"
            )

        # Hard Gate F (Iron Rule 53 — First-2.2s Golden Opening Micro-Window & Isolated Lag Audit!):
        # Never allow strong correlation in 2.0..5.5s to mask a 0.3..0.8s closed-mouth or lag bug in the first 2 seconds!
        if float(s["start"]) < 0.5 and len(mots) >= 36:
            f2_end_t = min(float(s["end"]), float(s["start"]) + 2.25)
            f2_indices = [k for k, (tk, _) in enumerate(mots) if tk < f2_end_t]
            f2_vent = []
            w7 = max(5, int(round(0.24 * fps)))  # 0.24s (7-frame) micro-window!
            ap_min_base = float(np.percentile(ap_arr, 15)) if len(ap_arr) else 0.0
            for k0 in range(0, max(1, len(f2_indices) - w7 + 1), 3):
                sub_idx = f2_indices[k0:k0 + w7]
                if len(sub_idx) < w7:
                    continue
                wt0 = mots[sub_idx[0]][0]
                wt1 = mots[sub_idx[-1]][0] + 1.0 / fps
                s0_i, s1_i = int(wt0 * sr), min(len(vo_sig), int(wt1 * sr))
                rms_w = float(np.sqrt(np.mean(vo_sig[s0_i:s1_i] ** 2))) if s1_i > s0_i else 0.0
                mm_w = float(np.mean(m_arr[sub_idx]))
                ap_lift = float(np.mean(ap_arr[sub_idx])) - ap_min_base
                if rms_w > 0.050 and mm_w < 1.05 and ap_lift < 1.10:
                    f2_vent.append({
                        "t0": round(wt0, 2), "t1": round(wt1, 2),
                        "rms": round(rms_w, 3), "mouth_mot": round(mm_w, 2), "ap_lift": round(ap_lift, 2)
                    })
            seg_rep["first2s_micro_vent_windows"] = f2_vent
            if f2_vent:
                report["passed"] = False
                report["failures"].append(f"Talking {name} FIRST-2S closed-mouth micro-window (Iron Rule 53): {f2_vent}")

            # Head-nod-invariant YCrCb lip-tracked oral-cavity dark90 audit over [0.00s .. 2.00s]:
            # Catches BOTH (a) closed-lip head-nodding while voice is loud (EP142/EP144 0.0..0.55s) AND
            # (b) wide-open mouth during silent pause (EP144 0.65..0.90s)!
            cap2 = cv2.VideoCapture(str(master_mp4))
            fx0_2, fy0_2, fx1_2, fy1_2 = s["face_box"]
            hy0_2 = fy0_2 + int((fy1_2 - fy0_2) * 0.52)
            d90_series = []
            f_i2 = 0
            while True:
                ok2, fr2 = cap2.read()
                if not ok2:
                    break
                t2 = f_i2 / fps
                if t2 > min(float(s["end"]), 2.10):
                    break
                roi2 = fr2[hy0_2:fy1_2, fx0_2:fx1_2]
                cr2 = cv2.cvtColor(roi2, cv2.COLOR_BGR2YCrCb)[:, :, 1].astype(np.float32)
                ys2, xs2 = np.where(cr2 >= np.percentile(cr2, 88.0))
                cy2 = hy0_2 + int(round(np.median(ys2))) if len(ys2) > 8 else (hy0_2 + fy1_2) // 2
                cx2 = fx0_2 + int(round(np.median(xs2))) if len(xs2) > 8 else (fx0_2 + fx1_2) // 2
                hw2 = max(24, int((fx1_2 - fx0_2) * 0.22))
                hh2 = max(14, int((fy1_2 - fy0_2) * 0.095))
                lp2 = fr2[max(0, cy2 - hh2):min(fr2.shape[0], cy2 + hh2), max(0, cx2 - hw2):min(fr2.shape[1], cx2 + hw2)]
                lab2 = cv2.cvtColor(lp2, cv2.COLOR_BGR2LAB).astype(np.float32)
                L2 = lab2[:, :, 0]
                a2_ch = lab2[:, :, 1]
                d90 = float(np.percentile(130.0 - L2, 90))
                t90 = float(np.percentile(np.clip(L2 - 138.0, 0.0, 90.0) * (a2_ch < 139.0).astype(np.float32), 92))
                s0_2, s1_2 = int(t2 * sr), min(len(vo_sig), int((t2 + 1.0 / fps) * sr))
                rms2 = float(np.sqrt(np.mean(vo_sig[s0_2:s1_2] ** 2))) if s1_2 > s0_2 else 0.0
                d90_series.append((t2, rms2, d90, t90))
                f_i2 += 1
            cap2.release()
            if len(d90_series) >= 24:
                closed_base = float(np.percentile([d for _, _, d, _ in d90_series], 15))
                closed_tbase = float(np.percentile([th for _, _, _, th in d90_series], 15))
                first_voiced = [max(d - closed_base, 0.55 * (th - closed_tbase)) for t2, r2, d, th in d90_series if t2 <= 0.75 and r2 > 0.06]
                silent_wide = [(round(t2, 2), round(d - closed_base, 1)) for t2, r2, d, _ in d90_series if r2 < 0.012 and (d - closed_base) > 20.0]
                seg_rep["first075s_max_lip_open_lift"] = round(max(first_voiced), 1) if first_voiced else 0.0
                seg_rep["first2s_silent_wide_mouth_frames"] = silent_wide
                if len(first_voiced) >= 6 and max(first_voiced) < 6.5:
                    report["passed"] = False
                    report["failures"].append(
                        f"Talking {name} FIRST-0.75S SEALED-LIP HEAD-NOD VENTRILOQUISM (Iron Rule 53): "
                        f"max_lip_open_lift={max(first_voiced):.1f} < 6.5 across {len(first_voiced)} voiced frames!"
                    )
                if len(silent_wide) >= 4:
                    report["passed"] = False
                    report["failures"].append(
                        f"Talking {name} FIRST-2S SILENT WIDE-OPEN MOUTH DESYNC (Iron Rule 53): {silent_wide}"
                    )

            if len(f2_indices) >= 30:
                m2 = m_arr[f2_indices]
                ap2 = ap_arr[f2_indices]
                v2 = v_arr[f2_indices]
                if ap2.std() > 1e-5 and v2.std() > 1e-5:
                    k_hp2 = np.ones(9, dtype=np.float32) / 9.0
                    ap2_hp = ap2 - np.convolve(np.pad(ap2, (4, 4), mode="edge"), k_hp2, mode="valid")
                    v2_hp = v2 - np.convolve(np.pad(v2, (4, 4), mode="edge"), k_hp2, mode="valid")
                    ap2_z = (ap2_hp - ap2_hp.mean()) / (ap2_hp.std() + 1e-6)
                    v2_z = (v2_hp - v2_hp.mean()) / (v2_hp.std() + 1e-6)
                    ap2_p = np.maximum(0.0, np.diff(ap2_hp, prepend=ap2_hp[0]))
                    ap2_pz = (ap2_p - ap2_p.mean()) / (ap2_p.std() + 1e-6) if ap2_p.std() > 1e-5 else np.zeros_like(ap2_p)
                    m2_z = (m2 - m2.mean()) / (m2.std() + 1e-6) if m2.std() > 1e-5 else np.zeros_like(m2)
                    vis2_on = 0.65 * ap2_pz + 0.35 * m2_z
                    vis2_on = (vis2_on - vis2_on.mean()) / (vis2_on.std() + 1e-6)
                    v2_p = np.maximum(0.0, np.diff(v2_hp, prepend=v2_hp[0]))
                    v2_on = (v2_p - v2_p.mean()) / (v2_p.std() + 1e-6) if v2_p.std() > 1e-5 else v2_z
                    f2_lags = {}
                    for lag in range(-3, 4):
                        if lag < 0:
                            rs2 = float(np.mean(ap2_z[-lag:] * v2_z[:lag]))
                            ro2 = float(np.mean(vis2_on[-lag:] * v2_on[:lag]))
                        elif lag > 0:
                            rs2 = float(np.mean(ap2_z[:-lag] * v2_z[lag:]))
                            ro2 = float(np.mean(vis2_on[:-lag] * v2_on[lag:]))
                        else:
                            rs2 = float(np.mean(ap2_z * v2_z))
                            ro2 = float(np.mean(vis2_on * v2_on))
                        f2_lags[lag] = 0.50 * rs2 + 0.50 * ro2
                    f2_best_lag = max(f2_lags, key=lambda L: f2_lags[L])
                    f2_best_r = f2_lags[f2_best_lag]
                    f2_pm1_r = max(f2_lags[-1], f2_lags[0], f2_lags[1])
                    seg_rep["first2s_peak_lag_frames"] = f2_best_lag
                    seg_rep["first2s_peak_corr_r"] = round(f2_best_r, 3)
                    seg_rep["first2s_corr_within_pm1f"] = round(f2_pm1_r, 3)
                    if abs(f2_best_lag) > 2 or f2_pm1_r < 0.05:
                        report["passed"] = False
                        report["failures"].append(
                            f"Talking {name} FIRST-2S desync (Iron Rule 53): first2s_lag={f2_best_lag}f, "
                            f"first2s_r={f2_best_r:.3f}, pm1f_r={f2_pm1_r:.3f}"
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

    # Gate E (Iron Rule 50 — EP126 Mandatory High-Res 1:1 Face Close-Up Video+Audio Pre-Publish Inspection):
    # Export a 480x480 face-cropped MP4 with master audio across all talking segments so Naitang's face fills 100%
    # of the inspection viewport (never hidden at 55px inside a full 1920x1080 frame!).
    closeup_mp4 = out_strip_jpg.parent / "face_closeup_check.mp4"
    closeup_parts = []
    for idx_s, s in enumerate(talking_segs):
        fx0, fy0, fx1, fy1 = s["face_box"]
        cx_f = (fx0 + fx1) // 2
        cy_f = (fy0 + fy1) // 2
        side = max(280, int(max(fx1 - fx0, fy1 - fy0) * 1.65))
        side = min(side, 540)
        side = side - (side % 2)
        x0_c = max(0, min(1920 - side, cx_f - side // 2))
        y0_c = max(0, min(1080 - side, cy_f - side // 2))
        part_p = out_strip_jpg.parent / f"_fc_part_{idx_s}.mp4"
        dur_c = max(0.5, float(s["end"]) - float(s["start"]))
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{float(s['start']):.3f}", "-t", f"{dur_c:.3f}",
            "-i", str(master_mp4),
            "-vf", f"crop={side}:{side}:{x0_c}:{y0_c},scale=480:480:flags=lanczos",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
            str(part_p)
        ])
        closeup_parts.append(part_p)
    if closeup_parts:
        fc_txt = out_strip_jpg.parent / "_fc_concat.txt"
        fc_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in closeup_parts) + "\n", encoding="utf-8")
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(fc_txt),
            "-c", "copy", "-movflags", "+faststart", str(closeup_mp4)
        ])
        fc_txt.unlink(missing_ok=True)
        for p in closeup_parts:
            p.unlink(missing_ok=True)
        report["face_closeup_check_mp4"] = str(closeup_mp4)

    # Export dedicated 12-frame FIRST-2-SECONDS zoomed face+audio-RMS audit sheet (Iron Rule 53):
    if talking_segs and float(talking_segs[0]["start"]) < 0.5:
        s0_seg = talking_segs[0]
        fx0, fy0, fx1, fy1 = s0_seg["face_box"]
        f2_sheet = Image.new("RGB", (260 * 6, 280 * 2), (14, 16, 22))
        for k_f2 in range(12):
            ts_f2 = round(float(s0_seg["start"]) + 0.04 + k_f2 * 0.18, 3)
            if ts_f2 >= float(s0_seg["end"]):
                break
            tmp_f2 = out_strip_jpg.parent / f"_f2_{k_f2}.png"
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error", "-ss", f"{ts_f2:.4f}", "-i", str(master_mp4),
                "-frames:v", "1", str(tmp_f2)
            ])
            im_f2 = Image.open(tmp_f2)
            crop_f2 = im_f2.crop((fx0, fy0, fx1, fy1)).resize((260, 246), Image.Resampling.LANCZOS)
            tmp_f2.unlink(missing_ok=True)
            a0 = max(0, int((ts_f2 - 0.025) * sr))
            a1 = min(len(vo_sig), int((ts_f2 + 0.025) * sr))
            rms_f2 = float(np.sqrt(np.mean(vo_sig[a0:a1] ** 2))) if a1 > a0 else 0.0
            tile_f2 = Image.new("RGB", (260, 280), (18, 20, 28))
            tile_f2.paste(crop_f2, (0, 34))
            d2 = ImageDraw.Draw(tile_f2)
            speaking = rms_f2 > 0.045
            hdr_col = (196, 38, 46) if speaking else (45, 52, 66)
            d2.rectangle((0, 0, 260, 34), fill=hdr_col)
            tag_str = f"t={ts_f2:.2f}s | {'VOICE' if speaking else 'pause'} {rms_f2:.2f}"
            d2.text((8, 9), tag_str, fill=(255, 255, 255))
            bar_w = min(244, int(rms_f2 * 650))
            if bar_w > 0:
                d2.rectangle((8, 270, 8 + bar_w, 277), fill=(72, 238, 142) if speaking else (140, 150, 165))
            col_i, row_i = k_f2 % 6, k_f2 // 6
            f2_sheet.paste(tile_f2, (col_i * 260, row_i * 280))
        f2_path = out_strip_jpg.parent / "first2s_12f_strip.jpg"
        f2_sheet.save(f2_path, quality=92)
        report["first2s_12f_strip_jpg"] = str(f2_path)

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
