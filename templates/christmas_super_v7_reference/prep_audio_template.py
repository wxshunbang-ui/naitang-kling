#!/usr/bin/env python3
"""
EP120 (DeepSeek Search API Image Search) Audio Prep, Forced Alignment, BGM Sidechain Mix & Flow Slot Audit.
"""
import json
import re
import shutil
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from pypinyin import lazy_pinyin

EP = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip/ep120_deepseek_search_api_image")
AUDIO = EP / "audio"
RAW = EP / "clips/raw"
QC = EP / "qc"
RAW.mkdir(parents=True, exist_ok=True)
QC.mkdir(parents=True, exist_ok=True)

SEG_DEFS = [
    ("talk1", "国产大模型又悄悄带来大更新！最新接口正式上线以文搜图和以图搜图功能！"),
    ("talk2a", "这次能力完全由自研搜索引擎驱动，不仅能拿文字找配图，还能拿照片反查全网原图！"),
    ("talk2b", "更实用的是它支持指定局部区域搜索，你只需框选画面一角，就能精准挖出同款信息！"),
    ("cinema_m1", "计费标准直接和文本搜索完全一致，开发者接进智能体和检索系统，几乎不用额外掏钱！"),
    ("cinema_m2", "从十月上线网页搜索，到十一月推出全家桶接口，如今补齐图片检索，视觉能力彻底打通！"),
    ("talk5a", "这样免费升级的视觉搜索能力，你平时会用它帮你找图查资料吗？"),
    ("talk5b", "喜欢这期内容记得点赞关注，奶糖下期继续带你聊前沿科技！"),
]

def clean_zh(s: str) -> str:
    return re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s)

def norm_digits(s: str) -> str:
    s = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s).lower()
    for a, b in [("deepseek", "深搜"), ("11", "十一"), ("10", "十")]:
        s = s.replace(a, b)
    return s

def py_sim(a: str, b: str) -> float:
    pa = " ".join(lazy_pinyin(norm_digits(a)))
    pb = " ".join(lazy_pinyin(norm_digits(b)))
    return round(SequenceMatcher(None, pa, pb).ratio(), 3)

dl = Path.home() / "Downloads"
latest_wav = sorted(dl.glob("Generated Audio*.wav"), key=lambda p: p.stat().st_mtime, reverse=True)[0]
raw_in = AUDIO / "vo_raw_leda.wav"
if not raw_in.exists() or "--audio-only" in sys.argv:
    shutil.copy2(latest_wav, raw_in)
    print(f"Using newest Leda WAV: {latest_wav.name}")

raw_48k = AUDIO / "vo_raw_48k.wav"
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(raw_in), "-ar", "48000", "-ac", "1", str(raw_48k)])

y, sr = sf.read(str(raw_48k))
if y.ndim > 1:
    y = y.mean(axis=1)

win = int(0.02 * sr)
rms = np.array([np.sqrt(np.mean(y[i:i+win]**2)) for i in range(0, len(y) - win, win)])
thr = max(0.008, float(np.percentile(rms, 90)) * 0.04)
speech = rms > thr

min_sil_frames = int(0.14 / 0.02)
nz = np.where(speech)[0]
first_s = max(0, int(nz[0]) - 4)
last_s = min(len(speech), int(nz[-1]) + 6)

out_chunks = []
idx = first_s
while idx < last_s:
    if speech[idx]:
        j = idx
        while j < last_s and speech[j]:
            j += 1
        out_chunks.append(y[idx*win : min(len(y), j*win)])
        idx = j
    else:
        j = idx
        while j < last_s and not speech[j]:
            j += 1
        sil_len = j - idx
        if sil_len <= min_sil_frames:
            out_chunks.append(y[idx*win : min(len(y), j*win)])
        else:
            keep_s = int(0.13 * sr)
            seg_y = y[idx*win : min(len(y), j*win)]
            half = keep_s // 2
            out_chunks.append(np.concatenate([seg_y[:half], seg_y[-half:]]))
        idx = j

y_tight = np.concatenate(out_chunks)
y_tight = np.concatenate([np.zeros(int(0.06 * sr)), y_tight, np.zeros(int(0.12 * sr))])
tight_48k = AUDIO / "vo_tight_48k.wav"
sf.write(str(tight_48k), y_tight, sr)

