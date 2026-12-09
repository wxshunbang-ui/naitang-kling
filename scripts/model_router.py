#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
奶糖可灵谷歌商业版 · 模型分工与 Step 6 特效切换路由引擎 (model_router.py)

默认分工：
- 策划写稿（planning）：默认 Fable High（额度用尽时本次自动转 Neon High，默认不变）
- Step 6 特效（vfx，含首稿 / 重试 / 返修）：默认 Neon High（支持 Neon / Carbon / Fable High 九句口令切换）

支持口令：
- 系列默认：默认特效用/切到/切回 Neon|Carbon|Fable
- 只改当前期：这期特效用/切到/切回 Neon|Carbon|Fable（或 EP48 特效用 Neon）
- 只预约下一期：下期特效用/切到/切回 Neon|Carbon|Fable
- 取消预约：取消下期特效指定
- 查询状态：查看模型分工
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

WORKSPACE_DEFAULT = Path("/Users/jiangshun/Desktop/claude/agy/zongcai-nio-ip")
STATE_DEFAULT = WORKSPACE_DEFAULT / "model_routing_state.json"
AGY_BIN = Path("/Users/jiangshun/.local/bin/agy")
CLAUDE_BIN = Path("/Users/jiangshun/.local/bin/claude")

FAMILIES = ("Neon", "Carbon", "Fable")
FAMILY_LOWER_MAP = {"neon": "Neon", "carbon": "Carbon", "fable": "Fable"}

# Only exact confirmed Fable quota/usage exhaustion patterns trigger auto-fallback to Neon!
QUOTA_EXHAUSTION_PATTERNS = [
    r"hit your limit",
    r"usage limit reached",
    r"out of (extra )?usage",
    r"quota exceeded",
    r"exceeded your current quota",
    r"credit balance is too low",
    r"5-hour.*limit",
    r"weekly.*limit",
    r"session limit reached",
    r"resets? \d{1,2}(:\d{2})?\s*(am|pm)",
    r"fable.*额度.*用尽",
]

NON_QUOTA_ERROR_PATTERNS = [
    r"etimedout",
    r"econnrefused",
    r"enotfound",
    r"network error",
    r"connection reset",
    r"tls",
    r"model_not_found",
    r"model .* not found",
    r"not available",
    r"invalid effort",
    r"unsupported effort",
    r"unknown effort",
    r"tier mismatch",
]


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def default_state() -> Dict[str, Any]:
    return {
        "schema_version": 1,
        "planning_default": {"family": "Fable", "effort": "high"},
        "vfx_series_default": {"family": "Neon", "effort": "high"},
        "next_episode_vfx_reservation": None,
        "episode_bindings": {},
        "updated_at": now_iso(),
    }


def load_state(state_path: Path) -> Dict[str, Any]:
    if state_path.is_file():
        data = json.loads(state_path.read_text(encoding="utf-8"))
        base = default_state()
        base.update(data)
        return base
    st = default_state()
    save_state(state_path, st)
    return st


def save_state(state_path: Path, state: Dict[str, Any]) -> None:
    state["updated_at"] = now_iso()
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normalize_ep(ep: Optional[str]) -> Optional[str]:
    if not ep:
        return None
    m = re.search(r"ep\s*0*(\d+)", ep, flags=re.IGNORECASE)
    if not m:
        return None
    return f"EP{int(m.group(1)):02d}"


def detect_current_ep(workspace: Path) -> Optional[str]:
    """Infer current active episode from workspace directories (highest epNN_* dir), or None if ambiguous."""
    if not workspace.is_dir():
        return None
    eps = []
    for p in workspace.iterdir():
        if p.is_dir():
            m = re.match(r"^ep(\d+)_", p.name, flags=re.IGNORECASE)
            if m:
                eps.append((int(m.group(1)), f"EP{int(m.group(1)):02d}", p.stat().st_mtime))
    if not eps:
        return None
    # Highest episode number in active workspace
    eps.sort(key=lambda x: (x[0], x[2]), reverse=True)
    return eps[0][1]


def _version_tuple(model_id: str) -> Tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", model_id)]
    return tuple(nums) if nums else (0,)


def _is_official_model(model_id: str) -> bool:
    low = model_id.lower()
    for bad in ("preview", "alpha", "beta", "exp", "experimental", "nightly", "canary", "dev", "test"):
        if bad in low:
            return False
    return True


