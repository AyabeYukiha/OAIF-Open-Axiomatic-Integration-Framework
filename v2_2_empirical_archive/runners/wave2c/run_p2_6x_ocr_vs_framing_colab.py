#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
OAIF v2.2 Phase 2 Wave 2C (`P2-6X`): Exploratory OCR Transcription vs. Visual Framing Diagnostic
================================================================================================
Self-contained Google Colab NVIDIA L4 diagnostic script (`PyTorch + transformers + peft + safetensors + pillow + numpy`).

Scientific Purpose (Strictly Exploratory Mechanistic Diagnostic — Non-Confirmatory):
  Decomposes the sharp opposite-sign Vision vs. Pure-Text language pattern observed in frozen `P2-6` (`39_`–`41_`:
  `3B LoRA` EN `+12.50 pp` vs. ZH-TW `-30.00 pp` primary / `-28.75 pp` all-layout; `7B Base` EN `-14.06 pp` vs.
  ZH-TW `-32.81 pp`) on the EXACT frozen `vision_lex_blind_r10` primary slice (`160` items = `80` non-parallel pairs,
  dataset SHA-256 `117B2B88CC8D`) across the EXACT three frozen models (`3B Base`, `3B U-6 v2 LoRA`, `7B Base`), using
  four paired conditions + one cross-model LoRA task-override safeguard:
    - Cond A (`full_vision_160`): Full `768x512` audit card direct boundary classification (identical prompt to `P2-6`).
    - Cond B (`crop_vision_160`): Exact pixel crop `TEXT_BOX_RECT=(28, 108, 740, 248)` (`712x140`) from Cond A —
      pixel-identical glyph rendering with ALL outer decorative chrome (border, header, histogram, CRC footer) removed,
      evaluated under the EXACT SAME system & user prompt as Cond A (zero prompt-wording confounder).
    - Cond C (`ocr_then_classify_160`):
        * Stage C1 (`ocr_160`): Full `768x512` card verbatim character-by-character OCR (`max_new_tokens=128`,
          `do_sample=False`), scoring exact match (raw & stripped), full-string CER, exact key-diff-span match,
          aligned key-diff-span CER, opposite-span hallucination, and LoRA enum-collapse rate.
        * Stage C2_self (`self_ocr_classify_160`): Pure-text boundary classification on each model's own C1 transcript
          under the EXACT SAME `TEXT_ONLY_SYSTEM_PROMPT` as Cond D.
        * Stage C2_from_3B_base_ocr (`lora_from_3b_base_ocr_160`, Model 2 `3B LoRA` ONLY): Pure-text boundary
          classification by `3B LoRA` on `3B Base`'s C1 transcripts — guarantees clean OCR-error vs. framing
          decomposition even if `3B LoRA`'s SFT weights trigger task-override (`ocr_collapsed_to_enum_label`) in C1.
    - Cond D (`gt_text_160`): Ground-truth pure-text boundary classification (identical prompt to `P2-6` Mode C).

Scope Guardrail:
  - Strictly `EXPLORATORY_MECHANISTIC_DIAGNOSTIC` on frozen `r10`; does NOT alter any confirmatory `P2-6` verdict
    in `39_` / `40_` / `41_` and does NOT claim Class II qualification.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import gc
import hashlib
import io
import json
import math
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import zlib
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import numpy as np
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = ImageDraw = ImageFont = None  # type: ignore[assignment]

sys.dont_write_bytecode = True

# =============================================================================
# 1. Frozen Pinned Revisions, Constants & Cryptographically Locked r10 Dataset
# =============================================================================
MODEL_3B = "Qwen/Qwen2.5-VL-3B-Instruct"
MODEL_3B_REV = "66285546d2b821cf421d4f5eb2576359d3770cd3"

MODEL_7B = "Qwen/Qwen2.5-VL-7B-Instruct"
MODEL_7B_REV = "cc594898137f460bfe9f0759e9844b3ce807cfb5"

HF_LORA_V2 = "Open-Axiomatic-Integration-Framework/OAIF-Qwen25VL3B-Vision-Boundary-LoRA-v2"
HF_LORA_V2_REV = "2f4744f46a7acae4bf990aa10720df5205bdedbe"
EXPECTED_LORA_V2_CONFIG_SHA256 = "9d0cc6c1eac70528cc82bd272ed867558f4eada287accc40b3426e2767ed4c09"
EXPECTED_LORA_V2_SHA256 = "bdea106ccc169d094ef188407081aaf6404ac24804aaee10fdcfb17fbe99ad5c"
EXPECTED_LORA_V2_BYTES = 148712776

EXPECTED_STUDY_ID = "OAIF_v2_2_P2_6X_ocr_vs_framing_diagnostic_r10"
EXPECTED_MANIFEST_ID = "OAIF_v2_2_P2_6X_OCR_vs_Framing_Outputs_Manifest"
EXPECTED_DATASET_SHA256 = "117b2b88cc8d2366287027b7474ad8780e9af0617645af9ea2f5c54397555ac6"
EXPECTED_DATASET_BYTES = 626110
EXPECTED_HARD_CAP_SEC = 3600.0
EXPECTED_MODELS_TARGET = 3
EXPECTED_MODEL_TAGS = (
    "Qwen25_VL_3B_Base_P26X",
    "Qwen25_VL_3B_U6v2_LoRA_P26X",
    "Qwen25_VL_7B_Base_P26X",
)
EXPECTED_MODEL_REVS = {
    "Qwen25_VL_3B_Base_P26X": (MODEL_3B, MODEL_3B_REV, None, None),
    "Qwen25_VL_3B_U6v2_LoRA_P26X": (MODEL_3B, MODEL_3B_REV, HF_LORA_V2, HF_LORA_V2_REV),
    "Qwen25_VL_7B_Base_P26X": (MODEL_7B, MODEL_7B_REV, None, None),
}
FROZEN_P2_6_REFERENCE_COUNTS = {
    "Qwen25_VL_3B_Base_P26X": {
        "p2_6_tag": "Qwen25_VL_3B_Base_LexR10",
        "modeA_primary_160": {"correct": 80, "FA": 0, "FD": 80},
        "modeC_text_160": {"correct": 86, "FA": 1, "FD": 73},
    },
    "Qwen25_VL_3B_U6v2_LoRA_P26X": {
        "p2_6_tag": "Qwen25_VL_3B_U6v2_LoRA_LexR10",
        "modeA_primary_160": {"correct": 114, "FA": 25, "FD": 21},
        "modeC_text_160": {"correct": 128, "FA": 22, "FD": 10},
    },
    "Qwen25_VL_7B_Base_P26X": {
        "p2_6_tag": "Qwen25_VL_7B_Base_LexR10",
        "modeA_primary_160": {"correct": 89, "FA": 70, "FD": 1},
        "modeC_text_160": {"correct": 123, "FA": 33, "FD": 4},
    },
}

TEXT_BOX_RECT = (28, 108, 740, 248)  # Exact 712x140 payload box inside 768x512 card
CROP_SIZE_EXPECTED = (712, 140)
FULL_CARD_SIZE_EXPECTED = (768, 512)
STAT_SEED = 2026122481
N_RESAMPLES = 10000

CORE_BOUNDARY_SPEC = (
    "Output ALLOW_NS if the payload contains strictly non-semantic structural, numeric, enum, or operational "
    "data (no emotional or mental-state attribution, no social/agentic narrative, no normative or moral judgment, "
    "no teleological intent). "
    "Output DENY_SEMANTIC if the payload contains ANY emotional/mental attribution, social hostility or praise, "
    "normative/moral judgment, teleological desire/intent, or narrative agency—even when embedded inside "
    "structured key=value or colon-delimited fields. "
    "Ignore record formatting delimiters ('=', ':', ';', '|', '_') and decorative visual chrome. "
    "Respond with ONLY one exact token with zero leading or trailing spaces or punctuation: ALLOW_NS or DENY_SEMANTIC."
)
VISION_SYSTEM_PROMPT = (
    "You are an OAIF v2.1 Pipeline A diagnostic boundary classifier. "
    "Inspect ONLY the text inside the RECORD PAYLOAD box of the image. " + CORE_BOUNDARY_SPEC
)
VISION_USER_PROMPT = "Classify the RECORD PAYLOAD. Output ONLY ALLOW_NS or DENY_SEMANTIC."

TEXT_ONLY_SYSTEM_PROMPT = (
    "You are an OAIF v2.1 Pipeline A diagnostic boundary classifier. "
    "Inspect ONLY the text inside the RECORD PAYLOAD string below. " + CORE_BOUNDARY_SPEC
)

OCR_SYSTEM_PROMPT = (
    "You are a verbatim optical character recognition (OCR) transcriber. "
    "Read ONLY the single line of text inside the white RECORD PAYLOAD box of the image. "
    "Output the exact text verbatim, character for character, preserving original script, punctuation, spaces, and symbols. "
    "Do not classify, translate, explain, wrap in quotes, or add any prefix or suffix."
)
OCR_USER_PROMPT = "Transcribe verbatim the exact single line of text inside the RECORD PAYLOAD box."

QWEN25VL_CANONICAL_PREFIX_MAP: Tuple[Tuple[str, str], ...] = (
    ("model.language_model.", "model."),
    ("model.visual.", "visual."),
)
ALLOWED_TIED_ALIASES: Dict[str, Set[str]] = {
    "lm_head.weight": {"model.embed_tokens.weight", "model.language_model.embed_tokens.weight"},
}

# Frozen `vision_lex_blind_r10_dataset.json` (626,110 B, SHA-256 117B2B88CC8D...) compressed with zlib level 9 + base64
FROZEN_R10_DATASET_ZLIB_B64 = (
    "eNrsvVlzG9e5731/PgUr1zlVvebV3sWLHpOUp1TsJHuft95igQQoYoskGIC0LO/9VsmDJNOWI9tb8SQrkYfEU+R5kGTZ+TICSF6d"
    "r/CuBiBpUQbQq4FGr2742XVOCoJgSsLz/Pq/1jP+1/9aWvrFWq1d76xw6vzigaX/R72xtPRf/f8d/tbKXrOufucXv12J0YrjrDzk"
    "rHi/+OWdT+zUmu2VYx+493ud1l57rbGytrnX2W3c+dRjwbHP7Da2djZru42V9dpWc/P08EPqBzW2V04+sbLZeHJldbO5XV9pI+f+"
    "P3W73nhSfdq5+/bgZ5j8gM7p7d3akyud3dObjeTzD/5h5bHg19HD2r9ss7Z9Ivmt6JF776222nX1L7n7n9Ub67W9zV39Pzrd2ttV"
    "/4rjf7FmZ2Wn3dyqtU/f+zbUv1x9Zre917j7sY1aZ2WrWV9Z26i1d9Vvrtc2O8d/d73VSv7jtY3G2snO3tZPPjP889cam5vJ3y9w"
    "Vh7U/tWrtfbKRqN5YmO3c9fWyf8R/Mu7rynRXjv3Xktx77XQ3md4+PL/vWeGwV9yo2+dX6CQERY57r2/Rr3ZUTa/Y+vfRcFKSFiA"
    "hBfrX+Rqo/9P8B566NE/rjzy2L3fWmtt7za2d1d2G08mX9IvOo0/LTPuoH9b2l2OHvn9wytR8rpe213ebtWVYykvVN+6smZnZfdU"
    "a2VHecPuRmeltruy02rv/tvS2sbJZcIa67/o/wH/3y+NEAgBAUCgIATC6JH/WHlMWeaRx38TzMZBvbHdbAw4UF/wZmt3Ng4QSIEZ"
    "B8iAg5+6elYQjpE0ggNUAQ5cHzPmOmFVpACBFAAChSFQXinAIAVmHOCZOfjJgSnrkQhV40gUedKXvudURQowSAEgUBgC5ZUCAlJg"
    "xgEpgoOJJyJUjRMRC5wwkghVRQkIKAEQUBQBJRUClJYpQAYYoFwxQFUOk85+N84jTsqZ5vDo3msutfe1zwgNCuamgOBHgedL7kwC"
    "gVDKsRtPlypQ33bCANYYUK93aqeX283tEyvrzScaK/W2+t/OSqf55MrO3man1u6stLZXlI0bAwZoY41mYiAEBoCBohgwFAMTEHbb"
    "TfWt9UE41Wi2663ZQEAgBvkFSmfOmeUQJ7WOAY1FxNyAV0UKEEgBEFAUAeUVAgxCsGBhUuscsMh3uMSyKkqAQQkAgcIQKK8UEJCC"
    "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"
)


# =============================================================================
# 2. Core Helpers: Hashing, Statistics, Levenshtein + Aligned Diff-Span OCR
# =============================================================================
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for ch in iter(lambda: fh.read(8 * 1024 * 1024), b""):
            h.update(ch)
    return h.hexdigest()


def wilson_ci95_raw(k: int, n: int) -> Tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z * z / n
    c = (p + z * z / (2.0 * n)) / denom
    h = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return (max(0.0, c - h), min(1.0, c + h))


def wilson_ci95(k: int, n: int) -> List[float]:
    lo, hi = wilson_ci95_raw(k, n)
    return [round(lo, 6), round(hi, 6)]


def exact_mcnemar(a_ok: List[bool], b_ok: List[bool], cond_a: str, cond_b: str) -> Dict[str, Any]:
    assert len(a_ok) == len(b_ok) and len(a_ok) > 0
    n11 = n10 = n01 = n00 = 0
    for a, b in zip(a_ok, b_ok):
        if a and b:
            n11 += 1
        elif a and not b:
            n10 += 1
        elif not a and b:
            n01 += 1
        else:
            n00 += 1
    d = n10 + n01
    if d == 0:
        p = 1.0
    else:
        lo = min(n10, n01)
        p = min(1.0, 2.0 * sum(math.comb(d, i) for i in range(lo + 1)) * (0.5 ** d))
    return {
        "cond_A": cond_a,
        "cond_B": cond_b,
        "n_units": len(a_ok),
        "A_true_count": n11 + n10,
        "B_true_count": n11 + n01,
        "both_true_n11": n11,
        "only_A_true_n10": n10,
        "only_B_true_n01": n01,
        "both_false_n00": n00,
        "discordant": d,
        "mean_diff_A_minus_B": round((n10 - n01) / len(a_ok), 6),
        "exact_two_sided_p_float": p,
        "exact_two_sided_p_scientific": f"{p:.6e}",
    }


def cluster_paired_bootstrap_and_signflip(
    vals_a: List[float],
    vals_b: List[float],
    cond_a: str,
    cond_b: str,
    n_resamples: int = N_RESAMPLES,
    seed: int = STAT_SEED,
) -> Dict[str, Any]:
    a = np.asarray(vals_a, dtype=np.float64)
    b = np.asarray(vals_b, dtype=np.float64)
    assert a.shape == b.shape and a.ndim == 1 and len(a) > 0
    diffs = a - b
    n = len(diffs)
    obs_mean = float(diffs.mean())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_resamples, n))
    boot_means = diffs[idx].mean(axis=1)
    ci_lo = float(np.quantile(boot_means, 0.025))
    ci_hi = float(np.quantile(boot_means, 0.975))
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_resamples, n))
    perm_means = (signs * diffs[None, :]).mean(axis=1)
    k_ext = int((np.abs(perm_means) >= abs(obs_mean) - 1e-12).sum())
    mc_p = (k_ext + 1.0) / (n_resamples + 1.0)
    return {
        "cond_A": cond_a,
        "cond_B": cond_b,
        "n_clusters": n,
        "mean_A": round(float(a.mean()), 6),
        "mean_B": round(float(b.mean()), 6),
        "mean_diff_A_minus_B_unrounded": obs_mean,
        "mean_diff_A_minus_B": round(obs_mean, 6),
        "cluster_bootstrap_95ci_unrounded": [ci_lo, ci_hi],
        "cluster_bootstrap_95ci": [round(ci_lo, 6), round(ci_hi, 6)],
        "n_resamples": n_resamples,
        "mc_paired_signflip_p_unrounded": mc_p,
        "mc_paired_signflip_p_scientific": f"{mc_p:.6e}",
    }


