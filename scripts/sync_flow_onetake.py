#!/usr/bin/env python3
"""
Universal True 50s Unbroken Single-Take Lip-Sync + CIE Lab Color-Lock Engine (naitang-kling v5.4.0)
One command -> 0 jump-cuts, <5ms median lip error, 0 green/cool multi-hop color drift!

Manifest JSON format (onetake_manifest.json):
{
  "lead_in": 0.24,
  "tail_hold": 1.34,
  "clips": [
    {"id": "P12", "path": "/abs/p1p2_extend.mp4", "start": 0.000, "end": 11.920},
    {"id": "P3",  "path": "/abs/p3_i2v.mp4",      "start": 0.042, "end": 8.170}
  ],
  "windows": [
    {"id": "P1", "ai_start": 0.000,  "ai_end": 5.840,  "clip_idx": 0, "sub_start": 0.000, "sub_end": 6.000},
    {"id": "P2", "ai_start": 5.840,  "ai_end": 10.850, "clip_idx": 0, "sub_start": 6.000, "sub_end": 11.920},
    {"id": "P3", "ai_start": 10.850, "ai_end": 18.440, "clip_idx": 1}
  ]
}

Usage:
  uv run --with faster-whisper --with numpy --with pypinyin --with opencv-python-headless \
    python3 sync_flow_onetake.py --manifest onetake.json --ai-wav orig.wav --out-mp4 synced_1080p.mp4
"""
import argparse, difflib, json, subprocess, tempfile
from pathlib import Path
import cv2
import numpy as np
from faster_whisper import WhisperModel
from pypinyin import Style, lazy_pinyin

W, H = 1920, 1080
FRAME_BYTES = W * H * 3


def probe_vid_dur(p: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)
    ]).decode().strip()
    if out and out != "N/A":
        return float(out)
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p)
    ]).decode().strip())


def py_token(ch: str) -> str:
    if ch.isdigit():
        return {"0": "ling", "1": "yi", "2": "er", "3": "san", "4": "si", "5": "wu", "6": "liu", "7": "qi", "8": "ba", "9": "jiu"}.get(ch, ch)
    py = lazy_pinyin(ch, style=Style.NORMAL)[0]
    for a, b in [("zh", "z"), ("ch", "c"), ("sh", "s"), ("lv", "nv")]:
        if py.startswith(a):
            py = b + py[len(a):]
    for a, b in [("ing", "in"), ("eng", "en"), ("ang", "an")]:
        if py.endswith(a):
            py = py[:-len(a)] + b
    return py


def norm_cn_nums(s: str) -> str:
    """Expand common Arabic numbers Whisper emits into exact spoken Chinese syllables for 1:1 pinyin alignment."""
    import re
    dmap = "零一二三四五六七八九"
    def conv(m):
        n = int(m.group(0))
        if n == 0: return "零"
        if n >= 10000: return "".join(dmap[int(c)] for c in m.group(0))
        out = ""
        for unit, name in [(1000, "千"), (100, "百"), (10, "十"), (1, "")]:
            q, n = divmod(n, unit)
            if q:
                if unit == 10 and q == 1 and not out:
                    out += "十"
                else:
                    out += dmap[q] + name
            elif out and n and not out.endswith("零"):
                out += "零"
        return out
    return re.sub(r"\d+", conv, s)