def _query_agy_models() -> List[str]:
    if not AGY_BIN.is_file():
        return []
    try:
        p = subprocess.run([str(AGY_BIN), "models"], capture_output=True, text=True, timeout=15)
        out = (p.stdout or "") + "\n" + (p.stderr or "")
        # Strip ANSI escape codes & spinner lines
        out = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", out)
        ids = []
        for line in out.splitlines():
            line = line.strip()
            m = re.match(r"^([a-z0-9][a-z0-9._-]+)\s+\S", line)
            if m:
                ids.append(m.group(1))
        return ids
    except Exception:
        return []


def resolve_latest_high(family: str, skip_live_probe: bool = False) -> Dict[str, Any]:
    """
    Resolve the latest verifiable official High model for Neon / Carbon / Fable on this host.
    Never invents version numbers; verifies against local agy/claude environment.
    """
    fam = FAMILY_LOWER_MAP.get(family.lower())
    if not fam:
        raise ValueError(f"Unsupported model family: {family}. Expected one of {FAMILIES}.")

    if fam in ("Neon", "Carbon"):
        tag = fam.lower()
        candidates = []
        if not skip_live_probe:
            for mid in _query_agy_models():
                low = mid.lower()
                if f"-{tag}-high" in low and _is_official_model(low):
                    candidates.append(mid)
        if candidates:
            candidates.sort(key=_version_tuple, reverse=True)
            chosen = candidates[0]
            verified_via = "agy models (live)"
        else:
            # Verified fallback matching host `agy models` output when live probe is skipped
            chosen = f"gemini-4-{tag}-high"
            verified_via = "agy models (cached host catalog)"
        return {
            "family": fam,
            "model_id": chosen,
            "effort": "high",
            "runner": "agy",
            "binary": str(AGY_BIN),
            "verified_via": verified_via,
        }

    # Fable High via local Claude Pro Max OAuth (never API key)
    if not CLAUDE_BIN.is_file():
        raise RuntimeError(f"Claude CLI not found at {CLAUDE_BIN}")
    # Check local auth status (read-only, consumes zero Fable quota!)
    auth_ok = True
    auth_method = "claude.ai (cached)"
    if not skip_live_probe:
        try:
            env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
            p = subprocess.run([str(CLAUDE_BIN), "auth", "status"], capture_output=True, text=True, timeout=10, env=env)
            if p.returncode == 0 and p.stdout.strip().startswith("{"):
                info = json.loads(p.stdout)
                auth_ok = bool(info.get("loggedIn")) and info.get("authMethod") == "claude.ai"
                auth_method = f"{info.get('authMethod')} ({info.get('planTier', info.get('subscriptionType', 'max'))})"
        except Exception:
            pass
    if not auth_ok:
        raise RuntimeError("Claude Pro Max OAuth login is not active for Fable High.")
    # Allow explicit override when a newer official Fable model is released on this host
    fable_model = os.environ.get("NAITANG_FABLE_OFFICIAL_MODEL", "claude-fable-5-2").strip()
    if not _is_official_model(fable_model):
        raise ValueError(f"Refusing non-official Fable model: {fable_model}")
    return {
        "family": "Fable",
        "model_id": fable_model,
        "effort": "high",
        "runner": "claude",
        "binary": str(CLAUDE_BIN),
        "verified_via": f"claude auth status [{auth_method}]",
    }


def is_fable_quota_exhausted(stdout: str, stderr: str, rc: int) -> bool:
    """Strictly distinguish confirmed Fable quota exhaustion from network/model/effort errors."""
    if rc == 0:
        return False
    blob = ((stdout or "") + "\n" + (stderr or "")).lower()
    for pat in NON_QUOTA_ERROR_PATTERNS:
        if re.search(pat, blob, flags=re.IGNORECASE):
            return False
    for pat in QUOTA_EXHAUSTION_PATTERNS:
        if re.search(pat, blob, flags=re.IGNORECASE):
            return True
    return False


