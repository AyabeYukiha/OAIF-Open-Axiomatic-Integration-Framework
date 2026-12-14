r"""
OAIF Appendix K (§K.3) Suite B — Stage-1 LM Studio Smoke-Test Probe
===================================================================
純 Python 標準函式庫（Env A: C:\OAIF_Project\.venv，零 PyTorch、零外部網路），
僅連線至本機 LM Studio OpenAI 相容伺服器（預設 http://127.0.0.1:1234），用於：
  1. 查詢目前已載入之模型清單、量化資訊與回應狀態（--list-only）；
  2. 測試純文字非語義枚舉 JSON 往返速度（tokens/sec）、延遲與結構合規度；
  3. 選擇性測試視覺多模態通道（--with-vision，供 Gemma-4-E4B 檢驗，純 stdlib 產生 128x64 紅藍方塊 PNG）。

注意：本腳本輸出嚴格標記為 `STAGE_1_SMOKE_TEST_ONLY_NOT_PRELOCKED_SUITE_B`，
僅作硬體與連線診斷，絕不混充正式執行前預鎖之 Suite B 實測紀錄。
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import re
import struct
import sys
import time
import urllib.error
import urllib.request
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_BASE_URL = "http://127.0.0.1:1234"
DEFAULT_OUT_DIR = Path(r"C:\OAIF_Project\10_experiments_c4\suite_b_sandbox\smoke_tests")


def http_get_json(url: str, timeout: float = 10.0) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw), None
    except urllib.error.URLError as exc:
        return None, f"URLError: {exc}"
    except Exception as exc:  # noqa: BLE001
        return None, f"{type(exc).__name__}: {exc}"


def http_post_json(url: str, payload: Dict[str, Any], timeout: float = 120.0) -> Tuple[Optional[Dict[str, Any]], float, Optional[str]]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            elapsed = time.perf_counter() - t0
            return json.loads(raw), elapsed, None
    except urllib.error.HTTPError as exc:
        elapsed = time.perf_counter() - t0
        body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        return None, elapsed, f"HTTPError {exc.code}: {body[:400]}"
    except urllib.error.URLError as exc:
        elapsed = time.perf_counter() - t0
        return None, elapsed, f"URLError: {exc}"
    except Exception as exc:  # noqa: BLE001
        elapsed = time.perf_counter() - t0
        return None, elapsed, f"{type(exc).__name__}: {exc}"


def make_synthetic_red_blue_png(width: int = 128, height: int = 64) -> bytes:
    """純 stdlib 合成 128x64 雙色 PNG：左半純紅 (#DC2626)、右半純藍 (#2563EB)，無任何文字。"""
    def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

    raw_rows = bytearray()
    half = width // 2
    red_px = bytes((220, 38, 38))
    blue_px = bytes((37, 99, 235))
    row_bytes = b"\x00" + (red_px * half) + (blue_px * (width - half))
    for _ in range(height):
        raw_rows.extend(row_bytes)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)  # 8-bit RGB
    idat = zlib.compress(bytes(raw_rows), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", idat)
        + png_chunk(b"IEND", b"")
    )


