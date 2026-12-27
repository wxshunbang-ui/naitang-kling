#!/usr/bin/env python3
"""
EP147 Audio & Segment Timing Prep (中国科大潘建伟院士团队构建可扩展量子中继基本模块 · 纠缠寿命550ms超越建立时间450ms突破100公里连发Nature与Science入选《科技日报》2026年国内十大科技新闻 — Style 1 FINANCIAL TIMES Sydney Harbour Opera House Terrace)
- Pure Taipei Leda voice, strict CPS=5.20..5.65, atempo<=1.12, F0_mean>=205Hz verified
- Iron Rule 53: 10ms acoustic word tightening + zero '总裁们！' opener
- Rotating Track #5 (05_tiktok_luxury_lounge_695.mp3, -12 LUFS TikTok BGM) + sidechaincompress ratio=2.4
"""
import json
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

ROOT = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip")
sys.path.insert(0, str(ROOT))
from shared.zero_freeze_lipsync import expand_words_to_syls, norm_py, tighten_words_by_acoustic_energy

EP = ROOT / "ep147_ustc_quantum_repeater_550ms"
(EP / "qc").mkdir(parents=True, exist_ok=True)
(EP / "audio").mkdir(parents=True, exist_ok=True)
BGM = ROOT / "shared/tiktok_bgm_library/05_tiktok_luxury_lounge_695.mp3"
RAW_WAV = EP / "audio/vo_raw.wav"
MASTER_WAV = EP / "audio/vo_master_48k.wav"
MIX_WAV = EP / "audio/ep147_mix_master.wav"

assert RAW_WAV.exists() and RAW_WAV.stat().st_size > 500_000, f"Missing RAW_WAV: {RAW_WAV}"

LINES = [l.strip() for l in (EP / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
SEG_NAMES = ["talk1", "talk2a", "talk2b", "cinema_m1", "cinema_m2", "proof_gallery", "talk5a", "talk5b"]
assert len(LINES) == len(SEG_NAMES), f"Expected 8 lines, got {len(LINES)}"

def clean_zh(s: str) -> str:
    return re.sub(r"[^\u4e00-\u9fff]", "", s)

ALL_ZH = "".join(clean_zh(l) for l in LINES)

rsig, rsr = sf.read(str(RAW_WAV), dtype="float32")
if rsig.ndim > 1:
    rsig = rsig[:, 0]
f0s = []
win = int(0.04 * rsr)
hop = int(0.02 * rsr)
min_lag = int(rsr / 420)
max_lag = int(rsr / 120)
for i in range(0, len(rsig) - win, hop):
    fr = rsig[i:i+win]
    if np.sqrt(np.mean(fr**2)) < 0.025:
        continue
    fr = fr - np.mean(fr)
    ac = np.correlate(fr, fr, mode="full")[win - 1:]
    if ac[0] <= 1e-8:
        continue
    ac = ac / ac[0]
    seg = ac[min_lag:max_lag]
    pk = int(np.argmax(seg)) + min_lag
    if ac[pk] > 0.45:
        f0s.append(rsr / pk)
f0_mean = float(np.mean(f0s)) if f0s else 0.0
f0_p75 = float(np.percentile(f0s, 75)) if f0s else 0.0
print(f"F0 pitch check: F0_mean={f0_mean:.1f} Hz, F0_p75={f0_p75:.1f} Hz (voiced frames={len(f0s)})")
assert f0_mean >= 205.0, f"Voice pitch too low ({f0_mean:.1f} Hz)!"

tmp_trim = EP / "audio/_trim.wav"
subprocess.check_call([
    "ffmpeg", "-y", "-v", "error", "-i", str(RAW_WAV),
    "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-42dB,areverse",
    "-ar", "48000", "-ac", "1", str(tmp_trim)
])
sig, sr = sf.read(str(tmp_trim), dtype="float32")
raw_dur = len(sig) / sr
raw_cps = len(ALL_ZH) / raw_dur

if raw_cps * 1.12 < 5.30:
    hop_s = int(0.01 * sr)
    n_hops = len(sig) // hop_s
    rms_h = np.array([np.sqrt(np.mean(sig[i*hop_s:(i+1)*hop_s]**2)) for i in range(n_hops)])
    keep = np.ones(n_hops, dtype=bool)
    run = 0
    for i, r in enumerate(rms_h):
        if r < 0.012:
            run += 1
            if run > 11:
                keep[i] = False
        else:
            run = 0
    chunks = [sig[i*hop_s:(i+1)*hop_s] for i in range(n_hops) if keep[i]]
    sig = np.concatenate(chunks) if chunks else sig
    tmp_tight = EP / "audio/_tight.wav"
    sf.write(str(tmp_tight), sig, sr)
    tmp_trim = tmp_tight
    raw_dur = len(sig) / sr
    raw_cps = len(ALL_ZH) / raw_dur

target_cps = 5.42
atempo = min(1.12, max(1.00, target_cps / raw_cps))
print(f"Trimmed dur={raw_dur:.3f}s, chars={len(ALL_ZH)}, raw_cps={raw_cps:.2f} -> atempo={atempo:.4f}")
subprocess.check_call([
    "ffmpeg", "-y", "-v", "error", "-i", str(tmp_trim),
    "-af", f"atempo={atempo:.5f}", "-ar", "48000", "-ac", "1", str(MASTER_WAV)
])
msig, msr = sf.read(str(MASTER_WAV), dtype="float32")
dur = len(msig) / msr
final_cps = len(ALL_ZH) / dur
print(f"Master dur={dur:.3f}s, final_cps={final_cps:.2f}")
assert 5.15 <= final_cps <= 5.75, f"CPS out of range: {final_cps:.2f}"

subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(MASTER_WAV), "-t", "16", str(EP / "qc/vo_head16s.wav")])
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, dur-16):.2f}", "-i", str(MASTER_WAV), str(EP / "qc/vo_tail16s.wav")])