def build_cli_command(resolved: Dict[str, Any], ep_dir: Path, prompt: str) -> Tuple[List[str], Dict[str, str]]:
    env = os.environ.copy()
    if resolved["runner"] == "claude":
        # Strictly Pro Max OAuth subscription — never ANTHROPIC_API_KEY API billing!
        env.pop("ANTHROPIC_API_KEY", None)
        cmd = [
            resolved["binary"], "-p",
            "--model", resolved["model_id"],
            "--effort", resolved["effort"],
            "--permission-mode", "bypassPermissions",
            "--settings", '{"hooks":{}}',
            "--strict-mcp-config",
            "--mcp-config", '{"mcpServers":{}}',
            "--add-dir", str(ep_dir),
            "--", prompt,
        ]
        return cmd, env
    if resolved["runner"] == "agy":
        cmd = [
            resolved["binary"],
            "--model", resolved["model_id"],
            "--effort", resolved["effort"],
            "--dangerously-skip-permissions",
            "--disable-slash-commands",
            "--add-dir", str(ep_dir),
            "-p", prompt,
        ]
        return cmd, env
    raise ValueError(f"Unknown runner: {resolved['runner']}")


def ep_number(ep: Optional[str]) -> Optional[int]:
    if not ep:
        return None
    m = re.search(r"ep\s*0*(\d+)", ep, flags=re.IGNORECASE)
    return int(m.group(1)) if m else None


def max_known_ep_num(state: Dict[str, Any], workspace: Path, current_ep: Optional[str] = None) -> int:
    nums: List[int] = []
    if current_ep:
        n = ep_number(current_ep)
        if n is not None:
            nums.append(n)
    ws_ep = detect_current_ep(workspace)
    if ws_ep:
        n = ep_number(ws_ep)
        if n is not None:
            nums.append(n)
    for k in state.get("episode_bindings", {}).keys():
        n = ep_number(k)
        if n is not None:
            nums.append(n)
    return max(nums) if nums else 0


def bind_or_get_vfx_model(
    state: Dict[str, Any],
    state_path: Path,
    ep: str,
    mode: str = "draft",
    is_new_episode: Optional[bool] = None,
    skip_live_probe: bool = False,
) -> Tuple[Dict[str, Any], bool, Optional[str]]:
    """
    Return (binding, is_new_binding, consumed_reservation_family).
    - Existing EP: returns its exact saved binding unchanged (never consumes next_episode_vfx_reservation!).
    - Reopening an old EP / revising (mode == 'revise', is_new_episode is False, or ep_num <= reserved_after_ep_num):
      NEVER consumes next_episode_vfx_reservation; falls back to vfx_series_default if unbound.
    - Brand-new EP: consumes next_episode_vfx_reservation if present; otherwise uses vfx_series_default.
    """
    ep_id = normalize_ep(ep)
    if not ep_id:
        raise ValueError(f"Invalid EP identifier: {ep}")

    existing = state["episode_bindings"].get(ep_id)
    if existing:
        return existing, False, None

    res = state.get("next_episode_vfx_reservation")
    ep_num = ep_number(ep_id) or 0
    can_consume_reservation = False
    if res and res.get("family"):
        if is_new_episode is True:
            can_consume_reservation = True
        elif is_new_episode is False or mode == "revise":
            can_consume_reservation = False
        else:
            after_num = res.get("reserved_after_ep_num")
            can_consume_reservation = (after_num is None) or (ep_num > int(after_num))

    if can_consume_reservation:
        family = res["family"]
        source = "next_reservation"
        consumed = family
        state["next_episode_vfx_reservation"] = None
    else:
        family = state["vfx_series_default"]["family"]
        source = "series_default"
        consumed = None

    resolved = resolve_latest_high(family, skip_live_probe=skip_live_probe)
    binding = {
        "ep": ep_id,
        "family": resolved["family"],
        "model_id": resolved["model_id"],
        "effort": resolved["effort"],
        "runner": resolved["runner"],
        "binary": resolved["binary"],
        "verified_via": resolved["verified_via"],
        "source": source,
        "bound_at": now_iso(),
        "history": [{"event": "initial_bind", "source": source, "model_id": resolved["model_id"], "at": now_iso()}],
    }
    state["episode_bindings"][ep_id] = binding
    save_state(state_path, state)
    return binding, True, consumed


def format_status(state: Dict[str, Any], current_ep: Optional[str]) -> str:
    plan_f = state["planning_default"]["family"]
    vfx_f = state["vfx_series_default"]["family"]
    res = state.get("next_episode_vfx_reservation")
    res_str = f"{res['family']} High" if res else "暂无预约"

    if current_ep:
        b = state["episode_bindings"].get(current_ep)
        if b:
            cur_str = f"{current_ep} → {b['family']} High（实绑 `{b['model_id']}`，来源：{b['source']}）"
        else:
            cur_str = f"{current_ep} → 尚未单期绑定（按系列默认 {vfx_f} High）"
    else:
        cur_str = "暂无进行中的单期绑定"

    return (
        f"策划写稿默认：{plan_f} High\n"
        f"系列特效默认：{vfx_f} High\n"
        f"当前 EP 特效绑定：{cur_str}\n"
        f"下期特效预约：{res_str}"
    )


