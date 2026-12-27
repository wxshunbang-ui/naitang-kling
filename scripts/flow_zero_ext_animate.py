#!/usr/bin/env python3
"""
Zero-Extension Playwright Flow /animate Driver (Veo 3.1 Lite · 0 Credits · Clean Profile).
Supports automatic start-frame upload (`upload_frame_path`) and per-job `use_frame` (True for I2V talking, False for T2V B-roll).
"""
import json, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE_DIR = "/Users/jiangshun/Library/Application Support/gflow-cli/profile_jenius0725"


def ensure_zero_credit_model(page):
    """Ensure Veo 3.1 - Lite [Lower Priority] (0 credits) + 16:9 + 8s + x1 is selected so '点数不足警告' NEVER blocks generation!"""
    trig = page.locator('button[aria-label="设置触发器"], button[aria-label*="Settings" i]')
    if trig.count() == 0:
        return
    trig_txt = trig.last.inner_text()
    low_cred = page.locator('button[aria-label*="点数不足"], button[aria-label*="Insufficient" i]').count() > 0
    if "Lower Priority" in trig_txt and not low_cred:
        return
    print(f"  [0-CREDIT SWITCH] Switching from '{trig_txt.replace(chr(10), ' ')}' to Veo 3.1 - Lite [Lower Priority] (0 credits)...", flush=True)
    trig.last.click()
    page.wait_for_timeout(700)
    r16 = page.get_by_role("radio", name="16:9")
    if r16.count(): r16.first.click()
    r8 = page.get_by_role("radio", name=re.compile(r"^8\s*(秒|s)", re.I))
    if r8.count(): r8.first.click()
    rx1 = page.get_by_role("radio", name="x1")
    if rx1.count(): rx1.first.click()
    mod_btn = page.get_by_role("button", name=re.compile(r"选择模型系列|Select model|Model", re.I))
    if mod_btn.count():
        mod_btn.last.click()
        page.wait_for_timeout(600)
        lp = page.get_by_role("menuitem", name=re.compile(r"Lower Priority", re.I))
        if lp.count():
            lp.first.click()
            page.wait_for_timeout(700)
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)


def ensure_frame_in_modal(page, frame_name: str, upload_frame_path: str = None):
    clicked_frame = page.evaluate("""(fname) => {
        const opts = [...document.querySelectorAll('.cdk-overlay-container [role="option"], [role="option"]')];
        const target = opts.find(o => o.innerText.includes(fname));
        if (!target) return { ok: false, opts: opts.map(o => o.innerText.trim()).slice(0, 15) };
        const alreadySelected = target.getAttribute('aria-selected') === 'true' || target.classList.contains('mdc-list-item--selected');
        if (!alreadySelected) {
            target.click();
        }
        return { ok: true, alreadySelected };
    }""", frame_name)
    if clicked_frame.get("ok"):
        print(f"  [FRAME SELECT] {frame_name}: {clicked_frame}", flush=True)
        return True

    assert upload_frame_path and Path(upload_frame_path).exists(), f"Frame {frame_name} not in project and no valid upload_frame_path! Saw: {clicked_frame}"
    print(f"  [UPLOAD] Uploading start frame {upload_frame_path} into Flow project ...")
    uploaded = False
    up_btn = page.locator('.cdk-overlay-container').get_by_role("button", name=re.compile(r"上传媒体|Upload media", re.I))
    if up_btn.count() > 0 and up_btn.first.is_visible():
        try:
            with page.expect_file_chooser(timeout=12000) as fc_info:
                up_btn.first.click()
            fc_info.value.set_files(upload_frame_path)
            uploaded = True
        except Exception as e:
            print(f"  [UPLOAD] file_chooser click warning: {e}")
    if not uploaded:
        file_inps = page.locator('input[type="file"]')
        assert file_inps.count() > 0, "Could not find 上传媒体 button or input[type=file] in Start frame modal!"
        file_inps.last.set_input_files(upload_frame_path)

    # Wait up to 25s for upload to finish and either auto-attach or appear in [role="option"]
    for _ in range(25):
        page.wait_for_timeout(1000)
        # Check if modal already closed & attached, or if frame_name now appears in [role="option"]
        res = page.evaluate("""(fname) => {
            const opts = [...document.querySelectorAll('[role="option"]')];
            const target = opts.find(o => o.innerText.includes(fname));
            if (target) { target.click(); return { clicked: true }; }
            if (opts.length === 0) return { modal_closed: true };
            return { waiting: true, count: opts.length };
        }""", frame_name)
        if res.get("clicked") or res.get("modal_closed"):
            print(f"  [UPLOAD] Start frame ready: {res}")
            return True
    raise RuntimeError(f"Timed out waiting for uploaded frame {frame_name} to appear!")


