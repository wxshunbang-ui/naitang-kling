#!/usr/bin/env python3
"""
Word-Level Piecewise Time-Warp Lip-Sync Engine (naitang-kling v5.0.0 Google Flow Hybrid Core)
Combines:
  - Visual Master: Google Flow Omni 1.2 Flash 1080p (MUTED, 100% zero watermark, real neck/shoulder/hair/lip motion)
  - Audio Master:  Google AI Studio Gemini 3.8 Flash TTS Leda (100% authentic Taiwanese Naitang voice!)

Supports:
  1. Single-segment sync:
     uv run --with faster-whisper --with numpy python3 sync_flow_to_aistudio.py \
       --flow-mp4 seg1_1080p.mp4 --ai-wav seg1_tw.wav --out-mp4 seg1_synced.mp4
  2. Multi-segment concat sync (e.g. 4 x 12-14s segments -> 1 seamless 50s 1080p master talking-head track):
     uv run --with faster-whisper --with numpy python3 sync_flow_to_aistudio.py \
       --manifest segments.json --out-mp4 naitang_50s_synced_1080p.mp4
     where segments.json = {"segments": [{"flow_mp4": "...", "ai_wav": "..."}, ...]}
"""
import argparse, difflib, json, subprocess, tempfile
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

T2S = str.maketrans(
    "總裁們講虛帶點熱門帳面隊其實算抽淨潤嚇喔為這與來會時說個進過還對關機開連從將無經產體發動現業頭價賣買錢塊萬億點麼樣嗎呢吧啊這裡那裡國議院黨圍剿場轉問鬆認確電腦剛鏈長獨衛報致態備清釋錄查擺檯增規蹤滅守源盤風逃則弈畢誇班",
    "总裁们讲虚带点热门帐面队其实算抽净润吓喔为这与来会时说个进过还对关机开连从将无经产体发动现业头价卖买钱块万亿点么样吗呢吧啊这里那里国议院党围剿场转问松认确电脑刚链长独卫报致态备清释录查摆台增规踪灭守源盘风逃则弈毕夸班",
)


def norm_zh(s: str) -> str:
    s = s.strip().translate(T2S).replace("帳", "账")
    return "".join(ch for ch in s if "\u4e00" <= ch <= "\u9fff")


def extract_char_timestamps(model: WhisperModel, media_path: Path) -> tuple[list[tuple[str, float, float]], float]:
    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(media_path),
        "-vn", "-f", "f32le", "-acodec", "pcm_f32le", "-ar", "16000", "-ac", "1", "-"
    ])
    audio = np.frombuffer(pcm, dtype=np.float32)
    dur = len(audio) / 16000.0
    segs, _ = model.transcribe(audio, language="zh", word_timestamps=True, vad_filter=False)
    chars: list[tuple[str, float, float]] = []
    for seg in segs:
        if not seg.words:
            continue
        for w in seg.words:
            txt = norm_zh(w.word)
            if not txt:
                continue
            dt = max(0.02, w.end - w.start) / len(txt)
            for idx, ch in enumerate(txt):
                chars.append((ch, w.start + idx * dt, w.start + (idx + 1) * dt))
    return chars, dur


def build_anchors(ai_chars, ai_dur, fl_chars, fl_dur):
    ai_str = "".join(c[0] for c in ai_chars)
    fl_str = "".join(c[0] for c in fl_chars)
    print(f"  AI Studio ASR ({ai_dur:.2f}s): {ai_str}")
    print(f"  Flow Scratch  ({fl_dur:.2f}s): {fl_str}")

    sm = difflib.SequenceMatcher(None, ai_str, fl_str, autojunk=False)
    matched = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                ai_mid = 0.5 * (ai_chars[i1 + k][1] + ai_chars[i1 + k][2])
                fl_mid = 0.5 * (fl_chars[j1 + k][1] + fl_chars[j1 + k][2])
                matched.append((ai_mid, fl_mid))

    # Trim Flow's silent lead-in naturally so t=0 starts at ~1.0x speed
    t_fl_start = max(0.0, matched[0][1] - matched[0][0]) if matched else 0.0
    raw_pts = [(0.0, t_fl_start)] + matched
    if ai_chars and fl_chars:
        raw_pts.append((ai_chars[-1][2], fl_chars[-1][2]))
    raw_pts.append((ai_dur, fl_dur))

    pts = [raw_pts[0]]
    for ta, tf in raw_pts[1:]:
        pa, pf = pts[-1]
        if ta <= pa + 0.04:
            continue
        if tf < pf:
            tf = pf + 0.01
        pts.append((ta, tf))

    if len(pts) >= 5:
        sm_pts = [pts[0]]
        for i in range(1, len(pts) - 1):
            ta = pts[i][0]
            tf = 0.25 * pts[i - 1][1] + 0.50 * pts[i][1] + 0.25 * pts[i + 1][1]
            tf = max(sm_pts[-1][1] + 0.005, min(fl_dur, tf))
            sm_pts.append((ta, tf))
        sm_pts.append(pts[-1])
        pts = sm_pts

    print(f"  Matched {len(matched)}/{max(1, len(ai_str))} chars -> {len(pts)} monotonic anchors")
    return pts