# Count spoken syllables cleanly (DeepSeek = 2 syllables -> normalize count)
def count_spoken(s: str) -> int:
    s2 = re.sub(r"DeepSeek", "深搜", s)
    return len(clean_zh(s2))

total_chars = sum(count_spoken(t) for _, t in SEG_DEFS)
tight_dur = len(y_tight) / sr
raw_cps = total_chars / tight_dur
target_cps = 5.42
atempo = min(1.12, max(1.00, round(target_cps / raw_cps, 4)))
print(f"Tightened VO: {tight_dur:.3f}s ({total_chars} chars, raw CPS={raw_cps:.2f}) -> atempo={atempo:.4f}")

vo_48k = AUDIO / "vo_master_48k.wav"
vo_16k = AUDIO / "vo_master_16k.wav"
af = (
    f"atempo={atempo:.4f},"
    "highpass=f=85,"
    "equalizer=f=3200:t=q:w=1.2:g=1.8,"
    "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120:makeup=2,"
    "loudnorm=I=-15:TP=-1.5:LRA=8"
)
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(tight_48k), "-af", af, "-ar", "48000", "-ac", "1", str(vo_48k)])
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(vo_48k), "-ar", "16000", "-ac", "1", str(vo_16k)])

y_m, sr_m = sf.read(str(vo_48k))
master_dur = len(y_m) / sr_m
print(f"Master VO: {master_dur:.3f}s, final CPS={total_chars/master_dur:.2f} ch/s")

wm = WhisperModel("small", device="cpu", compute_type="int8")
segs_w, _ = wm.transcribe(str(vo_16k), language="zh", word_timestamps=True, vad_filter=False)

asr_chars = []
for s in segs_w:
    for w in (s.words or []):
        wc = clean_zh(w.word)
        if not wc:
            continue
        if re.fullmatch(r"[A-Za-z]+", wc):
            asr_chars.append((wc.lower(), float(w.start), float(w.end)))
        else:
            dt = max(0.01, float(w.end) - float(w.start)) / len(wc)
            for ci, ch in enumerate(wc):
                asr_chars.append((ch, float(w.start) + ci * dt, float(w.start) + (ci + 1) * dt))

canon_chars = []
for seg_name, txt in SEG_DEFS:
    t2 = txt.replace("DeepSeek", "∮")
    for ch in re.sub(r"[^\u4e00-\u9fff0-9∮]", "", t2):
        canon_chars.append((seg_name, "DeepSeek" if ch == "∮" else ch))

n_c = len(canon_chars)
canon_py = ["deepseek" if c == "DeepSeek" else lazy_pinyin(c)[0] for _, c in canon_chars]
asr_py = [c if c.isascii() else lazy_pinyin(c)[0] for c, _, _ in asr_chars]

sm = SequenceMatcher(None, canon_py, asr_py, autojunk=False)
matched = [None] * n_c
for block in sm.get_matching_blocks():
    for k in range(block.size):
        matched[block.a + k] = (asr_chars[block.b + k][1], asr_chars[block.b + k][2])

i = 0
while i < n_c:
    if matched[i] is not None:
        i += 1
        continue
    j = i
    while j < n_c and matched[j] is None:
        j += 1
    t_prev = matched[i - 1][1] if i > 0 else 0.06
    t_next = matched[j][0] if j < n_c else max(t_prev + 0.1 * (j - i), master_dur - 0.12)
    step = max(0.02, (t_next - t_prev) / (j - i))
    for k in range(i, j):
        matched[k] = (t_prev + (k - i) * step, t_prev + (k - i + 1) * step)
    i = j

locked = []
for (seg_name, ch), (ts, te) in zip(canon_chars, matched):
    locked.append({"seg": seg_name, "char": ch, "start": round(ts, 4), "end": round(te, 4)})
(AUDIO / "vo_words_locked.json").write_text(json.dumps(locked, ensure_ascii=False, indent=2), encoding="utf-8")

seg_list = []
pos = 0
for s_idx, (seg_name, txt) in enumerate(SEG_DEFS):
    t2 = txt.replace("DeepSeek", "∮")
    nc = len(re.sub(r"[^\u4e00-\u9fff0-9∮]", "", t2))
    chunk = locked[pos:pos + nc]
    pos += nc
    t0 = 0.0 if s_idx == 0 else round((seg_list[-1]["raw_end"] + chunk[0]["start"]) / 2.0, 3)
    seg_list.append({
        "name": seg_name, "text": txt, "n_chars": nc,
        "t0": t0, "t1": 0.0, "raw_start": chunk[0]["start"], "raw_end": chunk[-1]["end"]
    })
