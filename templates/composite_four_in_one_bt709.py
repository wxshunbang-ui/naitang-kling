#!/usr/bin/env python3
"""
EP27 Four-in-One Hybrid Cinema BT.709 Streaming Compositor (16 GB Mac Safe < 150 MB RAM).
Streams:
- Full-screen & 316px circular portal Naitang 1.10x lip-locked talking-head plates (segA, segB, segC)
- 4 REAL 30fps 1080p moving AI Cinema <video> plates (cinema1..4.mp4) during Cut1a, Cut1b, Cut2a, Cut2b
- Claude Fable 5.2 High transparent spatial liquid-glass VFX + real SEC dual 8-Ks + real Starship/Tesla photos + karaoke subs
- Detachable ENABLE_COVER_HOOK_BANNER boolean switch (instant 15s pure-opening rollback via COVER_HOOK_BANNER=OFF)
"""
import asyncio, json, math, os, shutil, subprocess, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

ENABLE_COVER_HOOK_BANNER = os.environ.get("COVER_HOOK_BANNER", "1").strip().upper() not in ("0", "FALSE", "OFF")

BASE = Path(__file__).resolve().parents[1]
HOST_DIR = Path(os.environ.get("EP27_HOST_DIR", BASE / "flow"))
BGM_SRC = BASE / "audio/bgm_ep27_molten_pulse_124bpm.wav"
FPS = 30
W, H = 1920, 1080


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ]).decode("utf-8").strip()
    return max(0.5, float(out))


