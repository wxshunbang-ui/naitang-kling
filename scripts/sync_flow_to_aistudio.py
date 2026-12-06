#!/usr/bin/env python3
"""
Broadcast Cinema Edition Lip-Sync Engine (naitang-kling v5.2.0 — Google Flow Hybrid Core)
Combines:
  - Visual Master: Google Flow Omni 1.2 Flash 1080p (MUTED, 100% zero watermark, real neck/shoulder/hair/lip motion)
  - Audio Master:  Google AI Studio Gemini 3.8 Flash TTS Leda (100% authentic Taiwanese Naitang voice!)

v5.2.0 Engineering Laws Built-In:
  1. True RMS Acoustic Onset Calibration (10ms RMS > 0.015) — defeats Whisper's word-#0 start=0.00 lie!
  2. Optional --lead-in (default 0.24s) warm studio eye-contact opening breath before first spoken word
  3. Pinyin-normalized single-char alignment (handles homophone anti-filter swaps like 前旅友==前女友) + pause lock
  4. Exact ffprobe video-stream real_fps calibration (fixes minterpolate frame-count drift)
  5. C1 Gaussian Smoothing + Hard Anti-Twitch Velocity Limiter (peak_speed <= 1.26x)
  6. Zero-Drift 4-Frame (0.133s) silky alpha cross-dissolve across all multi-segment internal seams

Usage:
  1. Single-segment sync:
     uv run --with faster-whisper --with numpy --with pypinyin python3 sync_flow_to_aistudio.py \
       --flow-mp4 seg1_1080p.mp4 --ai-wav seg1_tw.wav --out-mp4 seg1_synced.mp4
  2. Multi-segment seamless cinema sync (recommended: 6-9s / 22-29 char zero-drop Omni 1.2 Flash clips):
     uv run --with faster-whisper --with numpy --with pypinyin python3 sync_flow_to_aistudio.py \
       --manifest segments.json --out-mp4 naitang_50s_synced_1080p.mp4 --lead-in 0.24 --xfade-frames 4
     where segments.json = {"segments": [{"flow_mp4": "...", "ai_wav": "...", "fl_start": 0.0, "fl_end": null}, ...]}
"""
import argparse, difflib, json, subprocess, tempfile
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

try:
    from pypinyin import Style, lazy_pinyin
except ImportError:
    lazy_pinyin = None
    Style = None

T2S = str.maketrans(
    "總裁們講虛帶點熱門帳面隊其實算抽淨潤嚇喔為這與來會時說個進過還對關機開連從將無經產體發動現業頭價賣買錢塊萬億點麼樣嗎呢吧啊這裡那裡國議院黨圍剿場轉問鬆認確電腦剛鏈長獨衛報致態備清釋錄查擺檯增規蹤滅守源盤風逃則弈畢誇班旅夥",
    "总裁们讲虚带点热门帐面队其实算抽净润吓喔为这与来会时说个进过还对关机开连从将无经产体发动现业头价卖买钱块万亿点么样吗呢吧啊这里那里国议院党围剿场转问松认确电脑刚链长独卫报致态备清释录查摆台增规踪灭守源盘风逃则弈毕夸班旅伙",
)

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


def norm_zh(s: str) -> str:
    s = s.strip().translate(T2S).replace("帳", "账")
    return "".join(ch for ch in s if "\u4e00" <= ch <= "\u9fff")


def py_token(ch: str) -> str:
    if lazy_pinyin is None:
        return ch
    py = lazy_pinyin(ch, style=Style.NORMAL)[0]
    for a, b in [("zh", "z"), ("ch", "c"), ("sh", "s"), ("lv", "nv")]:
        if py.startswith(a):
            py = b + py[len(a):]
    for a, b in [("ing", "in"), ("eng", "en"), ("ang", "an")]:
        if py.endswith(a):
            py = py[:-len(a)] + b
    return py