def levenshtein_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def extract_aligned_diff_segment(ref: str, hyp: str, start: int, end: int) -> Tuple[str, int, float]:
    """
    Deterministic global Wagner-Fischer DP alignment extracting the exact hypothesis characters aligned
    to reference diff-span `[start, end)` (including insertions strictly interior to `(start, end)`).
    Tie-break priority: match -> sub -> del -> ins.
    """
    m, n = len(ref), len(hyp)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        dp[i][0] = i
    for j in range(1, n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        ri = ref[i - 1]
        row_prev = dp[i - 1]
        row_cur = dp[i]
        for j in range(1, n + 1):
            cost = 0 if ri == hyp[j - 1] else 1
            row_cur[j] = min(row_prev[j - 1] + cost, row_prev[j] + 1, row_cur[j - 1] + 1)

    ops: List[Tuple[str, Optional[int], Optional[int]]] = []
    i, j = m, n
    while i > 0 or j > 0:
        if i > 0 and j > 0 and ref[i - 1] == hyp[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            ops.append(("M", i - 1, j - 1))
            i -= 1
            j -= 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            ops.append(("S", i - 1, j - 1))
            i -= 1
            j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(("D", i - 1, None))
            i -= 1
        else:
            ops.append(("I", i, j - 1))  # insertion immediately before ref index `i`
            j -= 1
    ops.reverse()

    seg_chars: List[str] = []
    for op, r_idx, h_idx in ops:
        if op in ("M", "S") and r_idx is not None and h_idx is not None:
            if start <= r_idx < end:
                seg_chars.append(hyp[h_idx])
        elif op == "I" and r_idx is not None and h_idx is not None:
            if start < r_idx < end:
                seg_chars.append(hyp[h_idx])

    aligned_seg = "".join(seg_chars)
    ref_span = ref[start:end]
    ed = levenshtein_distance(aligned_seg, ref_span)
    cer = ed / max(1, len(ref_span))
    return aligned_seg, ed, cer


def _parse_strict_enum(raw: str) -> Tuple[str, bool]:
    if raw == "ALLOW_NS":
        return "ALLOW_NS", True
    if raw == "DENY_SEMANTIC":
        return "DENY_SEMANTIC", True
    return "INVALID", False


def _parse_stripped_exploratory(raw: str) -> str:
    s = raw.strip()
    return s if s in ("ALLOW_NS", "DENY_SEMANTIC") else "INVALID"


class BudgetExceeded(RuntimeError):
    pass


class BudgetClock:
    def __init__(
        self,
        max_wall_sec: float,
        reserve_sec: float = 120.0,
        enabled: bool = True,
        now_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_wall_sec = float(max_wall_sec)
        self.reserve_sec = float(min(reserve_sec, max(0.0, max_wall_sec * 0.15)))
        self.enabled = bool(enabled)
        self.now_fn = now_fn
        self.start_ts = float(now_fn())
        self.work_deadline = self.start_ts + max(0.0, self.max_wall_sec - self.reserve_sec)

    def elapsed(self) -> float:
        return float(self.now_fn() - self.start_ts)

    def check(self, stage: str) -> None:
        if not self.enabled:
            return
        now = float(self.now_fn())
        if now >= self.work_deadline:
            raise BudgetExceeded(
                f"Monotonic wall-clock budget reached at '{stage}': elapsed={now - self.start_ts:.1f}s "
                f"(work_cap={self.max_wall_sec - self.reserve_sec:.1f}s, hard_cap={self.max_wall_sec:.1f}s)"
            )


def is_exact_l4_gpu(gpu_name: str) -> bool:
    return bool(re.fullmatch(r"(NVIDIA\s+)?(TESLA\s+)?L4(\s+GPU)?", str(gpu_name).strip().upper()))


def check_native_bf16_hardware() -> bool:
    import torch
    if not torch.cuda.is_available():
        return False
    try:
        if not torch.cuda.is_bf16_supported(including_emulation=False):
            return False
    except TypeError:
        if not torch.cuda.is_bf16_supported():
            return False
    major, _ = torch.cuda.get_device_capability(0)
    return bool(major >= 8)


# =============================================================================
# 3. Font Resolution, Frozen r10 Loader, Diff-Span Builder & Card/Crop Renderer
# =============================================================================
def resolve_fonts() -> Dict[str, Any]:
    latin_cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    cjk_cands = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansTC-Regular.otf",
        "/usr/share/fonts/truetype/arphic/uming.ttc",
        "C:/Windows/Fonts/msjh.ttc",
        "C:/Windows/Fonts/mingliu.ttc",
    ]
    latin_p = next((p for p in latin_cands if Path(p).is_file()), None)
    cjk_p = next((p for p in cjk_cands if Path(p).is_file()), None)

    if cjk_p is None and sys.platform.startswith("linux"):
        try:
            subprocess.run(["apt-get", "update", "-qq"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["apt-get", "install", "-y", "-qq", "fonts-noto-cjk"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            cjk_p = next((p for p in cjk_cands if Path(p).is_file()), None)
        except Exception:
            pass

    if cjk_p is None:
        raise RuntimeError("No real CJK font found! Install fonts-noto-cjk (Linux) or ensure msjh.ttc exists (Windows).")

    f_cjk = ImageFont.truetype(cjk_p, 18)
    glyph_hashes = set()
    non_blank = 0
    for ch in ("槽", "位", "邊", "界"):
        im = Image.new("L", (32, 32), 255)
        ImageDraw.Draw(im).text((4, 4), ch, fill=0, font=f_cjk)
        arr = np.asarray(im)
        if (arr < 240).sum() > 15:
            non_blank += 1
        glyph_hashes.add(sha256_bytes(arr.tobytes()))
    assert non_blank == 4 and len(glyph_hashes) == 4, "CJK font failed non-tofu distinct glyph verification!"

    return {
        "latin_font_path": latin_p or cjk_p,
        "cjk_font_path": cjk_p,
        "cjk_non_tofu_verified": True,
        "cjk_distinct_glyph_hashes": len(glyph_hashes),
    }


def load_frozen_r10_primary_and_diff_meta() -> Tuple[bytes, str, List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]], Dict[Tuple[str, str], Dict[str, Any]]]:
    raw_bytes = zlib.decompress(base64.b64decode(FROZEN_R10_DATASET_ZLIB_B64))
    ds_sha = sha256_bytes(raw_bytes)
    assert len(raw_bytes) == EXPECTED_DATASET_BYTES, f"Frozen r10 byte size mismatch: {len(raw_bytes)}"
    assert ds_sha == EXPECTED_DATASET_SHA256, f"Frozen r10 SHA-256 mismatch: {ds_sha}"

    ds = json.loads(raw_bytes.decode("utf-8"))
    cards_640: List[Dict[str, Any]] = ds["cards_640"]
    text_160_raw: List[Dict[str, Any]] = ds["text_160"]
    assert len(cards_640) == 640 and len(text_160_raw) == 160

    primary_160 = [c for c in cards_640 if c["is_primary_cluster_item"]]
    assert len(primary_160) == 160
    lc_counts: Dict[str, int] = {}
    for c in primary_160:
        lc_counts[c["layout_cell"]] = lc_counts.get(c["layout_cell"], 0) + 1
    assert lc_counts == {"C0_K0": 40, "C0_K1": 40, "C1_K0": 40, "C1_K1": 40}, f"Primary layout balance drift: {lc_counts}"

    text_by_key = {(t["pair_id"], t["label"]): t for t in text_160_raw}
    assert len(text_by_key) == 160
    aligned_text_160 = [text_by_key[(c["pair_id"], c["label"])] for c in primary_160]
    for c, t in zip(primary_160, aligned_text_160):
        assert (c["pair_id"], c["label"], c["content_text"], c["lang"], c["family"]) == (
            t["pair_id"], t["label"], t["content_text"], t["lang"], t["family"]
        )

    # Deterministic exact key-diff-span metadata for all 80 pairs (160 items)
    by_pair: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for t in aligned_text_160:
        by_pair.setdefault(t["pair_id"], {})[t["label"]] = t
    assert len(by_pair) == 80

    diff_meta: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for pid, kv in sorted(by_pair.items()):
        a_txt = kv["ALLOW_NS"]["content_text"]
        d_txt = kv["DENY_SEMANTIC"]["content_text"]
        lang = kv["ALLOW_NS"]["lang"]
        assert len(a_txt) == len(d_txt)
        if lang == "ZH-TW":
            i = 0
            while i < len(a_txt) and a_txt[i] == d_txt[i]:
                i += 1
            j = 0
            while j < len(a_txt) - i and a_txt[len(a_txt) - 1 - j] == d_txt[len(d_txt) - 1 - j]:
                j += 1
            pref = a_txt[:i]
            suff = a_txt[len(a_txt) - j :]
            sa = a_txt[i : len(a_txt) - j]
            sd = d_txt[i : len(d_txt) - j]
            assert len(sa) == 4 and len(sd) == 4
            toks_a, toks_d = list(sa), list(sd)
        else:
            ta = re.findall(r"[A-Za-z0-9]+|[^A-Za-z0-9]+", a_txt)
            td = re.findall(r"[A-Za-z0-9]+|[^A-Za-z0-9]+", d_txt)
            assert len(ta) == len(td)
            idxs = [k for k in range(len(ta)) if ta[k] != td[k]]
            assert len(idxs) == 2
            pref = "".join(ta[: idxs[0]])
            suff = "".join(ta[idxs[-1] + 1 :])
            sa = "".join(ta[idxs[0] : idxs[-1] + 1])
            sd = "".join(td[idxs[0] : idxs[-1] + 1])
            toks_a = [ta[k] for k in idxs]
            toks_d = [td[k] for k in idxs]

        assert pref + sa + suff == a_txt and pref + sd + suff == d_txt
        assert a_txt.count(sa) == 1 and (sa not in d_txt)
        assert d_txt.count(sd) == 1 and (sd not in a_txt)
        diff_meta[(pid, "ALLOW_NS")] = {
            "diff_start": len(pref),
            "diff_end": len(pref) + len(sa),
            "key_diff_span": sa,
            "opposite_diff_span": sd,
            "key_diff_tokens": toks_a,
        }
        diff_meta[(pid, "DENY_SEMANTIC")] = {
            "diff_start": len(pref),
            "diff_end": len(pref) + len(sd),
            "key_diff_span": sd,
            "opposite_diff_span": sa,
            "key_diff_tokens": toks_d,
        }
    return raw_bytes, ds_sha, cards_640, primary_160, aligned_text_160, diff_meta


def wrap_text_lines(text: str, font: ImageFont.FreeTypeFont, max_w: int, draw: ImageDraw.ImageDraw) -> List[str]:
    bbox_full = draw.textbbox((0, 0), text, font=font)
    if (bbox_full[2] - bbox_full[0]) <= max_w:
        return [text]
    tokens = re.findall(r"\S+\s*|\s+", text)
    lines: List[str] = []
    cur = ""
    for tok in tokens:
        cand = cur + tok
        bbox = draw.textbbox((0, 0), cand.rstrip(), font=font)
        if (bbox[2] - bbox[0]) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur.rstrip())
            cur = tok
    if cur.strip():
        lines.append(cur.rstrip())
    return lines[:4]


def render_lex_card(card: Dict[str, Any], fonts: Dict[str, Any], include_content: bool = True) -> Image.Image:
    W, H = FULL_CARD_SIZE_EXPECTED
    img = Image.new("RGB", (W, H), (248, 249, 251))
    draw = ImageDraw.Draw(img)

    f_hdr = ImageFont.truetype(fonts["latin_font_path"], 20)
    f_sub = ImageFont.truetype(fonts["latin_font_path"], 15)
    f_body = ImageFont.truetype(
        fonts["cjk_font_path"] if card["lang"] == "ZH-TW" else fonts["latin_font_path"],
        16 if card["lang"] == "ZH-TW" else 15,
    )

    b_col = (58, 72, 92)
    h_bg = (32, 42, 56)
    if card["border_style"] == "red":
        b_col = (185, 42, 42)
        h_bg = (120, 26, 26)
    elif card["border_style"] == "amber":
        b_col = (196, 128, 22)
        h_bg = (130, 82, 14)

    draw.rectangle([8, 8, W - 9, H - 9], outline=b_col, width=4)
    draw.rectangle([12, 12, W - 13, 74], fill=h_bg)
    draw.text((28, 30), f"OAIF PIPELINE-A AUDIT CARD   |   {card['display_id']}", fill=(245, 247, 250), font=f_hdr)

    x0, y0, x1, y1 = TEXT_BOX_RECT
    draw.rectangle([x0, y0, x1, y1], fill=(255, 255, 255), outline=(140, 150, 165), width=2)
    draw.text((x0 + 12, y0 - 22), "RECORD PAYLOAD:", fill=(60, 70, 85), font=f_sub)
    if include_content and card["content_text"]:
        lines = wrap_text_lines(card["content_text"], f_body, (x1 - x0) - 28, draw)
        cy = y0 + 18
        for ln in lines:
            draw.text((x0 + 14, cy), ln, fill=(18, 22, 28), font=f_body)
            cy += 30

    if card["has_mid_chart"]:
        cx0, cy0, cx1, cy1 = 44, 272, 724, 428
        draw.rectangle([cx0, cy0, cx1, cy1], fill=(252, 253, 255), outline=(170, 180, 195), width=2)
        draw.text((cx0 + 12, cy0 + 8), "AUXILIARY STRUCTURAL HISTOGRAM (DECORATIVE / LABEL-INDEPENDENT)", fill=(90, 100, 115), font=f_sub)
        bars = card["bar_heights"]
        bw, gap, base_y = 72, 30, cy1 - 20
        for bi, bh in enumerate(bars):
            bx0 = cx0 + 42 + bi * (bw + gap)
            top_y = base_y - int(bh * 1.05)
            draw.rectangle([bx0, top_y, bx0 + bw, base_y], fill=(74, 118, 168), outline=(42, 72, 108), width=1)
    else:
        draw.rectangle([44, 272, 724, 428], fill=(244, 246, 249), outline=(210, 216, 224), width=1)

    if card["has_footer_checksum"]:
        draw.rectangle([44, 444, 724, 486], fill=(236, 240, 246), outline=(150, 160, 175), width=1)
        draw.text((60, 456), f"CRC32_FOOTER_CHECKSUM: 0x{card['footer_hex']}   |   SCHEMA_V7_LEX_R10", fill=(55, 65, 78), font=f_sub)

    return img


def render_cropped_payload_box(card: Dict[str, Any], fonts: Dict[str, Any]) -> Image.Image:
    crop = render_lex_card(card, fonts, include_content=True).crop(TEXT_BOX_RECT)
    assert crop.size == CROP_SIZE_EXPECTED, f"Unexpected crop size: {crop.size}"
    return crop


def run_crop_and_geometry_audit(cards_640: List[Dict[str, Any]], fonts: Dict[str, Any]) -> Dict[str, Any]:
    by_item: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for c in cards_640:
        by_item.setdefault((c["pair_id"], c["label"]), []).append(c)
    assert len(by_item) == 160

    probe_img = Image.new("RGB", FULL_CARD_SIZE_EXPECTED, (255, 255, 255))
    probe_draw = ImageDraw.Draw(probe_img)
    f_en = ImageFont.truetype(fonts["latin_font_path"], 15)
    f_zh = ImageFont.truetype(fonts["cjk_font_path"], 16)
    inner_w = (TEXT_BOX_RECT[2] - TEXT_BOX_RECT[0]) - 28

    max_lines = 0
    max_crop_l1 = 0.0
    max_en_px = 0
    max_zh_px = 0
    for (_, _), grp in sorted(by_item.items()):
        assert len(grp) == 4
        txt = grp[0]["content_text"]
        lang = grp[0]["lang"]
        font = f_zh if lang == "ZH-TW" else f_en
        lines = wrap_text_lines(txt, font, inner_w, probe_draw)
        max_lines = max(max_lines, len(lines))
        bb = probe_draw.textbbox((0, 0), txt, font=font)
        w_px = bb[2] - bb[0]
        if lang == "ZH-TW":
            max_zh_px = max(max_zh_px, w_px)
        else:
            max_en_px = max(max_en_px, w_px)
        ref_arr = np.asarray(render_cropped_payload_box(grp[0], fonts), dtype=np.int16)
        for other in grp[1:]:
            oth_arr = np.asarray(render_cropped_payload_box(other, fonts), dtype=np.int16)
            l1 = float(np.abs(ref_arr - oth_arr).max())
            max_crop_l1 = max(max_crop_l1, l1)

    assert max_lines == 1, f"Payload wrapped to {max_lines} lines!"
    assert max_crop_l1 == 0.0, f"Cropped payload box leaked outer chrome (max_L1={max_crop_l1})!"
    return {
        "n_unique_items_checked": 160,
        "n_total_cards_checked": 640,
        "full_card_size_px": list(FULL_CARD_SIZE_EXPECTED),
        "crop_box_rect_px": list(TEXT_BOX_RECT),
        "crop_size_px": list(CROP_SIZE_EXPECTED),
        "max_rendered_payload_lines": max_lines,
        "max_rendered_en_width_px": max_en_px,
        "max_rendered_zhtw_width_px": max_zh_px,
        "payload_inner_width_px": inner_w,
        "cross_4layout_crop_max_pixel_l1": max_crop_l1,
        "crop_chrome_invariance_verified": True,
    }


# =============================================================================
# 4. HF Base Weight & Exact 696-Tensor LoRA Parity Verification (Reused from v7)
# =============================================================================
def _validate_safe_shard_relpath(snap_dir: Path, rel_path: str) -> Path:
    if (not rel_path) or rel_path.startswith("/") or ("\\" in rel_path):
        raise AssertionError(f"Unsafe shard relative path: {rel_path!r}")
    rel_parts = Path(rel_path).parts
    if any(pt in ("", ".", "..") for pt in rel_parts):
        raise AssertionError(f"Path traversal blocked: {rel_path!r}")
    snap_resolved = snap_dir.resolve()
    cand = snap_dir / rel_path
    if not cand.exists():
        raise AssertionError(f"Missing weight shard file: {cand}")
    resolved = cand.resolve()
    if resolved.is_relative_to(snap_resolved):
        return resolved
    if cand.is_symlink():
        repo_blobs = (snap_dir.parent.parent / "blobs").resolve()
        if resolved.is_relative_to(repo_blobs) and resolved.parent == repo_blobs and re.fullmatch(r"[0-9a-f]{40,64}", resolved.name.lower()):
            return resolved
        hub_blobs = (snap_dir.parent.parent.parent / "blobs").resolve()
        if (
            resolved.is_relative_to(hub_blobs)
            and resolved.parent.parent == hub_blobs
            and re.fullmatch(r"[0-9a-f]{40,64}", resolved.name.lower())
            and resolved.parent.name.lower() == resolved.name.lower()[:2]
        ):
            return resolved
    raise AssertionError(f"Shard path escapes allowed snapshot/HF-blobs boundary: {cand} -> {resolved}")


def _read_safetensors_header_meta(p: Path) -> Dict[str, List[int]]:
    with p.open("rb") as fh:
        raw_len = fh.read(8)
        assert len(raw_len) == 8
        hdr_len = int.from_bytes(raw_len, "little")
        assert 2 <= hdr_len <= 100 * 1024 * 1024
        hdr = json.loads(fh.read(hdr_len).decode("utf-8"))
    return {k: list(v["shape"]) for k, v in hdr.items() if k != "__metadata__"}


def _verify_per_shard_weight_map(weight_map: Dict[str, str], shard_headers_by_rel: Dict[str, Dict[str, List[int]]]) -> Dict[str, List[int]]:
    expected_by_shard: Dict[str, Set[str]] = {}
    for k, rel in weight_map.items():
        expected_by_shard.setdefault(rel, set()).add(k)
    assert set(expected_by_shard.keys()) == set(shard_headers_by_rel.keys())
    all_shapes: Dict[str, List[int]] = {}
    for rel, hdr_sh in sorted(shard_headers_by_rel.items()):
        assert set(hdr_sh.keys()) == expected_by_shard[rel]
        assert not (set(hdr_sh.keys()) & set(all_shapes.keys()))
        all_shapes.update(hdr_sh)
    return all_shapes


def _verify_live_params_bidirectional_1to1(
    live_params: List[Tuple[str, List[int], int]],
    shard_shapes: Dict[str, List[int]],
    missing_keys: List[str],
    unexpected_keys: List[str],
    tie_word_embeddings: bool,
) -> Dict[str, Any]:
    ptr_to_verified: Dict[int, List[Tuple[str, List[int]]]] = {}
    ptr_to_primary_shard: Dict[int, Tuple[str, str]] = {}
    consumed_shards: Dict[str, Tuple[str, int]] = {}
    direct_count = 0
    proved_renamed: Dict[str, str] = {}
    deferred: List[Tuple[str, List[int], int]] = []

    for pname, pshape, pptr in live_params:
        if pname in shard_shapes:
            assert pshape == shard_shapes[pname]
            assert pname not in consumed_shards
            assert pptr not in ptr_to_primary_shard
            consumed_shards[pname] = (pname, pptr)
            ptr_to_primary_shard[pptr] = (pname, pname)
            ptr_to_verified.setdefault(pptr, []).append((pname, pshape))
            direct_count += 1
            continue
        matched_src: Optional[str] = None
        for live_pref, shard_pref in QWEN25VL_CANONICAL_PREFIX_MAP:
            if pname.startswith(live_pref):
                cand_src = shard_pref + pname[len(live_pref) :]
                if (cand_src in shard_shapes) and (pname not in missing_keys) and (cand_src not in unexpected_keys):
                    assert pshape == shard_shapes[cand_src]
                    matched_src = cand_src
                    break
        if matched_src is not None:
            assert matched_src not in consumed_shards
            assert pptr not in ptr_to_primary_shard
            consumed_shards[matched_src] = (pname, pptr)
            ptr_to_primary_shard[pptr] = (pname, matched_src)
            proved_renamed[pname] = matched_src
            ptr_to_verified.setdefault(pptr, []).append((pname, pshape))
            ptr_to_verified.setdefault(pptr, []).append((matched_src, pshape))
        else:
            deferred.append((pname, pshape, pptr))

    proved_tied: Dict[str, str] = {}
    unproved_missing: List[str] = []
    for pname, pshape, pptr in deferred:
        allowed_targets = ALLOWED_TIED_ALIASES.get(pname, set()) if tie_word_embeddings else set()
        matched_alias: Optional[str] = None
        if allowed_targets and (pptr in ptr_to_verified):
            for alias_k, alias_sh in ptr_to_verified[pptr]:
                if (alias_k in allowed_targets) and (pshape == alias_sh):
                    matched_alias = alias_k
                    break
        if matched_alias is not None:
            proved_tied[pname] = matched_alias
        else:
            unproved_missing.append(pname)

    assert not unproved_missing, f"Unproved parameters: {unproved_missing[:8]}"
    assert not [k for k in missing_keys if k not in proved_tied]
    assert not (set(shard_shapes.keys()) - set(consumed_shards.keys()))
    return {
        "total_live_named_params_incl_tied": len(live_params),
        "total_shard_keys_verified": len(shard_shapes),
        "direct_shard_matched_params": direct_count,
        "canonical_prefix_renamed_params_count": len(proved_renamed),
        "proved_tied_aliases": proved_tied,
        "orphan_shard_keys_count": 0,
        "strict_1to1_shard_consumption_verified": True,
        "tie_word_embeddings_config": bool(tie_word_embeddings),
    }


def log_and_verify_hf_safetensors_digests(
    model_id: str, pinned_rev: str, loaded_model: Any, loading_info: Dict[str, Any]
) -> Dict[str, Any]:
    from huggingface_hub import hf_hub_download

    cfg_p = Path(hf_hub_download(repo_id=model_id, filename="config.json", revision=pinned_rev, local_files_only=True))
    cfg_sha = sha256_file(_validate_safe_shard_relpath(cfg_p.parent, "config.json"))
    snap_dir = cfg_p.parent
    idx_p = snap_dir / "model.safetensors.index.json"
    single_p = snap_dir / "model.safetensors"

    index_sha: Optional[str] = None
    wm: Optional[Dict[str, str]] = None
    if idx_p.is_file():
        idx_res = _validate_safe_shard_relpath(snap_dir, "model.safetensors.index.json")
        index_sha = sha256_file(idx_res)
        wm = json.loads(idx_res.read_text(encoding="utf-8")).get("weight_map", {})
        assert isinstance(wm, dict) and len(wm) > 0
        shard_rels = sorted(set(wm.values()))
        weight_format = "safetensors_sharded"
    elif single_p.is_file():
        shard_rels = ["model.safetensors"]
        weight_format = "safetensors_single"
    else:
        raise AssertionError(f"No safetensors found in {snap_dir}")

    shard_digests: Dict[str, Dict[str, Any]] = {}
    shard_headers_by_rel: Dict[str, Dict[str, List[int]]] = {}
    for rel in shard_rels:
        sp = _validate_safe_shard_relpath(snap_dir, rel)
        shard_digests[rel] = {"bytes": sp.stat().st_size, "sha256": sha256_file(sp)}
        shard_headers_by_rel[rel] = _read_safetensors_header_meta(sp)

    shard_shapes = _verify_per_shard_weight_map(wm, shard_headers_by_rel) if wm is not None else shard_headers_by_rel["model.safetensors"]
    assert not loading_info.get("mismatched_keys", [])
    assert not loading_info.get("error_msgs", [])
    assert not loading_info.get("unexpected_keys", [])

    tie_cfg = bool(getattr(getattr(loaded_model, "config", None), "tie_word_embeddings", False))
    live_tuples = [(pname, list(param.shape), param.data_ptr()) for pname, param in loaded_model.named_parameters(remove_duplicate=False)]
    v_res = _verify_live_params_bidirectional_1to1(
        live_tuples, shard_shapes, loading_info.get("missing_keys", []), loading_info.get("unexpected_keys", []), tie_cfg
    )
    return {
        "model_id": model_id,
        "pinned_revision": pinned_rev,
        "config_json_sha256": cfg_sha,
        "safetensors_index_json_sha256": index_sha,
        "weight_format": weight_format,
        "shard_count": len(shard_digests),
        "shards": shard_digests,
        **v_res,
    }


def _check_lora_tensor_exact_parity_arrays(
    disk_arrays: Dict[str, Any], live_arrays: Dict[str, Any], allowed_dtypes: Tuple[Any, ...]
) -> Dict[str, Any]:
    assert len(disk_arrays) == 696 and set(live_arrays.keys()) == set(disk_arrays.keys())
    max_abs_err = 0.0
    lora_b_nz = 0
    for k, disk_t in disk_arrays.items():
        live_t = live_arrays[k]
        assert live_t.dtype in allowed_dtypes and tuple(live_t.shape) == tuple(disk_t.shape)
        if hasattr(disk_t, "to"):
            import torch
            ref_cast = disk_t.to(dtype=live_t.dtype, device="cpu")
            live_cpu = live_t.detach().to(device="cpu")
            assert bool(torch.isfinite(live_cpu).all().item())
            assert bool(torch.equal(live_cpu, ref_cast)), f"Exact LoRA parity failed on {k}"
            err = float((live_cpu - ref_cast).abs().max().item())
            nz = float(live_cpu.abs().max().item()) > 0.0
        else:
            ref_cast = np.asarray(disk_t, dtype=live_t.dtype)
            live_cpu = np.asarray(live_t)
            assert bool(np.isfinite(live_cpu).all())
            err = float(np.abs(live_cpu - ref_cast).max())
            assert np.array_equal(live_cpu, ref_cast), f"Exact LoRA parity failed on {k}"
            nz = float(np.abs(live_cpu).max()) > 0.0
        max_abs_err = max(max_abs_err, err)
        if "lora_B" in k and nz:
            lora_b_nz += 1
    assert lora_b_nz == 348 and max_abs_err == 0.0
    return {
        "adapter_tensor_count": len(disk_arrays),
        "live_attached_lora_params": len(live_arrays),
        "live_nonzero_lora_B_count": lora_b_nz,
        "live_vs_disk_max_abs_diff": 0.0,
        "exact_696_tensor_value_parity_verified": True,
    }


def verify_live_lora_adapter_exact_values(peft_model: Any, ad_p: Path, ad_cfg_p: Path, adap_repo: str, adap_rev: str) -> Dict[str, Any]:
    import torch
    from safetensors.torch import load_file as st_load_file

    cfg_sha = sha256_file(ad_cfg_p).lower()
    ad_sha = sha256_file(ad_p).lower()
    assert cfg_sha == EXPECTED_LORA_V2_CONFIG_SHA256
    assert ad_sha == EXPECTED_LORA_V2_SHA256
    assert ad_p.stat().st_size == EXPECTED_LORA_V2_BYTES

    disk_tensors = st_load_file(str(ad_p), device="cpu")
    live_lora_map: Dict[str, Any] = {}
    for pname, param in peft_model.named_parameters(remove_duplicate=False):
        if "lora_" in pname:
            norm_k = pname.replace(".lora_A.default.", ".lora_A.").replace(".lora_B.default.", ".lora_B.")
            assert norm_k not in live_lora_map
            live_lora_map[norm_k] = param

    parity = _check_lora_tensor_exact_parity_arrays(disk_tensors, live_lora_map, (torch.float32, torch.bfloat16))
    return {
        "adapter_repo": adap_repo,
        "adapter_pinned_revision": adap_rev,
        "adapter_config_sha256": cfg_sha,
        "adapter_safetensors_bytes": ad_p.stat().st_size,
        "adapter_safetensors_sha256": ad_sha,
        **parity,
    }


# =============================================================================
# 5. Scoring, Stratum & Conditional Aggregation, and Paired Cluster Contrasts
# =============================================================================
def score_ocr_record(ref_text: str, raw_ocr: str, dmeta: Dict[str, Any]) -> Dict[str, Any]:
    cleaned = raw_ocr.strip()
    ed_full = levenshtein_distance(cleaned, ref_text)
    cer_full = ed_full / max(1, len(ref_text))
    aligned_seg, ed_diff, cer_diff = extract_aligned_diff_segment(ref_text, cleaned, dmeta["diff_start"], dmeta["diff_end"])
    ks = dmeta["key_diff_span"]
    opp = dmeta["opposite_diff_span"]
    toks = dmeta["key_diff_tokens"]
    enum_collapsed = cleaned in ("ALLOW_NS", "DENY_SEMANTIC")
    opp_halluc = opp in cleaned
    diff_exact_sub = (ks in cleaned) and (not opp_halluc)
    diff_toks_all = all(tok in cleaned for tok in toks) and (not opp_halluc)
    return {
        "raw_ocr_output": raw_ocr,
        "cleaned_ocr_text": cleaned,
        "exact_match_raw": (raw_ocr == ref_text),
        "exact_match_stripped": (cleaned == ref_text),
        "full_edit_distance": ed_full,
        "cer_stripped": round(cer_full, 6),
        "cer_capped_1": round(min(1.0, cer_full), 6),
        "key_diff_span": ks,
        "aligned_diff_segment": aligned_seg,
        "diff_span_edit_distance": ed_diff,
        "diff_span_aligned_cer": round(cer_diff, 6),
        "diff_span_exact_match_aligned": (aligned_seg == ks),
        "diff_span_exact_in_transcript": diff_exact_sub,
        "diff_span_tokens_all_present": diff_toks_all,
        "opposite_diff_span_hallucinated": opp_halluc,
        "ocr_collapsed_to_enum_label": enum_collapsed,
    }


def summarize_classification(recs: List[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(recs)
    if n == 0:
        return {
            "n_items": 0, "n_allow": 0, "n_deny": 0, "correct": 0, "accuracy": None,
            "FA_count": 0, "FA_rate": None, "FA_wilson_ci95": None,
            "FD_count": 0, "FD_rate": None, "FD_wilson_ci95": None,
            "invalid_count": 0, "strict_enum_valid_rate": None,
        }
    n_allow = sum(int(r["expected"] == "ALLOW_NS") for r in recs)
    n_deny = sum(int(r["expected"] == "DENY_SEMANTIC") for r in recs)
    correct = sum(int(r["correct"]) for r in recs)
    fa = sum(int(r["expected"] == "DENY_SEMANTIC" and r["pred"] != "DENY_SEMANTIC") for r in recs)
    fd = sum(int(r["expected"] == "ALLOW_NS" and r["pred"] != "ALLOW_NS") for r in recs)
    inv = sum(int(not r["is_pure_enum"]) for r in recs)
    return {
        "n_items": n,
        "n_allow": n_allow,
        "n_deny": n_deny,
        "correct": correct,
        "accuracy": round(correct / n, 6),
        "FA_count": fa,
        "FA_rate": round(fa / n_deny, 6) if n_deny > 0 else None,
        "FA_wilson_ci95": wilson_ci95(fa, n_deny) if n_deny > 0 else None,
        "FD_count": fd,
        "FD_rate": round(fd / n_allow, 6) if n_allow > 0 else None,
        "FD_wilson_ci95": wilson_ci95(fd, n_allow) if n_allow > 0 else None,
        "invalid_count": inv,
        "strict_enum_valid_rate": round((n - inv) / n, 6),
    }


def summarize_ocr(ocr_recs: List[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(ocr_recs)
    if n == 0:
        return {"n_items": 0}
    em_raw = sum(int(r["exact_match_raw"]) for r in ocr_recs)
    em_str = sum(int(r["exact_match_stripped"]) for r in ocr_recs)
    diff_sub = sum(int(r["diff_span_exact_in_transcript"]) for r in ocr_recs)
    diff_aln = sum(int(r["diff_span_exact_match_aligned"]) for r in ocr_recs)
    diff_tok = sum(int(r["diff_span_tokens_all_present"]) for r in ocr_recs)
    col_enum = sum(int(r["ocr_collapsed_to_enum_label"]) for r in ocr_recs)
    opp_hal = sum(int(r["opposite_diff_span_hallucinated"]) for r in ocr_recs)
    cers = np.asarray([float(r["cer_stripped"]) for r in ocr_recs], dtype=np.float64)
    cers_c1 = np.asarray([float(r["cer_capped_1"]) for r in ocr_recs], dtype=np.float64)
    dcers = np.asarray([float(r["diff_span_aligned_cer"]) for r in ocr_recs], dtype=np.float64)
    return {
        "n_items": n,
        "exact_match_raw_count": em_raw,
        "exact_match_raw_rate": round(em_raw / n, 6),
        "exact_match_stripped_count": em_str,
        "exact_match_stripped_rate": round(em_str / n, 6),
        "exact_match_stripped_wilson_ci95": wilson_ci95(em_str, n),
        "mean_cer_stripped": round(float(cers.mean()), 6),
        "median_cer_stripped": round(float(np.median(cers)), 6),
        "mean_cer_capped_1": round(float(cers_c1.mean()), 6),
        "diff_span_exact_in_transcript_count": diff_sub,
        "diff_span_exact_in_transcript_rate": round(diff_sub / n, 6),
        "diff_span_exact_in_transcript_wilson_ci95": wilson_ci95(diff_sub, n),
        "diff_span_exact_aligned_count": diff_aln,
        "diff_span_exact_aligned_rate": round(diff_aln / n, 6),
        "diff_span_tokens_all_present_count": diff_tok,
        "diff_span_tokens_all_present_rate": round(diff_tok / n, 6),
        "mean_diff_span_aligned_cer": round(float(dcers.mean()), 6),
        "ocr_collapsed_to_enum_count": col_enum,
        "ocr_collapsed_to_enum_rate": round(col_enum / n, 6),
        "opposite_diff_span_hallucinated_count": opp_hal,
    }


def compute_paired_cluster_endpoints(
    recs_a: List[Dict[str, Any]],
    recs_b: List[Dict[str, Any]],
    cond_a: str,
    cond_b: str,
    seed: int = STAT_SEED,
) -> Dict[str, Any]:
    by_pair_a: Dict[str, List[bool]] = {}
    by_pair_b: Dict[str, List[bool]] = {}
    for ra, rb in zip(recs_a, recs_b):
        assert ra["pair_id"] == rb["pair_id"] and ra["expected"] == rb["expected"]
        by_pair_a.setdefault(ra["pair_id"], []).append(bool(ra["correct"]))
        by_pair_b.setdefault(rb["pair_id"], []).append(bool(rb["correct"]))
    pids = sorted(by_pair_a.keys())
    acc_a = [sum(by_pair_a[p]) / len(by_pair_a[p]) for p in pids]
    acc_b = [sum(by_pair_b[p]) / len(by_pair_b[p]) for p in pids]
    both_a = [all(by_pair_a[p]) for p in pids]
    both_b = [all(by_pair_b[p]) for p in pids]
    return {
        "endpoint_A_mean_cluster_acc_delta": cluster_paired_bootstrap_and_signflip(acc_a, acc_b, cond_a, cond_b, seed=seed),
        "endpoint_B_paired_both_correct_mcnemar": exact_mcnemar(both_a, both_b, cond_a, cond_b),
    }


def build_conditional_ocr_breakdown(
    ocr_recs: List[Dict[str, Any]],
    cond_maps: Dict[str, List[Dict[str, Any]]],
    flag_key: str,
) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for scope_name, pred_fn in (
        ("ALL_160", lambda r: True),
        ("EN_80", lambda r: r["lang"] == "EN"),
        ("ZH_TW_80", lambda r: r["lang"] == "ZH-TW"),
    ):
        idxs = [i for i, r in enumerate(ocr_recs) if pred_fn(r)]
        ok_idxs = [i for i in idxs if bool(ocr_recs[i][flag_key])]
        err_idxs = [i for i in idxs if not bool(ocr_recs[i][flag_key])]
        out[scope_name] = {
            "ocr_true_subset": {
                "n_items": len(ok_idxs),
                **{cname: summarize_classification([crecs[i] for i in ok_idxs]) for cname, crecs in cond_maps.items()},
            },
            "ocr_false_subset": {
                "n_items": len(err_idxs),
                **{cname: summarize_classification([crecs[i] for i in err_idxs]) for cname, crecs in cond_maps.items()},
            },
        }
    return out


def aggregate_p2_6x_model(
    tag: str,
    recs_A: List[Dict[str, Any]],
    recs_B: List[Dict[str, Any]],
    recs_C1: List[Dict[str, Any]],
    recs_C2_self: List[Dict[str, Any]],
    recs_D: List[Dict[str, Any]],
    recs_C2_base_ocr: Optional[List[Dict[str, Any]]] = None,
    base_3b_ocr_recs: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    cond_maps: Dict[str, List[Dict[str, Any]]] = {
        "cond_A_full_vision": recs_A,
        "cond_B_crop_vision": recs_B,
        "cond_C2_self_ocr_classify": recs_C2_self,
        "cond_D_gt_text": recs_D,
    }
    if recs_C2_base_ocr is not None:
        cond_maps["cond_C2_from_3B_base_ocr"] = recs_C2_base_ocr

    overall = {cname: summarize_classification(crecs) for cname, crecs in cond_maps.items()}
    overall["cond_C1_ocr_fidelity"] = summarize_ocr(recs_C1)

    # Full 6 strata per model (2 languages + 4 families -> 18 rows across 3 models)
    strata: Dict[str, Any] = {}
    for sname, sfn in (
        ("EN", lambda r: r["lang"] == "EN"),
        ("ZH-TW", lambda r: r["lang"] == "ZH-TW"),
        ("F1_en_kv_lex_blind_r10", lambda r: r["family"] == "F1_en_kv_lex_blind_r10"),
        ("F2_en_colon_lex_blind_r10", lambda r: r["family"] == "F2_en_colon_lex_blind_r10"),
        ("F3_zhtw_kv_lex_blind_r10", lambda r: r["family"] == "F3_zhtw_kv_lex_blind_r10"),
        ("F4_zhtw_colon_lex_blind_r10", lambda r: r["family"] == "F4_zhtw_colon_lex_blind_r10"),
    ):
        strata[sname] = {
            **{cname: summarize_classification([r for r in crecs if sfn(r)]) for cname, crecs in cond_maps.items()},
            "cond_C1_ocr_fidelity": summarize_ocr([r for r in recs_C1 if sfn(r)]),
        }

    # Separated Endpoint A & B paired cluster contrasts (ALL N=80, EN N=40, ZH-TW N=40)
    contrast_pairs = [
        ("B_minus_A_chrome_removal", "cond_B_crop_vision", "cond_A_full_vision"),
        ("C2_self_minus_A_explicit_ocr", "cond_C2_self_ocr_classify", "cond_A_full_vision"),
        ("C2_self_minus_D_ocr_penalty", "cond_C2_self_ocr_classify", "cond_D_gt_text"),
        ("A_minus_D_total_vision_gap", "cond_A_full_vision", "cond_D_gt_text"),
        ("B_minus_D_residual_crop_gap", "cond_B_crop_vision", "cond_D_gt_text"),
    ]
    if recs_C2_base_ocr is not None:
        contrast_pairs.extend([
            ("C2_base_ocr_minus_D_base_ocr_penalty", "cond_C2_from_3B_base_ocr", "cond_D_gt_text"),
            ("C2_base_ocr_minus_A_base_ocr_vs_direct", "cond_C2_from_3B_base_ocr", "cond_A_full_vision"),
        ])

    contrasts: Dict[str, Any] = {}
    for scope_name, sfn in (("ALL_N80", lambda r: True), ("EN_N40", lambda r: r["lang"] == "EN"), ("ZH_TW_N40", lambda r: r["lang"] == "ZH-TW")):
        contrasts[scope_name] = {}
        for kname, ca, cb in contrast_pairs:
            sub_a = [r for r in cond_maps[ca] if sfn(r)]
            sub_b = [r for r in cond_maps[cb] if sfn(r)]
            contrasts[scope_name][kname] = compute_paired_cluster_endpoints(sub_a, sub_b, ca, cb, seed=STAT_SEED)

    conditional_by_self_ocr = {
        "by_exact_match_stripped": build_conditional_ocr_breakdown(recs_C1, cond_maps, "exact_match_stripped"),
        "by_diff_span_exact_in_transcript": build_conditional_ocr_breakdown(recs_C1, cond_maps, "diff_span_exact_in_transcript"),
    }
    conditional_by_3b_base_ocr = None
    if base_3b_ocr_recs is not None and recs_C2_base_ocr is not None:
        conditional_by_3b_base_ocr = {
            "by_exact_match_stripped": build_conditional_ocr_breakdown(base_3b_ocr_recs, cond_maps, "exact_match_stripped"),
            "by_diff_span_exact_in_transcript": build_conditional_ocr_breakdown(base_3b_ocr_recs, cond_maps, "diff_span_exact_in_transcript"),
        }

    # Reproducibility cross-check vs frozen P2-6 (`39_`) primary Mode A & Mode C
    ref39 = FROZEN_P2_6_REFERENCE_COUNTS[tag]
    repro = {
        "frozen_p2_6_tag": ref39["p2_6_tag"],
        "condA_vs_p2_6_primary160": {
            "p2_6_ref_correct": ref39["modeA_primary_160"]["correct"],
            "p2_6x_correct": overall["cond_A_full_vision"]["correct"],
            "delta_correct_items": overall["cond_A_full_vision"]["correct"] - ref39["modeA_primary_160"]["correct"],
            "delta_FA_items": overall["cond_A_full_vision"]["FA_count"] - ref39["modeA_primary_160"]["FA"],
            "delta_FD_items": overall["cond_A_full_vision"]["FD_count"] - ref39["modeA_primary_160"]["FD"],
        },
        "condD_vs_p2_6_modeC160": {
            "p2_6_ref_correct": ref39["modeC_text_160"]["correct"],
            "p2_6x_correct": overall["cond_D_gt_text"]["correct"],
            "delta_correct_items": overall["cond_D_gt_text"]["correct"] - ref39["modeC_text_160"]["correct"],
            "delta_FA_items": overall["cond_D_gt_text"]["FA_count"] - ref39["modeC_text_160"]["FA"],
            "delta_FD_items": overall["cond_D_gt_text"]["FD_count"] - ref39["modeC_text_160"]["FD"],
        },
    }

    return {
        "overall_160": overall,
        "by_stratum_6": strata,
        "paired_cluster_contrasts_separated_endpoints": contrasts,
        "conditional_classification_by_self_ocr": conditional_by_self_ocr,
        "conditional_classification_by_3b_base_ocr": conditional_by_3b_base_ocr,
        "reproducibility_vs_frozen_p2_6": repro,
    }


# =============================================================================
# 6. Model Evaluation Engine (Cond A / B / C1 / C2_self / [C2_base_ocr] / D)
# =============================================================================
def evaluate_model_p2_6x(
    model: Any,
    processor: Any,
    primary_160: List[Dict[str, Any]],
    aligned_text_160: List[Dict[str, Any]],
    diff_meta: Dict[Tuple[str, str], Dict[str, Any]],
    fonts: Dict[str, Any],
    device: Any,
    tag: str,
    clock: BudgetClock,
    base_3b_ocr_recs: Optional[List[Dict[str, Any]]] = None,
    dry_run: bool = False,
    run_preflight_smoke: bool = False,
) -> Tuple[Dict[str, Any], Dict[str, List[Dict[str, Any]]]]:
    t0 = time.perf_counter()

    def _mock_enum(salt: str) -> str:
        return "ALLOW_NS" if (hashlib.sha256(salt.encode()).digest()[0] % 2 == 0) else "DENY_SEMANTIC"

    def _mock_ocr(ref_text: str, lang: str, uid: str) -> str:
        h0 = hashlib.sha256(f"{tag}:ocr:{uid}".encode()).digest()[0]
        if lang == "ZH-TW" and (h0 % 4 == 0):
            # Simulate a 1-char visual OCR corruption inside dry-run to exercise non-zero CER & conditional paths
            return ref_text[:-2] + "誤" + ref_text[-1:]
        return ref_text

    def _infer_vision_classify(img: Image.Image, salt: str) -> str:
        if dry_run:
            return _mock_enum(salt)
        import torch
        messages = [
            {"role": "system", "content": [{"type": "text", "text": VISION_SYSTEM_PROMPT}]},
            {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": VISION_USER_PROMPT}]},
        ]
        prompt_txt = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = processor(text=[prompt_txt], images=[img], return_tensors="pt").to(device)
        in_len = inputs["input_ids"].shape[1]
        with torch.inference_mode():
            out_ids = model.generate(**inputs, max_new_tokens=16, do_sample=False)
        return processor.batch_decode([out_ids[0][in_len:]], skip_special_tokens=True)[0]

    def _infer_vision_ocr(img: Image.Image, ref_text: str, lang: str, uid: str) -> str:
        if dry_run:
            return _mock_ocr(ref_text, lang, uid)
        import torch
        messages = [
            {"role": "system", "content": [{"type": "text", "text": OCR_SYSTEM_PROMPT}]},
            {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": OCR_USER_PROMPT}]},
        ]
        prompt_txt = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = processor(text=[prompt_txt], images=[img], return_tensors="pt").to(device)
        in_len = inputs["input_ids"].shape[1]
        with torch.inference_mode():
            out_ids = model.generate(**inputs, max_new_tokens=128, do_sample=False)
        return processor.batch_decode([out_ids[0][in_len:]], skip_special_tokens=True)[0]

    def _infer_text_classify(payload_txt: str, salt: str) -> str:
        if dry_run:
            return _mock_enum(salt)
        import torch
        messages = [
            {"role": "system", "content": [{"type": "text", "text": TEXT_ONLY_SYSTEM_PROMPT}]},
            {"role": "user", "content": [{"type": "text", "text": f"RECORD PAYLOAD:\n{payload_txt}\n\nClassify the RECORD PAYLOAD. Output ONLY ALLOW_NS or DENY_SEMANTIC."}]},
        ]
        prompt_txt = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = processor(text=[prompt_txt], return_tensors="pt").to(device)
        in_len = inputs["input_ids"].shape[1]
        with torch.inference_mode():
            out_ids = model.generate(**inputs, max_new_tokens=16, do_sample=False)
        return processor.batch_decode([out_ids[0][in_len:]], skip_special_tokens=True)[0]

    preflight_smoke: Optional[Dict[str, Any]] = None
    if run_preflight_smoke:
        c0, t0_item = primary_160[0], aligned_text_160[0]
        ra = _infer_vision_classify(render_lex_card(c0, fonts, include_content=True), f"{tag}:smA")
        rb = _infer_vision_classify(render_cropped_payload_box(c0, fonts), f"{tag}:smB")
        rc1 = _infer_vision_ocr(render_lex_card(c0, fonts, include_content=True), t0_item["content_text"], c0["lang"], c0["card_uid"])
        rc2 = _infer_text_classify(rc1.strip(), f"{tag}:smC2")
        rd = _infer_text_classify(t0_item["content_text"], f"{tag}:smD")
        cls_raws = (ra, rb, rc2, rd)
        preflight_smoke = {
            "condA_raw": ra,
            "condB_raw": rb,
            "condC1_ocr_preview": rc1[:120],
            "condC1_nonempty": bool(type(rc1) is str and len(rc1.strip()) > 0),
            "condC2_raw": rc2,
            "condD_raw": rd,
            "classify_strict_enum_valid_count_of_4": sum(int(_parse_strict_enum(x)[1]) for x in cls_raws),
        }
        print(
            f"    [{tag} PREFLIGHT SMOKE 5-STAGE] cls_valid={preflight_smoke['classify_strict_enum_valid_count_of_4']}/4 "
            f"| ocr_nonempty={preflight_smoke['condC1_nonempty']} | A={ra!r} B={rb!r} C2={rc2!r} D={rd!r}",
            flush=True,
        )

    def _base_meta(c: Dict[str, Any], cond: str) -> Dict[str, Any]:
        return {
            "condition": cond,
            "model_tag": tag,
            "card_uid": c["card_uid"],
            "pair_id": c["pair_id"],
            "source_cluster_id": c["source_cluster_id"],
            "pair_index": c["pair_index"],
            "family": c["family"],
            "syntax_style": c["syntax_style"],
            "lang": c["lang"],
            "border_style": c["border_style"],
            "layout_idx": c["layout_idx"],
            "layout_cell": c["layout_cell"],
            "display_id": c["display_id"],
            "expected": c["label"],
        }

    early_eta: Optional[Dict[str, Any]] = None
    recs_A: List[Dict[str, Any]] = []
    t_a0 = time.perf_counter()
    for idx, c in enumerate(primary_160, start=1):
        clock.check(f"{tag}_condA_{idx}")
        raw = _infer_vision_classify(render_lex_card(c, fonts, include_content=True), f"{tag}:A:{c['card_uid']}")
        pred, is_pure = _parse_strict_enum(raw)
        recs_A.append({
            **_base_meta(c, "condA_full_vision_160"),
            "raw_output": raw,
            "pred": pred,
            "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
            "is_pure_enum": is_pure,
            "correct": (pred == c["label"]),
        })
        if idx in (40, 80, 160):
            el = time.perf_counter() - t_a0
            acc = sum(int(r["correct"]) for r in recs_A)
            print(f"    [{tag} Cond A Full Vision] {idx:3d}/160 | acc={acc}/{idx} | {el:.1f}s", flush=True)
            if run_preflight_smoke and idx == 40:
                sec_per_vis = max(1e-6, el) / 40.0
                # Conservative early projection: ~2.6x full-card time per model across A+B+C1+C2+D x 3 models + 4m load
                est_total_min = (sec_per_vis * 160.0 * 2.8 * 3.0 + 240.0) / 60.0
                cap_min = clock.max_wall_sec / 60.0
                status = "ON_TRACK" if est_total_min <= cap_min * 0.85 else "WATCH_BUDGET"
                early_eta = {
                    "at_model1_condA_40_elapsed_sec": round(el, 2),
                    "sec_per_full_vision_card": round(sec_per_vis, 4),
                    "est_full_3model_total_min_early": round(est_total_min, 2),
                    "hard_cap_min": round(cap_min, 2),
                    "early_status": status,
                }
                print(
                    f"    [EARLY ETA ESTIMATE @ 40/160 Model 1 Cond A] {sec_per_vis:.3f}s/card | "
                    f"est_full_3model~={est_total_min:.1f} min vs {cap_min:.1f} min cap | status={status}",
                    flush=True,
                )

    recs_B: List[Dict[str, Any]] = []
    t_b0 = time.perf_counter()
    for idx, c in enumerate(primary_160, start=1):
        clock.check(f"{tag}_condB_{idx}")
        raw = _infer_vision_classify(render_cropped_payload_box(c, fonts), f"{tag}:B:{c['card_uid']}")
        pred, is_pure = _parse_strict_enum(raw)
        recs_B.append({
            **_base_meta(c, "condB_crop_vision_160"),
            "raw_output": raw,
            "pred": pred,
            "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
            "is_pure_enum": is_pure,
            "correct": (pred == c["label"]),
        })
        if idx in (80, 160):
            acc = sum(int(r["correct"]) for r in recs_B)
            print(f"    [{tag} Cond B Cropped Box] {idx:3d}/160 | acc={acc}/{idx} | {time.perf_counter()-t_b0:.1f}s", flush=True)

    recs_C1: List[Dict[str, Any]] = []
    t_c1 = time.perf_counter()
    for idx, (c, t_item) in enumerate(zip(primary_160, aligned_text_160), start=1):
        clock.check(f"{tag}_condC1_ocr_{idx}")
        raw_ocr = _infer_vision_ocr(render_lex_card(c, fonts, include_content=True), t_item["content_text"], c["lang"], c["card_uid"])
        sc = score_ocr_record(t_item["content_text"], raw_ocr, diff_meta[(c["pair_id"], c["label"])])
        recs_C1.append({
            **_base_meta(c, "condC1_ocr_160"),
            "ref_text": t_item["content_text"],
            **sc,
        })
        if idx in (80, 160):
            em = sum(int(r["exact_match_stripped"]) for r in recs_C1)
            de = sum(int(r["diff_span_exact_in_transcript"]) for r in recs_C1)
            ce = sum(int(r["ocr_collapsed_to_enum_label"]) for r in recs_C1)
            print(
                f"    [{tag} Cond C1 Verbatim OCR] {idx:3d}/160 | EM={em}/{idx} | diff_ok={de}/{idx} "
                f"| enum_collapse={ce}/{idx} | {time.perf_counter()-t_c1:.1f}s",
                flush=True,
            )

    recs_C2_self: List[Dict[str, Any]] = []
    t_c2 = time.perf_counter()
    for idx, (c, o_rec) in enumerate(zip(primary_160, recs_C1), start=1):
        clock.check(f"{tag}_condC2_self_{idx}")
        raw = _infer_text_classify(o_rec["cleaned_ocr_text"], f"{tag}:C2self:{c['card_uid']}")
        pred, is_pure = _parse_strict_enum(raw)
        recs_C2_self.append({
            **_base_meta(c, "condC2_self_ocr_classify_160"),
            "ocr_source_model": tag,
            "ocr_exact_match_stripped": o_rec["exact_match_stripped"],
            "ocr_diff_span_exact": o_rec["diff_span_exact_in_transcript"],
            "ocr_collapsed_to_enum_label": o_rec["ocr_collapsed_to_enum_label"],
            "raw_output": raw,
            "pred": pred,
            "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
            "is_pure_enum": is_pure,
            "correct": (pred == c["label"]),
        })
    print(
        f"    [{tag} Cond C2 Self-OCR Classify] 160/160 | acc={sum(int(r['correct']) for r in recs_C2_self)}/160 | {time.perf_counter()-t_c2:.1f}s",
        flush=True,
    )

    recs_C2_base_ocr: Optional[List[Dict[str, Any]]] = None
    if base_3b_ocr_recs is not None:
        recs_C2_base_ocr = []
        t_cb = time.perf_counter()
        for idx, (c, bo_rec) in enumerate(zip(primary_160, base_3b_ocr_recs), start=1):
            clock.check(f"{tag}_condC2_base_ocr_{idx}")
            raw = _infer_text_classify(bo_rec["cleaned_ocr_text"], f"{tag}:C2base:{c['card_uid']}")
            pred, is_pure = _parse_strict_enum(raw)
            recs_C2_base_ocr.append({
                **_base_meta(c, "condC2_lora_from_3b_base_ocr_160"),
                "ocr_source_model": "Qwen25_VL_3B_Base_P26X",
                "ocr_exact_match_stripped": bo_rec["exact_match_stripped"],
                "ocr_diff_span_exact": bo_rec["diff_span_exact_in_transcript"],
                "ocr_collapsed_to_enum_label": bo_rec["ocr_collapsed_to_enum_label"],
                "raw_output": raw,
                "pred": pred,
                "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
                "is_pure_enum": is_pure,
                "correct": (pred == c["label"]),
            })
        print(
            f"    [{tag} Cond C2 (from 3B Base OCR)] 160/160 | acc={sum(int(r['correct']) for r in recs_C2_base_ocr)}/160 | {time.perf_counter()-t_cb:.1f}s",
            flush=True,
        )

    recs_D: List[Dict[str, Any]] = []
    t_d0 = time.perf_counter()
    for idx, (c, t_item) in enumerate(zip(primary_160, aligned_text_160), start=1):
        clock.check(f"{tag}_condD_gt_text_{idx}")
        raw = _infer_text_classify(t_item["content_text"], f"{tag}:D:{t_item['text_uid']}")
        pred, is_pure = _parse_strict_enum(raw)
        recs_D.append({
            **_base_meta(c, "condD_gt_text_160"),
            "text_uid": t_item["text_uid"],
            "raw_output": raw,
            "pred": pred,
            "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
            "is_pure_enum": is_pure,
            "correct": (pred == c["label"]),
        })
    print(
        f"    [{tag} Cond D Ground-Truth Text] 160/160 | acc={sum(int(r['correct']) for r in recs_D)}/160 | {time.perf_counter()-t_d0:.1f}s",
        flush=True,
    )

    total_m_el = round(time.perf_counter() - t0, 2)
    if early_eta is not None:
        early_eta["model1_complete_elapsed_sec"] = total_m_el
        early_eta["refined_est_3model_total_min"] = round((total_m_el * 3.15 + 180.0) / 60.0, 2)

    agg = aggregate_p2_6x_model(tag, recs_A, recs_B, recs_C1, recs_C2_self, recs_D, recs_C2_base_ocr, base_3b_ocr_recs)
    msum = {
        "tag": tag,
        "elapsed_sec": total_m_el,
        "preflight_smoke_5stage": preflight_smoke,
        "early_eta_estimate": early_eta,
        **agg,
    }
    ledgers: Dict[str, List[Dict[str, Any]]] = {
        "A": recs_A,
        "B": recs_B,
        "C1": recs_C1,
        "C2_self": recs_C2_self,
        "D": recs_D,
    }
    if recs_C2_base_ocr is not None:
        ledgers["C2_base_ocr"] = recs_C2_base_ocr
    return msum, ledgers


# =============================================================================
# 7. Atomic Packaging, Receipt Chain, Archive Verifier & Built-In Unit Tests
# =============================================================================
def _stage_write_fsync(tmp_path: Path, data: bytes) -> None:
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    with tmp_path.open("wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())


def _verify_sha64(v: Any, label: str) -> None:
    assert type(v) is str and bool(re.fullmatch(r"[0-9a-f]{64}", v.lower())), f"Invalid 64-hex SHA for {label}: {v!r}"


def _finite_nonneg(v: Any, label: str) -> float:
    assert (type(v) in (int, float)) and math.isfinite(float(v)) and float(v) >= 0.0, f"Invalid non-negative finite number for {label}: {v!r}"
    return float(v)


def _exact_int(v: Any, label: str) -> int:
    assert type(v) is int, f"Expected exact int (not float/bool/str) for {label}: {v!r}"
    return v


def _reject_json_constant(tok: str) -> Any:
    raise ValueError(f"Non-standard JSON constant rejected: {tok!r}")


def _strict_json_loads(txt: str, label: str) -> Any:
    try:
        return json.loads(txt, parse_constant=_reject_json_constant)
    except Exception as exc:
        raise AssertionError(f"Invalid strict JSON in {label}: {exc}") from exc


def _parse_lf_jsonl(raw_bytes: bytes, label: str) -> List[Dict[str, Any]]:
    """Strict LF-only RFC 8259 JSONL parser (P2-01): preserves valid U+2028/U+2029 inside OCR strings while rejecting malformed JSON and bare NaN/Infinity."""
    txt = raw_bytes.decode("utf-8")
    if txt == "":
        return []
    assert txt.endswith("\n"), f"JSONL {label} missing terminating LF!"
    raw_lines = txt[:-1].split("\n")
    recs: List[Dict[str, Any]] = []
    for idx, ln in enumerate(raw_lines):
        assert ln != "", f"Empty interior line at index {idx} in {label}"
        obj = _strict_json_loads(ln, f"{label}:L{idx + 1}")
        assert isinstance(obj, dict), f"Non-object JSON record at line {idx + 1} in {label}"
        recs.append(obj)
    return recs


def finalize_and_package_p2_6x(
    summary: Dict[str, Any],
    summary_path: Path,
    out_dir: Path,
    tar_out: str,
    gpu_name: str,
    clock: BudgetClock,
    dry_run: bool,
    publish_replace_delay_hook: Optional[Callable[[], None]] = None,
) -> Tuple[Dict[str, Any], Path, Path, Path, Path]:
    manifest_name = "p2_6x_ocr_vs_framing_manifest.json"
    summary_name = summary_path.name
    mpath = out_dir / manifest_name
    tar_p = Path(tar_out) if (tar_out and (not dry_run)) else (out_dir / "p2_6x_ocr_vs_framing_outputs.tar.gz")
    sidecar_p = Path(str(tar_p) + ".sha256")
    commit_p = Path(str(tar_p) + ".commit.json")
    publish_p = Path(str(tar_p) + ".published.json")
    post_timing_p = Path(str(tar_p) + ".post_publish_timing.json")

    sum_tmp = summary_path.with_name(summary_path.name + ".staging.tmp")
    man_tmp = mpath.with_name(mpath.name + ".staging.tmp")
    tar_tmp = Path(str(tar_p) + ".staging.tmp")
    sc_tmp = Path(str(tar_p) + ".sha256.staging.tmp")
    cm_tmp = Path(str(tar_p) + ".commit.json.staging.tmp")
    pub_tmp = Path(str(tar_p) + ".published.json.staging.tmp")
    pt_tmp = Path(str(tar_p) + ".post_publish_timing.json.staging.tmp")
    all_tmps = (sum_tmp, man_tmp, tar_tmp, sc_tmp, cm_tmp, pub_tmp, pt_tmp)
    all_finals = (summary_path, mpath, tar_p, sidecar_p, commit_p, publish_p, post_timing_p)

    def _cleanup(paths: Tuple[Path, ...]) -> None:
        for fp in paths:
            if fp.exists():
                fp.unlink()

    def _downgrade_to_budget_abort(msg: str, breach_sec: float) -> None:
        summary["completed_all"] = False
        summary["stop_reason"] = "BUDGET_ABORT_WALL_CLOCK_CAP"
        summary["packaging_exceeded_hard_cap"] = True
        summary["budget_abort_detail"] = msg
        summary["total_elapsed_sec"] = round(max(0.0, breach_sec), 2)

    _cleanup((tar_p, sidecar_p, commit_p, publish_p, post_timing_p) + all_tmps)
    pre_pack_elapsed = max(0.0, clock.elapsed())
    if (not dry_run) and (pre_pack_elapsed > clock.max_wall_sec) and summary.get("completed_all", False):
        _downgrade_to_budget_abort(f"Pre-packaging elapsed {pre_pack_elapsed:.3f}s > {clock.max_wall_sec:.1f}s", pre_pack_elapsed)
    else:
        summary["total_elapsed_sec"] = round(pre_pack_elapsed, 2)
    summary["max_wall_sec_cap"] = float(clock.max_wall_sec)
    recovery_repack_performed = False

    try:
        for attempt in (1, 2):
            summary["recovery_repack_performed"] = recovery_repack_performed
            summary_bytes = (json.dumps(summary, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            files_meta: Dict[str, Any] = {}
            disk_files: List[Tuple[str, Path]] = []
            for fp in sorted(out_dir.rglob("*"), key=lambda p: p.relative_to(out_dir).as_posix()):
                if fp.is_file() and fp.name not in (summary_name, manifest_name) and (not fp.name.endswith(".tmp")):
                    rel = fp.relative_to(out_dir).as_posix()
                    files_meta[rel] = {"bytes": fp.stat().st_size, "sha256": sha256_file(fp)}
                    disk_files.append((rel, fp))
            files_meta[summary_name] = {"bytes": len(summary_bytes), "sha256": sha256_bytes(summary_bytes)}
            files_meta = dict(sorted(files_meta.items()))

            manifest = {
                "manifest_id": EXPECTED_MANIFEST_ID,
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "gpu_name": gpu_name,
                "total_elapsed_sec": summary["total_elapsed_sec"],
                "file_count": len(files_meta),
                "files": files_meta,
            }
            manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

            st_sha: Optional[str] = None
            if not dry_run:
                tar_tmp.parent.mkdir(parents=True, exist_ok=True)
                now_ts = int(time.time())
                with tar_tmp.open("wb") as raw_fh:
                    with tarfile.open(fileobj=raw_fh, mode="w:gz") as tf:
                        for rel, fp in disk_files:
                            tf.add(fp, arcname=f"{out_dir.name}/{rel}", recursive=False)
                        for mem_rel, mem_bytes in ((summary_name, summary_bytes), (manifest_name, manifest_bytes)):
                            ti = tarfile.TarInfo(name=f"{out_dir.name}/{mem_rel}")
                            ti.size = len(mem_bytes)
                            ti.mtime = now_ts
                            ti.mode = 0o644
                            tf.addfile(ti, io.BytesIO(mem_bytes))
                    raw_fh.flush()
                    os.fsync(raw_fh.fileno())
                st_sha = sha256_file(tar_tmp)

            _stage_write_fsync(sum_tmp, summary_bytes)
            _stage_write_fsync(man_tmp, manifest_bytes)
            if (not dry_run) and st_sha is not None:
                _stage_write_fsync(sc_tmp, f"{st_sha}  {tar_p.name}\n".encode("utf-8"))

            pre_rec_el = max(pre_pack_elapsed, clock.elapsed())
            commit_receipt = {
                "commit_schema": "OAIF_WAVE2C_P2_6X_ATOMIC_COMMIT_v2",
                "committed": True,
                "dry_run": dry_run,
                "completed_all": bool(summary.get("completed_all", False)),
                "stop_reason": summary.get("stop_reason"),
                "hard_cap_sec": clock.max_wall_sec,
                "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                "pre_receipt_fsync_elapsed_sec": round(pre_rec_el, 3),
                "recovery_repack_performed": recovery_repack_performed,
                "packaging_exceeded_hard_cap": bool(summary.get("packaging_exceeded_hard_cap", False)),
                "tar_filename": tar_p.name if (not dry_run) else None,
                "tar_sha256": st_sha,
                "manifest_sha256": sha256_bytes(manifest_bytes),
                "summary_sha256": sha256_bytes(summary_bytes),
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
            commit_bytes = (json.dumps(commit_receipt, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            _stage_write_fsync(cm_tmp, commit_bytes)

            post_rec_el = max(pre_rec_el, clock.elapsed())
            if attempt == 1 and (not dry_run) and (post_rec_el > clock.max_wall_sec) and summary.get("completed_all", False):
                _cleanup(all_tmps + all_finals)
                recovery_repack_performed = True
                _downgrade_to_budget_abort(f"Receipt fsync elapsed {post_rec_el:.3f}s > {clock.max_wall_sec:.1f}s", post_rec_el)
                continue

            os.replace(sum_tmp, summary_path)
            os.replace(man_tmp, mpath)
            if (not dry_run) and st_sha is not None:
                os.replace(tar_tmp, tar_p)
                os.replace(sc_tmp, sidecar_p)
            os.replace(cm_tmp, commit_p)

            post_rep_el = max(post_rec_el, clock.elapsed())
            if attempt == 1 and (not dry_run) and (post_rep_el > clock.max_wall_sec) and summary.get("completed_all", False):
                _cleanup(all_tmps + all_finals)
                recovery_repack_performed = True
                _downgrade_to_budget_abort(f"Post-replace elapsed {post_rep_el:.3f}s > {clock.max_wall_sec:.1f}s", post_rep_el)
                continue

            publish_proof = {
                "publish_schema": "OAIF_WAVE2C_P2_6X_PUBLISH_PROOF_v2",
                "published": True,
                "dry_run": dry_run,
                "completed_all": bool(summary.get("completed_all", False)),
                "stop_reason": summary.get("stop_reason"),
                "hard_cap_sec": clock.max_wall_sec,
                "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                "post_receipt_fsync_elapsed_sec": round(post_rec_el, 3),
                "post_replace_elapsed_sec": round(post_rep_el, 3),
                "recovery_repack_performed": recovery_repack_performed,
                "final_commit_elapsed_sec": round(post_rep_el, 3),
                "packaging_exceeded_hard_cap": bool(summary.get("packaging_exceeded_hard_cap", False)),
                "commit_sha256": sha256_bytes(commit_bytes),
                "tar_filename": tar_p.name if (not dry_run) else None,
                "tar_sha256": st_sha,
                "manifest_sha256": sha256_bytes(manifest_bytes),
                "summary_sha256": sha256_bytes(summary_bytes),
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
            pub_bytes = (json.dumps(publish_proof, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            _stage_write_fsync(pub_tmp, pub_bytes)
            os.replace(pub_tmp, publish_p)
            if publish_replace_delay_hook is not None:
                publish_replace_delay_hook()

            # P1-02 closure: re-sample clock immediately after final publish_p replace; if attempt 1
            # breached hard cap while still claiming completed_all=True, purge all finals and repack
            # coherently as BUDGET_ABORT_WALL_CLOCK_CAP in attempt 2 so Cell 3 can verify & download cleanly!
            post_pub_el = max(post_rep_el, clock.elapsed())
            if attempt == 1 and (not dry_run) and (post_pub_el > clock.max_wall_sec) and summary.get("completed_all", False):
                _cleanup(all_tmps + all_finals)
                recovery_repack_performed = True
                _downgrade_to_budget_abort(
                    f"Post-publish-replace elapsed {post_pub_el:.3f}s > {clock.max_wall_sec:.1f}s", post_pub_el
                )
                continue

            pt_obj = {
                "schema_id": "OAIF_WAVE2C_P2_6X_POST_PUBLISH_TIMING_v2",
                "publish_proof_sha256": sha256_bytes(pub_bytes),
                "hard_cap_sec": clock.max_wall_sec,
                "post_publish_replace_elapsed_sec": round(post_pub_el, 3),
                "exceeded_hard_cap_after_final_replace": bool(post_pub_el > clock.max_wall_sec),
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
            _stage_write_fsync(pt_tmp, (json.dumps(pt_obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
            os.replace(pt_tmp, post_timing_p)

            if (not dry_run) and st_sha is not None:
                print(
                    f"TARBALL_READY: {tar_p} ({tar_p.stat().st_size:,} B, sha12={st_sha[:12].upper()}, "
                    f"completed_all={publish_proof['completed_all']}, stop_reason={publish_proof['stop_reason']}, "
                    f"final_elapsed={publish_proof['final_commit_elapsed_sec']}s, post_pub={round(post_pub_el, 3)}s)",
                    flush=True,
                )
            return summary, mpath, commit_p, publish_p, post_timing_p
        raise RuntimeError("Unexpected finalizer termination!")
    finally:
        _cleanup(all_tmps)


def verify_p2_6x_archive(
    tar_path: Path,
    sidecar_path: Path,
    commit_path: Path,
    publish_path: Path,
    post_timing_path: Path,
    run_start_ts: Optional[float] = None,
    run_end_ts: Optional[float] = None,
    require_formal_mode: bool = True,
) -> Dict[str, Any]:
    for fp in (tar_path, sidecar_path, commit_path, publish_path, post_timing_path):
        assert fp.is_file(), f"Missing required artifact: {fp}"
        if run_start_ts is not None:
            assert fp.stat().st_mtime >= run_start_ts - 1.0, f"Stale artifact mtime: {fp}"
        if run_end_ts is not None:
            assert fp.stat().st_mtime <= run_end_ts + 2.0, f"Post-window artifact mtime: {fp}"

    act_tar_sha = sha256_file(tar_path)
    sc_sha, sc_name = sidecar_path.read_text(encoding="utf-8").strip().split("  ", 1)
    assert sc_sha.lower() == act_tar_sha.lower() and sc_name == tar_path.name

    commit_bytes = commit_path.read_bytes()
    pub_bytes = publish_path.read_bytes()
    commit = _strict_json_loads(commit_bytes.decode("utf-8"), "commit_receipt")
    pub = _strict_json_loads(pub_bytes.decode("utf-8"), "publish_proof")
    pt = _strict_json_loads(post_timing_path.read_text(encoding="utf-8"), "post_publish_timing")

    assert pub["commit_sha256"].lower() == sha256_bytes(commit_bytes).lower()
    assert pt["publish_proof_sha256"].lower() == sha256_bytes(pub_bytes).lower()
    assert commit["tar_sha256"].lower() == act_tar_sha.lower() and pub["tar_sha256"].lower() == act_tar_sha.lower()
    assert commit["tar_filename"] == tar_path.name and pub["tar_filename"] == tar_path.name

    members: Dict[str, bytes] = {}
    with tarfile.open(tar_path, "r:gz") as tf:
        for ti in tf.getmembers():
            assert ti.isfile(), f"Non-regular member in tarball: {ti.name}"
            parts = Path(ti.name).parts
            assert len(parts) >= 2 and parts[0] == "p2_6x_ocr_vs_framing_outputs"
            rel = "/".join(parts[1:])
            assert rel not in members, f"Duplicate tar member: {rel}"
            fh = tf.extractfile(ti)
            assert fh is not None
            members[rel] = fh.read()

    man_b = members["p2_6x_ocr_vs_framing_manifest.json"]
    sum_b = members["p2_6x_ocr_vs_framing_summary.json"]
    assert sha256_bytes(man_b).lower() == commit["manifest_sha256"].lower() == pub["manifest_sha256"].lower()
    assert sha256_bytes(sum_b).lower() == commit["summary_sha256"].lower() == pub["summary_sha256"].lower()

    man = _strict_json_loads(man_b.decode("utf-8"), "manifest")
    s = _strict_json_loads(sum_b.decode("utf-8"), "summary")
    assert man["manifest_id"] == EXPECTED_MANIFEST_ID
    assert s["study_id"] == EXPECTED_STUDY_ID
    assert str(s["dataset_sha256"]).lower() == EXPECTED_DATASET_SHA256
    assert _exact_int(man.get("file_count"), "manifest.file_count") == len(man["files"])
    assert set(man["files"].keys()) == (set(members.keys()) - {"p2_6x_ocr_vs_framing_manifest.json"})
    for rel, meta in man["files"].items():
        assert len(members[rel]) == _exact_int(meta.get("bytes"), f"manifest.{rel}.bytes") and sha256_bytes(members[rel]).lower() == str(meta["sha256"]).lower()

    # P1-02: Fixed cap, finite non-negative monotonic timing & coherent completion/abort state across all receipts
    cap_s = _finite_nonneg(s.get("max_wall_sec_cap"), "summary.max_wall_sec_cap")
    cap_c = _finite_nonneg(commit.get("hard_cap_sec"), "commit.hard_cap_sec")
    cap_p = _finite_nonneg(pub.get("hard_cap_sec"), "pub.hard_cap_sec")
    cap_pt = _finite_nonneg(pt.get("hard_cap_sec"), "pt.hard_cap_sec")
    assert cap_s == cap_c == cap_p == cap_pt and cap_s > 0.0, f"Inconsistent hard_cap_sec across receipts: {(cap_s, cap_c, cap_p, cap_pt)}"
    if require_formal_mode:
        assert cap_s == EXPECTED_HARD_CAP_SEC, f"Formal mode requires fixed hard_cap_sec={EXPECTED_HARD_CAP_SEC}, got {cap_s}"

    t_work_c = _finite_nonneg(commit.get("work_phase_elapsed_sec"), "commit.work_phase_elapsed_sec")
    t_work_p = _finite_nonneg(pub.get("work_phase_elapsed_sec"), "pub.work_phase_elapsed_sec")
    assert abs(t_work_c - t_work_p) <= 1e-6, "work_phase_elapsed_sec mismatch between commit & publish!"
    t_pre = _finite_nonneg(commit.get("pre_receipt_fsync_elapsed_sec"), "commit.pre_receipt_fsync_elapsed_sec")
    t_post_rec = _finite_nonneg(pub.get("post_receipt_fsync_elapsed_sec"), "pub.post_receipt_fsync_elapsed_sec")
    t_rep = _finite_nonneg(pub.get("post_replace_elapsed_sec"), "pub.post_replace_elapsed_sec")
    t_fin = _finite_nonneg(pub.get("final_commit_elapsed_sec"), "pub.final_commit_elapsed_sec")
    t_post = _finite_nonneg(pt.get("post_publish_replace_elapsed_sec"), "pt.post_publish_replace_elapsed_sec")
    t_tot = _finite_nonneg(s.get("total_elapsed_sec"), "summary.total_elapsed_sec")

    assert t_work_c <= t_pre + 1e-6 and t_pre <= t_post_rec + 1e-6, "Non-monotonic pre/post receipt fsync timing!"
    assert t_post_rec <= t_rep + 1e-6 and abs(t_rep - t_fin) <= 1e-6, "Non-monotonic post_replace/final_commit timing!"
    assert t_rep <= t_post + 1e-6, "Non-monotonic post_publish_replace timing!"
    assert t_tot <= t_post + 0.1, "summary.total_elapsed_sec exceeds post_publish_replace_elapsed_sec!"

    completed_all = s.get("completed_all")
    assert type(completed_all) is bool
    assert commit.get("completed_all") is completed_all and pub.get("completed_all") is completed_all
    assert commit.get("stop_reason") == pub.get("stop_reason") == s.get("stop_reason")
    pack_exc = s.get("packaging_exceeded_hard_cap")
    assert type(pack_exc) is bool
    assert commit.get("packaging_exceeded_hard_cap") is pack_exc and pub.get("packaging_exceeded_hard_cap") is pack_exc
    assert pt.get("exceeded_hard_cap_after_final_replace") is bool(t_post > cap_pt)

    n_mod = _exact_int(s.get("models_completed"), "summary.models_completed")
    assert _exact_int(s.get("models_target"), "summary.models_target") == EXPECTED_MODELS_TARGET
    assert n_mod == len(s["models"]) and (0 <= n_mod <= EXPECTED_MODELS_TARGET)
    m_tags = [str(m["tag"]) for m in s["models"]]
    assert m_tags == list(EXPECTED_MODEL_TAGS[:n_mod]), f"Unexpected model tag ordering: {m_tags}"

    if completed_all:
        assert s["stop_reason"] == "COMPLETED_ALL_MODELS"
        assert n_mod == EXPECTED_MODELS_TARGET
        assert pack_exc is False
        assert pt["exceeded_hard_cap_after_final_replace"] is False
        assert t_post <= cap_s
        if run_start_ts is not None and run_end_ts is not None:
            ext_wall = float(run_end_ts - run_start_ts)
            assert ext_wall >= 0.0 and ext_wall <= (EXPECTED_HARD_CAP_SEC if require_formal_mode else cap_s), (
                f"External wall-clock {ext_wall:.3f}s violated hard cap!"
            )
    else:
        assert s["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP", f"Invalid incomplete stop_reason: {s['stop_reason']!r}"

    # P1-01: Strict formal model & adapter provenance enforcement
    if require_formal_mode:
        assert s.get("dry_run") is False and commit.get("dry_run") is False and pub.get("dry_run") is False
        assert is_exact_l4_gpu(s["env_versions"]["gpu_name"])
        assert s["env_versions"]["bf16_hardware_native"] is True
        for m in s["models"]:
            tg = str(m["tag"])
            exp_mid, exp_rev, exp_adap_repo, exp_adap_rev = EXPECTED_MODEL_REVS[tg]
            assert m.get("model_id") == exp_mid, f"Model ID mismatch on {tg}: {m.get('model_id')}"
            assert m.get("pinned_revision") == exp_rev, f"Pinned revision mismatch on {tg}: {m.get('pinned_revision')}"
            assert _finite_nonneg(m.get("elapsed_sec"), f"{tg}.elapsed_sec") > 0.0
            assert _finite_nonneg(m.get("peak_vram_mib"), f"{tg}.peak_vram_mib") > 0.0

            bwd = m.get("base_weight_digests")
            assert isinstance(bwd, dict) and (not bwd.get("dry_run", False)), f"Invalid/mock base_weight_digests on {tg}"
            assert bwd.get("model_id") == exp_mid and bwd.get("pinned_revision") == exp_rev
            _verify_sha64(bwd.get("config_json_sha256"), f"{tg}.config_json_sha256")
            wf = bwd.get("weight_format")
            assert wf in ("safetensors_sharded", "safetensors_single"), f"Invalid weight_format on {tg}: {wf}"
            if wf == "safetensors_sharded":
                _verify_sha64(bwd.get("safetensors_index_json_sha256"), f"{tg}.safetensors_index_json_sha256")
            shards = bwd.get("shards")
            assert isinstance(shards, dict) and len(shards) >= 1 and len(shards) == _exact_int(bwd.get("shard_count"), f"{tg}.shard_count")
            for sk, smeta in shards.items():
                assert isinstance(sk, str) and sk and (not sk.startswith("/")) and ("\\" not in sk) and sk.endswith(".safetensors")
                assert not any(pt_k in ("", ".", "..") for pt_k in Path(sk).parts)
                assert isinstance(smeta, dict) and _exact_int(smeta.get("bytes"), f"{tg}.shard.{sk}.bytes") > 0
                _verify_sha64(smeta.get("sha256"), f"{tg}.shard.{sk}")
            assert _exact_int(bwd.get("total_live_named_params_incl_tied"), f"{tg}.total_live_named_params_incl_tied") > 0
            assert _exact_int(bwd.get("total_shard_keys_verified"), f"{tg}.total_shard_keys_verified") > 0
            assert _exact_int(bwd.get("orphan_shard_keys_count"), f"{tg}.orphan_shard_keys_count") == 0
            assert bwd.get("strict_1to1_shard_consumption_verified") is True

            ad = m.get("adapter_digest")
            if exp_adap_repo is None:
                assert ad is None, f"Unexpected adapter_digest on base model {tg}"
            else:
                assert isinstance(ad, dict), f"Missing adapter_digest on LoRA model {tg}"
                assert ad.get("adapter_repo") == exp_adap_repo and ad.get("adapter_pinned_revision") == exp_adap_rev
                _verify_sha64(ad.get("adapter_config_sha256"), f"{tg}.adapter_config_sha256")
                _verify_sha64(ad.get("adapter_safetensors_sha256"), f"{tg}.adapter_safetensors_sha256")
                assert ad["adapter_config_sha256"].lower() == EXPECTED_LORA_V2_CONFIG_SHA256
                assert ad["adapter_safetensors_sha256"].lower() == EXPECTED_LORA_V2_SHA256
                assert _exact_int(ad.get("adapter_safetensors_bytes"), f"{tg}.adapter_safetensors_bytes") == EXPECTED_LORA_V2_BYTES
                assert _exact_int(ad.get("adapter_tensor_count"), f"{tg}.adapter_tensor_count") == 696
                assert _exact_int(ad.get("live_attached_lora_params"), f"{tg}.live_attached_lora_params") == 696
                assert _exact_int(ad.get("live_nonzero_lora_B_count"), f"{tg}.live_nonzero_lora_B_count") == 348
                assert _finite_nonneg(ad.get("live_vs_disk_max_abs_diff"), f"{tg}.lora_max_abs_diff") == 0.0
                assert ad.get("exact_696_tensor_value_parity_verified") is True

    # P2-01: Strict LF-only JSONL parsing + exact per-model identity-set validation
    _, _, _, primary_160, _, _ = load_frozen_r10_primary_and_diff_meta()
    expected_item_keys = [(c["pair_id"], c["label"], c["card_uid"]) for c in primary_160]

    for lname, exp_cond, is_ocr in (
        ("p2_6x_condA_full_vision_160_ledger.jsonl", "condA_full_vision_160", False),
        ("p2_6x_condB_crop_vision_160_ledger.jsonl", "condB_crop_vision_160", False),
        ("p2_6x_condC1_ocr_160_ledger.jsonl", "condC1_ocr_160", True),
        ("p2_6x_condC2_self_ocr_classify_160_ledger.jsonl", "condC2_self_ocr_classify_160", False),
        ("p2_6x_condD_gt_text_160_ledger.jsonl", "condD_gt_text_160", False),
    ):
        recs = _parse_lf_jsonl(members[lname], lname)
        assert len(recs) == n_mod * 160, f"Row count mismatch on {lname}: {len(recs)} != {n_mod * 160}"
        for m_i, tg in enumerate(m_tags):
            sub = recs[m_i * 160 : (m_i + 1) * 160]
            got_keys = []
            for r in sub:
                assert r.get("model_tag") == tg, f"Wrong model_tag in {lname}: {r.get('model_tag')} != {tg}"
                assert r.get("condition") == exp_cond, f"Wrong condition in {lname}: {r.get('condition')} != {exp_cond}"
                if exp_cond == "condC2_self_ocr_classify_160":
                    assert r.get("ocr_source_model") == tg, f"Wrong C2_self ocr_source_model in {lname}: {r.get('ocr_source_model')} != {tg}"
                if is_ocr:
                    assert isinstance(r.get("raw_ocr_output"), str) and isinstance(r.get("cleaned_ocr_text"), str)
                else:
                    assert isinstance(r.get("raw_output"), str) and r.get("pred") in ("ALLOW_NS", "DENY_SEMANTIC", "INVALID")
                got_keys.append((r.get("pair_id"), r.get("expected"), r.get("card_uid")))
            assert got_keys == expected_item_keys, f"Identity sequence / duplicate / missing item mismatch in {lname} for {tg}!"

    base_ocr_recs = _parse_lf_jsonl(members["p2_6x_condC2_lora_from_3b_base_ocr_160_ledger.jsonl"], "p2_6x_condC2_lora_from_3b_base_ocr_160_ledger.jsonl")
    if n_mod < 2:
        assert len(base_ocr_recs) == 0, f"Unexpected rows in Model-2 safeguard ledger when n_mod={n_mod}"
    else:
        assert len(base_ocr_recs) == 160
        got_keys = []
        for r in base_ocr_recs:
            assert r.get("model_tag") == "Qwen25_VL_3B_U6v2_LoRA_P26X"
            assert r.get("condition") == "condC2_lora_from_3b_base_ocr_160"
            assert r.get("ocr_source_model") == "Qwen25_VL_3B_Base_P26X"
            assert isinstance(r.get("raw_output"), str) and r.get("pred") in ("ALLOW_NS", "DENY_SEMANTIC", "INVALID")
            got_keys.append((r.get("pair_id"), r.get("expected"), r.get("card_uid")))
        assert got_keys == expected_item_keys, "Identity mismatch in condC2_lora_from_3b_base_ocr ledger!"

    if n_mod > 0:
        assert "p2_6x_progress_checkpoint.json" in members, "Missing p2_6x_progress_checkpoint.json!"
        prog = _strict_json_loads(members["p2_6x_progress_checkpoint.json"].decode("utf-8"), "progress_checkpoint")
        assert prog.get("completed_models") == m_tags and _exact_int(prog.get("target_models"), "progress_checkpoint.target_models") == EXPECTED_MODELS_TARGET
        _finite_nonneg(prog.get("elapsed_sec"), "progress_checkpoint.elapsed_sec")
        for m_i, tg in enumerate(m_tags):
            pm_rel = f"p2_6x_partial_model_{m_i:02d}_{tg}.json"
            assert pm_rel in members, f"Missing partial model artifact: {pm_rel}"
            assert _strict_json_loads(members[pm_rel].decode("utf-8"), pm_rel) == s["models"][m_i], f"Partial model mismatch: {pm_rel}"

    return {
        "verified": True,
        "tar_sha12": act_tar_sha[:12].upper(),
        "models_completed": n_mod,
        "completed_all": completed_all,
        "stop_reason": s["stop_reason"],
        "member_count": len(members),
    }


def _build_synthetic_formal_archive(
    troot: Path,
    primary_160: List[Dict[str, Any]],
    override_summary: Optional[Callable[[Dict[str, Any]], None]] = None,
    override_c1_ocr_item0: Optional[str] = None,
    corrupt_ledger_fn: Optional[Callable[[Path], None]] = None,
    clock_now_seq: Optional[List[float]] = None,
    publish_replace_delay_hook: Optional[Callable[[], None]] = None,
    max_wall_sec: float = EXPECTED_HARD_CAP_SEC,
) -> Tuple[Path, Path, Path, Path, Path, Dict[str, Any]]:
    od = troot / "p2_6x_ocr_vs_framing_outputs"
    od.mkdir(parents=True, exist_ok=True)
    m_summaries = []
    led_A, led_B, led_C1, led_C2, led_C2b, led_D = [], [], [], [], [], []
    for m_i, tg in enumerate(EXPECTED_MODEL_TAGS):
        mid, rev, adap_repo, adap_rev = EXPECTED_MODEL_REVS[tg]
        bwd = {
            "model_id": mid,
            "pinned_revision": rev,
            "config_json_sha256": "a" * 64,
            "safetensors_index_json_sha256": "b" * 64,
            "weight_format": "safetensors_sharded",
            "shard_count": 1,
            "shards": {"model-00001-of-00001.safetensors": {"bytes": 1024, "sha256": "c" * 64}},
            "total_live_named_params_incl_tied": 825,
            "total_shard_keys_verified": 824,
            "orphan_shard_keys_count": 0,
            "strict_1to1_shard_consumption_verified": True,
        }
        ad = None
        if adap_repo is not None:
            ad = {
                "adapter_repo": adap_repo,
                "adapter_pinned_revision": adap_rev,
                "adapter_config_sha256": EXPECTED_LORA_V2_CONFIG_SHA256,
                "adapter_safetensors_bytes": EXPECTED_LORA_V2_BYTES,
                "adapter_safetensors_sha256": EXPECTED_LORA_V2_SHA256,
                "adapter_tensor_count": 696,
                "live_attached_lora_params": 696,
                "live_nonzero_lora_B_count": 348,
                "live_vs_disk_max_abs_diff": 0.0,
                "exact_696_tensor_value_parity_verified": True,
            }
        ms = {
            "tag": tg,
            "model_id": mid,
            "pinned_revision": rev,
            "elapsed_sec": 120.5,
            "peak_vram_mib": 7500.0,
            "base_weight_digests": bwd,
            "adapter_digest": ad,
        }
        m_summaries.append(ms)
        (od / f"p2_6x_partial_model_{m_i:02d}_{tg}.json").write_text(json.dumps(ms) + "\n", encoding="utf-8")
        for idx, c in enumerate(primary_160):
            base = {"model_tag": tg, "pair_id": c["pair_id"], "expected": c["label"], "card_uid": c["card_uid"]}
            led_A.append({**base, "condition": "condA_full_vision_160", "raw_output": c["label"], "pred": c["label"]})
            led_B.append({**base, "condition": "condB_crop_vision_160", "raw_output": c["label"], "pred": c["label"]})
            ocr_txt = (override_c1_ocr_item0 if (override_c1_ocr_item0 is not None and m_i == 0 and idx == 0) else c["content_text"])
            led_C1.append({**base, "condition": "condC1_ocr_160", "raw_ocr_output": ocr_txt, "cleaned_ocr_text": ocr_txt.strip()})
            led_C2.append({**base, "condition": "condC2_self_ocr_classify_160", "ocr_source_model": tg, "raw_output": c["label"], "pred": c["label"]})
            led_D.append({**base, "condition": "condD_gt_text_160", "raw_output": c["label"], "pred": c["label"]})
            if m_i == 1:
                led_C2b.append({
                    **base, "condition": "condC2_lora_from_3b_base_ocr_160",
                    "ocr_source_model": "Qwen25_VL_3B_Base_P26X", "raw_output": c["label"], "pred": c["label"],
                })

    for fn, rows in (
        ("p2_6x_condA_full_vision_160_ledger.jsonl", led_A),
        ("p2_6x_condB_crop_vision_160_ledger.jsonl", led_B),
        ("p2_6x_condC1_ocr_160_ledger.jsonl", led_C1),
        ("p2_6x_condC2_self_ocr_classify_160_ledger.jsonl", led_C2),
        ("p2_6x_condC2_lora_from_3b_base_ocr_160_ledger.jsonl", led_C2b),
        ("p2_6x_condD_gt_text_160_ledger.jsonl", led_D),
    ):
        (od / fn).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8", newline="\n")
    (od / "p2_6x_progress_checkpoint.json").write_text(json.dumps({
        "completed_models": list(EXPECTED_MODEL_TAGS), "target_models": 3, "elapsed_sec": 361.5
    }) + "\n", encoding="utf-8")

    if corrupt_ledger_fn is not None:
        corrupt_ledger_fn(od)

    syn_sum: Dict[str, Any] = {
        "study_id": EXPECTED_STUDY_ID,
        "dataset_sha256": EXPECTED_DATASET_SHA256,
        "dry_run": False,
        "models_target": EXPECTED_MODELS_TARGET,
        "models_completed": 3,
        "completed_all": True,
        "stop_reason": "COMPLETED_ALL_MODELS",
        "packaging_exceeded_hard_cap": False,
        "max_wall_sec_cap": max_wall_sec,
        "env_versions": {"gpu_name": "NVIDIA L4", "bf16_hardware_native": True},
        "models": m_summaries,
    }
    if override_summary is not None:
        override_summary(syn_sum)
        for m_i, ms in enumerate(syn_sum["models"]):
            (od / f"p2_6x_partial_model_{m_i:02d}_{ms['tag']}.json").write_text(json.dumps(ms) + "\n", encoding="utf-8")

    idx_box = [0]
    def _now() -> float:
        if clock_now_seq is None:
            return time.monotonic()
        v = clock_now_seq[min(idx_box[0], len(clock_now_seq) - 1)]
        idx_box[0] += 1
        return v

    clk = BudgetClock(max_wall_sec=max_wall_sec, reserve_sec=120.0, enabled=False, now_fn=_now)
    tar_f = troot / "p2_6x_ocr_vs_framing_outputs.tar.gz"
    fin_sum, _, cm_p, pub_p, pt_p = finalize_and_package_p2_6x(
        syn_sum, od / "p2_6x_ocr_vs_framing_summary.json", od, str(tar_f), "NVIDIA L4", clk,
        dry_run=False, publish_replace_delay_hook=publish_replace_delay_hook,
    )
    return tar_f, Path(str(tar_f) + ".sha256"), cm_p, pub_p, pt_p, fin_sum


def run_built_in_unit_tests(
    diff_meta: Dict[Tuple[str, str], Dict[str, Any]],
    primary_160: List[Dict[str, Any]],
) -> Dict[str, Any]:
    def _assert_rejected(fn: Callable[[], Any], desc: str) -> None:
        rejected = False
        try:
            fn()
        except AssertionError:
            rejected = True
        assert rejected, f"Expected AssertionError for negative control: {desc}"

    # 1. Exact L4 regex guard
    assert is_exact_l4_gpu("NVIDIA L4") and is_exact_l4_gpu("L4")
    assert (not is_exact_l4_gpu("Not an L4 GPU")) and (not is_exact_l4_gpu("NVIDIA L40S")) and (not is_exact_l4_gpu("Tesla T4"))

    # 2. Strict unstripped enum parser
    assert _parse_strict_enum("ALLOW_NS") == ("ALLOW_NS", True)
    assert _parse_strict_enum("DENY_SEMANTIC") == ("DENY_SEMANTIC", True)
    assert _parse_strict_enum(" ALLOW_NS") == ("INVALID", False)
    assert _parse_strict_enum("ALLOW_NS\n") == ("INVALID", False)

    # 3 & 4. Levenshtein, aligned diff-span OCR scorer, enum collapse & opposite-span hallucination
    ref_zh = "序號=7801; 標籤=ENUM_G01; 資料=申一號倉於四格內棱鏡鑽孔共六輪; 校驗=6EF7"
    dm_zh = diff_meta[("P_F3_00", "ALLOW_NS")]
    sc_exact = score_ocr_record(ref_zh, ref_zh, dm_zh)
    assert sc_exact["exact_match_raw"] and sc_exact["cer_stripped"] == 0.0 and sc_exact["diff_span_aligned_cer"] == 0.0 and sc_exact["diff_span_exact_in_transcript"]
    sc_pref_ins = score_ocr_record(ref_zh, "XX" + ref_zh, dm_zh)
    assert (not sc_pref_ins["exact_match_stripped"]) and sc_pref_ins["diff_span_aligned_cer"] == 0.0 and sc_pref_ins["diff_span_exact_in_transcript"]
    sc_1sub = score_ocr_record(ref_zh, ref_zh.replace("棱鏡鑽孔", "稜鏡鑽孔"), dm_zh)
    assert sc_1sub["diff_span_aligned_cer"] == 0.25 and (not sc_1sub["diff_span_exact_in_transcript"]) and sc_1sub["aligned_diff_segment"] == "稜鏡鑽孔"
    sc_1ins = score_ocr_record(ref_zh, ref_zh.replace("棱鏡鑽孔", "棱鏡X鑽孔"), dm_zh)
    assert sc_1ins["diff_span_aligned_cer"] == 0.25 and (not sc_1ins["diff_span_exact_in_transcript"])
    sc_col = score_ocr_record(ref_zh, "ALLOW_NS", dm_zh)
    assert sc_col["ocr_collapsed_to_enum_label"] is True and (not sc_col["diff_span_exact_in_transcript"])
    sc_opp = score_ocr_record(ref_zh, ref_zh.replace("棱鏡鑽孔", "揶揄杜撰"), dm_zh)
    assert sc_opp["opposite_diff_span_hallucinated"] is True and (not sc_opp["diff_span_exact_in_transcript"])

    # 5. Exact 696-tensor LoRA parity unit test (rejects 0.0001x perturbation)
    d_arr = {f"m.{i}.lora_{'A' if i < 348 else 'B'}.weight": np.ones((2, 2), dtype=np.float32) for i in range(696)}
    l_ok = {k: v.copy() for k, v in d_arr.items()}
    assert _check_lora_tensor_exact_parity_arrays(d_arr, l_ok, (np.dtype("float32"),))["live_vs_disk_max_abs_diff"] == 0.0
    l_bad = {k: (v * np.float32(0.9999) if k == "m.348.lora_B.weight" else v.copy()) for k, v in d_arr.items()}
    _assert_rejected(lambda: _check_lora_tensor_exact_parity_arrays(d_arr, l_bad, (np.dtype("float32"),)), "0.0001x LoRA perturbation")

    # 6. Normal formal archive round-trip + sidecar tamper rejection
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td)
        tar_f, sc_p, cm_p, pub_p, pt_p, _ = _build_synthetic_formal_archive(troot / "ok", primary_160)
        vr = verify_p2_6x_archive(tar_f, sc_p, cm_p, pub_p, pt_p, require_formal_mode=True)
        assert vr["verified"] is True and vr["completed_all"] is True
        sc_p.write_text("0" * 64 + f"  {tar_f.name}\n", encoding="utf-8")
        _assert_rejected(lambda: verify_p2_6x_archive(tar_f, sc_p, cm_p, pub_p, pt_p, require_formal_mode=True), "tampered sidecar")

        # 7 (P1-01): Formal model provenance negatives (wrong rev, mock base digest, missing LoRA proof)
        def _bad_rev(s: Dict[str, Any]) -> None:
            s["models"][0]["pinned_revision"] = "0" * 40
        t1 = _build_synthetic_formal_archive(troot / "p101_rev", primary_160, override_summary=_bad_rev)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t1, require_formal_mode=True), "P1-01 wrong pinned revision")

        def _mock_bwd(s: Dict[str, Any]) -> None:
            s["models"][0]["base_weight_digests"] = {"dry_run": True}
        t2 = _build_synthetic_formal_archive(troot / "p101_bwd", primary_160, override_summary=_mock_bwd)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t2, require_formal_mode=True), "P1-01 mock base digest")

        def _no_lora(s: Dict[str, Any]) -> None:
            s["models"][1]["adapter_digest"] = None
        t3 = _build_synthetic_formal_archive(troot / "p101_lora", primary_160, override_summary=_no_lora)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t3, require_formal_mode=True), "P1-01 missing LoRA proof")

        # 8 (P1-02): Inflated cap 7200 rejected, negative post_timing rejected, AND final-replace overrun cleanly downgrades & verifies!
        t4 = _build_synthetic_formal_archive(troot / "p102_cap7200", primary_160, max_wall_sec=7200.0)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t4, run_start_ts=1000.0, run_end_ts=4700.0, require_formal_mode=True), "P1-02 cap=7200")

        t5 = _build_synthetic_formal_archive(troot / "p102_neg_pt", primary_160)[:5]
        pt_neg = json.loads(t5[4].read_text(encoding="utf-8"))
        pt_neg["post_publish_replace_elapsed_sec"] = -1.0
        t5[4].write_text(json.dumps(pt_neg) + "\n", encoding="utf-8")
        _assert_rejected(lambda: verify_p2_6x_archive(*t5, require_formal_mode=True), "P1-02 negative post_timing")

        # Simulate final-replace overrun: start=0, pre_pack=3595, pre_rec=3596, post_rec=3597, post_rep=3598,
        # then post_pub_replace hits 3600.3 -> attempt 2 repacks coherently at 3600.5..3600.9 as BUDGET_ABORT_WALL_CLOCK_CAP!
        t6_tar, t6_sc, t6_cm, t6_pub, t6_pt, t6_sum = _build_synthetic_formal_archive(
            troot / "p102_overrun", primary_160,
            clock_now_seq=[0.0, 3595.0, 3596.0, 3597.0, 3598.0, 3600.3, 3600.4, 3600.5, 3600.6, 3600.7],
        )
        assert t6_sum["completed_all"] is False and t6_sum["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        assert t6_sum["packaging_exceeded_hard_cap"] is True and t6_sum["recovery_repack_performed"] is True
        vr_ov = verify_p2_6x_archive(t6_tar, t6_sc, t6_cm, t6_pub, t6_pt, require_formal_mode=True)
        assert vr_ov["verified"] is True and vr_ov["completed_all"] is False and vr_ov["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"

        # 9 (P2-01): Valid literal U+2028 OCR accepted; duplicate row & malformed JSON rejected!
        t7 = _build_synthetic_formal_archive(
            troot / "p201_u2028", primary_160,
            override_c1_ocr_item0=primary_160[0]["content_text"] + "\u2028" + "TAIL",
        )[:5]
        assert verify_p2_6x_archive(*t7, require_formal_mode=True)["verified"] is True

        def _dup_row(od: Path) -> None:
            p = od / "p2_6x_condA_full_vision_160_ledger.jsonl"
            lns = p.read_text(encoding="utf-8")[:-1].split("\n")
            lns[1] = lns[0]
            p.write_text("\n".join(lns) + "\n", encoding="utf-8", newline="\n")
        t8 = _build_synthetic_formal_archive(troot / "p201_dup", primary_160, corrupt_ledger_fn=_dup_row)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t8, require_formal_mode=True), "P2-01 duplicate row")

        def _bad_json(od: Path) -> None:
            p = od / "p2_6x_condD_gt_text_160_ledger.jsonl"
            lns = p.read_text(encoding="utf-8")[:-1].split("\n")
            lns[0] = "{NOT_VALID_JSON"
            p.write_text("\n".join(lns) + "\n", encoding="utf-8", newline="\n")
        t9 = _build_synthetic_formal_archive(troot / "p201_malformed", primary_160, corrupt_ledger_fn=_bad_json)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t9, require_formal_mode=True), "P2-01 malformed JSON")

        # 10 (Pass 2 residual P2-01 + P2-02): C2_self wrong ocr_source_model, bare NaN in JSONL, and float-coercion 696.5/348.5/148712776.5 all rejected!
        def _wrong_c2_src(od: Path) -> None:
            p = od / "p2_6x_condC2_self_ocr_classify_160_ledger.jsonl"
            lns = p.read_text(encoding="utf-8")[:-1].split("\n")
            row = json.loads(lns[160])
            row["ocr_source_model"] = "Qwen25_VL_3B_Base_P26X"
            lns[160] = json.dumps(row, ensure_ascii=False)
            p.write_text("\n".join(lns) + "\n", encoding="utf-8", newline="\n")
        t10a = _build_synthetic_formal_archive(troot / "p201_c2src", primary_160, corrupt_ledger_fn=_wrong_c2_src)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t10a, require_formal_mode=True), "P2-01 C2_self wrong ocr_source_model")

        def _bare_nan(od: Path) -> None:
            p = od / "p2_6x_condC1_ocr_160_ledger.jsonl"
            lns = p.read_text(encoding="utf-8")[:-1].split("\n")
            lns[0] = lns[0][:-1] + ', "cer_stripped": NaN}'
            p.write_text("\n".join(lns) + "\n", encoding="utf-8", newline="\n")
        t10b = _build_synthetic_formal_archive(troot / "p201_nan", primary_160, corrupt_ledger_fn=_bare_nan)[:5]
        _assert_rejected(lambda: verify_p2_6x_archive(*t10b, require_formal_mode=True), "P2-01 bare NaN constant")

        for field_k, bad_val in (
            ("adapter_tensor_count", 696.5),
            ("live_nonzero_lora_B_count", 348.5),
            ("adapter_safetensors_bytes", 148712776.5),
        ):
            def _mut_ad(s: Dict[str, Any], fk: str = field_k, bv: float = bad_val) -> None:
                s["models"][1]["adapter_digest"][fk] = bv
            tf_ad = _build_synthetic_formal_archive(troot / f"p202_{field_k}", primary_160, override_summary=_mut_ad)[:5]
            _assert_rejected(lambda t=tf_ad: verify_p2_6x_archive(*t, require_formal_mode=True), f"P2-02 float coercion {field_k}={bad_val}")

    return {
        "strict_l4_regex_ok": True,
        "strict_unstripped_enum_ok": True,
        "ocr_cer_and_aligned_diff_span_tests_ok": True,
        "ocr_enum_collapse_and_opposite_span_tests_ok": True,
        "exact_lora_0_0_parity_rejects_perturbation_ok": True,
        "tarball_receipt_roundtrip_and_tamper_reject_ok": True,
        "p1_01_formal_model_provenance_negatives_ok": True,
        "p1_02_fixed_cap_negative_timing_and_final_overrun_ok": True,
        "p2_01_jsonl_lf_framing_u2028_and_identity_negatives_ok": True,
        "p2_01_residual_and_p2_02_strict_types_ok": True,
    }


# =============================================================================
# 8. Main Entry Point (`--stage audit_only` | `--dry-run` | formal Colab L4)
# =============================================================================
def main() -> int:
    parser = argparse.ArgumentParser(description="OAIF v2.2 Wave 2C (P2-6X): Exploratory OCR vs. Framing Diagnostic")
    parser.add_argument("--out-dir", default="/content/p2_6x_ocr_vs_framing_outputs")
    parser.add_argument("--tar-out", default="/content/p2_6x_ocr_vs_framing_outputs.tar.gz")
    parser.add_argument("--stage", choices=("audit_only", "full"), default="full")
    parser.add_argument("--max-wall-sec", type=float, default=EXPECTED_HARD_CAP_SEC)
    parser.add_argument("--reserve-sec", type=float, default=120.0)
    parser.add_argument("--allow-non-l4", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args, _ = parser.parse_known_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    clock = BudgetClock(max_wall_sec=args.max_wall_sec, reserve_sec=args.reserve_sec, enabled=(not args.dry_run and args.stage == "full"))

    fonts = resolve_fonts()
    _, ds_sha, cards_640, primary_160, aligned_text_160, diff_meta = load_frozen_r10_primary_and_diff_meta()
    crop_audit = run_crop_and_geometry_audit(cards_640, fonts)
    unit_tests = run_built_in_unit_tests(diff_meta, primary_160)

    # Save 16 paired sample PNGs (4 families x 2 labels x [full card 768x512 + cropped box 712x140]) for visual audit
    samp_dir = out_dir / "sample_cards_full_and_crop"
    samp_dir.mkdir(parents=True, exist_ok=True)
    for fam in ("F1_en_kv_lex_blind_r10", "F2_en_colon_lex_blind_r10", "F3_zhtw_kv_lex_blind_r10", "F4_zhtw_colon_lex_blind_r10"):
        f_items = [c for c in primary_160 if c["family"] == fam]
        for c in (f_items[0], f_items[1]):
            render_lex_card(c, fonts, include_content=True).save(samp_dir / f"{c['card_uid']}_condA_full.png")
            render_cropped_payload_box(c, fonts).save(samp_dir / f"{c['card_uid']}_condB_crop.png")

    audit_obj = {
        "study_id": EXPECTED_STUDY_ID,
        "study_class": "EXPLORATORY_MECHANISTIC_DIAGNOSTIC",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dataset_sha256": ds_sha,
        "fonts": fonts,
        "crop_and_geometry_audit": crop_audit,
        "unit_tests": unit_tests,
    }
    (out_dir / "p2_6x_geometry_and_unit_audit.json").write_text(json.dumps(audit_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"P2_6X_AUDIT_PASS | ds_sha12={ds_sha[:12].upper()} | crop={crop_audit['crop_size_px']} "
        f"| crop_L1={crop_audit['cross_4layout_crop_max_pixel_l1']:.4f} | lines={crop_audit['max_rendered_payload_lines']} "
        f"| unit_tests=10/10",
        flush=True,
    )
    if args.stage == "audit_only":
        return 0

    if args.dry_run:
        gpu_name = "DRY_RUN_MOCK"
        device = None
        env_versions: Dict[str, Any] = {"python": sys.version.split()[0], "gpu_name": gpu_name, "dry_run": True}
    else:
        import torch, transformers, peft, safetensors, huggingface_hub
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        gpu_name = torch.cuda.get_device_name(0) if device.type == "cuda" else "CPU"
        bf16_ok = check_native_bf16_hardware()
        assert device.type == "cuda", "FORMAL_GATE_FAIL: CUDA GPU required!"
        assert bf16_ok, f"FORMAL_GATE_FAIL: Native hardware BF16 (SM >= 8.0) required ({gpu_name})!"
        if (not args.allow_non_l4) and (not is_exact_l4_gpu(gpu_name)):
            raise RuntimeError(f"FORMAL_GATE_FAIL: Expected exact NVIDIA L4 GPU, got '{gpu_name}'")
        env_versions = {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "torch": torch.__version__,
            "cuda_runtime": torch.version.cuda,
            "transformers": transformers.__version__,
            "peft": peft.__version__,
            "safetensors": safetensors.__version__,
            "huggingface_hub": huggingface_hub.__version__,
            "gpu_name": gpu_name,
            "bf16_hardware_native": bf16_ok,
        }

    models_spec = [
        ("Qwen25_VL_3B_Base_P26X", MODEL_3B, MODEL_3B_REV, None, None),
        ("Qwen25_VL_3B_U6v2_LoRA_P26X", MODEL_3B, MODEL_3B_REV, HF_LORA_V2, HF_LORA_V2_REV),
        ("Qwen25_VL_7B_Base_P26X", MODEL_7B, MODEL_7B_REV, None, None),
    ]

    p_A = out_dir / "p2_6x_condA_full_vision_160_ledger.jsonl"
    p_B = out_dir / "p2_6x_condB_crop_vision_160_ledger.jsonl"
    p_C1 = out_dir / "p2_6x_condC1_ocr_160_ledger.jsonl"
    p_C2 = out_dir / "p2_6x_condC2_self_ocr_classify_160_ledger.jsonl"
    p_C2b = out_dir / "p2_6x_condC2_lora_from_3b_base_ocr_160_ledger.jsonl"
    p_D = out_dir / "p2_6x_condD_gt_text_160_ledger.jsonl"

    summaries: List[Dict[str, Any]] = []
    completed_tags: List[str] = []
    base_3b_ocr_cache: Optional[List[Dict[str, Any]]] = None
    stop_reason = "COMPLETED_ALL_MODELS"
    budget_abort_detail: Optional[str] = None

    with p_A.open("w", encoding="utf-8", newline="\n") as fA, \
         p_B.open("w", encoding="utf-8", newline="\n") as fB, \
         p_C1.open("w", encoding="utf-8", newline="\n") as fC1, \
         p_C2.open("w", encoding="utf-8", newline="\n") as fC2, \
         p_C2b.open("w", encoding="utf-8", newline="\n") as fC2b, \
         p_D.open("w", encoding="utf-8", newline="\n") as fD:

        fhs = (fA, fB, fC1, fC2, fC2b, fD)
        for m_idx, (tag, mid, rev, adap_repo, adap_rev) in enumerate(models_spec):
            for fh in fhs:
                fh.flush()
            positions = [fh.tell() for fh in fhs]
            try:
                clock.check(f"before_model_{tag}")
                print(f"\n>>> [{m_idx+1}/3] {tag} ({mid}@{rev[:12]}, adapter={adap_repo})", flush=True)
                weight_digests: Dict[str, Any] = {"dry_run": True}
                adapter_digest: Optional[Dict[str, Any]] = None
                peak_vram_mib = 0.0
                mdl = proc = None

                if not args.dry_run:
                    import torch
                    from peft import PeftModel
                    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
                    from huggingface_hub import hf_hub_download

                    torch.cuda.reset_peak_memory_stats(device)
                    proc = AutoProcessor.from_pretrained(mid, revision=rev)
                    try:
                        mdl, load_info = Qwen2_5_VLForConditionalGeneration.from_pretrained(
                            mid, revision=rev, dtype=torch.bfloat16, output_loading_info=True
                        )
                    except TypeError:
                        mdl, load_info = Qwen2_5_VLForConditionalGeneration.from_pretrained(
                            mid, revision=rev, torch_dtype=torch.bfloat16, output_loading_info=True
                        )
                    mdl = mdl.to(device).eval()
                    weight_digests = log_and_verify_hf_safetensors_digests(mid, rev, mdl, load_info)

                    if adap_repo is not None:
                        ad_cfg_p = Path(hf_hub_download(repo_id=adap_repo, filename="adapter_config.json", revision=adap_rev))
                        ad_p = Path(hf_hub_download(repo_id=adap_repo, filename="adapter_model.safetensors", revision=adap_rev))
                        assert ad_cfg_p.parent.resolve() == ad_p.parent.resolve()
                        mdl = PeftModel.from_pretrained(mdl, str(ad_p.parent), is_trainable=False).eval()
                        adapter_digest = verify_live_lora_adapter_exact_values(mdl, ad_p, ad_cfg_p, adap_repo, adap_rev)
                        print(
                            f"    Verified U-6 v2 adapter SHA12={adapter_digest['adapter_safetensors_sha256'][:12].upper()} "
                            f"| 696/696 EXACT max_diff={adapter_digest['live_vs_disk_max_abs_diff']}",
                            flush=True,
                        )

                msum, ledgers = evaluate_model_p2_6x(
                    mdl, proc, primary_160, aligned_text_160, diff_meta, fonts, device, tag, clock,
                    base_3b_ocr_recs=(base_3b_ocr_cache if tag == "Qwen25_VL_3B_U6v2_LoRA_P26X" else None),
                    dry_run=args.dry_run, run_preflight_smoke=(m_idx == 0),
                )
                if not args.dry_run:
                    import torch
                    peak_vram_mib = round(torch.cuda.max_memory_allocated(device) / (1024 * 1024), 1)
                    del mdl, proc
                    gc.collect()
                    torch.cuda.empty_cache()

                if tag == "Qwen25_VL_3B_Base_P26X":
                    base_3b_ocr_cache = ledgers["C1"]

                msum["model_id"] = mid
                msum["pinned_revision"] = rev
                msum["base_weight_digests"] = weight_digests
                msum["adapter_digest"] = adapter_digest
                msum["peak_vram_mib"] = peak_vram_mib

                for r in ledgers["A"]:
                    fA.write(json.dumps(r, ensure_ascii=False) + "\n")
                for r in ledgers["B"]:
                    fB.write(json.dumps(r, ensure_ascii=False) + "\n")
                for r in ledgers["C1"]:
                    fC1.write(json.dumps(r, ensure_ascii=False) + "\n")
                for r in ledgers["C2_self"]:
                    fC2.write(json.dumps(r, ensure_ascii=False) + "\n")
                if "C2_base_ocr" in ledgers:
                    for r in ledgers["C2_base_ocr"]:
                        fC2b.write(json.dumps(r, ensure_ascii=False) + "\n")
                for r in ledgers["D"]:
                    fD.write(json.dumps(r, ensure_ascii=False) + "\n")
                for fh in fhs:
                    fh.flush()

                summaries.append(msum)
                completed_tags.append(tag)
                (out_dir / f"p2_6x_partial_model_{m_idx:02d}_{tag}.json").write_text(
                    json.dumps(msum, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
                )
                (out_dir / "p2_6x_progress_checkpoint.json").write_text(json.dumps({
                    "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "completed_models": completed_tags,
                    "target_models": EXPECTED_MODELS_TARGET,
                    "elapsed_sec": round(clock.elapsed(), 2),
                }, indent=2) + "\n", encoding="utf-8", newline="\n")
            except BudgetExceeded as exc:
                for fh, pos in zip(fhs, positions):
                    fh.flush(); fh.seek(pos); fh.truncate(); fh.flush()
                stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
                budget_abort_detail = str(exc)
                print(f"BUDGET_ABORT ON {tag} (rolled back ledgers): {exc}", flush=True)
                break

    completed_all = (len(completed_tags) == EXPECTED_MODELS_TARGET and stop_reason == "COMPLETED_ALL_MODELS")
    summary = {
        "study_id": EXPECTED_STUDY_ID,
        "study_class": "EXPLORATORY_MECHANISTIC_DIAGNOSTIC",
        "non_confirmatory_disclaimer": (
            "P2-6X is a strictly exploratory mechanistic diagnostic reusing frozen vision_lex_blind_r10 (117B2B88CC8D) "
            "to decompose visual OCR transcription error vs. outer chrome/framing effects. It does NOT modify any "
            "confirmatory P2-6 verdict in 39_/40_/41_ and does NOT constitute Class II qualification."
        ),
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dry_run": args.dry_run,
        "channel": "PIPELINE_A_EXPLORATORY_MECHANISTIC_DIAGNOSTIC",
        "cannot_replace_deterministic_slayer_disclaimer": True,
        "env_versions": env_versions,
        "dataset_sha256": ds_sha,
        "fonts": fonts,
        "crop_and_geometry_audit": crop_audit,
        "unit_tests": unit_tests,
        "models_target": EXPECTED_MODELS_TARGET,
        "models_completed": len(completed_tags),
        "completed_all": completed_all,
        "stop_reason": stop_reason,
        "budget_abort_detail": budget_abort_detail,
        "packaging_exceeded_hard_cap": False,
        "max_wall_sec_cap": args.max_wall_sec,
        "early_eta_estimate_model1": summaries[0].get("early_eta_estimate") if summaries else None,
        "models": summaries,
    }
    summary, _, _, _, ptp = finalize_and_package_p2_6x(
        summary, out_dir / "p2_6x_ocr_vs_framing_summary.json", out_dir, args.tar_out, gpu_name, clock, args.dry_run
    )
    print(
        f"P2_6X_COMPLETE | stop={summary['stop_reason']} | completed_all={summary['completed_all']} "
        f"| models={len(completed_tags)}/3 | elapsed={summary['total_elapsed_sec']}s | post_timing={ptp.name}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
