#!/usr/bin/env python3
"""Format Claude stream-json output into a clean, real-time human-readable monitor log."""
import json, sys

for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    try:
        ev = json.loads(raw)
    except Exception:
        print(raw, flush=True)
        continue

    etype = ev.get("type")
    if etype == "system" and ev.get("subtype") == "init":
        print(f"\n🚀 [Fable 5.2 High 已启动] model={ev.get('model')} | cwd={ev.get('cwd')}\n" + "=" * 72, flush=True)
    elif etype == "assistant":
        msg = ev.get("message", {})
        for block in msg.get("content", []):
            btype = block.get("type")
            if btype == "thinking":
                th = block.get("thinking", "").strip()
                if th:
                    print(f"\n🧠 [Fable 5.2 High 深度思考]\n{th}\n" + "-" * 60, flush=True)
            elif btype == "text":
                tx = block.get("text", "").strip()
                if tx:
                    print(f"\n💬 [Fable 5.2 High 决策输出]\n{tx}\n", flush=True)
            elif btype == "tool_use":
                name = block.get("name")
                inp = block.get("input", {})
                summary = json.dumps(inp, ensure_ascii=False)
                if len(summary) > 260:
                    summary = summary[:260] + " ..."
                print(f"🔧 [调用工具: {name}] {summary}", flush=True)
    elif etype == "result":
        cost = ev.get("total_cost_usd")
        dur = ev.get("duration_ms", 0) / 1000.0
        print("\n" + "=" * 72 + f"\n✅ [Fable 5.2 High 全部任务完成!] 耗时: {dur:.1f}s\n", flush=True)