def extract_chars_with_rms_onset(model: WhisperModel, media_path: Path, rms_thresh: float = 0.015):
    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(media_path),
        "-vn", "-f", "f32le", "-acodec", "pcm_f32le", "-ar", "16000", "-ac", "1", "-"
    ])
    audio = np.frombuffer(pcm, dtype=np.float32)
    dur = len(audio) / 16000.0

    # Measure TRUE acoustic onset (10ms RMS > threshold) to defeat Whisper's start=0.00 lie!
    rms_onset = 0.0
    win = 160
    for i in range(0, len(audio) - win, win):
        if float(np.sqrt(np.mean(audio[i:i + win] ** 2))) > rms_thresh:
            rms_onset = i / 16000.0
            break

    segs, _ = model.transcribe(audio, language="zh", word_timestamps=True, vad_filter=False)
    chars: list[tuple[str, str, float, float]] = []
    for seg in segs:
        for w in (seg.words or []):
            txt = norm_zh(w.word)
            if not txt:
                continue
            ws, we = float(w.start), float(w.end)
            # Clamp word #0 start to true acoustic onset (-35ms natural lip anticipation)!
            if not chars and rms_onset > ws + 0.06:
                ws = min(we - 0.03 * len(txt), max(ws, rms_onset - 0.035))
            dt = max(0.02, we - ws) / len(txt)
            for idx, ch in enumerate(txt):
                chars.append((ch, py_token(ch), ws + idx * dt, ws + (idx + 1) * dt))
    return chars, dur, rms_onset


def build_anchors(ai_chars, ai_dur, ai_onset, fl_chars, fl_dur, fl_onset, has_tail_hold: bool):
    ai_py = [c[1] for c in ai_chars]
    fl_py = [c[1] for c in fl_chars]
    print(f"  AI Studio ASR ({ai_dur:.2f}s, onset={ai_onset:.3f}s): {''.join(c[0] for c in ai_chars)}")
    print(f"  Flow Scratch  ({fl_dur:.2f}s, onset={fl_onset:.3f}s): {''.join(c[0] for c in fl_chars)}")

    sm = difflib.SequenceMatcher(None, ai_py, fl_py, autojunk=False)
    pairs = []
    exact_cnt = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                pairs.append((i1 + k, j1 + k))
                exact_cnt += 1
        elif tag == "replace":
            ni, nj = i2 - i1, j2 - j1
            for k in range(ni):
                jk = j1 + min(nj - 1, int(round(k * (nj - 1) / max(1, ni - 1))))
                pairs.append((i1 + k, jk))
        elif tag == "delete":
            for k in range(i2 - i1):
                jk = min(len(fl_chars) - 1, max(0, j1 - 1 if j1 > 0 else 0))
                pairs.append((i1 + k, jk))

    # TRUE acoustic-onset lead-in trim so lips part at exact millisecond sound starts!
    t_fl_start = max(0.0, (fl_onset - 0.035) - max(0.0, ai_onset - 0.035))
    raw_pts = [(0.0, t_fl_start)]
    if pairs:
        raw_pts.append((max(0.0, ai_onset - 0.03), max(0.0, fl_onset - 0.03)))

    for idx_p, (ia, jf) in enumerate(pairs):
        _, _, sa, ea = ai_chars[ia]
        _, _, sf, ef = fl_chars[jf]
        if idx_p > 0:
            p_ia, p_jf = pairs[idx_p - 1]
            ai_gap = sa - ai_chars[p_ia][3]
            fl_gap = sf - fl_chars[p_jf][3]
            if ai_gap >= 0.14 and fl_gap >= 0.06:
                raw_pts.append((ai_chars[p_ia][3], fl_chars[p_jf][3]))
                raw_pts.append((sa, sf))
        raw_pts.append((0.5 * (sa + ea), 0.5 * (sf + ef)))

    if pairs:
        last_ai_e = ai_chars[pairs[-1][0]][3]
        last_fl_e = fl_chars[pairs[-1][1]][3]
        raw_pts.append((last_ai_e, last_fl_e))
        if has_tail_hold:
            raw_pts.append((ai_dur, min(fl_dur, last_fl_e + 0.25)))
        else:
            raw_pts.append((ai_dur, min(fl_dur, last_fl_e + max(0.04, ai_dur - last_ai_e))))
    else:
        raw_pts.append((ai_dur, fl_dur))

    pts = [raw_pts[0]]
    for ta, tf in raw_pts[1:]:
        pa, pf = pts[-1]
        if ta <= pa + 0.020:
            continue
        tf = max(pf + 0.004, min(fl_dur, tf))
        pts.append((ta, tf))

    avg_spd = (pts[-1][1] - pts[0][1]) / max(0.1, pts[-1][0] - pts[0][0])
    print(f"  Pinyin match {exact_cnt}/{max(1, len(ai_chars))} -> {len(pts)} anchors | fl_start={t_fl_start:.3f}s | avg={avg_spd:.2f}x")
    return pts


