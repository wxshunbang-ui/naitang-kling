#!/usr/bin/env python3
"""
Subtitle Alignment & Pre-Flight Audio-Sync Guard for 「奶糖可灵商业版 4.1」(naitang-kling v4.1).

Prevents the exact Episode-2 golden-6s subtitle desync bug where VAD/silence-only
guesswork miscounted an extra emotional pause in the opening hook and shifted
subtitles by +1 clause until a stretched later cue absorbed the drift.

Modes:
  1. verify   (zero external deps; runs in <0.3s; also invoked inside composite_kling_fable52.py)
       python3 align_and_verify_subs.py verify --audio epXX_leda_raw.wav --subs epXX_subs.json

  2. align    (word-level ASR alignment via faster-whisper; generates exact epXX_subs.json timestamps)
       uv run --with faster-whisper python3 align_and_verify_subs.py align \
         --audio epXX_leda_raw.wav --subs epXX_subs.json --out epXX_subs_aligned.json

  3. qc       (extracts golden-10s per-subtitle midpoint frames + full-video QC contact sheet)
       python3 align_and_verify_subs.py qc --mp4 final.mp4 --subs epXX_subs.json --out-dir qc_frames
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import struct
import subprocess
import sys
import wave
from pathlib import Path

CJK_OR_ALNUM_RE = re.compile(r"[\u4e00-\u9fffA-Za-z0-9]")


def count_spoken_chars(text: str) -> int:
    return len(CJK_OR_ALNUM_RE.findall(text))


def read_wav_rms_frames(wav_path: str, win_sec: float = 0.02) -> tuple[list[tuple[float, float]], float]:
    """Return list of (time_sec, rms_db) in 20ms frames plus total duration."""
    with wave.open(wav_path, "rb") as w:
        sr = w.getframerate()
        n_channels = w.getnchannels()
        sampwidth = w.getsampwidth()
        n_frames = w.getnframes()
        raw = w.readframes(n_frames)

    if sampwidth != 2:
        raise ValueError(f"Expected 16-bit PCM WAV, got {sampwidth * 8}-bit: {wav_path}")

    total_samples = n_frames * n_channels
    samples = struct.unpack(f"<{total_samples}h", raw)
    if n_channels > 1:
        samples = samples[::n_channels]

    win = max(1, int(sr * win_sec))
    rms: list[tuple[float, float]] = []
    for i in range(0, len(samples), win):
        chunk = samples[i:i + win]
        if not chunk:
            break
        val = math.sqrt(sum(x * x for x in chunk) / len(chunk)) / 32768.0
        db = 20.0 * math.log10(max(val, 1e-9))
        rms.append((i / sr, db))
    return rms, n_frames / sr


def detect_speech_bursts(
    rms: list[tuple[float, float]],
    total_dur: float,
    db_thresh: float = -34.0,
    min_pause: float = 0.22,
) -> list[tuple[float, float]]:
    """Detect speech bursts separated by pauses >= min_pause seconds."""
    bursts: list[tuple[float, float]] = []
    in_speech = False
    s_start = 0.0
    sil_start: float | None = None
    for t, db in rms:
        if db > db_thresh:
            if not in_speech:
                in_speech = True
                s_start = t
            sil_start = None
        else:
            if in_speech:
                if sil_start is None:
                    sil_start = t
                elif t - sil_start >= min_pause:
                    bursts.append((round(s_start, 3), round(sil_start, 3)))
                    in_speech = False
                    sil_start = None
    if in_speech:
        bursts.append((round(s_start, 3), round(total_dur, 3)))
    return bursts


def validate_subtitles_against_audio(audio_path: str, sub_cfg: dict) -> tuple[list[str], list[str], dict]:
    """
    Pre-flight hard sync validator.
    Returns (errors, warnings, stats).
    """
    errors: list[str] = []
    warnings: list[str] = []

    rms, audio_dur = read_wav_rms_frames(audio_path, win_sec=0.02)
    bursts = detect_speech_bursts(rms, audio_dur, db_thresh=-34.0, min_pause=0.22)
    subs = sub_cfg.get("subtitles", [])
    anchors = sub_cfg.get("anchors", [])

    # 1. Anchor monotonicity check
    for i in range(1, len(anchors)):
        if anchors[i][0] <= anchors[i - 1][0] or anchors[i][1] < anchors[i - 1][1]:
            errors.append(
                f"ANCHOR_NON_MONOTONIC: anchors[{i-1}]={anchors[i-1]} -> anchors[{i}]={anchors[i]}"
            )

    if not subs:
        warnings.append("No subtitles found in subs JSON.")
        return errors, warnings, {"audio_dur": audio_dur, "bursts": bursts}

    # Estimate median active speaking rate (chars / active_speech_sec) across full video
    active_rates: list[float] = []
    cue_metrics: list[tuple[int, float, float, int, float, float]] = []
    for idx, sub in enumerate(subs):
        s = float(sub["start"])
        e = float(sub["end"])
        dur = e - s
        n_ch = count_spoken_chars(sub["text"])
        active_dur = sum(0.02 for t, db in rms if s <= t <= e and db > -34.0)
        cue_metrics.append((idx, s, e, n_ch, dur, active_dur))
        if active_dur > 0.45 and n_ch >= 5:
            active_rates.append(n_ch / active_dur)
    median_rate = sorted(active_rates)[len(active_rates) // 2] if active_rates else 5.0

    prev_end = -1.0
    for idx, s, e, n_ch, dur, active_dur in cue_metrics:
        sub = subs[idx]
        text = sub["text"]
        is_golden_open = s < 10.0

        if dur <= 0.15:
            errors.append(f"SUB[{idx}] INVALID_DURATION ({s:.2f}-{e:.2f}s): {text}")
            continue
        if s < prev_end - 0.02:
            errors.append(f"SUB[{idx}] OVERLAP ({s:.2f}s < prev_end {prev_end:.2f}s): {text}")
        prev_end = e
        if s > audio_dur + 0.3:
            errors.append(f"SUB[{idx}] PAST_AUDIO_END ({s:.2f}s > {audio_dur:.2f}s): {text}")

        if active_dur < 0.15:
            errors.append(f"SUB[{idx}] SILENT_CUE (active={active_dur:.2f}s in {s:.2f}-{e:.2f}s): {text}")
            continue

        active_rate = n_ch / active_dur
        total_rate = n_ch / dur
        # Internal clause breaks (excluding trailing punctuation at the end of the line)
        inner_text = re.sub(r"[，。！？、；：,.!?]+$", "", text.strip())
        n_inner_clauses = len(re.findall(r"[，。！？、；：,.!?]", inner_text)) + 1

        # 2. Extreme active speaking-rate anomalies (classic sign of shifted/squeezed/merged cues)
        if n_ch >= 8:
            if active_rate > max(7.05, median_rate * 1.28):
                errors.append(
                    f"SUB[{idx}] ACTIVE_RATE_TOO_FAST (有效语速 {active_rate:.2f} 字/秒 vs 全片中位 {median_rate:.2f}, "
                    f"{n_ch}字/有效发声{active_dur:.2f}s @ {s:.2f}-{e:.2f}s) — 疑似漏算停顿把多句硬塞进短段: 「{text}」"
                )
            elif total_rate < 3.55 and n_inner_clauses == 1 and (is_golden_open or active_rate < median_rate * 0.76):
                errors.append(
                    f"SUB[{idx}] RATE_TOO_SLOW (总语速 {total_rate:.2f} / 有效 {active_rate:.2f} 字/秒 vs 中位 {median_rate:.2f}, "
                    f"{n_ch}字/{dur:.2f}s @ {s:.2f}-{e:.2f}s) — 无内部停顿标点却过度拉长，疑似吞并错位语音块: 「{text}」"
                )

        # 3. Multi-burst swallowing check in golden first 10s (and anywhere with 0 internal commas)
        inner_bursts = [
            b for b in bursts
            if (min(e, b[1]) - max(s, b[0])) >= 0.55
        ]
        long_bursts = [b for b in inner_bursts if (b[1] - b[0]) >= 1.05]
        if len(long_bursts) > n_inner_clauses and (is_golden_open or total_rate < 3.8):
            errors.append(
                f"SUB[{idx}] MERGED_BURSTS ({s:.2f}-{e:.2f}s 仅 {n_inner_clauses} 个子句却跨了 {len(long_bursts)} 个长语音块 "
                f"{long_bursts}，总语速 {total_rate:.2f} 字/秒) — 典型顺延错轴吸收信号: 「{text}」"
            )

        # 4. Mid-word sustained speech cut check (only flag if there is NO breath dip < -28dB within ±0.14s)
        for label, bound in (("start", s), ("end", e)):
            if bound <= 0.15 or bound >= audio_dur - 0.15:
                continue
            local_dbs = [db for t, db in rms if bound - 0.14 <= t <= bound + 0.14]
            if local_dbs and min(local_dbs) > -26.0:
                msg = (
                    f"SUB[{idx}] MID_SPEECH_CUT ({label}={bound:.2f}s 附近 ±0.14s 最低电平仍达 {min(local_dbs):.1f}dB，无换气谷底): 「{text}」"
                )
                if is_golden_open:
                    errors.append(msg)
                else:
                    warnings.append(msg)

    stats = {
        "audio_dur": round(audio_dur, 3),
        "n_subs": len(subs),
        "n_bursts": len(bursts),
        "median_rate": round(median_rate, 2),
        "bursts_first_12s": [b for b in bursts if b[0] < 12.0],
    }
    return errors, warnings, stats


def align_with_faster_whisper(audio_path: str, subs_path: str, out_path: str, model_size: str = "small") -> None:
    """
    Use faster-whisper word_timestamps to align every subtitle line in subs_path
    to exact millisecond spoken boundaries in audio_path.
    """
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise SystemExit(
            "faster-whisper not installed. Run with:\n"
            f"  uv run --with faster-whisper python3 {__file__} align --audio {audio_path} --subs {subs_path} --out {out_path}"
        ) from exc

    with open(subs_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    subs = cfg.get("subtitles", [])
    full_prompt = " ".join(s["text"] for s in subs)

    print(f"Loading faster-whisper ({model_size}) for word-level alignment...", flush=True)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        audio_path,
        language="zh",
        initial_prompt=full_prompt,
        word_timestamps=True,
        vad_filter=False,
    )

    # Flatten every recognized character with its (start, end) timestamp
    char_timeline: list[tuple[str, float, float]] = []
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            clean = "".join(CJK_OR_ALNUM_RE.findall(w.word))
            if not clean:
                continue
            w_dur = max(0.02, w.end - w.start)
            per_ch = w_dur / len(clean)
            for k, ch in enumerate(clean):
                char_timeline.append((ch, w.start + k * per_ch, w.start + (k + 1) * per_ch))

    if not char_timeline:
        raise RuntimeError("ASR returned 0 word timestamps.")

    asr_str = "".join(c for c, _, _ in char_timeline)
    print(f"ASR recognized {len(asr_str)} chars.", flush=True)

    # Dynamic programming / greedy monotonic fuzzy alignment of each subtitle line onto char_timeline
    from difflib import SequenceMatcher

    target_chars: list[tuple[int, str]] = []
    for idx, sub in enumerate(subs):
        for ch in CJK_OR_ALNUM_RE.findall(sub["text"]):
            target_chars.append((idx, ch))
    target_str = "".join(ch for _, ch in target_chars)

    sm = SequenceMatcher(None, target_str, asr_str, autojunk=False)
    t_to_asr: dict[int, int] = {}
    for block in sm.get_matching_blocks():
        for k in range(block.size):
            t_to_asr[block.a + k] = block.b + k

    # Interpolate any unmatched target char indices monotonically
    matched_keys = sorted(t_to_asr.keys())
    if not matched_keys:
        raise RuntimeError("Failed to match script text to ASR output.")

    def get_asr_idx(t_idx: int) -> int:
        if t_idx in t_to_asr:
            return t_to_asr[t_idx]
        # Nearest left/right matched anchor
        left = [k for k in matched_keys if k < t_idx]
        right = [k for k in matched_keys if k > t_idx]
        if left and right:
            lk, rk = left[-1], right[0]
            frac = (t_idx - lk) / (rk - lk)
            return int(round(t_to_asr[lk] + frac * (t_to_asr[rk] - t_to_asr[lk])))
        if left:
            lk = left[-1]
            return min(len(char_timeline) - 1, t_to_asr[lk] + (t_idx - lk))
        rk = right[0]
        return max(0, t_to_asr[rk] - (rk - t_idx))

    # Map each subtitle line
    line_ranges: dict[int, list[int]] = {}
    for t_idx, (line_idx, _) in enumerate(target_chars):
        line_ranges.setdefault(line_idx, []).append(t_idx)

    new_subs = []
    for idx, sub in enumerate(subs):
        t_indices = line_ranges.get(idx, [])
        if not t_indices:
            new_subs.append(sub)
            continue
        a_start = get_asr_idx(t_indices[0])
        a_end = get_asr_idx(t_indices[-1])
        st = max(0.0, round(char_timeline[a_start][1] - 0.04, 2))
        en = round(char_timeline[a_end][2] + 0.10, 2)
        if new_subs and st < new_subs[-1]["end"] + 0.04:
            mid = round((new_subs[-1]["end"] + st) / 2.0, 2)
            new_subs[-1]["end"] = max(new_subs[-1]["start"] + 0.2, mid - 0.02)
            st = round(mid + 0.02, 2)
        updated = dict(sub)
        updated["start"] = st
        updated["end"] = max(st + 0.25, en)
        new_subs.append(updated)
        print(
            f"  [{idx:2d}] {updated['start']:5.2f}s - {updated['end']:5.2f}s "
            f"(was {sub['start']:5.2f}-{sub['end']:5.2f}s) | {sub['text']}"
        )

    cfg["subtitles"] = new_subs
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    print(f"\nWrote ASR-aligned subs to: {out_path}")

    # Immediately verify the aligned result
    errs, warns, stats = validate_subtitles_against_audio(audio_path, cfg)
    print(f"Post-align verification: {len(errs)} errors, {len(warns)} warnings (median {stats['median_rate']} 字/秒)")
    for w in warns:
        print(f"  WARN: {w}")
    for e in errs:
        print(f"  ERR:  {e}")


def extract_qc_frames(mp4_path: str, subs_path: str, out_dir: str) -> None:
    """Extract per-subtitle midpoint frames for the golden first 10s + full-video checkpoints."""
    with open(subs_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    subs = cfg.get("subtitles", [])
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    targets: list[tuple[str, float]] = []
    # Every subtitle in the golden first 10s
    for idx, sub in enumerate(subs):
        s, e = float(sub["start"]), float(sub["end"])
        if s < 10.0:
            mid = round((s + e) / 2.0, 2)
            targets.append((f"golden_sub{idx:02d}_{mid:.2f}s", mid))

    # 4 checkpoints across the rest of the video
    if subs:
        last_end = float(subs[-1]["end"])
        for frac in (0.28, 0.50, 0.74, 0.96):
            ts = round(last_end * frac, 2)
            if ts >= 10.5:
                targets.append((f"mid_{ts:.2f}s", ts))

    imgs: list[str] = []
    for name, ts in targets:
        dst = str(out / f"qc_{name}.jpg")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", mp4_path, "-vframes", "1", dst],
            check=True,
        )
        imgs.append(dst)

    # Also slice a 12s audio clip of the opening for direct multimodal audition
    wav_12s = str(out / "qc_golden_first12s.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", mp4_path, "-t", "12", "-vn", "-ac", "1", "-ar", "16000", wav_12s],
        check=True,
    )
    print(f"Extracted {len(imgs)} QC frames + golden 12s audio clip into {out_dir}")
    for p in imgs:
        print(f"  - {p}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Naitang-Kling v4.1 Subtitle Alignment & Sync Guard")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ver = sub.add_parser("verify", help="Run zero-dep pre-flight subtitle-vs-audio sync guard")
    p_ver.add_argument("--audio", required=True)
    p_ver.add_argument("--subs", required=True)

    p_aln = sub.add_parser("align", help="Run faster-whisper word-level alignment to fix/build subs JSON")
    p_aln.add_argument("--audio", required=True)
    p_aln.add_argument("--subs", required=True)
    p_aln.add_argument("--out", required=True)
    p_aln.add_argument("--model", default="small")

    p_qc = sub.add_parser("qc", help="Extract golden-10s per-subtitle midpoint QC frames + 12s audio")
    p_qc.add_argument("--mp4", required=True)
    p_qc.add_argument("--subs", required=True)
    p_qc.add_argument("--out-dir", required=True)

    args = ap.parse_args()
    if args.cmd == "verify":
        with open(args.subs, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        errs, warns, stats = validate_subtitles_against_audio(args.audio, cfg)
        print(
            f"[Subtitle Sync Guard] audio={stats['audio_dur']}s | subs={stats['n_subs']} | "
            f"bursts={stats['n_bursts']} | median_rate={stats['median_rate']} 字/秒"
        )
        print(f"  First-12s WAV bursts: {stats['bursts_first_12s']}")
        for w in warns:
            print(f"  [WARN] {w}")
        for e in errs:
            print(f"  [FAIL] {e}")
        if errs:
            print(
                f"\nBLOCKED: {len(errs)} subtitle-audio sync error(s) detected! "
                "Fix with `align_and_verify_subs.py align` before rendering."
            )
            sys.exit(2)
        print("PASS: All subtitle cues passed audio-sync & speaking-rate validation.")
    elif args.cmd == "align":
        align_with_faster_whisper(args.audio, args.subs, args.out, model_size=args.model)
    elif args.cmd == "qc":
        extract_qc_frames(args.mp4, args.subs, args.out_dir)


if __name__ == "__main__":
    main()