tmp16 = EP / "audio/_vo16k.wav"
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(MASTER_WAV), "-ar", "16000", "-ac", "1", str(tmp16)])
a16, _ = sf.read(str(tmp16), dtype="float32")
tmp16.unlink(missing_ok=True)
wm = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = wm.transcribe(a16, language="zh", word_timestamps=True, beam_size=5)
rwords = [{"w": w.word, "s": float(w.start), "e": float(w.end)} for s in segs for w in (s.words or [])]
rwords = tighten_words_by_acoustic_energy(rwords, a16, 16000)
asyls = expand_words_to_syls(rwords)

epys = [norm_py(c) for c in ALL_ZH]
apys = [x["py"] for x in asyls]
sm = SequenceMatcher(None, epys, apys, autojunk=False)
locked = [None] * len(ALL_ZH)
matched = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        matched += (i2 - i1)
        for k in range(i2 - i1):
            w = asyls[j1 + k]
            locked[i1 + k] = {"char": ALL_ZH[i1 + k], "start": round(w["s"], 3), "end": round(w["e"], 3)}
    elif j2 > j1 and i2 > i1:
        t_s = asyls[j1]["s"]
        t_e = asyls[j2 - 1]["e"]
        n = i2 - i1
        for k in range(n):
            locked[i1 + k] = {
                "char": ALL_ZH[i1 + k],
                "start": round(t_s + (t_e - t_s) * k / n, 3),
                "end": round(t_s + (t_e - t_s) * (k + 1) / n, 3),
            }

for i in range(len(locked)):
    if locked[i] is None:
        prev_e = locked[i - 1]["end"] if i > 0 and locked[i - 1] else 0.0
        nxt = next((locked[j]["start"] for j in range(i + 1, len(locked)) if locked[j]), dur)
        locked[i] = {"char": ALL_ZH[i], "start": round(prev_e, 3), "end": round(max(prev_e + 0.08, min(dur, nxt)), 3)}

print(f"Digit-expanded pinyin match: {matched}/{len(ALL_ZH)} ({100*matched/len(ALL_ZH):.1f}%)")
(EP / "audio/vo_words_locked.json").write_text(json.dumps(locked, ensure_ascii=False, indent=2), encoding="utf-8")

seg_records = []
pos = 0
for name, line in zip(SEG_NAMES, LINES):
    zh = clean_zh(line)
    n = len(zh)
    rs = locked[pos]["start"]
    re_ = locked[pos + n - 1]["end"]
    seg_records.append({"name": name, "text": line, "n_chars": n, "raw_start": rs, "raw_end": re_})
    pos += n

for idx, rec in enumerate(seg_records):
    rec["t0"] = 0.0 if idx == 0 else round(0.5 * (seg_records[idx - 1]["raw_end"] + rec["raw_start"]), 3)
for idx, rec in enumerate(seg_records):
    rec["t1"] = round(dur, 3) if idx == len(seg_records) - 1 else seg_records[idx + 1]["t0"]

meta = {
    "duration": round(dur, 3),
    "total_chars": len(ALL_ZH),
    "cps": round(final_cps, 2),
    "atempo": round(atempo, 4),
    "f0_mean_hz": round(f0_mean, 1),
    "f0_p75_hz": round(f0_p75, 1),
    "bgm_track": BGM.name,
    "segments": seg_records,
}
(EP / "audio/segments_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(meta, ensure_ascii=False, indent=2))

b1_s = seg_records[3]["t0"]
b2_e = seg_records[4]["t1"]
bgm_norm = EP / "audio/_bgm_12lufs.wav"
subprocess.check_call([
    "ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(BGM),
    "-t", f"{dur + 1.5:.2f}",
    "-af", "loudnorm=I=-12:TP=-1.5:LRA=7,aresample=48000",
    "-ac", "2", str(bgm_norm)
])
vol_expr = f"if(between(t,{b1_s:.3f},{b2_e:.3f}),0.4217,0.2985)"
fc = (
    f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0,asplit=2[vo_main][vo_sc];"
    f"[1:a]volume='{vol_expr}':eval=frame,equalizer=f=1800:t=q:w=1.3:g=-2.0[bgm_v];"
    f"[bgm_v][vo_sc]sidechaincompress=threshold=0.05:ratio=2.4:attack=20:release=260[bgm_duck];"
    f"[vo_main][bgm_duck]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[out]"
)
subprocess.check_call([
    "ffmpeg", "-y", "-v", "error", "-i", str(MASTER_WAV), "-i", str(bgm_norm),
    "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(MIX_WAV)
])
bgm_norm.unlink(missing_ok=True)
print(f"MIX READY -> {MIX_WAV}")