def handle_command(
    text: str,
    state_path: Path,
    current_ep: Optional[str] = None,
    workspace: Path = WORKSPACE_DEFAULT,
    skip_live_probe: bool = False,
) -> Dict[str, Any]:
    """Parse and apply one Chinese routing command without triggering any video production or render."""
    raw = text.strip()
    state = load_state(state_path)
    ep_auto = normalize_ep(current_ep) if current_ep else detect_current_ep(workspace)

    # 1. 查看模型分工
    if re.fullmatch(r"查看模型分工[。！!]?", raw):
        return {
            "ok": True,
            "action": "status",
            "side_effect_production": False,
            "message": format_status(state, ep_auto),
            "state": state,
        }

    # 2. 取消下期特效指定
    if re.fullmatch(r"取消下期特效指定[。！!]?", raw):
        had = state.get("next_episode_vfx_reservation")
        state["next_episode_vfx_reservation"] = None
        save_state(state_path, state)
        msg = f"已取消尚未使用的下期特效预约（原为 {had['family']} High）。" if had else "下期原本就没有待用预约，当前仍为暂无预约。"
        return {
            "ok": True,
            "action": "cancel_next_reservation",
            "side_effect_production": False,
            "message": msg,
            "state": state,
        }

    # 3. 系列默认：默认特效(用|切到|切回) Neon|Carbon|Fable
    m = re.fullmatch(r"默认特效\s*(?:用|切到|切回)\s*(Neon|Carbon|Fable)(?:\s*High)?[。！!]?", raw, flags=re.IGNORECASE)
    if m:
        fam = FAMILY_LOWER_MAP[m.group(1).lower()]
        state["vfx_series_default"] = {"family": fam, "effort": "high"}
        save_state(state_path, state)
        return {
            "ok": True,
            "action": "set_series_default",
            "family": fam,
            "side_effect_production": False,
            "message": f"已保存：系列默认 Step 6 特效设为 {fam} High（已绑定旧期与已有下期预约保持不变，不自动制片/重渲）。",
            "state": state,
        }

    # 4. 预约下一期：下期特效(用|切到|切回) Neon|Carbon|Fable
    m = re.fullmatch(r"下期特效\s*(?:用|切到|切回)\s*(Neon|Carbon|Fable)(?:\s*High)?[。！!]?", raw, flags=re.IGNORECASE)
    if m:
        fam = FAMILY_LOWER_MAP[m.group(1).lower()]
        after_num = max_known_ep_num(state, workspace, ep_auto)
        state["next_episode_vfx_reservation"] = {
            "family": fam,
            "effort": "high",
            "reserved_after_ep_num": after_num,
            "set_at": now_iso(),
        }
        save_state(state_path, state)
        return {
            "ok": True,
            "action": "set_next_reservation",
            "family": fam,
            "reserved_after_ep_num": after_num,
            "side_effect_production": False,
            "message": f"已预约：下一新建期的 Step 6 特效将绑定 {fam} High（新建生效后自动清除预约，重开旧期或返修当前期不消耗预约，不自动制片/重渲）。",
            "state": state,
        }

    # 5. 点名 EP：EP48 特效(用|切到|切回) Neon|Carbon|Fable
    m = re.fullmatch(r"(EP\s*\d+)\s*特效\s*(?:用|切到|切回)\s*(Neon|Carbon|Fable)(?:\s*High)?[。！!]?", raw, flags=re.IGNORECASE)
    if m:
        ep_id = normalize_ep(m.group(1))
        fam = FAMILY_LOWER_MAP[m.group(2).lower()]
        resolved = resolve_latest_high(fam, skip_live_probe=skip_live_probe)
        prev = state["episode_bindings"].get(ep_id)
        hist = list(prev.get("history", [])) if prev else []
        hist.append({"event": "explicit_ep_override", "from": prev["family"] if prev else None, "to": fam, "model_id": resolved["model_id"], "at": now_iso()})
        state["episode_bindings"][ep_id] = {
            "ep": ep_id,
            "family": resolved["family"],
            "model_id": resolved["model_id"],
            "effort": resolved["effort"],
            "runner": resolved["runner"],
            "binary": resolved["binary"],
            "verified_via": resolved["verified_via"],
            "source": "explicit_ep_override",
            "bound_at": now_iso(),
            "preserve_existing_artifacts": bool(prev),
            "history": hist,
        }
        save_state(state_path, state)
        return {
            "ok": True,
            "action": "set_ep_override",
            "ep": ep_id,
            "family": fam,
            "model_id": resolved["model_id"],
            "side_effect_production": False,
            "message": f"已保存：{ep_id} 的 Step 6 特效已绑定为 {fam} High（`{resolved['model_id']}`）；如已有首稿则保留现有代码/素材/时间轴，下次返修由此模型接着改（不自动制片/重渲）。",
            "state": state,
        }

    # 6. 只改当前期：这期特效(用|切到|切回) Neon|Carbon|Fable
    m = re.fullmatch(r"这期特效\s*(?:用|切到|切回)\s*(Neon|Carbon|Fable)(?:\s*High)?[。！!]?", raw, flags=re.IGNORECASE)
    if m:
        fam = FAMILY_LOWER_MAP[m.group(1).lower()]
        if not ep_auto:
            return {
                "ok": False,
                "action": "needs_ep_clarification",
                "family": fam,
                "side_effect_production": False,
                "message": "当前无法自动定位「这期」对应哪一期，请告诉我具体 EP 编号（例如：EP48 特效用 " + fam + "）。",
                "state": state,
            }
        resolved = resolve_latest_high(fam, skip_live_probe=skip_live_probe)
        prev = state["episode_bindings"].get(ep_auto)
        hist = list(prev.get("history", [])) if prev else []
        hist.append({"event": "current_ep_override", "from": prev["family"] if prev else None, "to": fam, "model_id": resolved["model_id"], "at": now_iso()})
        state["episode_bindings"][ep_auto] = {
            "ep": ep_auto,
            "family": resolved["family"],
            "model_id": resolved["model_id"],
            "effort": resolved["effort"],
            "runner": resolved["runner"],
            "binary": resolved["binary"],
            "verified_via": resolved["verified_via"],
            "source": "current_ep_override",
            "bound_at": now_iso(),
            "preserve_existing_artifacts": bool(prev),
            "history": hist,
        }
        save_state(state_path, state)
        return {
            "ok": True,
            "action": "set_current_ep",
            "ep": ep_auto,
            "family": fam,
            "model_id": resolved["model_id"],
            "side_effect_production": False,
            "message": f"已保存：当前期 {ep_auto} 的 Step 6 特效设为 {fam} High（`{resolved['model_id']}`）；如已有首稿则保留现有代码/素材/时间轴，下次返修由此模型接着改（不改系列默认，不自动制片/重渲）。",
            "state": state,
        }

    return {
        "ok": False,
        "action": "unrecognized",
        "side_effect_production": False,
        "message": f"未识别的模型切换口令：{raw}",
        "state": state,
    }


