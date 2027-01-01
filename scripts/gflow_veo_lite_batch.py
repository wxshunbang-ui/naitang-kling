#!/usr/bin/env python3
"""
Naitang 20261227 New Year's Eve Perfect Edition (v7.3.1) — Official gflow-cli v0.123.0+ Veo 3.1 Lite Batch Runner.
- Automatic clean-project pool rotation from `gflow.db` (zero `createProject` RPC burst + zero polluted-project `出了点问题` loops!)
- Drives Google Flow's native Agent-Centric /animate composer (`GFLOW_CLI_AGENT_CENTRIC_COMPOSER=1`)
  with `--browser-visibility headed --model veo-lite-lp --aspect 16:9` (0 credits, 65-72s human spacing, automatic resume).
"""
import argparse
import json
import os
import sqlite3
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

def _resolve_gflow_db() -> Path:
    if os.environ.get("GFLOW_DB_PATH"):
        return Path(os.environ["GFLOW_DB_PATH"])
    candidates = [
        Path.home() / "Library/Application Support/gflow-cli/gflow.db",
        Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "gflow-cli/gflow.db",
        Path(os.environ.get("APPDATA", str(Path.home()))) / "gflow-cli/gflow.db",
        Path.home() / ".local/share/gflow-cli/gflow.db",
    ]
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]


GFLOW_DB = _resolve_gflow_db()


def wait_for_rolling_hour_slot(max_per_hour: int = 9, window_min: float = 61.2) -> None:
    """Google Flow enforces ~10 real veo-lite-lp submissions per rolling 60m.
    Auto-pace against gflow.db so nonstop 24/7 runs never hit composer rate-limit toasts."""
    if not GFLOW_DB.exists():
        return
    while True:
        try:
            conn = sqlite3.connect(str(GFLOW_DB))
            rows = conn.execute(
                """
                SELECT started_at FROM operations
                WHERE flow_project_id IS NOT NULL
                   OR error_detail LIKE '%clicking submit%'
                ORDER BY started_at DESC
                LIMIT 30
                """
            ).fetchall()
            conn.close()
        except Exception:
            return
        now = datetime.now(timezone.utc)
        recent_ages_sec = []
        for (ts_str,) in rows:
            if not ts_str:
                continue
            try:
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                age_s = (now - dt).total_seconds()
                if 0 <= age_s < window_min * 60.0:
                    recent_ages_sec.append(age_s)
            except Exception:
                continue
        if len(recent_ages_sec) < max_per_hour:
            return
        recent_ages_sec.sort(reverse=True)  # oldest first
        oldest_in_cap = recent_ages_sec[len(recent_ages_sec) - max_per_hour]
        wait_s = max(15, int(window_min * 60.0 - oldest_in_cap) + 6)
        print(
            f"[ROLLING-HOUR-GUARD] {len(recent_ages_sec)} real Flow ops in last {window_min:.1f}m "
            f"(cap={max_per_hour}); sleeping {wait_s}s for next clean slot...",
            flush=True,
        )
        time.sleep(wait_s)


def get_clean_projects(exclude: set[str]) -> list[str]:
    if not GFLOW_DB.exists():
        return []
    try:
        conn = sqlite3.connect(str(GFLOW_DB))
        rows = conn.execute(
            """
            SELECT p.flow_project_id
            FROM projects p
            WHERE NOT EXISTS (
                SELECT 1 FROM operations o
                WHERE o.flow_project_id = p.flow_project_id
                  AND o.status = 'failed'
            )
            AND (
                SELECT count(*) FROM operations o2
                WHERE o2.flow_project_id = p.flow_project_id
            ) <= 2
            ORDER BY p.created_at DESC
            LIMIT 40
            """
        ).fetchall()
        conn.close()
        return [r[0] for r in rows if r[0] and r[0] not in exclude]
    except Exception:
        return []