def iter_exact_frames(path: Path, n_target: int):
    cmd = [
        "ffmpeg", "-v", "error", "-threads", "2", "-i", str(path), "-an",
        "-vf", f"scale={W}:{H}:in_color_matrix=bt709:out_range=full",
        "-frames:v", str(n_target), "-threads", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder:
        last = None
        try:
            for _ in range(n_target):
                frame = decoder.stdout.read(W * H * 3)
                if frame:
                    if len(frame) != W * H * 3:
                        raise RuntimeError(f"Truncated frame in {path}")
                    last = np.frombuffer(frame, dtype=np.uint8).reshape(H, W, 3)
                if last is None:
                    raise RuntimeError(f"Empty plate: {path}")
                yield last
            decoder.wait()
        finally:
            decoder.stdout.close()
            if decoder.poll() is None:
                decoder.terminate()


def iter_cinema_frames(path: Path, n_target: int):
    """Streams real moving 1080p AI cinema B-roll smoothly stretched to exact n_target frames
    with warm obsidian-gold cinema grade (zero green cast, zero tail freeze)."""
    src_dur = probe_duration(path)
    target_dur = max(0.5, n_target / FPS)
    pts_ratio = max(0.65, min(1.65, (target_dur + 0.15) / max(0.5, src_dur)))
    vf = (
        f"setpts={pts_ratio:.4f}*PTS,fps={FPS},"
        f"scale={W}:{H}:force_original_aspect_ratio=increase:in_color_matrix=bt709:out_range=full,"
        f"crop={W}:{H},"
        f"colorbalance=rs=0.04:gs=-0.02:bs=-0.03:rm=0.04:gm=-0.015:bm=-0.02,"
        f"eq=contrast=1.05:saturation=1.06:brightness=-0.04"
    )
    cmd = [
        "ffmpeg", "-v", "error", "-threads", "2", "-stream_loop", "1", "-i", str(path), "-an",
        "-vf", vf, "-frames:v", str(n_target), "-threads", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder:
        last = None
        try:
            for idx in range(n_target):
                frame = decoder.stdout.read(W * H * 3)
                if frame and len(frame) == W * H * 3:
                    last = np.frombuffer(frame, dtype=np.uint8).reshape(H, W, 3).copy()
                if last is None:
                    raise RuntimeError(f"Empty cinema clip: {path}")
                # Soft 5-frame fade-in/out at shot join for cinematic smoothness
                if idx < 4:
                    a = (idx + 1) / 5.0
                    yield np.rint(last * a + np.array([14, 16, 24], dtype=np.float32) * (1.0 - a)).astype(np.uint8)
                else:
                    yield last
            decoder.wait()
        finally:
            decoder.stdout.close()
            if decoder.poll() is None:
                decoder.terminate()


def build_base_video(meta: dict):
    import cv2
    n_total   = int(round(meta["total_dur"] * FPS))
    f_c1_in   = int(round(meta["c1_in"] * FPS))
    f_c1_mid  = int(round(meta.get("c1_mid", (meta["c1_in"] + meta["c1_out"]) * 0.5) * FPS))
    f_c1_out  = int(round(meta["c1_out"] * FPS))
    f_c2_in   = int(round(meta["c2_in"] * FPS))
    f_c2_mid  = int(round(meta.get("c2_mid", (meta["c2_in"] + meta["c2_out"]) * 0.5) * FPS))
    f_c2_out  = int(round(meta["c2_out"] * FPS))

    n_segA  = f_c1_in
    n_cut1a = f_c1_mid - f_c1_in
    n_cut1b = f_c1_out - f_c1_mid
    n_segB  = f_c2_in - f_c1_out
    n_cut2a = f_c2_mid - f_c2_in
    n_cut2b = f_c2_out - f_c2_mid
    n_segC  = n_total - f_c2_out

    a_in = meta["stage_a_in"]
    px0, py0, pd = meta["portal"]["x0"], meta["portal"]["y0"], meta["portal"]["d"]

    def smooth(x):
        x = max(0.0, min(1.0, x))
        return x * x * (3.0 - 2.0 * x)

    # Rich warm obsidian-carbon stage backdrop (BGR: B=18, G=15, R=22)
    obsidian = np.full((H, W, 3), (18, 15, 22), dtype=np.uint8)
    y, x = np.ogrid[:pd, :pd]
    distance = np.hypot(x + 0.5 - pd / 2, y + 0.5 - pd / 2)

    def place_portal(fr, openness):
        canvas = obsidian.copy()
        crop = fr[32:892, 530:1390]
        portrait = cv2.resize(crop, (pd, pd), interpolation=cv2.INTER_AREA)
        alpha = np.clip(pd / 2 * openness - distance + 0.5, 0, 1)[:, :, None]
        region = canvas[py0:py0 + pd, px0:px0 + pd]
        region[:] = np.rint(portrait * alpha + region * (1 - alpha))
        return canvas

    def aperture(t, begin, end):
        return smooth(min((t - begin) / 0.24, (end - t) / 0.24))

    print(f"Streaming {n_total} hybrid base frames (4 real 30fps AI cinema plates + 3 synced host plates) | COVER_HOOK_BANNER={ENABLE_COVER_HOOK_BANNER}")
    out_base = BASE / "overlay/base_1080p.mp4"
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p",
        "-c:v", "libx264", "-threads", "2", "-tune", "zerolatency", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        str(out_base), "-loglevel", "error"
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        g_f = 0
        try:
            for fr in iter_exact_frames(HOST_DIR / "segA_synced.mp4", n_segA):
                t = g_f / FPS
                base = fr if t < a_in else place_portal(fr, aperture(t, a_in, meta["c1_in"]))
                proc.stdin.write(memoryview(base))
                g_f += 1
            for fr in iter_cinema_frames(HOST_DIR / "cinema1_boardroom_8k.mp4", n_cut1a):
                proc.stdin.write(memoryview(fr))
                g_f += 1
            for fr in iter_cinema_frames(HOST_DIR / "cinema2_orbital_unclamp.mp4", n_cut1b):
                proc.stdin.write(memoryview(fr))
                g_f += 1
            for fr in iter_exact_frames(HOST_DIR / "segB_synced.mp4", n_segB):
                base = place_portal(fr, aperture(g_f / FPS, meta["c1_out"], meta["c2_in"]))
                proc.stdin.write(memoryview(base))
                g_f += 1
            for fr in iter_cinema_frames(HOST_DIR / "cinema3_gold_vote_scale.mp4", n_cut2a):
                proc.stdin.write(memoryview(fr))
                g_f += 1
            for fr in iter_cinema_frames(HOST_DIR / "cinema4_starbase_giga_split.mp4", n_cut2b):
                proc.stdin.write(memoryview(fr))
                g_f += 1
            for fr in iter_exact_frames(HOST_DIR / "segC_synced.mp4", n_segC):
                proc.stdin.write(memoryview(fr))
                g_f += 1
        finally:
            proc.stdin.close()
        if proc.wait() or g_f != n_total:
            raise RuntimeError(f"Base render failed at frame {g_f}/{n_total}")
    return out_base, g_f


def render_chunk(args):
    worker_id, start_f, end_f, html_path, out_mov, hook_flag = args
    async def _run():
        from playwright.async_api import async_playwright
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(channel="chrome")
            try:
                page = await browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
                await page.goto(Path(html_path).as_uri(), wait_until="load")
                await page.wait_for_function("() => window.__ready === true", timeout=25000)
                await page.evaluate(f"window.__ENABLE_COVER_HOOK_BANNER__ = {'true' if hook_flag else 'false'};")
                cmd = [
                    "ffmpeg", "-y", "-threads", "1", "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
                    "-threads", "1", "-c:v", "qtrle", "-pix_fmt", "argb", str(out_mov), "-loglevel", "error"
                ]
                with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
                    try:
                        for f in range(start_f, end_f):
                            await page.evaluate("t => window.setTime(t)", f / FPS)
                            proc.stdin.write(await page.screenshot(type="png", omit_background=True))
                    finally:
                        proc.stdin.close()
                    return proc.wait()
            finally:
                await browser.close()
    rc = asyncio.run(_run())
    if rc != 0:
        raise RuntimeError(f"worker {worker_id} rc={rc}")
    return str(out_mov)


def synth_sfx(path: Path, f1: float, f2: float, dur: float = 0.22, amp: float = 0.22):
    import wave
    sr = 48000
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    env = np.exp(-t * 16.0) * np.minimum(1.0, t / 0.008)
    sig = amp * env * (0.65 * np.sin(2 * np.pi * f1 * t) + 0.35 * np.sin(2 * np.pi * f2 * t))
    pcm = np.clip(sig * 32767, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(np.column_stack([pcm, pcm]).ravel().tobytes())


def synth_brush_whoosh(path: Path):
    import wave
    sr = 48000
    dur = 0.24
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    rng = np.random.default_rng(2701)
    n = rng.standard_normal(len(t))
    kernel = np.hanning(31); kernel /= kernel.sum()
    bristle = np.convolve(n, kernel, mode="same")
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.4 * np.exp(-t * 5.0)
    sig = 0.16 * env * (0.75 * bristle + 0.25 * np.sin(2 * np.pi * (190 + 260 * t) * t))
    pcm = np.clip(sig * 32767, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(np.column_stack([pcm, pcm]).ravel().tobytes())


def build_master_audio(meta: dict, total_dur: float) -> Path:
    ms_lead = int(round(meta["lead"] * 1000))
    sfx_dir = BASE / "audio/sfx"; sfx_dir.mkdir(exist_ok=True)
    chime = sfx_dir / "chime.wav"
    impact = sfx_dir / "impact.wav"
    stamp = sfx_dir / "stamp.wav"
    brush = sfx_dir / "brush_whoosh.wav"
    synth_sfx(chime, 1318.5, 1975.5, 0.20, 0.13)
    synth_sfx(impact, 146.8, 293.7, 0.34, 0.21)
    synth_sfx(stamp, 246.9, 493.9, 0.34, 0.18)
    synth_brush_whoosh(brush)

    c1a, c1b = meta["c1_in"], meta["c1_out"]
    c2a, c2b = meta["c2_in"], meta["c2_out"]
    vol_expr = f"if(between(t,{c1a:.3f},{c1b:.3f})+between(t,{c2a:.3f},{c2b:.3f}),0.235,0.195)"

    inputs = [
        "-i", str(BASE / "audio/vo_master_48k.wav"),
        "-stream_loop", "-1", "-i", str(BGM_SRC),
        "-i", str(chime),
        "-i", str(impact),
        "-i", str(stamp),
    ]
    if ENABLE_COVER_HOOK_BANNER:
        inputs += ["-i", str(brush)]

    fc = [
        f"[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=75,volume=1.10,adelay={ms_lead}|{ms_lead}[vo];",
        f"[1:a]atrim=0:{total_dur:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
        f"equalizer=f=350:t=q:w=1.2:g=-3.5,equalizer=f=1800:t=q:w=1.4:g=-2.5,"
        f"volume='{vol_expr}':eval=frame,afade=t=in:st=0:d=0.35,afade=t=out:st={total_dur - 1.25:.3f}:d=1.20[bgm];",
    ]
    mix = ["[vo]", "[bgm]"]
    chime_times = [meta["stage_a_in"], meta["a2_in"], meta["c1_out"], meta["c2_out"]]
    fc.append(f"[2:a]asplit={len(chime_times)}" + "".join(f"[ch{i}]" for i in range(len(chime_times))) + ";")
    for i, ct in enumerate(chime_times):
        ms = int(round(ct * 1000))
        fc.append(f"[ch{i}]volume=0.13,adelay={ms}|{ms}[c{i}];")
        mix.append(f"[c{i}]")
    imp_times = [meta["c1_in"], meta.get("c1_mid", 21.04), meta["c2_in"], meta.get("c2_mid", 42.79)]
    fc.append(f"[3:a]asplit={len(imp_times)}" + "".join(f"[im{i}]" for i in range(len(imp_times))) + ";")
    for i, it in enumerate(imp_times):
        ms = int(round(it * 1000))
        fc.append(f"[im{i}]volume=0.16,adelay={ms}|{ms}[ip{i}];")
        mix.append(f"[ip{i}]")
    ms_st = int(round(meta["stamp_t"] * 1000))
    fc.append(f"[4:a]volume=0.17,adelay={ms_st}|{ms_st}[st];")
    mix.append("[st]")

    if ENABLE_COVER_HOOK_BANNER:
        fc.append("[5:a]volume=0.20,adelay=100|100[br];")
        mix.append("[br]")

    fc.append(
        "".join(mix) +
        f"amix=inputs={len(mix)}:duration=longest:dropout_transition=0:normalize=0,"
        f"atrim=0:{total_dur:.4f},asetpts=PTS-STARTPTS,"
        f"loudnorm=I=-14:TP=-1.5:LRA=8[aout]"
    )
    out_wav = BASE / "audio/ep27_master_audio.wav"
    subprocess.run([
        "ffmpeg", "-y"] + inputs + [
        "-filter_complex", "".join(fc), "-map", "[aout]", "-ar", "48000", "-ac", "2",
        str(out_wav), "-loglevel", "error"
    ], check=True)
    return out_wav


def render_episode():
    t0 = time.time()
    (BASE / "output").mkdir(parents=True, exist_ok=True)
    cfg = json.loads((BASE / "overlay/timeline_config.json").read_text(encoding="utf-8"))
    meta = json.loads((BASE / "overlay/timeline_meta.json").read_text(encoding="utf-8"))
    meta.setdefault("c1_mid", cfg.get("c1_mid", 21.04))
    meta.setdefault("c2_mid", cfg.get("c2_mid", 42.79))

    base_vid, total_frames = build_base_video(meta)
    master_wav = build_master_audio(meta, total_frames / FPS)

    n_workers = 2
    chunk = math.ceil(total_frames / n_workers)
    html_path = BASE / "overlay/ep27_motion_overlay.html"
    chunk_dir = BASE / "overlay/chunks"; chunk_dir.mkdir(exist_ok=True)
    tasks = [
        (w, w * chunk, min(total_frames, (w + 1) * chunk), str(html_path), str(chunk_dir / f"ov_{w}.mov"), ENABLE_COVER_HOOK_BANNER)
        for w in range(n_workers) if w * chunk < total_frames
    ]

    print(f"Rendering {total_frames} EP27 Four-in-One Hybrid Cinema frames across {len(tasks)} workers (COVER_HOOK_BANNER={ENABLE_COVER_HOOK_BANNER})...")
    with ProcessPoolExecutor(max_workers=len(tasks)) as ex:
        movs = list(ex.map(render_chunk, tasks))
    concat_txt = chunk_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{m}'" for m in movs) + "\n", encoding="utf-8")

    out_hq = BASE / "output/总裁陛下_EP27_特斯拉SpaceX3.4万亿合并谈崩SEC双8K拆解_1080p终版.mp4"
    out_fast = BASE / "output/ep27_fast_1080p.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(base_vid), "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-i", str(master_wav),
        "-filter_complex",
        "[0:v]scale=in_color_matrix=bt709:flags=accurate_rnd,format=rgb24,eq=contrast=1.015:saturation=1.02:brightness=0.002,unsharp=5:5:0.14,noise=alls=2:allf=t+u[bg];"
        "[bg][1:v]overlay=0:0:shortest=1:format=rgb,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd,format=yuv420p[vout]",
        "-map", "[vout]", "-map", "2:a", "-c:v", "libx264", "-threads", "2", "-tune", "zerolatency", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_hq), "-loglevel", "error"
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(out_hq), "-c:v", "libx264", "-threads", "2", "-tune", "zerolatency", "-preset", "medium", "-crf", "21", "-maxrate", "2600k", "-bufsize", "5200k",
        "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_fast), "-loglevel", "error"
    ], check=True)
    print(f"EP27 COMPOSITE DONE in {time.time() - t0:.1f}s! HQ={out_hq.stat().st_size / 1e6:.2f}MB FAST={out_fast.stat().st_size / 1e6:.2f}MB")


def main():
    try:
        render_episode()
    finally:
        (BASE / "overlay/base_1080p.mp4").unlink(missing_ok=True)
        shutil.rmtree(BASE / "overlay/chunks", ignore_errors=True)


if __name__ == "__main__":
    main()