for s_idx in range(len(seg_list)):
    seg_list[s_idx]["t1"] = seg_list[s_idx + 1]["t0"] if s_idx < len(seg_list) - 1 else round(master_dur, 3)

meta_out = {
    "duration": round(master_dur, 3),
    "total_chars": total_chars,
    "cps": round(total_chars / master_dur, 2),
    "atempo": atempo,
    "segments": seg_list,
}
(AUDIO / "segments_meta.json").write_text(json.dumps(meta_out, ensure_ascii=False, indent=2), encoding="utf-8")
for s in seg_list:
    print(f"  {s['name']:10s}: [{s['t0']:.3f}s .. {s['t1']:.3f}s] ({s['t1']-s['t0']:.3f}s) | {s['text']}")

bgm_norm = AUDIO / "bgm_norm_12lufs.wav"
mix_wav = AUDIO / "ep120_mix_master.wav"
c_t0 = next(s["t0"] for s in seg_list if s["name"] == "cinema_m1")
c_t1 = next(s["t1"] for s in seg_list if s["name"] == "cinema_m2")
vol_expr = f"if(between(t,{c_t0:.3f},{c_t1:.3f}), 0.422, 0.298)"
fc = (
    f"[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asplit=2[vo_mix][vo_sc];"
    f"[1:a]aloop=loop=-1:size=2000000000,atrim=0:{master_dur:.4f},asetpts=PTS-STARTPTS,"
    f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
    f"equalizer=f=1800:t=q:w=1.0:g=-2.0,"
    f"volume='{vol_expr}':eval=frame,"
    f"afade=t=in:st=0:d=0.25,afade=t=out:st={master_dur-0.45:.3f}:d=0.45[bgm_v];"
    f"[bgm_v][vo_sc]sidechaincompress=threshold=0.05:ratio=2.4:attack=20:release=260[bgm_duck];"
    f"[vo_mix][bgm_duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
    f"alimiter=limit=0.95[out]"
)
subprocess.check_call([
    "ffmpeg", "-y", "-v", "error", "-i", str(vo_48k), "-i", str(bgm_norm),
    "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(mix_wav)
])
print(f"MIX WAV READY: {mix_wav} ({mix_wav.stat().st_size/1e6:.2f} MB)")

if "--audio-only" in sys.argv:
    print("EP120 AUDIO-ONLY COMPLETE!")
    sys.exit(0)

recent_mp4s = sorted(RAW.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
brolls = [p for p in recent_mp4s if p.name.startswith("cinema_")]
assert len(brolls) == 2, f"Expected cinema_m1.mp4 & cinema_m2.mp4 in {RAW}"
broll_names = {p.name for p in brolls}
cands = [p for p in recent_mp4s if p.name not in broll_names]
assert len(cands) == 5, f"Expected 5 talking clips, got {[p.name for p in cands]}"

talk_targets = {k: v for k, v in SEG_DEFS if k.startswith("talk")}
audit = {"cinema_m1": {"clip": "cinema_m1.mp4", "ok": True}, "cinema_m2": {"clip": "cinema_m2.mp4", "ok": True}}
for p in cands:
    s_clip, _ = wm.transcribe(str(p), language="zh", vad_filter=False)
    asr_t = "".join(x.text for x in s_clip)
    best_k, best_sc = None, -1.0
    for k, exp in talk_targets.items():
        sc = py_sim(asr_t, exp)
        if sc > best_sc:
            best_sc, best_k = sc, k
    print(f"  CLIP {p.name} -> {best_k} (py_sim={best_sc:.3f}) | ASR: {asr_t}")
    audit[best_k] = {"clip": p.name, "expected": talk_targets[best_k], "asr": asr_t, "py_sim": best_sc, "ok": best_sc >= 0.65}

(EP / "clips/slot_match_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
assert all(audit.get(k, {}).get("ok") for k in talk_targets), f"Audit failed: {audit}"
print("ALL EP120 AUDIO + SLOT AUDIT COMPLETE!")
