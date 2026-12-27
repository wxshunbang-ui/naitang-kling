#!/usr/bin/env python3
"""
Zero-Extension Playwright Flow /image Driver (Nano Banana 3 · 2K High · 0 Credits · Clean Profile).
Supports reference image attachment (`ref_name` + `upload_ref_path`) and aspect ratios (`16:9`, `3:4`, `4:3`, `9:16`, `1:1`).
"""
import json, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE_DIR = "/Users/jiangshun/Library/Application Support/gflow-cli/profile_jenius0725"


def configure_image_settings(page, aspect: str = "16:9"):
    trig = page.locator('button[aria-label="设置触发器"], button[aria-label*="Settings" i]')
    if trig.count() == 0:
        return
    trig.last.click()
    page.wait_for_timeout(600)
    # Select aspect ratio dropdown if different
    asp_btn = page.locator('.cdk-overlay-container button[aria-label*="宽高比"], .cdk-overlay-container button[aria-label*="Aspect" i]')
    if asp_btn.count() and aspect not in asp_btn.first.inner_text():
        asp_btn.first.click()
        page.wait_for_timeout(450)
        opt = page.locator('.cdk-overlay-container [role="menuitem"], .cdk-overlay-container [role="option"]').filter(has_text=aspect)
        if opt.count():
            opt.first.click()
            page.wait_for_timeout(450)
    # Select 2K if available
    r2k = page.locator('.cdk-overlay-container [role="radio"]').filter(has_text="2K")
    if r2k.count():
        r2k.first.click()
        page.wait_for_timeout(250)
    # Select x1
    rx1 = page.locator('.cdk-overlay-container [role="radio"]').filter(has_text="x1")
    if rx1.count():
        rx1.first.click()
        page.wait_for_timeout(250)
    page.keyboard.press("Escape")
    page.wait_for_timeout(450)


def attach_ref_image(page, ref_name: str, upload_ref_path: str):
    add_asset_btn = page.locator('button[aria-label="在提示框中添加素材"], button[aria-label*="Add ingredient" i], button[aria-label*="Add media" i]')
    assert add_asset_btn.count() > 0, "Could not find '在提示框中添加素材' button in /image composer!"
    add_asset_btn.last.click()
    page.wait_for_timeout(1100)

    clicked = page.evaluate("""(fname) => {
        const opts = [...document.querySelectorAll('.cdk-overlay-container [role="option"], [role="option"]')];
        const target = opts.find(o => (o.innerText || '').includes(fname));
        if (!target) return { ok: false, count: opts.length };
        const sel = target.getAttribute('aria-selected') === 'true' || target.classList.contains('mdc-list-item--selected');
        if (!sel) target.click();
        return { ok: true, alreadySelected: sel };
    }""", ref_name)

    if not clicked.get("ok"):
        assert upload_ref_path and Path(upload_ref_path).exists(), f"Ref {ref_name} not in Flow project and upload_ref_path missing!"
        print(f"  [UPLOAD REF] Uploading {upload_ref_path} ...", flush=True)
        uploaded = False
        up_btn = page.locator('.cdk-overlay-container').get_by_role("button", name=re.compile(r"上传媒体|Upload media", re.I))
        if up_btn.count() > 0 and up_btn.first.is_visible():
            try:
                with page.expect_file_chooser(timeout=12000) as fc:
                    up_btn.first.click()
                fc.value.set_files(upload_ref_path)
                uploaded = True
            except Exception as e:
                print(f"  [UPLOAD WARN] {e}", flush=True)
        if not uploaded:
            finps = page.locator('input[type="file"]')
            finps.last.set_input_files(upload_ref_path)
        for _ in range(25):
            page.wait_for_timeout(1000)
            res = page.evaluate("""(fname) => {
                const opts = [...document.querySelectorAll('[role="option"]')];
                const t = opts.find(o => (o.innerText || '').includes(fname));
                if (t) { t.click(); return { clicked: true }; }
                if (opts.length === 0) return { closed: true };
                return { waiting: true };
            }""", ref_name)
            if res.get("clicked") or res.get("closed"):
                break

    page.wait_for_timeout(600)
    add_btn = page.locator('.cdk-overlay-container').get_by_role("button", name=re.compile(r"添加到提示|Add to prompt", re.I))
    if add_btn.count() > 0 and add_btn.first.is_visible():
        add_btn.first.click()
        page.wait_for_timeout(1000)
    if page.locator('.cdk-overlay-container [role="listbox"]').count() > 0:
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)


