#!/usr/bin/env python3
"""
Naitang 2027 New Year Perfect Edition (v7.2.0) — Official gflow-cli v0.123.0+ Veo 3.1 Lite Batch Runner.
Drives Google Flow's native Agent-Centric /animate composer (`GFLOW_CLI_AGENT_CENTRIC_COMPOSER=1`)
with `--browser-visibility headed --model veo-lite-lp --aspect 16:9` (0 credits, zero reCAPTCHA automation flag,
65s human spacing between newly generated clips per Iron Rule 18 & 55, automatic resume).

Usage:
    python3 gflow_veo_lite_batch.py <path/to/flow_jobs.json> [--spacing 65]
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def run_batch(cfg_path: Path, spacing_sec: int = 65) -> None:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    project_id = (cfg.get("project_id") or "").strip()
    upload_frame_path = cfg.get("upload_frame_path") or ""
    jobs = cfg["jobs"]

    env = os.environ.copy()
    env["GFLOW_CLI_AGENT_CENTRIC_COMPOSER"] = "1"
    env["GFLOW_CLI_UPDATE_CHECK"] = "0"
    if not project_id:
        env.pop("GFLOW_CLI_PROJECT", None)

    generated_count = 0
    for idx, job in enumerate(jobs):
        name = job["name"]
        out_path = Path(job["out"])
        prompt = job["prompt"]
        use_frame = job.get("use_frame", True)
        frame_file = job.get("initial_frame") or upload_frame_path

        if out_path.exists() and out_path.stat().st_size > 100_000:
            print(f"[SKIP] ({idx + 1}/{len(jobs)}) {name} already exists ({out_path.stat().st_size / 1e6:.2f} MB)", flush=True)
            continue

        if generated_count > 0 and spacing_sec > 0:
            print(f"[PACING] Waiting {spacing_sec}s before submitting {name} (Iron Rule 18/55 anti-403 spacing)...", flush=True)
            time.sleep(spacing_sec)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        if use_frame:
            if not frame_file or not Path(frame_file).exists():
                raise FileNotFoundError(f"Job {name} requires initial_frame, but '{frame_file}' does not exist!")
            cmd = [
                "gflow", "video", "i2v",
                "--browser-visibility", "headed",
                *(["--project", project_id] if project_id else []),
                "--initial-frame", str(frame_file),
                "--aspect", "16:9",
                "--model", "veo-lite-lp",
                "--out-file", str(out_path),
                "--json",
                prompt,
            ]
        else:
            cmd = [
                "gflow", "video", "t2v",
                "--browser-visibility", "headed",
                *(["--project", project_id] if project_id else []),
                "--aspect", "16:9",
                "--model", "veo-lite-lp",
                "--out-file", str(out_path),
                "--json",
                prompt,
            ]

        print(f"\n[GFLOW-V7.2] ({idx + 1}/{len(jobs)}) Generating {name} ({'i2v' if use_frame else 't2v'}) -> {out_path} ...", flush=True)
        last_err = None
        for attempt in range(1, 5):
            proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
            if proc.returncode == 0 and out_path.exists() and out_path.stat().st_size > 100_000:
                print(f"[OK] {name} saved ({out_path.stat().st_size / 1e6:.2f} MB)", flush=True)
                generated_count += 1
                last_err = None
                break
            last_err = (proc.stderr or proc.stdout or f"exit {proc.returncode}")[-600:]
            print(f"[WARN] Attempt {attempt}/4 failed for {name}: {last_err}", flush=True)
            if (
                "PUBLIC_ERROR_UNUSUAL_ACTIVITY" in last_err
                or "eb1hJf" in last_err
                or "403 Forbidden" in last_err
                or "HTTP 403" in last_err
                or '"status": 403' in last_err
            ):
                raise RuntimeError(f"Flow 403/Unusual-Activity circuit breaker triggered on {name}; stop and cool down 38 min!")
            if attempt < 4:
                print("[RETRY-COOL] Waiting 65s before fresh-seed retry (stochastic scratch-audio resampler)...", flush=True)
                time.sleep(65)

        if last_err is not None:
            raise RuntimeError(f"Failed to generate {name}: {last_err}")

    print("\n[GFLOW-V7.2] ALL FLOW JOBS COMPLETED SUCCESSFULLY!", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("config", type=Path, help="Path to flow_jobs.json")
    ap.add_argument("--spacing", type=int, default=65, help="Seconds between newly submitted Flow jobs (default: 65)")
    args = ap.parse_args()
    run_batch(args.config, args.spacing)