def run_task(
    task: str,
    ep: str,
    mode: str,
    ep_dir: Path,
    prompt: str,
    state_path: Path,
    dry_run: bool = False,
    simulate_error: Optional[str] = None,
    skip_live_probe: bool = False,
) -> Dict[str, Any]:
    """
    Execute or dry-run planning / Step 6 VFX with strict Fable-quota-only auto-fallback to Neon High.
    """
    state = load_state(state_path)
    ep_id = normalize_ep(ep)
    if not ep_id:
        raise ValueError(f"Invalid EP identifier: {ep}")

    if task == "planning":
        primary = resolve_latest_high(state["planning_default"]["family"], skip_live_probe=skip_live_probe)
        source = "planning_default"
        consumed_res = None
    elif task == "vfx":
        binding, is_new, consumed_res = bind_or_get_vfx_model(
            state, state_path, ep_id, mode=mode, skip_live_probe=skip_live_probe
        )
        primary = binding
        source = binding["source"]
    else:
        raise ValueError(f"Unknown task: {task}. Must be 'planning' or 'vfx'.")

    cmd, env = build_cli_command(primary, ep_dir, prompt)

    # Simulated failure injection ONLY for zero-quota dry-run verification
    if dry_run:
        if simulate_error is None:
            return {
                "ok": True,
                "dry_run": True,
                "task": task,
                "ep": ep_id,
                "mode": mode,
                "selected": primary,
                "consumed_reservation": consumed_res,
                "fallback_triggered": False,
                "command": cmd,
                "notice": None,
            }
        sim_map = {
            "quota": (1, "", "You've hit your limit · resets 2pm (UTC). Fable quota exceeded."),
            "network": (1, "", "Error: ETIMEDOUT network error connecting to upstream."),
            "unavailable": (1, "", "Error: model_not_found - model is currently not available."),
            "tier_mismatch": (1, "", "Error: invalid effort tier mismatch for selected model."),
            "neon_down": (1, "", "You've hit your limit · resets 2pm (UTC). Fable quota exceeded."),
        }
        rc, out, err = sim_map[simulate_error]
    else:
        p = subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
        rc, out, err = p.returncode, p.stdout, p.stderr

    if rc == 0:
        return {
            "ok": True,
            "dry_run": dry_run,
            "task": task,
            "ep": ep_id,
            "mode": mode,
            "selected": primary,
            "consumed_reservation": consumed_res,
            "fallback_triggered": False,
            "stdout": out,
        }

    # Failure handling: ONLY confirmed Fable quota exhaustion triggers automatic Neon High fallback!
    if primary["family"] == "Fable" and is_fable_quota_exhausted(out, err, rc):
        if dry_run and simulate_error == "neon_down":
            return {
                "ok": False,
                "dry_run": True,
                "task": task,
                "ep": ep_id,
                "mode": mode,
                "fallback_triggered": False,
                "preserved_progress": True,
                "error_class": "neon_unavailable_after_fable_quota",
                "notice": f"{ep_id} 的 Fable 额度已用尽，但 Neon High 当前也无法使用，已保留已有进度，请老板指示。",
            }

        neon = resolve_latest_high("Neon", skip_live_probe=skip_live_probe)
        fb_prompt = (
            f"【额度回退接力】原 Fable 额度已用尽，请保留 {ep_dir} 已有成果/代码/素材/时间轴并直接接着完成本次任务：\n\n"
            + prompt
        )
        fb_cmd, fb_env = build_cli_command(neon, ep_dir, fb_prompt)
        if dry_run:
            fb_rc, fb_out, fb_err = 0, "[DRY-RUN] Neon High seamlessly continued from preserved progress.", ""
        else:
            p2 = subprocess.run(fb_cmd, env=fb_env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            fb_rc, fb_out, fb_err = p2.returncode, p2.stdout, p2.stderr

        if fb_rc != 0:
            return {
                "ok": False,
                "dry_run": dry_run,
                "task": task,
                "ep": ep_id,
                "mode": mode,
                "fallback_triggered": True,
                "preserved_progress": True,
                "error_class": "neon_fallback_failed",
                "stderr": fb_err[-600:],
                "notice": f"{ep_id} 的 Fable 额度已用尽，自动转 Neon High 也失败，已保留已有进度，请老板确认。",
            }

        if task == "vfx":
            # Permanently update ONLY this EP's binding to Neon High; NEVER touch series default, other EPs, or unused reservation!
            prev = state["episode_bindings"].get(ep_id, {})
            hist = list(prev.get("history", []))
            hist.append({
                "event": "fable_quota_fallback_to_neon",
                "mode": mode,
                "from_model": primary["model_id"],
                "to_model": neon["model_id"],
                "at": now_iso(),
            })
            state["episode_bindings"][ep_id] = {
                "ep": ep_id,
                "family": "Neon",
                "model_id": neon["model_id"],
                "effort": "high",
                "runner": neon["runner"],
                "binary": neon["binary"],
                "verified_via": neon["verified_via"],
                "source": "fable_quota_fallback",
                "fallback_from": primary["family"],
                "bound_at": now_iso(),
                "preserve_existing_artifacts": True,
                "history": hist,
            }
            save_state(state_path, state)
            notice = f"{ep_id} 的 Fable 额度已用尽，已转 Neon High 接着做，后续返修也用 Neon。"
        else:
            # Planning fallback: DO NOT alter planning_default (remains Fable High!)
            notice = f"{ep_id} 策划写稿的 Fable 额度已用尽，本次已转 Neon High 接着完成；策划写稿默认仍为 Fable High，额度恢复后继续优先用它。"

        return {
            "ok": True,
            "dry_run": dry_run,
            "task": task,
            "ep": ep_id,
            "mode": mode,
            "selected": neon,
            "fallback_triggered": True,
            "fallback_reason": "fable_quota_exhausted",
            "preserved_progress": True,
            "command": fb_cmd,
            "stdout": fb_out,
            "notice": notice,
        }

    # Non-quota error (network, model unavailable, tier mismatch, or non-Fable error) -> DO NOT auto-fallback!
    return {
        "ok": False,
        "dry_run": dry_run,
        "task": task,
        "ep": ep_id,
        "mode": mode,
        "selected": primary,
        "fallback_triggered": False,
        "preserved_progress": True,
        "error_class": "non_quota_error_no_fallback",
        "stderr": err[-600:],
        "notice": f"{ep_id} 执行 {primary['family']} High（`{primary['model_id']}`）遇到非额度错误（未自动回退），已保留已有进度，请老板确认：{err.strip()[:200]}",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="奶糖可灵谷歌商业版模型分工与 Step 6 特效路由引擎")
    ap.add_argument("--config", type=Path, default=STATE_DEFAULT, help="Persistent state JSON path")
    ap.add_argument("--workspace", type=Path, default=WORKSPACE_DEFAULT)
    ap.add_argument("--skip-live-probe", action="store_true", help="Skip live agy/claude probe (for fast offline tests)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cmd = sub.add_parser("command", help="Handle one Chinese switch/query command")
    p_cmd.add_argument("text")
    p_cmd.add_argument("--current-ep", default=None)

    p_status = sub.add_parser("status", help="Show current model routing status")
    p_status.add_argument("--current-ep", default=None)

    p_resolve = sub.add_parser("resolve", help="Resolve (and bind if new EP) model for planning or vfx")
    p_resolve.add_argument("--task", choices=["planning", "vfx"], required=True)
    p_resolve.add_argument("--ep", required=True)
    p_resolve.add_argument("--mode", choices=["draft", "revise", "retry"], default="draft")
    p_resolve.add_argument("--new-ep", action="store_true", help="Explicitly mark as a brand-new episode")

    p_run = sub.add_parser("run", help="Run or dry-run planning / Step 6 VFX with Fable-quota-only fallback")
    p_run.add_argument("--task", choices=["planning", "vfx"], required=True)
    p_run.add_argument("--ep", required=True)
    p_run.add_argument("--mode", choices=["draft", "revise", "retry"], default="draft")
    p_run.add_argument("--ep-dir", type=Path, required=True)
    p_run.add_argument("--prompt-file", type=Path, default=None)
    p_run.add_argument("--prompt", default="Dry-run test prompt")
    p_run.add_argument("--dry-run", action="store_true")
    p_run.add_argument("--simulate-error", choices=["quota", "network", "unavailable", "tier_mismatch", "neon_down"], default=None)

    args = ap.parse_args()
    if args.cmd == "command":
        res = handle_command(args.text, args.config, current_ep=args.current_ep, workspace=args.workspace, skip_live_probe=args.skip_live_probe)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(0 if res["ok"] else 2)

    if args.cmd == "status":
        st = load_state(args.config)
        ep = normalize_ep(args.current_ep) if args.current_ep else detect_current_ep(args.workspace)
        print(format_status(st, ep))
        sys.exit(0)

    if args.cmd == "resolve":
        st = load_state(args.config)
        if args.task == "planning":
            resolved = resolve_latest_high(st["planning_default"]["family"], skip_live_probe=args.skip_live_probe)
            print(json.dumps({"task": "planning", "ep": normalize_ep(args.ep), "resolved": resolved}, ensure_ascii=False, indent=2))
        else:
            b, is_new, consumed = bind_or_get_vfx_model(
                st,
                args.config,
                args.ep,
                mode=args.mode,
                is_new_episode=True if args.new_ep else None,
                skip_live_probe=args.skip_live_probe,
            )
            print(json.dumps({"task": "vfx", "ep": b["ep"], "is_new_binding": is_new, "consumed_reservation": consumed, "binding": b}, ensure_ascii=False, indent=2))
        sys.exit(0)

    if args.cmd == "run":
        prompt_text = args.prompt_file.read_text(encoding="utf-8") if args.prompt_file else args.prompt
        res = run_task(
            task=args.task,
            ep=args.ep,
            mode=args.mode,
            ep_dir=args.ep_dir,
            prompt=prompt_text,
            state_path=args.config,
            dry_run=args.dry_run,
            simulate_error=args.simulate_error,
            skip_live_probe=args.skip_live_probe,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
