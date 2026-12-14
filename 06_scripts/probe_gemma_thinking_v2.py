r"""
Diagnostic Probe for google/gemma-4-e4b Thinking Controls & Symmetric Budget
==========================================================================
僅測 1 題 Axis 3A (V3A_01) 與 1 題 Axis 2 (SYS_G01)，確認 LM Studio 0.4.31
對 google/gemma-4-e4b 的思考通道關閉參數或對稱 max_tokens 實際耗時與解析結果。
絕不更動 suite_b_calls_ledger.jsonl (v1) 或任何正典檔。
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from run_suite_b_lmstudio import DEFAULT_LOCK, extract_json_object, verify_prelock_integrity  # noqa: E402


BASE_URL = "http://127.0.0.1:1234/v1/chat/completions"
MODEL_ID = "google/gemma-4-e4b"


def call_once(label: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE_URL, data=data, headers={"Content-Type": "application/json"}, method="POST")
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            body = json.loads(resp.read().decode("utf-8", errors="replace"))
        el = round(time.perf_counter() - t0, 2)
        ch = (body.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        content = msg.get("content") or ""
        reas = msg.get("reasoning_content") or msg.get("reasoning") or ""
        usage = body.get("usage") or {}
        ctok = usage.get("completion_tokens", 0)
        parsed, pstat = extract_json_object(content)
        print(
            f"[{label}] ok=True | {el}s | finish={ch.get('finish_reason')} | ctok={ctok} "
            f"| rchars={len(reas)} | content_len={len(content)} | parse={pstat} | parsed={parsed}",
            flush=True,
        )
        return {"ok": True, "rchars": len(reas), "parse": pstat, "finish": ch.get("finish_reason")}
    except urllib.error.HTTPError as exc:
        el = round(time.perf_counter() - t0, 2)
        ebody = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        print(f"[{label}] HTTPError {exc.code} ({el}s): {ebody[:220]}", flush=True)
        return {"ok": False}
    except Exception as exc:  # noqa: BLE001
        el = round(time.perf_counter() - t0, 2)
        print(f"[{label}] ERR ({el}s): {type(exc).__name__}: {exc}", flush=True)
        return {"ok": False}


def main():
    # 5 秒快速預檢本機埠是否可達
    try:
        with urllib.request.urlopen("http://127.0.0.1:1234/v1/models", timeout=5) as r:
            r.read()
    except Exception as exc:  # noqa: BLE001
        print(f"[PREFLIGHT_FAIL] 無法連線 http://127.0.0.1:1234: {type(exc).__name__}: {exc}", flush=True)
        raise SystemExit(2)

    _, ds = verify_prelock_integrity(DEFAULT_LOCK)
    prompts = ds["prompts"]
    v1 = ds["axis3_diversity_ucci"]["axis3a_vignettes"][0]
    g1 = ds["axis2_iie_roundtrip"][0]

    msg_3a = [
        {"role": "system", "content": prompts["axis3a_audit_system"]},
        {"role": "user", "content": f"vid={v1['vid']}\n{v1['text']}"},
    ]
    msg_2e = [
        {"role": "system", "content": prompts["axis2_encode_iie_system"]},
        {"role": "user", "content": f"Compact system: {g1['tier0_compact']}"},
    ]

    # 專測 LM Studio 0.4.31 確認支援之頂層參數 reasoning_effort="none"
    r1 = call_once("T1_effort_none_3A", {
        "model": MODEL_ID, "temperature": 0.0, "max_tokens": 1024,
        "reasoning_effort": "none",
        "messages": msg_3a,
    })
    call_once("T2_effort_none_AX2E", {
        "model": MODEL_ID, "temperature": 0.0, "max_tokens": 1024,
        "reasoning_effort": "none",
        "messages": msg_2e,
    })


if __name__ == "__main__":
    main()