def build_cmd(use_frame: bool, frame_file: str, project_id: str, out_path: Path, prompt: str) -> list[str]:
    if use_frame:
        return [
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
    return [
        "gflow", "video", "t2v",
        "--browser-visibility", "headed",
        *(["--project", project_id] if project_id else []),
        "--aspect", "16:9",
        "--model", "veo-lite-lp",
        "--out-file", str(out_path),
        "--json",
        prompt,
    ]


def run_batch(cfg_path: Path, spacing_sec: int = 68) -> None:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    project_id = (cfg.get("project_id") or "").strip()
    upload_frame_path = cfg.get("upload_frame_path") or ""
    jobs = cfg["jobs"]

    used_or_bad_projects: set[str] = set()
    if not project_id:
        cands = get_clean_projects(used_or_bad_projects)
        if cands:
            project_id = cands[0]
            print(f"[CLEAN-PROJECT] Auto-selected unpolluted project: {project_id}", flush=True)

    env = os.environ.copy()
    env["GFLOW_CLI_AGENT_CENTRIC_COMPOSER"] = "1"
    env["GFLOW_CLI_UPDATE_CHECK"] = "0"
    env.pop("GFLOW_CLI_PROJECT", None)

    generated_count = 0
    cfg_dir = cfg_path.resolve().parent
    for idx, job in enumerate(jobs):
        name = job["name"]
        raw_out = Path(job["out"])
        out_path = raw_out if raw_out.is_absolute() else (cfg_dir / raw_out)
        prompt = job["prompt"]
        use_frame = job.get("use_frame", True)
        raw_frame = job.get("initial_frame") or upload_frame_path
        frame_file = str((Path(raw_frame) if Path(raw_frame).is_absolute() else (cfg_dir / raw_frame))) if raw_frame else ""

        if out_path.exists() and out_path.stat().st_size > 100_000:
            print(f"[SKIP] ({idx + 1}/{len(jobs)}) {name} already exists ({out_path.stat().st_size / 1e6:.2f} MB)", flush=True)
            continue

        if generated_count > 0 and spacing_sec > 0:
            print(f"[PACING] Waiting {spacing_sec}s before submitting {name} (Iron Rule 18/55 anti-403 spacing)...", flush=True)
            time.sleep(spacing_sec)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        if use_frame and (not frame_file or not Path(frame_file).exists()):
            raise FileNotFoundError(f"Job {name} requires initial_frame, but '{frame_file}' does not exist!")

        print(f"\n[GFLOW-V7.3] ({idx + 1}/{len(jobs)}) Generating {name} ({'i2v' if use_frame else 't2v'}) [proj={project_id or 'NEW'}] -> {out_path} ...", flush=True)
        last_err = None
        consec_composer_err = 0
        for attempt in range(1, 5):
            wait_for_rolling_hour_slot(max_per_hour=9, window_min=61.2)
            cmd = build_cmd(use_frame, str(frame_file), project_id, out_path, prompt)
            proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
            if proc.returncode == 0 and out_path.exists() and out_path.stat().st_size > 100_000:
                print(f"[OK] {name} saved ({out_path.stat().st_size / 1e6:.2f} MB)", flush=True)
                generated_count += 1
                last_err = None
                break
            full_err = proc.stderr or proc.stdout or f"exit {proc.returncode}"
            last_err = full_err[-900:]
            print(f"[WARN] Attempt {attempt}/4 failed for {name} (proj={project_id}): {last_err}", flush=True)
            if "PUBLIC_ERROR_PROMINENT_PEOPLE_FILTER_FAILED" in full_err and idx == 0 and attempt >= 2:
                raise RuntimeError(
                    f"Flow PROMINENT_PEOPLE_FILTER_FAILED twice on first clip {name} (deterministic on initial_frame); "
                    "regenerate anchor frame slightly (~2.4m) instead of burning retries!"
                )
            if (
                "PUBLIC_ERROR_UNUSUAL_ACTIVITY" in full_err
                or ("eb1hJf" in full_err and "no YhhmEf/eb1hJf" not in full_err)
                or "403 Forbidden" in full_err
                or "HTTP 403" in full_err
                or '"status": 403' in full_err
            ):
                raise RuntimeError(f"Flow HTTP 403 circuit breaker triggered on {name}; stop and cool down 38m before resuming!")

            is_composer_err = "composer showed an error" in full_err
            if is_composer_err:
                consec_composer_err += 1
            else:
                consec_composer_err = 0

            # Rotate away from polluted/multi-chat project immediately; on 2nd composer error use "" (brand-new project)
            if project_id:
                used_or_bad_projects.add(project_id)
            if consec_composer_err >= 1:
                project_id = ""
            else:
                cands = get_clean_projects(used_or_bad_projects)
                project_id = cands[0] if cands else ""
            print(f"[ROTATE-PROJECT] Switched to fresh clean project '{project_id or 'NEW'}' for next attempt.", flush=True)

            if attempt < 4:
                cool = 250 if consec_composer_err >= 2 else (95 if is_composer_err else 68)
                print(f"[RETRY-COOL] Waiting {cool}s before fresh-seed retry (composer_err_streak={consec_composer_err})...", flush=True)
                time.sleep(cool)

        if last_err is not None:
            raise RuntimeError(f"Failed to generate {name}: {last_err}")

    print("\n[GFLOW-V7.3] ALL FLOW JOBS COMPLETED SUCCESSFULLY!", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("config", type=Path, help="Path to flow_jobs.json")
    ap.add_argument("--spacing", type=int, default=68, help="Seconds between newly submitted Flow jobs (default: 68)")
    args = ap.parse_args()
    run_batch(args.config, args.spacing)