def run_image_jobs(project_id: str, jobs: list):
    url = f"https://flow.google.com/project/{project_id}"
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE_DIR,
            channel="chrome",
            headless=False,
            accept_downloads=True,
            args=["--disable-extensions", "--disable-blink-features=AutomationControlled"],
            viewport={"width": 1440, "height": 900},
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        for job in jobs:
            name = job["name"]
            out_path = Path(job["out"])
            prompt = job["prompt"]
            aspect = job.get("aspect", "16:9")
            ref_name = job.get("ref_name", "")
            upload_ref_path = job.get("upload_ref_path", "")
            needle = job.get("needle") or prompt[:26]

            if out_path.exists() and out_path.stat().st_size > 80_000:
                print(f"[SKIP] {name} already exists ({out_path.stat().st_size} bytes)", flush=True)
                continue

            success = False
            for attempt in range(1, 4):
                print(f"\n[FLOW-IMAGE] Generating {name} (attempt {attempt}/3, aspect={aspect}) | needle='{needle}' ...", flush=True)
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(3500)

                rm_cmd = page.locator('button[aria-label="移除命令"], button[aria-label*="Remove command" i]')
                if rm_cmd.count() and rm_cmd.first.is_visible():
                    rm_cmd.first.click()
                    page.wait_for_timeout(350)

                tb = page.locator('[role="textbox"][contenteditable="true"]').last
                tb.click()
                page.keyboard.press("Meta+A")
                page.keyboard.press("Backspace")
                tb.press_sequentially("/image", delay=35)
                page.wait_for_timeout(700)
                opt = page.get_by_role("option").filter(has_text="/image")
                if opt.count():
                    opt.first.click()
                else:
                    page.keyboard.press("Enter")
                page.wait_for_timeout(1000)

                configure_image_settings(page, aspect=aspect)

                refs = job.get("refs") or ([{"ref_name": ref_name, "upload_ref_path": upload_ref_path}] if ref_name else [])
                for r in refs:
                    attach_ref_image(page, r["ref_name"], r["upload_ref_path"])

                tb = page.locator('[role="textbox"][contenteditable="true"]').last
                tb.click()
                page.wait_for_timeout(200)
                page.keyboard.insert_text(prompt)
                page.wait_for_timeout(900)

                gen_btn = page.get_by_role("button", name=re.compile(r"开始生成|Generate", re.I))
                dispatched = False
                for _ in range(10):
                    if gen_btn.count() > 0 and gen_btn.last.is_enabled():
                        gen_btn.last.click()
                        dispatched = True
                        break
                    page.wait_for_timeout(400)
                assert dispatched, f"Generate button did not enable for {name}!"
                print(f"  -> Dispatched {name}, polling completion...", flush=True)

                page.wait_for_timeout(5000)
                t0 = time.time()
                last_ref = time.time()
                while time.time() - t0 < 140:
                    if "/chat/" in page.url:
                        bt = page.evaluate("() => document.body.innerText || ''")
                        idx = bt.rfind(needle)
                        if idx >= 0:
                            tail = bt[idx:idx+350]
                            if any(k in tail for k in ["生成失败", "图片已删除", "Failed to generate", "blocked"]):
                                print(f"  [WARN] {name} failed in chat: {tail[:120]}", flush=True)
                                break
                        page.goto(url, wait_until="domcontentloaded", timeout=60000)
                        page.wait_for_timeout(2800)

                    st = page.evaluate("""(needle) => {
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
                        const seen = new Set();
                        for (const el of document.querySelectorAll('img, button')) {
                            const tile = getTile(el);
                            if (!tile || seen.has(tile)) continue;
                            seen.add(tile);
                            const txt = tile.innerText || '';
                            if (!txt.includes(needle)) continue;
                            const hasVid = !!tile.querySelector('video') || txt.includes('play_circle');
                            if (hasVid) continue;
                            if (txt.includes('失败') || txt.includes('blocked')) return { failed: txt.slice(0, 180) };
                            const dl = [...tile.querySelectorAll('button')].find(b =>
                                !b.disabled && (
                                    (b.getAttribute('aria-label') || '') === '下载' ||
                                    /^download$/i.test((b.getAttribute('aria-label') || '')) ||
                                    (b.innerText || '').trim() === 'download'
                                )
                            );
                            const imgs = [...tile.querySelectorAll('img')].filter(i => i.naturalWidth > 200);
                            if (dl && imgs.length > 0) {
                                dl.setAttribute('data-target-img-dl', '1');
                                return { done: true, w: imgs[0].naturalWidth, h: imgs[0].naturalHeight };
                            }
                        }
                        return { waiting: true };
                    }""", needle)

                    if st.get("done"):
                        out_path.parent.mkdir(parents=True, exist_ok=True)
                        with page.expect_download(timeout=35000) as dl_info:
                            dl_loc = page.locator('button[data-target-img-dl="1"]').first
                            dl_loc.scroll_into_view_if_needed(timeout=5000)
                            dl_loc.click(force=True, timeout=5000)
                            page.wait_for_timeout(650)
                            mi = page.locator('[role="menuitem"]')
                            if mi.count() and mi.first.is_visible():
                                # Prefer highest resolution menuitem (4K or 2K) if listed
                                picked = False
                                for label in ["4K", "2K", "原始", "Original"]:
                                    cand = mi.filter(has_text=label)
                                    if cand.count() and cand.first.is_visible():
                                        cand.first.click()
                                        picked = True
                                        break
                                if not picked:
                                    mi.first.click()
                        dl_info.value.save_as(str(out_path))
                        page.evaluate("""() => document.querySelectorAll('[data-target-img-dl]').forEach(e => e.removeAttribute('data-target-img-dl'))""")
                        print(f"  [OK] Downloaded {name} -> {out_path} ({out_path.stat().st_size/1e6:.2f} MB)", flush=True)
                        success = True
                        break
                    if st.get("failed"):
                        print(f"  [WARN] {name} failed: {st['failed']}", flush=True)
                        break
                    if time.time() - last_ref >= 10:
                        page.goto(url, wait_until="domcontentloaded", timeout=60000)
                        page.wait_for_timeout(2600)
                        last_ref = time.time()
                    else:
                        page.wait_for_timeout(3000)

                if success:
                    break
            if not success:
                ctx.close()
                raise RuntimeError(f"Failed to generate image {name} after 3 attempts!")
        ctx.close()
    print("\n[FLOW-IMAGE] ALL IMAGE JOBS COMPLETED!", flush=True)


if __name__ == "__main__":
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    run_image_jobs(cfg["project_id"], cfg["jobs"])