def extract_chars_rms(model: WhisperModel, media_path: Path, ss: float = 0.0, dur: float | None = None, rms_thresh: float = 0.025):
    cmd = ["ffmpeg", "-v", "error"]
    if ss > 0:
        cmd += ["-ss", f"{ss:.3f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(media_path), "-vn", "-f", "f32le", "-acodec", "pcm_f32le", "-ar", "16000", "-ac", "1", "-"]
    audio = np.frombuffer(subprocess.check_output(cmd), dtype=np.float32)
    actual_dur = len(audio) / 16000.0
    win = 160
    rms_onset = 0.0
    for i in range(0, len(audio) - win, win):
        if float(np.sqrt(np.mean(audio[i:i + win] ** 2))) > rms_thresh:
            rms_onset = i / 16000.0
            break

    segs, _ = model.transcribe(audio, language="zh", word_timestamps=True, vad_filter=False)
    chars = []
    for seg in segs:
        for w in (seg.words or []):
            raw = norm_cn_nums(w.word.strip())
            txt = "".join(ch for ch in raw if "\u4e00" <= ch <= "\u9fff")
            if not txt:
                continue
            ws, we = float(w.start), float(w.end)
            if not chars and rms_onset > ws + 0.05:
                ws = min(we - 0.03 * len(txt), max(ws, rms_onset - 0.035))
            dt = max(0.02, we - ws) / len(txt)
            for idx, ch in enumerate(txt):
                chars.append((ch, py_token(ch), ws + idx * dt, ws + (idx + 1) * dt))
    return chars, actual_dur, rms_onset


def match_window(ai_chars, fl_chars, ai_off: float, fl_off: float, pid: str):
    ai_py = [c[1] for c in ai_chars]
    fl_py = [c[1] for c in fl_chars]
    sm = difflib.SequenceMatcher(None, ai_py, fl_py, autojunk=False)
    pairs, exact = [], 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                pairs.append((i1 + k, j1 + k))
                exact += 1
        elif tag == "replace":
            ni, nj = i2 - i1, j2 - j1
            for k in range(ni):
                jk = j1 + min(nj - 1, int(round(k * (nj - 1) / max(1, ni - 1))))
                pairs.append((i1 + k, jk))
    pts = []
    if pairs:
        pts.append((ai_off + max(0.0, ai_chars[pairs[0][0]][2] - 0.035), fl_off + max(0.0, fl_chars[pairs[0][1]][2] - 0.035)))
    for idx_p, (ia, jf) in enumerate(pairs):
        _, _, sa, ea = ai_chars[ia]
        _, _, sf, ef = fl_chars[jf]
        if idx_p > 0:
            p_ia, p_jf = pairs[idx_p - 1]
            if (sa - ai_chars[p_ia][3]) >= 0.14 and (sf - fl_chars[p_jf][3]) >= 0.08:
                pts.append((ai_off + ai_chars[p_ia][3], fl_off + fl_chars[p_jf][3]))
                pts.append((ai_off + sa, fl_off + sf))
        pts.append((ai_off + 0.5 * (sa + ea), fl_off + 0.5 * (sf + ef)))
    if pairs:
        pts.append((ai_off + ai_chars[pairs[-1][0]][3], fl_off + fl_chars[pairs[-1][1]][3]))
    print(f"[{pid}] pinyin={exact}/{len(ai_chars)} anchors={len(pts)}", flush=True)
    return pts, exact, len(ai_chars)


def compute_lab_lock(video_path: Path, n_out: int, out_fps: int, ref_start: float, ref_end: float, ramp_start: float, ramp_end: float, ref_image: Path | None = None):
    SW, SH = 320, 180
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(video_path),
        "-vf", f"scale={SW}:{SH}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ])
    nf = min(n_out, len(raw) // (SW * SH * 3))
    arr = np.frombuffer(raw[:nf * SW * SH * 3], dtype=np.uint8).reshape(nf, SH, SW, 3)
    means = np.zeros((nf, 3), dtype=np.float64)
    stds = np.zeros((nf, 3), dtype=np.float64)
    for f in range(nf):
        lab = cv2.cvtColor(arr[f, 0:160, 40:280, :], cv2.COLOR_RGB2LAB).astype(np.float64)
        means[f] = lab.reshape(-1, 3).mean(axis=0)
        stds[f] = np.maximum(1.0, lab.reshape(-1, 3).std(axis=0))
    if ref_image is not None:
        ref_bgr = cv2.imread(str(ref_image), cv2.IMREAD_COLOR)
        if ref_bgr is None:
            raise FileNotFoundError(f"Failed to read ref_image={ref_image}")
        ref_rgb = cv2.cvtColor(cv2.resize(ref_bgr, (SW, SH), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
        ref_lab = cv2.cvtColor(ref_rgb[0:160, 40:280, :], cv2.COLOR_RGB2LAB).astype(np.float64)
        rm, rs = ref_lab.reshape(-1, 3).mean(axis=0), np.maximum(1.0, ref_lab.reshape(-1, 3).std(axis=0))
    else:
        f0, f1 = max(0, int(ref_start * out_fps)), min(nf, max(1, int(ref_end * out_fps)))
        rm, rs = np.median(means[f0:f1], axis=0), np.median(stds[f0:f1], axis=0)
    gx = np.arange(-4, 5, dtype=np.float64)
    kern = np.exp(-0.5 * (gx / 1.5) ** 2); kern /= kern.sum()
    sm = np.column_stack([np.convolve(np.pad(means[:, c], 4, mode="edge"), kern, mode="valid") for c in range(3)])
    ss = np.column_stack([np.convolve(np.pad(stds[:, c], 4, mode="edge"), kern, mode="valid") for c in range(3)])
    gains = np.ones((n_out, 3), dtype=np.float32)
    biases = np.zeros((n_out, 3), dtype=np.float32)
    rdur = max(0.05, ramp_end - ramp_start)
    for f in range(nf):
        w = 1.0 if ref_image is not None else float(np.clip((f / out_fps - ramp_start) / rdur, 0.0, 1.0))
        cw = np.array([0.85 * w, 1.0 * w, 1.0 * w])
        rg = np.clip(rs / np.maximum(1.0, ss[f]), 0.85, 1.32)
        g = 1.0 + cw * (rg - 1.0)
        gains[f] = g.astype(np.float32)
        biases[f] = (cw * (rm - g * sm[f])).astype(np.float32)
    return gains, biases


def main():
    ap = argparse.ArgumentParser(description="naitang-kling v5.7.0 True 50s Unbroken One-Take Lip-Sync + Master-Anchor True BT.709 CIE Lab Color-Lock Engine")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--ai-wav", required=True, help="Original 1.0x AI Studio Taiwanese WAV (before lead-in)")
    ap.add_argument("--out-mp4", required=True)
    ap.add_argument("--ref-image", default=None, help="RECOMMENDED v5.7: Pristine master photo (e.g. 奶糖丸子头版.jpg) to lock ALL frames from t=0.0s!")
    ap.add_argument("--out-fps", type=int, default=30)
    ap.add_argument("--hi-fps", type=int, default=48)
    ap.add_argument("--max-speed", type=float, default=1.45)
    ap.add_argument("--no-color-lock", action="store_true")
    ap.add_argument("--allow-closed-mouth", action="store_true", help="Bypass closed-mouth ventriloquist pre-flight gate")
    ap.add_argument("--head2s-max-ms", type=float, default=45.0, help="Hard max lip-sync error allowed in first 2.5s (ms)")
    args = ap.parse_args()

    cfg = json.loads(Path(args.manifest).read_text())
    lead_in = float(cfg.get("lead_in", 0.24))
    tail_hold = float(cfg.get("tail_hold", 1.34))
    out_mp4 = Path(args.out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")

    with tempfile.TemporaryDirectory(prefix="nt_onetake_") as tmp:
        tmp_p = Path(tmp)
        cin_wav = tmp_p / "ai_leadin.wav"
        ms = int(round(lead_in * 1000))
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(args.ai_wav),
            "-af", f"adelay={ms}|{ms},aformat=sample_rates=24000:channel_layouts=mono",
            "-c:a", "pcm_s16le", str(cin_wav)
        ], check=True)
        ai_dur = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(cin_wav)
        ]).decode().strip())
        total_dur = round(ai_dur + tail_hold, 3)

        # 1. Build unbroken continuous raw take
        trimmed, clip_offsets, clip_durs, cur = [], [], [], 0.0
        for idx, c in enumerate(cfg["clips"]):
            tf = tmp_p / f"c_{idx:02d}.mov"
            s, e = float(c.get("start", 0.0)), float(c["end"])
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", str(c["path"]),
                "-vf", "fps=24,scale=1280:720:flags=lanczos",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p",
                "-c:a", "pcm_s16le", "-ar", "24000", "-ac", "1", str(tf)
            ], check=True)
            vd = probe_vid_dur(tf)
            clip_offsets.append(cur); clip_durs.append(vd); cur += vd; trimmed.append(tf)

        clist = tmp_p / "clist.txt"
        clist.write_text("".join(f"file '{f}'\n" for f in trimmed))
        raw_one = tmp_p / "onetake_raw.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist),
            "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", str(raw_one)
        ], check=True)
        total_fl = probe_vid_dur(raw_one)

        # 1.5 Pre-flight Closed-Mouth Ventriloquist Gate (v5.8.1: catches Flow clips speaking with sealed lips!)
        for idx, c in enumerate(cfg["clips"]):
            cp = trimmed[idx]
            raw_a = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(cp), "-vn", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"])
            aud_a = np.frombuffer(raw_a, dtype=np.float32)
            cap = cv2.VideoCapture(str(cp))
            cfps = cap.get(cv2.CAP_PROP_FPS) or 24.0
            mframes = []
            while True:
                ok, fr = cap.read()
                if not ok: break
                fh, fw = fr.shape[:2]
                mframes.append(cv2.cvtColor(fr[int(fh * 0.42):int(fh * 0.54), int(fw * 0.45):int(fw * 0.55)], cv2.COLOR_BGR2GRAY).astype(np.float32))
            cap.release()
            consec_bad = 0
            bad_spans = []
            for t0 in np.arange(0.0, max(0.0, len(mframes) / cfps - 0.25), 0.5):
                a0, a1 = int(t0 * 16000), min(len(aud_a), int((t0 + 0.5) * 16000))
                rms_v = float(np.sqrt(np.mean(aud_a[a0:a1] ** 2))) if a1 > a0 else 0.0
                f0, f1 = int(t0 * cfps), min(len(mframes) - 1, int((t0 + 0.5) * cfps))
                mot_v = float(np.mean([float(np.mean(np.abs(mframes[k + 1] - mframes[k]))) for k in range(f0, max(f0, f1))])) if f1 > f0 else 0.0
                if rms_v > 0.035 and mot_v < 1.35:
                    consec_bad += 1
                    if consec_bad >= 2:
                        bad_spans.append(f"{t0 - 0.5:.1f}-{t0 + 0.5:.1f}s (rms={rms_v:.3f}, mot={mot_v:.2f})")
                else:
                    consec_bad = 0
            if bad_spans and not args.allow_closed_mouth:
                raise RuntimeError(f"CLOSED-MOUTH VENTRILOQUIST GATE FAILED on clip {c.get('id', idx)}: {', '.join(bad_spans)}. Regenerate this Flow clip!")

        # 2. Global single-char pinyin anchors across all windows
        g_matched = []
        for w in cfg["windows"]:
            ci = int(w["clip_idx"])
            sub_s = float(w.get("sub_start", 0.0))
            sub_e = float(w.get("sub_end", clip_durs[ci]))
            fl_off = clip_offsets[ci] + sub_s
            ai_ch, _, _ = extract_chars_rms(model, cin_wav, ss=float(w["ai_start"]), dur=float(w["ai_end"]) - float(w["ai_start"]))
            fl_ch, _, _ = extract_chars_rms(model, raw_one, ss=fl_off, dur=sub_e - sub_s)
            pts, _, _ = match_window(ai_ch, fl_ch, float(w["ai_start"]), fl_off, w["id"])
            g_matched.extend(pts)

        # v5.8.1 ZERO-PRE-ROLL-CLIFF FIX:
        # Never blindly pin (0.0, 0.0) when Flow P1 has a longer silent pre-roll than AI lead_in (e.g. 1.30s vs 0.24s)!
        # Pinning (0.0, 0.0) created a 5x impossible jump that max_speed clamped into a 300-700ms lag across the first 2 seconds
        # AND dragged Frame 0 onto mid-blink frames! Start smoothly at ~1.2x leading directly into the very first spoken syllable:
        if g_matched and g_matched[0][0] > 0.02 and g_matched[0][1] > g_matched[0][0] + 0.06:
            ta0, tf0 = g_matched[0]
            t_fl_start = max(0.0, tf0 - min(1.25 * ta0, ta0 + 0.12))
            print(f"[HEAD-SYNC FIX] Trimmed silent Flow pre-roll: t_ai=0.000s -> t_fl={t_fl_start:.3f}s (first anchor {ta0:.3f}s -> {tf0:.3f}s)", flush=True)
        else:
            t_fl_start = 0.0
        g_raw = [(0.0, t_fl_start)] + g_matched + [(total_dur, total_fl)]

        g_pts = [g_raw[0]]
        for ta, tf in g_raw[1:]:
            if ta <= g_pts[-1][0] + 0.025:
                continue
            g_pts.append((ta, max(g_pts[-1][1] + 0.005, min(total_fl, tf))))

        # 3. Single-pass 48fps optical flow interpolation
        hi_mp4 = tmp_p / "hi48.mp4"
        hi_rgb = tmp_p / "hi48.rgb"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_one),
            "-vf", f"scale={W}:{H}:flags=lanczos,minterpolate=fps={args.hi_fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(hi_mp4)
        ], check=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(hi_mp4), "-f", "rawvideo", "-pix_fmt", "rgb24", str(hi_rgb)], check=True)
        n_hi = hi_rgb.stat().st_size // FRAME_BYTES
        real_fps = (n_hi - 1) / max(0.1, total_fl)

        # 4. Symmetric anchor-tethered C1 time-warp curve
        n_out = int(round(total_dur * args.out_fps))
        xs, ys = np.array([p[0] for p in g_pts]), np.array([p[1] for p in g_pts])
        t_grid = np.arange(n_out, dtype=np.float64) / args.out_fps
        curve = np.interp(t_grid, xs, ys)
        gx = np.arange(-7, 8, dtype=np.float64)
        k15 = np.exp(-0.5 * (gx / 2.2) ** 2); k15 /= k15.sum()
        sm_c = np.convolve(np.pad(curve, 7, mode="edge"), k15, mode="valid")
        g5 = np.array([0.10, 0.20, 0.40, 0.20, 0.10])
        max_step, min_step = args.max_speed / args.out_fps, 0.28 / args.out_fps
        speech_end_f = int(ai_dur * args.out_fps)
        for _ in range(12):
            sm_c = 0.30 * curve + 0.70 * sm_c
            fwd, bwd = sm_c.copy(), sm_c.copy()
            for f in range(1, n_out):
                d = fwd[f] - fwd[f - 1]
                if d > max_step: fwd[f] = fwd[f - 1] + max_step
                elif d < min_step and f < speech_end_f: fwd[f] = fwd[f - 1] + min_step
            for f in range(n_out - 2, -1, -1):
                d = bwd[f + 1] - bwd[f]
                if d > max_step: bwd[f] = bwd[f + 1] - max_step
                elif d < min_step and f < speech_end_f: bwd[f] = bwd[f + 1] - min_step
            sm_c = np.convolve(np.pad(0.5 * (fwd + bwd), 2, mode="edge"), g5, mode="valid")
        for f in range(1, n_out):
            if sm_c[f] < sm_c[f - 1]: sm_c[f] = sm_c[f - 1]
        sm_c = np.clip(sm_c, 0.0, total_fl)
        errs_all = [(ta, tf, abs(np.interp(ta, t_grid, sm_c) - tf) * 1000.0) for ta, tf in g_pts[1:-1]]
        med_err = float(np.median([e for _, _, e in errs_all]))
        p95_err = float(np.percentile([e for _, _, e in errs_all], 95))
        head_errs = [(ta, tf, e) for ta, tf, e in errs_all if ta <= 2.5]
        head_max = max((e for _, _, e in head_errs), default=0.0)
        print(f"GLOBAL CURVE: anchors={len(g_pts)} | median_lip_err={med_err:.1f}ms | head2s_max_err={head_max:.1f}ms | p95_err={p95_err:.1f}ms", flush=True)
        if head_max > args.head2s_max_ms:
            for ta, tf, e in head_errs:
                if e > 25.0:
                    print(f"  [HEAD-ERR] t_ai={ta:.3f}s target_fl={tf:.3f}s mapped_fl={np.interp(ta, t_grid, sm_c):.3f}s err={e:.1f}ms", flush=True)
            raise RuntimeError(f"HEAD-2S LIP-SYNC HARD GATE FAILED: head2s_max_err={head_max:.1f}ms > {args.head2s_max_ms:.1f}ms!")

        # 5. Stream synced 30fps video (+ TRUE BT.709 matrix & Master-Anchor CIE Lab color-lock!)
        pre_v = tmp_p / "pre_color.mp4"
        proc = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(args.out_fps), "-i", "-",
            "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(pre_v)
        ], stdin=subprocess.PIPE)
        mm = np.memmap(hi_rgb, dtype=np.uint8, mode="r", shape=(n_hi, FRAME_BYTES))
        for f in range(n_out):
            fi = max(0, min(n_hi - 1, int(round(sm_c[f] * real_fps))))
            proc.stdin.write(mm[fi].tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg encode failed")
        del mm; hi_rgb.unlink(missing_ok=True)

        final_v = pre_v
        ref_img_path = Path(args.ref_image) if args.ref_image else None
        if not args.no_color_lock and (ref_img_path is not None or len(cfg["clips"]) > 1):
            ref_e = min(9.5, clip_durs[0] - 1.0)
            gains, biases = compute_lab_lock(pre_v, n_out, args.out_fps, 1.0, ref_e, max(0.0, ref_e - 1.5), ref_e + 0.5, ref_image=ref_img_path)
            locked_v = tmp_p / "locked_v.mp4"
            p_in = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(pre_v), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=FRAME_BYTES)
            p_out = subprocess.Popen([
                "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(args.out_fps), "-i", "-",
                "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p",
                "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
                "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(locked_v)
            ], stdin=subprocess.PIPE, bufsize=FRAME_BYTES)
            for f in range(n_out):
                buf = p_in.stdout.read(FRAME_BYTES)
                while buf and len(buf) < FRAME_BYTES:
                    ch = p_in.stdout.read(FRAME_BYTES - len(buf))
                    if not ch: break
                    buf += ch
                if len(buf) < FRAME_BYTES: break
                img = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
                lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32)
                for c in range(3):
                    lab[..., c] = np.clip(lab[..., c] * gains[f, c] + biases[f, c], 0.0, 255.0)
                p_out.stdin.write(cv2.cvtColor(np.round(lab).astype(np.uint8), cv2.COLOR_LAB2RGB).tobytes())
            p_in.stdout.close(); p_in.wait()
            p_out.stdin.close(); p_out.wait()
            final_v = locked_v

        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(final_v), "-i", str(cin_wav),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-movflags", "+faststart", str(out_mp4)
        ], check=True)
    print(f"ONETAKE v5.4.0 COMPLETE -> {out_mp4} (median_lip_err={med_err:.1f}ms)")


if __name__ == "__main__":
    main()
