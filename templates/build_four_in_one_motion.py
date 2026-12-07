#!/usr/bin/env python3
"""EP27 《特斯拉×SpaceX 3.4万亿美元大合并突然终止》 motion-overlay builder.

Embeds the six real primary assets (two SEC Form 8-K scans + four real
photographs) as base64 data URIs, locks every subtitle character to the
Whisper word track, writes timeline_meta.json and emits the self-contained
ep27_motion_overlay.html consumed by the Playwright compositor:

    1920x1080 transparent viewport · window.setTime(t) · window.__ready
    window.__ENABLE_COVER_HOOK_BANNER__ (false disables the 0.10-1.85s hook)
"""
import base64
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OVERLAY = BASE / "overlay"

# placeholder in template -> (file in assets/real, mime subtype)
ASSETS = {
    "__IMG_SEC_TSLA_8K__": ("sec_tsla_8k_20261207.png", "png"),     # Tesla 8-K  0001628280-26-077532
    "__IMG_SEC_SPCX_8K__": ("sec_spcx_8k_20261207.png", "png"),     # SpaceX 8-K 0001628280-26-077534
    "__IMG_STARSHIP_STACK__": ("real_starship_stack.jpg", "jpeg"),  # Starship on the Starbase tower
    "__IMG_TESLA_FRONT__": ("real_tesla_front.jpg", "jpeg"),        # Model S, T emblem
    "__IMG_ELON_MUSK__": ("real_elon_musk.jpg", "jpeg"),            # portrait
    "__IMG_TESLA_GIGA__": ("real_tesla_gigafactory.jpg", "jpeg"),   # Gigafactory Texas
}

TIME_KEYS = ("stage_a_in", "a2_in", "c1_in", "c1_mid", "c1_out", "c2_in", "c2_mid", "c2_out", "debate_t", "stamp_t")


def image_uri(name: str, mime: str) -> str:
    path = BASE / "assets/real" / name
    if not path.is_file():
        sys.exit(f"[EP27] missing real asset: {path}")
    return f"data:image/{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def char_weights(text: str) -> list[float]:
    """Spoken length of every displayed character (0 = silent punctuation)."""
    weights = [0.0] * len(text)
    for m in re.finditer(r"[A-Za-z]+", text):
        token = m.group()
        spelled = token.isupper() and len(token) <= 4          # SEC / K / B are read letter by letter
        for i in range(m.start(), m.end()):
            weights[i] = 1.0 if spelled else 0.5                # SpaceX is read as a word
    for i, ch in enumerate(text):
        if "一" <= ch <= "鿿" or ch.isdigit():
            weights[i] = 1.0
        elif ch == "." and 0 < i < len(text) - 1 and text[i - 1].isdigit() and text[i + 1].isdigit():
            weights[i] = 1.0                                    # 3.4 -> 三「点」四
    return weights


def build_word_locked_clauses(words, raw_clauses, lead, total_dur):
    """Short clauses with one timestamp per character, warped along voiced time.

    Characters advance only while a Whisper word is sounding, so pauses inside
    a clause never drag the highlight ahead of the mouth, and Latin tokens
    (SpaceX / SEC / 8-K) take the time the voice really spends on them.
    """
    out = []
    for idx, (cs, ce, text) in enumerate(raw_clauses):
        next_s = raw_clauses[idx + 1][0] if idx + 1 < len(raw_clauses) else (total_dur - lead - 0.12)
        s_abs = round(cs + lead, 3)
        e_abs = round(min(next_s + lead - 0.01, ce + lead + 0.06, total_dur - 0.08), 3)
        spans = [(max(w["s"], cs), min(w["e"], ce)) for w in words if w["e"] > cs + 0.02 and w["s"] < ce - 0.02]
        spans = [(a, b) for a, b in spans if b - a > 1e-3]
        if not spans:
            spans = [(cs, ce)]
        voiced = sum(b - a for a, b in spans)
        weights = char_weights(text)
        total_w = sum(weights) or 1.0

        def time_at(frac: float) -> float:
            want, acc = frac * voiced, 0.0
            for a, b in spans:
                if acc + (b - a) >= want:
                    return a + (want - acc)
                acc += b - a
            return spans[-1][1]

        ch_ts, acc_w = [], 0.0
        for w in weights:
            ch_ts.append(round(min(e_abs, max(s_abs, time_at(acc_w / total_w) + lead)), 3))
            acc_w += w
        for k in range(1, len(ch_ts)):                          # monotonic, never ahead of the clause
            ch_ts[k] = max(ch_ts[k], ch_ts[k - 1])
        out.append({"s": s_abs, "e": e_abs, "t": text, "ct": ch_ts})
    return out