def render_part_rgb(
    model: WhisperModel, tmp_p: Path, part_idx: int,
    flow_mp4: Path, ai_wav: Path, n_out: int, out_fps: int, hi_fps: int,
    tail_pad: float, half_xfade: int, max_speed: float = 1.26,
    fl_start: float | None = None, fl_end: float | None = None,
):
    fl_in = flow_mp4
    if fl_start is not None or fl_end is not None:
        fl_trim = tmp_p / f"p{part_idx:02d}_fl_trim.mov"
        cmd = ["ffmpeg", "-y", "-v", "error"]
        if fl_start is not None:
            cmd += ["-ss", f"{fl_start:.3f}"]
        if fl_end is not None:
            cmd += ["-t", f"{fl_end - (fl_start or 0.0):.3f}"]
        cmd += ["-i", str(flow_mp4), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "24000", "-ac", "1", str(fl_trim)]
        subprocess.run(cmd, check=True)
        fl_in = fl_trim

    fl_vid_dur = probe_vid_dur(fl_in)
    ai_chars, ai_dur, ai_onset = extract_chars_with_rms_onset(model, ai_wav)
    fl_chars, fl_aud_dur, fl_onset = extract_chars_with_rms_onset(model, fl_in)
    anchors = build_anchors(ai_chars, ai_dur, ai_onset, fl_chars, min(fl_vid_dur, fl_aud_dur), fl_onset, tail_pad > 0)

    out_dur = n_out / out_fps
    if tail_pad > 0:
        anchors.append((out_dur, fl_vid_dur))

    xs = np.array([p[0] for p in anchors], dtype=np.float64)
    ys = np.array([p[1] for p in anchors], dtype=np.float64)

    hi_mp4 = tmp_p / f"p{part_idx:02d}_hi.mp4"
    raw_rgb = tmp_p / f"p{part_idx:02d}_hi.rgb"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(fl_in),
        "-vf", f"scale={W}:{H}:flags=lanczos,minterpolate=fps={hi_fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(hi_mp4)
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(hi_mp4),
        "-f", "rawvideo", "-pix_fmt", "rgb24", str(raw_rgb)
    ], check=True)

    n_hi = raw_rgb.stat().st_size // FRAME_BYTES
    real_fps = (n_hi - 1) / max(0.05, fl_vid_dur)

    t_grid = np.arange(n_out, dtype=np.float64) / out_fps
    t_fl_curve = np.interp(t_grid, xs, ys)
    # C1 Anti-Twitch Gaussian Smoothing (sigma=2.0 frames ~ 66ms)
    rad = 6
    gx = np.arange(-rad, rad + 1, dtype=np.float64)
    kern = np.exp(-0.5 * (gx / 2.0) ** 2)
    kern /= kern.sum()
    t_fl_smooth = np.convolve(np.pad(t_fl_curve, rad, mode="edge"), kern, mode="valid")
    # Hard Anti-Twitch Velocity Limiter (<= max_speed, default 1.26x)
    max_step = max_speed / out_fps
    min_step = 0.0 if tail_pad > 0 else (0.20 / out_fps)
    for f in range(1, n_out):
        step = t_fl_smooth[f] - t_fl_smooth[f - 1]
        if step > max_step:
            t_fl_smooth[f] = t_fl_smooth[f - 1] + max_step
        elif step < min_step:
            t_fl_smooth[f] = t_fl_smooth[f - 1] + min_step
    t_fl_smooth = np.clip(t_fl_smooth, 0.0, fl_vid_dur)
    peak_spd = float(np.max(np.diff(t_fl_smooth)) * out_fps) if n_out > 1 else 1.0

    part_rgb = tmp_p / f"part_{part_idx:02d}.rgb"
    mm = np.memmap(raw_rgb, dtype=np.uint8, mode="r", shape=(n_hi, FRAME_BYTES))

    def sample_frame(t_sec: float) -> np.ndarray:
        fi = max(0, min(n_hi - 1, int(round(max(0.0, min(fl_vid_dur, t_sec)) * real_fps))))
        return mm[fi].copy()

    pre_frames = [sample_frame(t_fl_smooth[0] - (half_xfade - k) / out_fps) for k in range(half_xfade)] if half_xfade > 0 else []
    post_frames = [sample_frame(t_fl_smooth[-1] + (k + 1) / out_fps) for k in range(half_xfade)] if half_xfade > 0 else []

    with open(part_rgb, "wb") as fout:
        for f in range(n_out):
            fi = max(0, min(n_hi - 1, int(round(t_fl_smooth[f] * real_fps))))
            fout.write(mm[fi].tobytes())
    del mm
    raw_rgb.unlink(missing_ok=True)
    hi_mp4.unlink(missing_ok=True)

    info = {
        "ai_dur": round(ai_dur, 3), "flow_dur": round(fl_vid_dur, 3), "out_dur": round(out_dur, 3),
        "n_out": n_out, "ai_onset": round(ai_onset, 3), "fl_onset": round(fl_onset, 3),
        "anchors_count": len(anchors), "peak_speed": round(peak_spd, 2),
    }
    return part_rgb, n_out, pre_frames, post_frames, info