def run_jobs(project_id: str, frame_name: str, jobs: list, upload_frame_path: str = None):
    url = f"https://flow.google.com/project/{project_id}"
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE_DIR,
            channel="chrome",
            headless=False,
            accept_downloads=True,
            ignore_default_args=["--enable-automation", "--no-sandbox"],
            args=[
                "--disable-extensions",
                "--disable-blink-features=AutomationControlled",
                "--password-store=basic",
                "--no-first-run",
                "--no-default-browser-check",
            ],
            viewport={"width": 1440, "height": 900},
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        print(f"[FLOW-ZERO-EXT] Navigating to {url} ...", flush=True)
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4500)

        for job in jobs:
            name = job["name"]
            out_path = Path(job["out"])
            prompt = job["prompt"]
            use_frame = job.get("use_frame", True)
            needle = job.get("needle") or (prompt.split('"')[1][:18] if '"' in prompt else prompt[:28])
            max_nlen = 18 if any("\u4e00" <= c <= "\u9fff" for c in needle) else 28
            if len(needle) > max_nlen:
                needle = needle.lstrip('"')[:max_nlen]
            if needle not in prompt:
                print(f"  [AUTO-FIX NEEDLE] '{needle}' not in prompt -> using '{prompt[15:38]}'", flush=True)
                needle = prompt[15:38]
            if out_path.exists() and out_path.stat().st_size > 100_000:
                print(f"[SKIP] {name} already exists ({out_path.stat().st_size} bytes)", flush=True)
                continue

            already_done = page.evaluate(
                """(needle) => {
                    function getTile(el) {
                        let cur = el;
                        while (cur && cur !== document.body) {
                            const t = cur.innerText || '';
                            const delBtns = [...cur.querySelectorAll('button')].filter(b =>
                                (b.innerText || '').trim() === 'delete' ||
                                (b.getAttribute('aria-label') || '').includes('回收站') ||
                                /trash/i.test(b.getAttribute('aria-label') || '')
                            ).length;
                            if (delBtns > 1 || t.includes('所有媒体') || t.includes('All media')) return null;
                            if (delBtns === 1 && t.length < 1950) return cur;
                            cur = cur.parentElement;
                        }
                        return null;
                    }
                    const dlBtns = [...document.querySelectorAll('button')].filter(b =>
                        !b.disabled && (
                            (b.getAttribute('aria-label') || '') === '下载' ||
                            /^download$/i.test(b.getAttribute('aria-label') || '') ||
                            (b.innerText || '').trim() === 'download'
                        )
                    );
                    for (const b of dlBtns) {
                        const tile = getTile(b);
                        if (!tile) continue;
                        const txt = tile.innerText || '';
                        const hasVid = !!tile.querySelector('video') || txt.includes('play_circle');
                        if (txt.includes(needle) && hasVid && !txt.includes('失败') && !txt.includes('blocked')) {
                            b.setAttribute('data-target-dl', '1');
                            return true;
                        }
                    }
                    return false;
                }""",
                needle,
            )
            if already_done:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                recovered = False
                for _dl_try in range(2):
                    try:
                        with page.expect_download(timeout=30000) as dl_info:
                            dl_loc = page.locator('button[data-target-dl="1"]').first
                            dl_loc.scroll_into_view_if_needed(timeout=5000)
                            dl_loc.click(force=True, timeout=5000)
                            page.wait_for_timeout(650)
                            mi = page.locator('[role="menuitem"]')
                            if mi.count() and mi.first.is_visible():
                                mi.first.click()
                        dl_info.value.save_as(str(out_path))
                        recovered = True
                        break
                    except Exception as e_rec:
                        print(f"  [WARN] Pre-existing download click retry ({e_rec})...", flush=True)
                        page.wait_for_timeout(1500)
                page.evaluate("""() => document.querySelectorAll('[data-target-dl]').forEach(e => e.removeAttribute('data-target-dl'))""")
                if recovered and out_path.exists() and out_path.stat().st_size > 50_000:
                    print(f"  [RECOVERED EXISTING] Downloaded {name} -> {out_path} ({out_path.stat().st_size/1e6:.2f} MB)", flush=True)
                    continue

            success = False
            failed_reason = "not_dispatched"
            for attempt in range(1, 4):
                print(f"\n[FLOW-ZERO-EXT] Submitting {name} (attempt {attempt}/3, use_frame={use_frame}) | needle='{needle}' ...", flush=True)
                # Always reset to clean project root so composer has zero leftover chips/modals from prior job!
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(3500)

                rm_cmd = page.locator('button[aria-label="移除命令"], button[aria-label*="Remove command" i]')
                if rm_cmd.count() and rm_cmd.first.is_visible():
                    rm_cmd.first.click()
                    page.wait_for_timeout(400)

                tb = page.locator('[role="textbox"][contenteditable="true"]').last
                tb.click()
                page.keyboard.press("Meta+A")
                page.keyboard.press("Backspace")
                tb.press_sequentially("/animate", delay=40)
                page.wait_for_timeout(700)
                opt = page.get_by_role("option").filter(has_text="/animate")
                if opt.count():
                    opt.first.click()
                else:
                    page.keyboard.press("Enter")
                page.wait_for_timeout(1100)

                ensure_zero_credit_model(page)

                if use_frame and frame_name:
                    start_btn = page.get_by_role("button", name=re.compile(r"^(开始|Start)$", re.I))
                    assert start_btn.count() > 0, "Could not find Start / 开始 frame button!"
                    start_btn.first.click()
                    page.wait_for_timeout(1200)

                    ensure_frame_in_modal(page, frame_name, upload_frame_path)
                    page.wait_for_timeout(700)

                    add_btn = page.locator('.cdk-overlay-container').get_by_role("button", name=re.compile(r"添加到提示|Add to prompt", re.I))
                    if add_btn.count() > 0 and add_btn.first.is_visible():
                        add_btn.first.click()
                        print("  Frame attach modal add result: {'ok': True, 'clicked': 'Playwright add_btn'}", flush=True)
                    else:
                        print("  Frame attach modal already closed after upload.", flush=True)
                    page.wait_for_timeout(1500)
                    if page.locator('.cdk-overlay-container [role="listbox"]').count() > 0:
                        page.keyboard.press("Escape")
                        page.wait_for_timeout(600)

                tb = page.locator('[role="textbox"][contenteditable="true"]').last
                tb.click()
                page.wait_for_timeout(250)
                page.keyboard.insert_text(prompt)
                page.wait_for_timeout(200)
                tb.type(" ")
                page.keyboard.press("Backspace")
                page.wait_for_timeout(900)

                gen_btn = page.get_by_role("button", name=re.compile(r"开始生成|Generate", re.I))
                sub = {"ok": False}
                for _w in range(15):
                    if gen_btn.count() > 0 and gen_btn.last.is_enabled():
                        gen_btn.last.click()
                        sub = {"ok": True, "label": "Playwright gen_btn"}
                        break
                    res_js = page.evaluate("""() => {
                        const b = [...document.querySelectorAll('button')].find(x =>
                            !x.disabled && (
                                /开始生成|Generate/i.test(x.getAttribute('aria-label') || '') ||
                                /开始生成|Generate/i.test(x.innerText || '') ||
                                x.innerText.trim() === 'arrow_forward'
                            )
                        );
                        if (!b) return null;
                        b.click();
                        return { ok: true, label: b.getAttribute('aria-label') || b.innerText.trim() };
                    }""")
                    if res_js:
                        sub = res_js
                        break
                    page.wait_for_timeout(400)
                print(f"  -> Dispatched {name}: {sub}, waiting for /chat/ navigation...", flush=True)
                if not sub.get("ok"):
                    dbg_btns = page.evaluate("""() => [...document.querySelectorAll('button')].slice(-12).map(b => ({t: b.innerText.trim(), a: b.getAttribute('aria-label'), d: b.disabled}))""")
                    print(f"  [DEBUG BUTTONS] {dbg_btns}", flush=True)
                    continue

                # Ensure SPA actually navigated into the newly created /chat/<chatId> thread!
                chat_url = None
                for _cw in range(28):
                    page.wait_for_timeout(500)
                    if "/chat/" in page.url:
                        chat_url = page.url
                        break
                    retry_btn = page.get_by_role("button", name=re.compile(r"^重试$|^Retry$", re.I))
                    if retry_btn.count() > 0 and retry_btn.first.is_visible():
                        print("  [COMPOSER-RETRY] Clicking '重试' on transient Flow RPC toast...", flush=True)
                        retry_btn.first.click()
                        page.wait_for_timeout(1500)
                        continue
                    if _cw == 10 and gen_btn.count() > 0 and gen_btn.last.is_enabled():
                        gen_btn.last.click()
                print(f"  -> Active thread URL: {chat_url or page.url}", flush=True)
                if not chat_url:
                    print(f"  [WARN] {name} did not enter /chat/ on attempt {attempt}, retrying...", flush=True)
                    failed_reason = "composer_did_not_enter_chat"
                    page.wait_for_timeout(5000)
                    continue

                t_start = time.time()
                last_refresh = time.time()
                failed_reason = None
                while time.time() - t_start < 210:
                    if "/chat/" in page.url:
                        chat_state = page.evaluate("""(needle) => {
                            const bt = document.body.innerText || '';
                            const idx = bt.lastIndexOf(needle);
                            if (idx >= 0) {
                                const tail = bt.slice(idx, idx + 1500);
                                if (
                                    tail.includes('视频已删除') ||
                                    tail.includes('音频生成失败') ||
                                    tail.includes('生成失败') ||
                                    tail.includes('无法生成') ||
                                    tail.includes('违反了我们的政策') ||
                                    tail.includes('Video deleted') ||
                                    tail.includes('Failed to generate')
                                ) {
                                    return { failed: tail };
                                }
                            }
                            const vids = [...document.querySelectorAll('video')];
                            const dls = [...document.querySelectorAll('button')].filter(b =>
                                !b.disabled && (
                                    (b.getAttribute('aria-label') || '') === '下载' ||
                                    /^download$/i.test((b.getAttribute('aria-label') || '')) ||
                                    (b.innerText || '').trim() === 'download'
                                )
                            );
                            if (vids.length > 0 && dls.length > 0) {
                                dls[dls.length - 1].setAttribute('data-target-dl', '1');
                                return { done: true, source: 'chat_direct' };
                            }
                            return { ok: true };
                        }""", needle)
                        if chat_state.get("failed"):
                            failed_reason = chat_state["failed"]
                            print(f"  [WARN] {name} failed in chat on attempt {attempt}: {failed_reason[:160]}", flush=True)
                            break
                        if chat_state.get("done"):
                            out_path.parent.mkdir(parents=True, exist_ok=True)
                            try:
                                with page.expect_download(timeout=35000) as dl_info:
                                    dl_loc = page.locator('button[data-target-dl="1"]').last
                                    dl_loc.scroll_into_view_if_needed(timeout=5000)
                                    dl_loc.click(force=True, timeout=5000)
                                    page.wait_for_timeout(650)
                                    mi = page.locator('[role="menuitem"]')
                                    if mi.count() and mi.first.is_visible():
                                        mi.first.click()
                                dl_info.value.save_as(str(out_path))
                                page.evaluate("""() => document.querySelectorAll('[data-target-dl]').forEach(e => e.removeAttribute('data-target-dl'))""")
                                print(f"  [OK-CHAT] Downloaded {name} -> {out_path} ({out_path.stat().st_size/1e6:.2f} MB)", flush=True)
                                success = True
                                break
                            except Exception as dl_err:
                                print(f"  [RETRY-CHAT-DL] Chat download click warning for {name} ({dl_err}), reloading chat...", flush=True)
                                page.evaluate("""() => document.querySelectorAll('[data-target-dl]').forEach(e => e.removeAttribute('data-target-dl'))""")
                                if chat_url:
                                    page.goto(chat_url, wait_until="domcontentloaded", timeout=60000)
                                    page.wait_for_timeout(2500)
                                last_refresh = time.time()
                                continue
                        if time.time() - last_refresh >= 20:
                            if chat_url:
                                page.goto(chat_url, wait_until="domcontentloaded", timeout=60000)
                                page.wait_for_timeout(2500)
                            last_refresh = time.time()
                        else:
                            page.wait_for_timeout(4000)
                        continue

                    status = page.evaluate(
                        """(needle) => {
                            function getTile(el) {
                                let cur = el;
                                while (cur && cur !== document.body) {
                                    const t = cur.innerText || '';
                                    const delBtns = [...cur.querySelectorAll('button')].filter(b =>
                                        (b.innerText || '').trim() === 'delete' ||
                                        (b.getAttribute('aria-label') || '').includes('回收站') ||
                                        /trash/i.test(b.getAttribute('aria-label') || '')
                                    ).length;
                                    if (delBtns > 1 || t.includes('所有媒体') || t.includes('All media')) return null;
                                    if ((delBtns === 1 || t.includes('失败') || t.includes('blocked')) && t.length < 1950) return cur;
                                    cur = cur.parentElement;
                                }
                                return null;
                            }
                            // Flow sorts '所有媒体' newest-first: find the FIRST tile matching needle and inspect its state!
                            const allTiles = [];
                            const seen = new Set();
                            for (const el of document.querySelectorAll('button, video, img')) {
                                const tile = getTile(el);
                                if (tile && !seen.has(tile) && (tile.innerText || '').includes(needle)) {
                                    seen.add(tile);
                                    allTiles.push(tile);
                                }
                            }
                            if (allTiles.length > 0) {
                                // Prefer any already-succeeded matching tile first; otherwise check newest tile state
                                for (const cand of allTiles) {
                                    const ctxt = cand.innerText || '';
                                    const cdl = [...cand.querySelectorAll('button')].find(b =>
                                        !b.disabled && (
                                            (b.getAttribute('aria-label') || '') === '下载' ||
                                            /^download$/i.test((b.getAttribute('aria-label') || '')) ||
                                            (b.innerText || '').trim() === 'download'
                                        )
                                    );
                                    const hasVid = !!cand.querySelector('video') || ctxt.includes('play_circle');
                                    if (cdl && hasVid && !ctxt.includes('失败') && !ctxt.includes('blocked')) {
                                        cdl.setAttribute('data-target-dl', '1');
                                        return { done: true };
                                    }
                                }
                                const newest = allTiles[0];
                                const txt = newest.innerText || '';
                                if (txt.includes('失败') || txt.includes('blocked')) {
                                    return { failed: txt.slice(0, 200) };
                                }
                            }
                            return { waiting: true };
                        }""",
                        needle,
                    )
                    if status.get("done"):
                        out_path.parent.mkdir(parents=True, exist_ok=True)
                        try:
                            with page.expect_download(timeout=35000) as dl_info:
                                dl_loc = page.locator('button[data-target-dl="1"]').first
                                dl_loc.scroll_into_view_if_needed(timeout=5000)
                                dl_loc.click(force=True, timeout=5000)
                                page.wait_for_timeout(650)
                                mi = page.locator('[role="menuitem"]')
                                if mi.count() and mi.first.is_visible():
                                    mi.first.click()
                            dl_info.value.save_as(str(out_path))
                            page.evaluate("""() => document.querySelectorAll('[data-target-dl]').forEach(e => e.removeAttribute('data-target-dl'))""")
                            print(f"  [OK] Downloaded {name} -> {out_path} ({out_path.stat().st_size/1e6:.2f} MB)", flush=True)
                            success = True
                            break
                        except Exception as dl_err:
                            print(f"  [RETRY-DL] Download click timed out for {name} ({dl_err}), reloading & retrying download...", flush=True)
                            page.evaluate("""() => document.querySelectorAll('[data-target-dl]').forEach(e => e.removeAttribute('data-target-dl'))""")
                            page.goto(url, wait_until="domcontentloaded", timeout=60000)
                            page.wait_for_timeout(2500)
                            last_refresh = time.time()
                            continue
                    if status.get("failed"):
                        failed_reason = status["failed"]
                        print(f"  [WARN] {name} failed on attempt {attempt}: {failed_reason}", flush=True)
                        break
                    if time.time() - last_refresh >= 18:
                        if chat_url and (int((time.time() - t_start) // 18) % 2 == 1):
                            page.goto(chat_url, wait_until="domcontentloaded", timeout=60000)
                            page.wait_for_timeout(2000)
                        else:
                            page.goto(url, wait_until="domcontentloaded", timeout=60000)
                            page.wait_for_timeout(2500)
                        last_refresh = time.time()
                    else:
                        page.wait_for_timeout(4000)

                if success:
                    print(f"  [HUMAN-PACING] Cooling 62s after {name} per Iron Rule 18/55...", flush=True)
                    page.wait_for_timeout(62000)
                    break
                page.wait_for_timeout(8000)

            if not success:
                ctx.close()
                raise RuntimeError(f"Failed to generate {name} after 3 attempts! Last reason: {failed_reason}")

        ctx.close()
    print("\n[FLOW-ZERO-EXT] ALL JOBS COMPLETED SUCCESSFULLY!", flush=True)


if __name__ == "__main__":
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    run_jobs(cfg["project_id"], cfg.get("frame_name", ""), cfg["jobs"], cfg.get("upload_frame_path"))
