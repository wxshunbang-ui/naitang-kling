#!/usr/bin/env python3
"""
Batch-record pure Taipei Taiwanese-accent Leda voiceovers via Google AI Studio Gemini 3.8 Flash TTS
using the clean zero-extension persistent profile (Iron Rule 24, 38, 51 & 53: ZERO '总裁们！' opener).
Usage: python3 shared/record_leda_zero_ext.py <script1.txt> <out1.wav> [<script2.txt> <out2.wav> ...]
"""
import base64
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE_DIR = "/Users/jiangshun/Library/Application Support/gflow-cli/profile_jenius0725"
STYLE_TEXT = (
    "用正宗甜美台北22岁女生台湾腔（自然台湾国语）真人口吻朗读！"
    "声线清甜软糯明亮、平舌轻柔绝不带大陆卷舌播音腔/北京腔/新闻主播腔，"
    "句尾语调自然轻扬带笑意、语速本身轻快利落、句间停顿极短不拖沓；"
    "第一句直接精神饱满、亲切甜美带好奇惊喜感利落开口，全程自然真人呼吸感，像台北甜美科技博主面对面兴奋分享！"
)


def record_batch(pairs: list[tuple[Path, Path]]):
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=False,
            channel="chrome",
            args=["--disable-extensions", "--disable-blink-features=AutomationControlled"],
            viewport={"width": 1440, "height": 960},
            accept_downloads=True,
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            for idx, (script_path, out_wav) in enumerate(pairs):
                tts_text = "\n".join(
                    l.strip() for l in script_path.read_text(encoding="utf-8").splitlines() if l.strip()
                )
                assert "总裁们" not in tts_text[:6], f"Iron Rule 53 violation in {script_path}!"
                out_wav.parent.mkdir(parents=True, exist_ok=True)

                print(f"[TTS {idx+1}/{len(pairs)}] Loading AI Studio Generate Speech for {script_path.parent.name} ...", flush=True)
                page.goto("https://aistudio.google.com/generate-speech", wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(4500)

                for _ in range(3):
                    bd = page.locator(".cdk-overlay-backdrop-showing")
                    if bd.count() > 0:
                        cm = page.locator(
                            '.cdk-overlay-container button:has-text("Close"), '
                            '.cdk-overlay-container button:has-text("Got it"), '
                            '.cdk-overlay-container button:has-text("Dismiss"), '
                            '.cdk-overlay-container button:has-text("close")'
                        ).first
                        if cm.count() > 0 and cm.is_visible():
                            cm.click()
                        else:
                            bd.first.click(force=True)
                        page.wait_for_timeout(700)
                    else:
                        break

                # Ensure Single-speaker mode if Multi-speaker is active
                single_btn = page.locator('button:has-text("Single-speaker"), [role="radio"]:has-text("Single-speaker")')
                if single_btn.count() > 0 and single_btn.first.is_visible():
                    try:
                        single_btn.first.click(timeout=2000)
                        page.wait_for_timeout(500)
                    except Exception:
                        pass

                # 1. Switch voice -> Leda (wait out Searching... per Iron Rule 51!)
                v_btn = page.locator('button[aria-label*="voice" i], button:has-text("Voice"), button:has-text("Speaker 1")').first
                v_txt = v_btn.inner_text() if v_btn.count() else ""
                if "Leda" not in v_txt:
                    open_v = page.locator('button[aria-label="Open voice settings"], button[aria-label*="voice settings" i]')
                    if open_v.count() > 0:
                        open_v.first.click()
                    else:
                        v_btn.click()
                    page.wait_for_timeout(1200)
                    sinp = page.locator('input[placeholder*="Search" i]')
                    if sinp.count() > 0 and sinp.first.is_visible():
                        sinp.first.click()
                        sinp.first.fill("Leda")
                        page.wait_for_timeout(1600)
                    leda_opt = page.get_by_text("Leda", exact=True)
                    assert leda_opt.count() > 0, "Could not find Leda voice option!"
                    leda_opt.first.click()
                    page.wait_for_timeout(900)
                    close_btn = page.locator('.cdk-overlay-container button:has-text("close"), .cdk-overlay-container button[aria-label*="Close" i]').first
                    if close_btn.count() > 0 and close_btn.is_visible():
                        close_btn.click()
                        page.wait_for_timeout(600)
                    else:
                        page.mouse.click(300, 120)
                        page.wait_for_timeout(600)

                body_check = page.evaluate("() => document.body.innerText")
                assert "Leda" in body_check, "Iron Rule 51 FAIL: Leda not confirmed in DOM!"
                print("  [OK] Voice locked to Leda!", flush=True)

                # 2. Fill Style (NEVER press Escape!)
                style_ta = page.locator('textarea[placeholder*="Describe the style" i], textarea[placeholder*="Describe the voice style" i], textarea[aria-label*="Style" i]')
                if style_ta.count() == 0 or not style_ta.first.is_visible():
                    s_btn = page.locator('button:has-text("Style")')
                    if s_btn.count() > 0 and s_btn.first.is_visible():
                        s_btn.first.click()
                        page.wait_for_timeout(700)
                style_ta = page.locator('textarea[placeholder*="style" i], textarea[aria-label*="Style" i]').first
                style_ta.click()
                style_ta.fill(STYLE_TEXT)
                page.wait_for_timeout(400)

                # 3. Fill Script text
                speech_ta = page.locator('textarea[aria-label*="Speech" i], textarea[placeholder*="Start writing" i], textarea[placeholder*="Enter text" i], textarea').last
                speech_ta.click()
                speech_ta.fill(tts_text)
                page.wait_for_timeout(300)
                speech_ta.type(" ")
                page.keyboard.press("Backspace")
                page.wait_for_timeout(500)

                # Clear any existing <audio> src before clicking Run
                page.evaluate("() => document.querySelectorAll('audio').forEach(a => a.removeAttribute('src'))")

                run_btn = page.locator('button:has-text("Run")').last
                print(f"  -> Clicking Run (disabled={run_btn.is_disabled()}) ...", flush=True)
                run_btn.click()

                saved = False
                for sec in range(95):
                    page.wait_for_timeout(1000)
                    srcs = page.evaluate(
                        """() => Array.from(document.querySelectorAll('audio'))
                        .map(a => a.src || (a.querySelector('source') && a.querySelector('source').src) || '')
                        .filter(s => s && (s.startsWith('data:audio') || s.startsWith('blob:')))"""
                    )
                    if srcs:
                        b64 = page.evaluate(
                            """async (url) => {
                                const resp = await fetch(url);
                                const buf = await resp.arrayBuffer();
                                const bytes = new Uint8Array(buf);
                                if (bytes.length < 50000) return null;
                                let bin = '';
                                for (let i = 0; i < bytes.length; i += 0x8000) {
                                    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
                                }
                                return btoa(bin);
                            }""",
                            srcs[-1],
                        )
                        if b64:
                            out_wav.write_bytes(base64.b64decode(b64))
                            print(f"  [OK] Saved {out_wav} ({out_wav.stat().st_size // 1024} KB) in {sec+1}s!", flush=True)
                            saved = True
                            break
                if not saved:
                    raise RuntimeError(f"Timed out waiting for TTS audio on {script_path}!")
        finally:
            ctx.close()


if __name__ == "__main__":
    args = sys.argv[1:]
    assert len(args) >= 2 and len(args) % 2 == 0, "Pass pairs of <script.txt> <out.wav>"
    pairs = [(Path(args[i]), Path(args[i + 1])) for i in range(0, len(args), 2)]
    record_batch(pairs)