def sync_single(model: WhisperModel, flow_mp4: Path, ai_wav: Path, out_mp4: Path, out_fps: int, hi_fps: int, tail_pad: float) -> dict:
    ai_chars, ai_dur = extract_char_timestamps(model, ai_wav)
    fl_chars, fl_dur = extract_char_timestamps(model, flow_mp4)
    anchors = build_anchors(ai_chars, ai_dur, fl_chars, fl_dur)

    xs = np.array([p[0] for p in anchors], dtype=np.float64)
    ys = np.array([p[1] for p in anchors], dtype=np.float64)

    W, H = 1920, 1080
    frame_bytes = W * H * 3

    with tempfile.TemporaryDirectory(prefix="flow_sync_") as tmp:
        tmp_p = Path(tmp)
        hi_mp4 = tmp_p / "flow_hi_fps.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(flow_mp4),
            "-vf", f"scale={W}:{H}:flags=lanczos,minterpolate=fps={hi_fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
            str(hi_mp4),
        ], check=True)

        raw_bin = tmp_p / "frames.rgb"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(hi_mp4),
            "-f", "rawvideo", "-pix_fmt", "rgb24", str(raw_bin),
        ], check=True)
        n_hi = raw_bin.stat().st_size // frame_bytes

        out_dur = round(ai_dur + tail_pad, 3)
        norm_wav = tmp_p / "ai_norm.wav"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(ai_wav),
            "-af", f"aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=75,apad=pad_dur=1.5,atrim=0:{out_dur:.3f}",
            "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(norm_wav),
        ], check=True)

        n_out = int(round(out_dur * out_fps))
        vid_only = tmp_p / "synced_video.mp4"
        proc = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(out_fps), "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
            str(vid_only),
        ], stdin=subprocess.PIPE)

        mm = np.memmap(raw_bin, dtype=np.uint8, mode="r", shape=(n_hi, frame_bytes))
        for i in range(n_out):
            t_ai = i / out_fps
            t_fl = float(np.interp(t_ai, xs, ys))
            idx = max(0, min(n_hi - 1, int(round(t_fl * hi_fps))))
            proc.stdin.write(mm[idx].tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg video encode failed")
        del mm

        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(vid_only), "-i", str(norm_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-shortest", "-movflags", "+faststart", str(out_mp4),
        ], check=True)

    return {
        "ai_dur": round(ai_dur, 3),
        "flow_dur": round(fl_dur, 3),
        "out_dur": out_dur,
        "anchors_count": len(anchors),
    }


def main():
    ap = argparse.ArgumentParser(description="Word-level lip-sync time-warper: Google Flow 1080p visual + AI Studio Taiwanese WAV")
    ap.add_argument("--flow-mp4", help="Single Flow 1080p MP4")
    ap.add_argument("--ai-wav", help="Single AI Studio Taiwanese WAV")
    ap.add_argument("--manifest", help="Multi-segment JSON manifest: {\"segments\": [{\"flow_mp4\":..., \"ai_wav\":...}, ...]}")
    ap.add_argument("--out-mp4", required=True)
    ap.add_argument("--out-fps", type=int, default=30)
    ap.add_argument("--hi-fps", type=int, default=48)
    ap.add_argument("--tail-pad", type=float, default=0.25)
    args = ap.parse_args()

    out_mp4 = Path(args.out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")

    if args.manifest:
        m = json.loads(Path(args.manifest).read_text())
        segs = m["segments"]
        with tempfile.TemporaryDirectory(prefix="flow_multi_") as tmp:
            tmp_p = Path(tmp)
            parts = []
            report = []
            for idx, seg in enumerate(segs):
                print(f"[Segment {idx+1}/{len(segs)}] Syncing {seg['flow_mp4']} -> {seg['ai_wav']}")
                p_out = tmp_p / f"part_{idx:02d}.mp4"
                pad = args.tail_pad if idx == len(segs) - 1 else 0.0
                info = sync_single(model, Path(seg["flow_mp4"]), Path(seg["ai_wav"]), p_out, args.out_fps, args.hi_fps, pad)
                parts.append(p_out)
                report.append(info)
            concat_txt = tmp_p / "concat.txt"
            concat_txt.write_text("".join(f"file '{p}'\n" for p in parts))
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(out_mp4)
            ], check=True)
        out_mp4.with_suffix(".sync.json").write_text(json.dumps({"segments": report}, ensure_ascii=False, indent=2))
        print(f"MULTI-SEGMENT SYNC COMPLETE -> {out_mp4} ({out_mp4.stat().st_size/1024/1024:.2f} MB)")
    else:
        if not args.flow_mp4 or not args.ai_wav:
            ap.error("Provide either --manifest OR both --flow-mp4 and --ai-wav")
        info = sync_single(model, Path(args.flow_mp4), Path(args.ai_wav), out_mp4, args.out_fps, args.hi_fps, args.tail_pad)
        out_mp4.with_suffix(".sync.json").write_text(json.dumps(info, ensure_ascii=False, indent=2))
        print(f"SINGLE-SEGMENT SYNC COMPLETE -> {out_mp4} ({out_mp4.stat().st_size/1024/1024:.2f} MB, dur={info['out_dur']:.2f}s)")


if __name__ == "__main__":
    main()
