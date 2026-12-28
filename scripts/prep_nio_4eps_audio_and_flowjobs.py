#!/usr/bin/env python3
"""
Batch Audio Prep (F0>=205Hz, CPS=5.20..5.60, atempo<=1.12, 10ms acoustic word tightening, -12 LUFS rotating TikTok BGM)
AND 5-Clip Flow Jobs Builder (ONLY 5 talking i2v clips; cinema_m1 & cinema_m2 are 100% real authentic NIO footage!)
for EP162, EP163, EP164, and EP165!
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

SEG_NAMES = ["talk1", "talk2a", "talk2b", "cinema_m1", "cinema_m2", "proof_gallery", "talk5a", "talk5b"]
TALK_NAMES = ["talk1", "talk2a", "talk2b", "talk5a", "talk5b"]

EPISODES = [
    {
        "ep_num": 162,
        "dir": "ep162_nio_cedar200_nwm30",
        "bgm": "08_tiktok_driving_beat_89.mp3",
        "anchor_name": "ep162_alpine_train_anchor_1080p",
        "scene_desc": (
            "Photorealistic 16:9 medium daylight shot under a warm timber-and-stone alpine terrace canopy in St. Moritz, locked tripod camera. "
            "While in the soft f/2.0 optical bokeh background behind the carved wooden balustrade, a bright-red panoramic Swiss alpine mountain train glides slowly and smoothly across a stone viaduct beneath snow-capped peaks and clear blue sky, "
            "the 35-year-old adult East Asian female television technology anchor in the sleeveless fitted summer sweetheart-neckline sundress and neat high bun updo speaks immediately from frame 1 (0.0s, zero silent greeting nod and zero closed-lip pause) "
            "slowly in a deep, low-pitched mature alto news-broadcast voice in Mandarin directly to camera with serene relaxed eyebrows, gentle eyes, subtle hand gesture, and soft, restrained, small-mouth human lip movements, saying verbatim in Mandarin: "
        ),
    },
    {
        "ep_num": 163,
        "dir": "ep163_nio_cedar200_nomi40",
        "bgm": "03_tiktok_fashion_club_623.mp3",
        "anchor_name": "ep163_singapore_monorail_anchor_1080p",
        "scene_desc": (
            "Photorealistic 16:9 medium daylight shot under a warm cream architectural pergola on a sunlit Marina Bay sky-garden terrace, locked tripod camera. "
            "While in the soft f/2.0 optical bokeh background behind the stone-and-glass terrace railing, a sleek white elevated monorail train glides smoothly and steadily along its aerial track across tropical greenery and modern skyline, "
            "the 35-year-old adult East Asian female television technology anchor in the sleeveless fitted summer sweetheart-neckline sundress and neat high bun updo speaks immediately from frame 1 (0.0s, zero silent greeting nod and zero closed-lip pause) "
            "slowly in a deep, low-pitched mature alto news-broadcast voice in Mandarin directly to camera with serene relaxed eyebrows, gentle eyes, subtle hand gesture, and soft, restrained, small-mouth human lip movements, saying verbatim in Mandarin: "
        ),
    },
    {
        "ep_num": 164,
        "dir": "ep164_nio_cedar200_rear_safety_parking",
        "bgm": "04_tiktok_chic_beat_371.mp3",
        "anchor_name": "ep164_fuji_swans_anchor_1080p",
        "scene_desc": (
            "Photorealistic 16:9 medium daylight shot under a warm cedar lakeside pavilion roof with soft cherry-blossom branches on Lake Kawaguchiko, locked tripod camera. "
            "While in the soft f/2.0 optical bokeh background behind the wooden railing, graceful white swans glide slowly across calm blue lake water beneath snow-capped Mount Fuji, "
            "the 35-year-old adult East Asian female television technology anchor in the sage-green and white fine-striped sweetheart-neckline sundress and sage-ribbon high bun updo speaks immediately from frame 1 (0.0s, zero silent greeting nod and zero closed-lip pause) "
            "slowly in a deep, low-pitched mature alto news-broadcast voice in Mandarin directly to camera with serene relaxed eyebrows, gentle eyes, subtle hand gesture, and soft, restrained, small-mouth human lip movements, saying verbatim in Mandarin: "
        ),
    },
    {
        "ep_num": 165,
        "dir": "ep165_nio_cedar200_5dcockpit_ecosystem",
        "bgm": "05_tiktok_luxury_lounge_695.mp3",
        "anchor_name": "ep165_harbour_yacht_anchor_1080p",
        "scene_desc": (
            "Photorealistic 16:9 medium daylight shot under a soft cream sunlit canopy on a warm sandstone harbour terrace, locked tripod camera. "
            "While in the soft optical bokeh background across the sparkling blue harbour behind the carved sandstone balustrade, a sleek white luxury motor yacht cruises slowly and smoothly forward across the water past white sail-roofed harbour architecture, "
            "the 35-year-old adult East Asian female television technology anchor in the sky-blue and white fine-gingham sweetheart-neckline sundress and pearl-pin high bun updo speaks immediately from frame 1 (0.0s, zero silent greeting nod and zero closed-lip pause) "
            "slowly in a deep, low-pitched mature alto news-broadcast voice in Mandarin directly to camera with serene relaxed eyebrows, gentle eyes, subtle hand gesture, and soft, restrained, small-mouth human lip movements, saying verbatim in Mandarin: "
        ),
    },
]


def clean_zh(s: str) -> str:
    return re.sub(r"[^\u4e00-\u9fff]", "", s)


def main():
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    for cfg in EPISODES:
        ep_num = cfg["ep_num"]
        ep = ROOT / cfg["dir"]
        (ep / "qc").mkdir(parents=True, exist_ok=True)
        (ep / "audio").mkdir(parents=True, exist_ok=True)
        (ep / "clips/raw").mkdir(parents=True, exist_ok=True)
        raw_wav = ep / "audio/vo_raw_leda.wav"
        master_wav = ep / "audio/vo_master_48k.wav"
        mix_wav = ep / f"audio/ep{ep_num}_mix_master.wav"
        bgm = ROOT / "shared/tiktok_bgm_library" / cfg["bgm"]

        lines = [l.strip() for l in (ep / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(lines) == 8, f"EP{ep_num}: expected 8 lines, got {len(lines)}"
        all_zh = "".join(clean_zh(l) for l in lines)

        rsig, rsr = sf.read(str(raw_wav), dtype="float32")
        if rsig.ndim > 1:
            rsig = rsig[:, 0]
        f0s = []
        win, hop = int(0.04 * rsr), int(0.02 * rsr)
        min_lag, max_lag = int(rsr / 420), int(rsr / 120)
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
        print(f"\n=== EP{ep_num} ({cfg['dir']}) F0={f0_mean:.1f}Hz (p75={f0_p75:.1f}Hz) ===", flush=True)
        assert f0_mean >= 205.0, f"EP{ep_num} F0 too low: {f0_mean:.1f}Hz!"

        tmp_trim = ep / "audio/_trim.wav"
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-42dB,areverse",
            "-ar", "48000", "-ac", "1", str(tmp_trim)
        ])
        sig, sr = sf.read(str(tmp_trim), dtype="float32")
        raw_dur = len(sig) / sr
        raw_cps = len(all_zh) / raw_dur

        for max_run, thr in [(10, 0.014), (8, 0.018), (6, 0.022)]:
            if raw_cps * 1.12 >= 5.32:
                break
            hop_s = int(0.01 * sr)
            n_hops = len(sig) // hop_s
            rms_h = np.array([np.sqrt(np.mean(sig[i*hop_s:(i+1)*hop_s]**2)) for i in range(n_hops)])
            keep = np.ones(n_hops, dtype=bool)
            run = 0
            for i, r in enumerate(rms_h):
                if r < thr:
                    run += 1
                    if run > max_run:
                        keep[i] = False
                else:
                    run = 0
            chunks = [sig[i*hop_s:(i+1)*hop_s] for i in range(n_hops) if keep[i]]
            sig = np.concatenate(chunks) if chunks else sig
            tmp_tight = ep / "audio/_tight.wav"
            sf.write(str(tmp_tight), sig, sr)
            tmp_trim = tmp_tight
            raw_dur = len(sig) / sr
            raw_cps = len(all_zh) / raw_dur

        target_cps = 5.42
        atempo = min(1.12, max(1.00, target_cps / raw_cps))
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(tmp_trim),
            "-af", f"atempo={atempo:.5f}", "-ar", "48000", "-ac", "1", str(master_wav)
        ])
        msig, msr = sf.read(str(master_wav), dtype="float32")
        dur = len(msig) / msr
        final_cps = len(all_zh) / dur
        print(f"  EP{ep_num}: dur={dur:.3f}s, chars={len(all_zh)}, CPS={final_cps:.2f}, atempo={atempo:.4f}", flush=True)
        assert 5.20 <= final_cps <= 5.65, f"EP{ep_num} CPS={final_cps:.2f} out of [5.20, 5.65]!"

        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(master_wav), "-t", "16", str(ep / "qc/vo_head16s.wav")])
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, dur-16):.2f}", "-i", str(master_wav), str(ep / "qc/vo_tail16s.wav")])

        tmp16 = ep / "audio/_vo16k.wav"
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(master_wav), "-ar", "16000", "-ac", "1", str(tmp16)])
        a16, _ = sf.read(str(tmp16), dtype="float32")
        tmp16.unlink(missing_ok=True)
        segs, _ = wm.transcribe(a16, language="zh", initial_prompt=all_zh, word_timestamps=True, beam_size=5)
        rwords = tighten_words_by_acoustic_energy([{"w": w.word, "s": float(w.start), "e": float(w.end)} for s in segs for w in (s.words or [])], a16, 16000)
        asyls = expand_words_to_syls(rwords)

        epys = [norm_py(c) for c in all_zh]
        apys = [x["py"] for x in asyls]
        sm = SequenceMatcher(None, epys, apys, autojunk=False)
        locked = [None] * len(all_zh)
        matched = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                matched += (i2 - i1)
                for k in range(i2 - i1):
                    w = asyls[j1 + k]
                    locked[i1 + k] = {"char": all_zh[i1 + k], "start": round(w["s"], 3), "end": round(w["e"], 3)}
            elif j2 > j1 and i2 > i1:
                t_s, t_e, n = asyls[j1]["s"], asyls[j2 - 1]["e"], i2 - i1
                for k in range(n):
                    locked[i1 + k] = {
                        "char": all_zh[i1 + k],
                        "start": round(t_s + (t_e - t_s) * k / n, 3),
                        "end": round(t_s + (t_e - t_s) * (k + 1) / n, 3),
                    }
        for i in range(len(locked)):
            if locked[i] is None:
                prev_e = locked[i - 1]["end"] if i > 0 and locked[i - 1] else 0.0
                nxt = next((locked[j]["start"] for j in range(i + 1, len(locked)) if locked[j]), dur)
                locked[i] = {"char": all_zh[i], "start": round(prev_e, 3), "end": round(max(prev_e + 0.08, min(dur, nxt)), 3)}

        for i, item in enumerate(locked):
            if item["end"] - item["start"] > 0.36:
                s0, s1 = int(item["start"] * 16000), int(item["end"] * 16000)
                hops = [np.sqrt(np.mean(a16[p:p+160]**2)) for p in range(s0, max(s0+160, s1-160), 160)]
                if len(hops) >= 8:
                    valley = [idx for idx, r in enumerate(hops[:-3]) if r < 0.015]
                    if valley:
                        new_s = round(item["start"] + (valley[-1] + 1) * 0.01, 3)
                        if item["end"] - new_s >= 0.08:
                            item["start"] = new_s

        print(f"  EP{ep_num} pinyin match: {matched}/{len(all_zh)} ({100*matched/len(all_zh):.1f}%)", flush=True)
        (ep / "audio/vo_words_locked.json").write_text(json.dumps(locked, ensure_ascii=False, indent=2), encoding="utf-8")

        seg_records, pos = [], 0
        for name, line in zip(SEG_NAMES, lines):
            zh = clean_zh(line)
            n = len(zh)
            seg_records.append({"name": name, "text": line, "n_chars": n, "raw_start": locked[pos]["start"], "raw_end": locked[pos + n - 1]["end"]})
            pos += n
        for idx, rec in enumerate(seg_records):
            rec["t0"] = 0.0 if idx == 0 else round(0.5 * (seg_records[idx - 1]["raw_end"] + rec["raw_start"]), 3)
        for idx, rec in enumerate(seg_records):
            rec["t1"] = round(dur, 3) if idx == len(seg_records) - 1 else seg_records[idx + 1]["t0"]

        meta = {
            "duration": round(dur, 3),
            "total_chars": len(all_zh),
            "cps": round(final_cps, 2),
            "atempo": round(atempo, 4),
            "f0_mean_hz": round(f0_mean, 1),
            "f0_p75_hz": round(f0_p75, 1),
            "bgm_track": bgm.name,
            "segments": seg_records,
        }
        (ep / "audio/segments_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

        b1_s, b2_e = seg_records[3]["t0"], seg_records[4]["t1"]
        bgm_norm = ep / "audio/_bgm_12lufs.wav"
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(bgm),
            "-t", f"{dur + 1.5:.2f}", "-af", "loudnorm=I=-12:TP=-1.5:LRA=7,aresample=48000", "-ac", "2", str(bgm_norm)
        ])
        vol_expr = f"if(between(t,{b1_s:.3f},{b2_e:.3f}),0.4217,0.2985)"
        fc = (
            f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0,asplit=2[vo_main][vo_sc];"
            f"[1:a]volume='{vol_expr}':eval=frame,equalizer=f=1800:t=q:w=1.3:g=-2.0[bgm_v];"
            f"[bgm_v][vo_sc]sidechaincompress=threshold=0.05:ratio=2.4:attack=20:release=260[bgm_duck];"
            f"[vo_main][bgm_duck]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[out]"
        )
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(master_wav), "-i", str(bgm_norm),
            "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(mix_wav)
        ])
        bgm_norm.unlink(missing_ok=True)
        (ep / "audio/_trim.wav").unlink(missing_ok=True)
        (ep / "audio/_tight.wav").unlink(missing_ok=True)

        # Build 5-clip flow_jobs.json (ONLY talking segments — cinema_m1 & cinema_m2 are 100% real NIO footage!)
        line_map = {rec["name"]: rec["text"] for rec in seg_records}
        jobs = []
        for tn in TALK_NAMES:
            txt_period = line_map[tn].replace("！", "。").replace("!", "。")
            first_clause = re.split(r"[，。！？,!]", line_map[tn])[0]
            jobs.append({
                "name": tn,
                "use_frame": True,
                "needle": first_clause,
                "out": str(ep / f"clips/raw/{tn}.mp4"),
                "prompt": f'{cfg["scene_desc"]}"{txt_period}" After finishing the sentence she closes her lips gently into a soft closed-lip smile.'
            })
        flow_manifest = {
            "project_id": "f367c596-bbab-49a7-9020-6b9e69474237",
            "frame_name": cfg["anchor_name"],
            "upload_frame_path": str(ep / f"assets/{cfg['anchor_name']}.jpg"),
            "jobs": jobs,
        }
        (ep / "flow_jobs.json").write_text(json.dumps(flow_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  EP{ep_num} MIX + 5-CLIP FLOW_JOBS READY!", flush=True)


if __name__ == "__main__":
    main()