def check_clauses(clauses) -> None:
    for i, c in enumerate(clauses):
        assert len(c["ct"]) == len(c["t"]), f"clause {i}: ct/char mismatch"
        assert c["e"] > c["s"], f"clause {i}: empty window"
        if i + 1 < len(clauses):
            assert c["e"] <= clauses[i + 1]["s"], f"clause {i} overlaps clause {i + 1}"


def node_check(path: Path) -> str:
    node = shutil.which("node")
    if not node:
        return "node not found - JS syntax check skipped"
    res = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"[EP27] engine syntax error:\n{res.stderr}")
    return "engine JS syntax OK"


def main():
    src = json.loads((OVERLAY / "timeline_config.json").read_text(encoding="utf-8"))
    lead = float(src.get("lead", 0.14))
    total_dur = float(src["total_dur"])

    words = []
    vo_path = BASE / "audio/vo_words.json"
    if vo_path.exists():
        vo = json.loads(vo_path.read_text(encoding="utf-8"))
        words = vo["words"] if isinstance(vo, dict) else vo

    raw = [(float(c[0]), float(c[1]), str(c[2])) for c in src["raw_clauses"]]
    clauses = build_word_locked_clauses(words, raw, lead, total_dur)
    check_clauses(clauses)

    meta = {"lead": lead, "total_dur": total_dur}
    meta.update({k: float(src[k]) for k in TIME_KEYS})
    meta.update({
        "hook_in": float(src.get("hook_in", 0.10)),
        "hook_out": float(src.get("hook_out", 1.85)),
        "vote_out": float(src.get("vote_out", 57.50)),
        "portal": {"cx": 1680, "cy": 490, "d": 316, "punch_r": 159.5, "x0": 1522, "y0": 332},
        "clauses": clauses,
    })
    order = [meta[k] for k in TIME_KEYS] + [total_dur]
    assert order == sorted(order), "timeline_config.json scene times are not ascending"
    (OVERLAY / "timeline_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    engine_path = OVERLAY / "ep27_vfx_engine.js"
    syntax = node_check(engine_path)
    tpl = (OVERLAY / "ep27_vfx_template.html").read_text(encoding="utf-8")
    engine_js = engine_path.read_text(encoding="utf-8")
    assert "</script" not in engine_js.lower(), "engine must not contain a closing script tag"

    data_script = "window.__EP27_DATA__ = " + json.dumps(meta, ensure_ascii=False).replace("</", "<\\/") + ";\n"
    html, sizes = tpl, []
    for token, (name, mime) in ASSETS.items():
        assert html.count(token) == 1, f"template must contain {token} exactly once"
        uri = image_uri(name, mime)
        sizes.append(f"{name} {len(uri) / 1e6:.2f}MB")
        html = html.replace(token, uri)
    assert html.count("__ENGINE_JS__") == 1, "template must contain __ENGINE_JS__ exactly once"
    html = html.replace("__ENGINE_JS__", data_script + engine_js)
    leftovers = re.findall(r"__(?:IMG_[A-Z0-9_]+|ENGINE_JS)__", html)
    assert not leftovers, f"unreplaced placeholders: {leftovers}"

    out_html = OVERLAY / "ep27_motion_overlay.html"
    out_html.write_text(html, encoding="utf-8")
    lens = [len(c["t"]) for c in clauses]
    print(f"[EP27] {syntax}")
    print(f"[EP27] embedded 6 real assets: " + " | ".join(sizes))
    print(f"[EP27] {len(clauses)} karaoke clauses, {min(lens)}-{max(lens)} chars, zero overlap, {len(words)} locked words")
    print(f"Built EP27 obsidian / molten-gold deal-collapse film -> {out_html} ({len(html) / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