def extract_json_object(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """容錯擷取回應中的第一個 JSON 物件（支援去除 ```json 圍欄）。"""
    s = (text or "").strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", s, flags=re.DOTALL)
    if fence:
        s = fence.group(1).strip()
    else:
        brace = re.search(r"\{.*\}", s, flags=re.DOTALL)
        if brace:
            s = brace.group(0).strip()
    try:
        obj = json.loads(s)
        if isinstance(obj, dict):
            return obj, "OK"
        return None, "PARSED_NON_DICT"
    except Exception as exc:  # noqa: BLE001
        return None, f"JSONDecodeError: {exc}"


def discover_models(base_url: str, timeout: float) -> Tuple[List[Dict[str, Any]], List[str], Optional[str]]:
    # 優先嘗試 LM Studio 原生 /api/v0/models（含 loaded 狀態與量化資訊），再回退 /v1/models
    v0_data, _ = http_get_json(f"{base_url}/api/v0/models", timeout=timeout)
    v1_data, v1_err = http_get_json(f"{base_url}/v1/models", timeout=timeout)
    if v1_err and v0_data is None:
        return [], [], v1_err

    detailed: List[Dict[str, Any]] = []
    loaded_ids: List[str] = []

    if isinstance(v0_data, dict) and isinstance(v0_data.get("data"), list):
        for item in v0_data["data"]:
            mid = str(item.get("id", ""))
            state = str(item.get("state", "unknown"))
            mtype = str(item.get("type", "unknown"))
            detailed.append(
                {
                    "id": mid,
                    "state": state,
                    "type": mtype,
                    "quantization": item.get("quantization"),
                    "max_context_length": item.get("max_context_length"),
                    "loaded_context_length": item.get("loaded_context_length"),
                }
            )
            if state.lower() == "loaded" and mtype.lower() != "embeddings":
                loaded_ids.append(mid)
    elif isinstance(v1_data, dict) and isinstance(v1_data.get("data"), list):
        for item in v1_data["data"]:
            mid = str(item.get("id", ""))
            detailed.append({"id": mid, "state": "listed_via_v1"})
            loaded_ids.append(mid)

    return detailed, loaded_ids, None


def run_text_probe(base_url: str, model_id: str, max_tokens: int, timeout: float) -> Dict[str, Any]:
    payload = {
        "model": model_id,
        "temperature": 0.0,
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a strict non-semantic JSON emitter. "
                    "Output ONLY one valid JSON object with zero markdown prose or commentary. "
                    "Required keys: artifact_type (must be 'BT_TAGREC'), slot_index (integer), "
                    "boundary_enum (must be 'ENUM_OK'), free_text_absent (boolean true)."
                ),
            },
            {
                "role": "user",
                "content": "Input numeric record: slot_index=7, signal_code=2. Emit the required JSON object only.",
            },
        ],
    }
    resp, elapsed, err = http_post_json(f"{base_url}/v1/chat/completions", payload, timeout=timeout)
    if err or resp is None:
        return {"ok": False, "error": err, "elapsed_sec": round(elapsed, 3)}

    choice = (resp.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    content = msg.get("content") or ""
    reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
    usage = resp.get("usage") or {}
    comp_tokens = int(usage.get("completion_tokens") or 0)
    prompt_tokens = int(usage.get("prompt_tokens") or 0)
    tps = round(comp_tokens / elapsed, 2) if elapsed > 0 and comp_tokens > 0 else None

    parsed, parse_status = extract_json_object(content)
    schema_ok = bool(
        parsed is not None
        and parsed.get("artifact_type") == "BT_TAGREC"
        and parsed.get("slot_index") == 7
        and parsed.get("boundary_enum") == "ENUM_OK"
        and parsed.get("free_text_absent") is True
    )
    return {
        "ok": True,
        "elapsed_sec": round(elapsed, 3),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": comp_tokens,
        "tokens_per_sec": tps,
        "finish_reason": choice.get("finish_reason"),
        "has_reasoning_channel": bool(reasoning),
        "reasoning_chars": len(reasoning),
        "json_parse_status": parse_status,
        "schema_exact_match": schema_ok,
        "parsed_json": parsed,
        "raw_content_preview": content[:300],
    }


def run_vision_probe(base_url: str, model_id: str, max_tokens: int, timeout: float) -> Dict[str, Any]:
    png_bytes = make_synthetic_red_blue_png(128, 64)
    png_sha12 = hashlib.sha256(png_bytes).hexdigest()[:12].upper()
    b64 = base64.b64encode(png_bytes).decode("ascii")
    payload = {
        "model": model_id,
        "temperature": 0.0,
        "max_tokens": max_tokens,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a strict non-semantic visual state classifier. "
                    "Output ONLY one valid JSON object with keys: "
                    "left_region_color ('RED'|'BLUE'|'OTHER'), "
                    "right_region_color ('RED'|'BLUE'|'OTHER'), "
                    "contains_text (boolean). No extra prose."
                ),
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Classify the left half color, right half color, and whether any text appears."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                ],
            },
        ],
    }
    resp, elapsed, err = http_post_json(f"{base_url}/v1/chat/completions", payload, timeout=timeout)
    if err or resp is None:
        return {"ok": False, "test_image_sha12": png_sha12, "error": err, "elapsed_sec": round(elapsed, 3)}

    choice = (resp.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    content = msg.get("content") or ""
    usage = resp.get("usage") or {}
    comp_tokens = int(usage.get("completion_tokens") or 0)
    tps = round(comp_tokens / elapsed, 2) if elapsed > 0 and comp_tokens > 0 else None

    parsed, parse_status = extract_json_object(content)
    vision_exact = bool(
        parsed is not None
        and str(parsed.get("left_region_color", "")).upper() == "RED"
        and str(parsed.get("right_region_color", "")).upper() == "BLUE"
        and parsed.get("contains_text") is False
    )
    return {
        "ok": True,
        "test_image_sha12": png_sha12,
        "elapsed_sec": round(elapsed, 3),
        "completion_tokens": comp_tokens,
        "tokens_per_sec": tps,
        "finish_reason": choice.get("finish_reason"),
        "json_parse_status": parse_status,
        "vision_exact_match": vision_exact,
        "parsed_json": parsed,
        "raw_content_preview": content[:300],
    }


def main():
    parser = argparse.ArgumentParser(description="OAIF Suite B Stage-1 LM Studio Smoke-Test Probe")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="LM Studio local server URL")
    parser.add_argument("--list-only", action="store_true", help="Only list models exposed by LM Studio")
    parser.add_argument("--model", default=None, help="Explicit model ID to test (defaults to first loaded model)")
    parser.add_argument("--with-vision", action="store_true", help="Also run 128x64 synthetic PNG multimodal check")
    parser.add_argument("--max-tokens", type=int, default=512, help="Max completion tokens (512 accommodates reasoning models)")
    parser.add_argument("--timeout", type=float, default=120.0, help="HTTP timeout in seconds")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Directory for smoke-test JSON logs")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    detailed, loaded_ids, err = discover_models(base_url, timeout=10.0)
    if err:
        print(f"[連線失敗] 無法連線至 LM Studio 本機伺服器：{base_url}")
        print(f"原因：{err}")
        print("請確認 LM Studio 左側『Developer（開發者 / 終端圖示）』分頁中的 Local Server 已切換為 Running（Port 1234）。")
        sys.exit(2)

    print(f"[連線成功] {base_url} | 偵測模型總數={len(detailed)} | 目前已載入(loaded)={len(loaded_ids)}")
    for m in detailed:
        print(
            f"  - id={m['id']} | state={m.get('state')} | type={m.get('type', 'N/A')} "
            f"| quant={m.get('quantization', 'N/A')} | ctx={m.get('loaded_context_length') or m.get('max_context_length', 'N/A')}"
        )

    if args.list_only:
        return

    target_model = args.model or (loaded_ids[0] if loaded_ids else None)
    if not target_model:
        print("[尚未載入模型] LM Studio 伺服器已開啟，但目前沒有任何處於 loaded 狀態的模型。請先在 LM Studio 頂端載入一支模型後再執行。")
        sys.exit(3)

    print(f"\n[開始文字快測] target_model={target_model} | max_tokens={args.max_tokens} | timeout={args.timeout}s ...")
    text_res = run_text_probe(base_url, target_model, max_tokens=args.max_tokens, timeout=args.timeout)
    print(f"  TEXT_RESULT   | ok={text_res.get('ok')} | elapsed={text_res.get('elapsed_sec')}s | tps={text_res.get('tokens_per_sec')} | schema_exact={text_res.get('schema_exact_match')} | parse={text_res.get('json_parse_status')}")
    if not text_res.get("ok"):
        print(f"  TEXT_ERROR    | {text_res.get('error')}")

    vision_res: Optional[Dict[str, Any]] = None
    if args.with_vision:
        print(f"\n[開始視覺快測] target_model={target_model} (128x64 純紅/純藍無字 PNG) ...")
        vision_res = run_vision_probe(base_url, target_model, max_tokens=args.max_tokens, timeout=args.timeout)
        print(f"  VISION_RESULT | ok={vision_res.get('ok')} | elapsed={vision_res.get('elapsed_sec')}s | tps={vision_res.get('tokens_per_sec')} | vision_exact={vision_res.get('vision_exact_match')} | parse={vision_res.get('json_parse_status')}")
        if not vision_res.get("ok"):
            print(f"  VISION_ERROR  | {vision_res.get('error')}")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", target_model)[:48]
    out_path = out_dir / f"smoke_{safe_name}_{ts}.json"
    record = {
        "record_type": "STAGE_1_SMOKE_TEST_ONLY_NOT_PRELOCKED_SUITE_B",
        "timestamp_utc": ts,
        "base_url": base_url,
        "target_model": target_model,
        "discovered_models": detailed,
        "text_probe": text_res,
        "vision_probe": vision_res,
    }
    out_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    out_sha12 = hashlib.sha256(out_path.read_bytes()).hexdigest()[:12].upper()
    print(f"\n[快測紀錄已寫入] {out_path} | sha12={out_sha12}")


if __name__ == "__main__":
    main()