def main():
    ap = argparse.ArgumentParser(description="Broadcast Cinema Lip-Sync Time-Warper v5.2: Google Flow 1080p visual + AI Studio Taiwanese WAV")
    ap.add_argument("--flow-mp4", help="Single Flow 1080p MP4")
    ap.add_argument("--ai-wav", help="Single AI Studio Taiwanese WAV")
    ap.add_argument("--manifest", help='Multi-segment JSON manifest: {"segments": [{"flow_mp4":..., "ai_wav":...}, ...]}')
    ap.add_argument("--out-mp4", required=True)
    ap.add_argument("--out-fps", type=int, default=30)
    ap.add_argument("--hi-fps", type=int, default=48)
    ap.add_argument("--lead-in", type=float, default=0.0, help="Prepend clean studio eye-contact opening breath in seconds (recommended: 0.24)")
    ap.add_argument("--tail-pad", type=float, default=0.25)
    ap.add_argument("--xfade-frames", type=int, default=4, help="Even number of zero-drift cross-dissolve frames at internal seams (default: 4)")
    ap.add_argument("--max-speed", type=float, default=1.26, help="Hard anti-twitch velocity cap (default: 1.26x)")
    args = ap.parse_args()

    out_mp4 = Path(args.out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")

    if args.manifest:
        segs = json.loads(Path(args.manifest).read_text())["segments"]
    else:
        if not args.flow_mp4 or not args.ai_wav:
            ap.error("Provide either --manifest OR both --flow-mp4 and --ai-wav")
        segs = [{"flow_mp4": args.flow_mp4, "ai_wav": args.ai_wav}]

    xfade = max(0, args.xfade_frames - (args.xfade_frames % 2))
    half = xfade // 2

    with tempfile.TemporaryDirectory(prefix="flow_cinema_") as tmp:
        tmp_p = Path(tmp)
        wav_parts = []
        part_arrays = []
        report = []
        cum_dur = 0.0
        cum_frames = 0

        for idx, seg in enumerate(segs):
            print(f"[Segment {idx+1}/{len(segs)}] Syncing {seg['flow_mp4']} -> {seg['ai_wav']}")
            seg_wav = tmp_p / f"seg_{idx:02d}_ai.wav"
            af_chain = []
            if idx == 0 and args.lead_in > 0:
                ms = int(round(args.lead_in * 1000))
                af_chain.append(f"adelay={ms}|{ms}")
            af_chain.append("aformat=sample_rates=48000:channel_layouts=stereo")
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", str(seg["ai_wav"]),
                "-af", ",".join(af_chain), "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(seg_wav)
            ], check=True)
            wav_parts.append(seg_wav)

            seg_dur = float(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(seg_wav)
            ]).decode().strip())
            tail = args.tail_pad if idx == len(segs) - 1 else 0.0
            cum_dur += seg_dur + tail
            target_end_frame = int(round(cum_dur * args.out_fps))
            n_out = target_end_frame - cum_frames
            cum_frames = target_end_frame

            p_rgb, n_f, pre_f, post_f, info = render_part_rgb(
                model, tmp_p, idx, Path(seg["flow_mp4"]), seg_wav, n_out,
                args.out_fps, args.hi_fps, tail, half, args.max_speed,
                seg.get("fl_start"), seg.get("fl_end"),
            )
            part_arrays.append((p_rgb, n_f, pre_f, post_f))
            report.append(info)

        # Concatenate clean AI Studio audio track
        full_wav = tmp_p / "full_ai.wav"
        if len(wav_parts) == 1:
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", str(wav_parts[0]),
                "-af", f"highpass=f=75,apad=pad_dur={args.tail_pad + 1.0:.2f},atrim=0:{cum_frames / args.out_fps:.3f}",
                "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(full_wav)
            ], check=True)
        else:
            alist = tmp_p / "alist.txt"
            alist.write_text("".join(f"file '{w}'\n" for w in wav_parts))
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(alist),
                "-af", f"highpass=f=75,apad=pad_dur={args.tail_pad + 1.0:.2f},atrim=0:{cum_frames / args.out_fps:.3f}",
                "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(full_wav)
            ], check=True)

        # Stream video with ZERO-DRIFT cross-dissolve across all internal seams
        vid_only = tmp_p / "synced_video.mp4"
        proc = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(args.out_fps), "-i", "-",
            "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p",
            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(vid_only)
        ], stdin=subprocess.PIPE)

        for p_idx, (p_rgb, n_frames, _pre, _post) in enumerate(part_arrays):
            mm = np.memmap(p_rgb, dtype=np.uint8, mode="r", shape=(n_frames, FRAME_BYTES))
            prev_post = part_arrays[p_idx - 1][3] if p_idx > 0 else None
            next_pre = part_arrays[p_idx + 1][2] if p_idx < len(part_arrays) - 1 else None
            for f in range(n_frames):
                if half > 0 and prev_post is not None and f < half:
                    alpha = (half + f + 1) / (xfade + 1)
                    blended = ((1.0 - alpha) * prev_post[f].astype(np.float32) + alpha * mm[f].astype(np.float32)).astype(np.uint8)
                    proc.stdin.write(blended.tobytes())
                elif half > 0 and next_pre is not None and f >= n_frames - half:
                    k = f - (n_frames - half)
                    alpha = (k + 1) / (xfade + 1)
                    blended = ((1.0 - alpha) * mm[f].astype(np.float32) + alpha * next_pre[k].astype(np.float32)).astype(np.uint8)
                    proc.stdin.write(blended.tobytes())
                else:
                    proc.stdin.write(mm[f].tobytes())
            del mm
            p_rgb.unlink(missing_ok=True)

        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg video encode failed")

        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(vid_only), "-i", str(full_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-shortest", "-movflags", "+faststart", str(out_mp4)
        ], check=True)

    out_mp4.with_suffix(".sync.json").write_text(json.dumps({"segments": report}, ensure_ascii=False, indent=2))
    print(f"CINEMA SYNC v5.2 COMPLETE -> {out_mp4} ({out_mp4.stat().st_size/1024/1024:.2f} MB, {cum_frames/args.out_fps:.2f}s)")


if __name__ == "__main__":
    main()
