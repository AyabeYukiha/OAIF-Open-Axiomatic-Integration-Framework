#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
OAIF v2.2 Phase 2 Wave 2B (`P2-4` v8): U-5 x Suite A 3-Generation Intergenerational Neural Chain
================================================================================================
Self-contained Google Colab NVIDIA L4 script (`PyTorch + safetensors`).
Budget Target: ~14-16 CU (~2.3h with verified exact KV-cache decoding & v8 explicit binary-step
Tier-2 trace, `slot_len=208`, `steps=800/1000`, `lr=1e-3`; hard monotonic cap `11700s` <= 22 CU).
Supports `--dry-run` locally to verify 100% of logic, fixed-slot token/exposure parity
(under early-EOS, missing-TRACE, overlength & 401-rejection stress tests), prompt-only
corruption injection, raw vs effective sentinel handoff separation, descriptive-only
non-negative transfer rate reporting, exact N=6 sign-flip inference on true paired diffs,
atomic mid-lineage rollback, 5/5 pre-publish fsync (incl. tar.gz staging, zero swallowed EIO)
+ 4-gate hard-cap finalizer + post-replace `.published.json` completion proof, pre-locked
hard-cap & external clock enforcement (`11700s`), duplicate-member rejection, and exact
6-lineage / 108-run / 18 unique pre-registered Lineage-0 BF16 safetensors completeness.

REMEDIATIONS CLOSED THROUGH v7 (10/10 Astra Wave 2B Pass 1–6 Findings Closed):
  - P1-04-01, P1-04-02, P1-04-03, P2-04-04 [CLOSED by Astra Pass 2–6].
  - P1-COMMON-01 [v7 — Closes Pass 6 A1/A2/A3/B1]: Exact `\\bL4\\b` GPU regex, non-emulated
      hardware BF16 check, monotonic `BudgetClock`, atomic rollback; genuine 5/5 `os.fsync`
      (summary, manifest, `tar.gz.staging.tmp`, sidecar, `.commit.json.staging.tmp`, zero
      swallowed `OSError`) BEFORE Gate 2 and BEFORE ANY `os.replace`; post-replace `.published.json`
      proof (`OAIF_WAVE2B_PUBLISH_PROOF_v7`); verifier & Cell 3 pin pre-locked `EXPECTED_HARD_CAP_SEC = 11700.0`
      and `EXPECTED_LINEAGES = 6` (`108` runs) rather than trusting receipts, require independent
      `run_start_ts`/`run_end_ts` on `completed_all=True`, reject `0/0` & `1/1` fake completion,
      and verify exact 18 unique pre-registered L0 checkpoint tags & physical files!
"""

from __future__ import annotations

import argparse
import datetime as dt
import gc
import hashlib
import io
import itertools
import json
import math
import os
import random
import re
import statistics
import sys
import tarfile
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

try:
    import safetensors
    from safetensors.torch import save_file as save_safetensors
    HAS_SAFETENSORS = True
    SAFETENSORS_VER = getattr(safetensors, "__version__", "unknown")
except ImportError:
    HAS_SAFETENSORS = False
    SAFETENSORS_VER = "missing"


# =============================================================================
# 1. Exact 49-Token Symbolic Vocabulary (Parity with OAIF U-5 / P2-2)
# =============================================================================
BASE_SPECIAL = ["<PAD>", "<BOS>", "<EOS>", "<SEP>"]
BASE_VOCAB = BASE_SPECIAL + [
    "SYS", "M=", "Q:", "ANS:", "EDGES:", "TRACE:", "END",
    "A0", "A1", "A2", "A3", "A4",
    "D0=", "D1=", "YES", "NO",
    "->", "=", "+", "*", "%", "(", ")", ";", ",", "|",
    *[str(i) for i in range(18)],
]
assert len(BASE_VOCAB) == 48
EXT_VOCAB = BASE_VOCAB + ["<FILL>"]
assert len(EXT_VOCAB) == 49
TOK2ID = {t: i for i, t in enumerate(EXT_VOCAB)}
ID2TOK = {i: t for i, t in enumerate(EXT_VOCAB)}
PAD_ID = TOK2ID["<PAD>"]
BOS_ID = TOK2ID["<BOS>"]
EOS_ID = TOK2ID["<EOS>"]
SEP_ID = TOK2ID["<SEP>"]
FILL_ID = TOK2ID["<FILL>"]

MODULUS = 11
SLOT_LEN = 208  # Fixed per-record training slot length (max prompt 55 + max binary-trace gen 147 = 198 <= 208)
EXPECTED_HARD_CAP_SEC = 11700.0
EXPECTED_LINEAGES = 6
EXPECTED_ARMS = ("Arm_A_compact", "Arm_B_trace")
EXPECTED_CKPT_NODES_PER_ARM = (
    "C0_G0", "C1_G1", "C1_G2", "C1_G3", "C23_shared_G1", "C2_G2", "C2_G3", "C3_G2", "C3_G3",
)
EXPECTED_L0_CKPT_TAGS = {
    f"L0_{arm}_{node}" for arm in EXPECTED_ARMS for node in EXPECTED_CKPT_NODES_PER_ARM
}
assert len(EXPECTED_L0_CKPT_TAGS) == 18


def encode_toks(toks: List[str]) -> List[int]:
    return [TOK2ID[t] for t in toks]


def decode_ids(ids: List[int]) -> List[str]:
    return [ID2TOK[i] for i in ids]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def sha256_int_list(arr: List[int]) -> str:
    return hashlib.sha256(json.dumps(arr, separators=(",", ":")).encode("utf-8")).hexdigest()


def wilson_ci95(k: int, n: int) -> List[float]:
    if n <= 0:
        return [0.0, 1.0]
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z * z / n
    c = (p + z * z / (2.0 * n)) / denom
    h = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return [round(max(0.0, c - h), 6), round(min(1.0, c + h), 6)]


def exact_paired_sign_flip_test(diffs: List[float]) -> Dict[str, Any]:
    """Exact two-sided paired sign-flip test over all 2^N enumerations (N <= 12)."""
    n = len(diffs)
    if n == 0:
        return {"n": 0, "mean": None, "sd": None, "t_ci95": None, "exact_two_sided_p": None, "min_achievable_p": None}
    obs_mean = statistics.fmean(diffs)
    abs_obs = abs(obs_mean)
    sd = statistics.stdev(diffs) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 0 else 0.0
    t_crit_map = {1: 12.706205, 2: 4.302653, 3: 3.182446, 4: 2.776445, 5: 2.570582, 6: 2.446912, 7: 2.364624}
    t_crit = t_crit_map.get(n - 1, 1.959964)
    half = t_crit * se

    total = 1 << n
    extreme = 0
    for signs in itertools.product((-1.0, 1.0), repeat=n):
        m = sum(s * d for s, d in zip(signs, diffs)) / n
        if abs(m) >= abs_obs - 1e-12:
            extreme += 1
    p_exact = extreme / total
    return {
        "n": n,
        "raw_diffs": [round(x, 6) for x in diffs],
        "mean": round(obs_mean, 6),
        "sd": round(sd, 6),
        "t_ci95": [round(obs_mean - half, 6), round(obs_mean + half, 6)],
        "exact_two_sided_p": round(p_exact, 6),
        "exact_permutations_enumerated": total,
        "min_achievable_p": round(2.0 / total, 6),
        "inference_method": f"exact_paired_sign_flip_2_pow_{n}",
    }


def descriptive_lineage_summary(vals: List[Optional[float]], denominator_label: str) -> Dict[str, Any]:
    """Descriptive-only summary for single non-negative transfer rates (NO invalid sign-flip vs 0!)."""
    valid = [float(v) for v in vals if v is not None]
    n = len(valid)
    if n == 0:
        return {
            "n_total": len(vals),
            "n_valid": 0,
            "denominator_label": denominator_label,
            "raw_values": vals,
            "mean": None,
            "sd": None,
            "min": None,
            "max": None,
            "t_ci95": None,
            "inference_method": "descriptive_only_nonnegative_rate_no_sign_flip_vs_zero",
        }
    mu = statistics.fmean(valid)
    sd = statistics.stdev(valid) if n > 1 else 0.0
    se = sd / math.sqrt(n)
    t_crit_map = {1: 12.706205, 2: 4.302653, 3: 3.182446, 4: 2.776445, 5: 2.570582, 6: 2.446912, 7: 2.364624}
    half = t_crit_map.get(n - 1, 1.959964) * se
    return {
        "n_total": len(vals),
        "n_valid": n,
        "denominator_label": denominator_label,
        "raw_values": [None if v is None else round(float(v), 6) for v in vals],
        "mean": round(mu, 6),
        "sd": round(sd, 6),
        "min": round(min(valid), 6),
        "max": round(max(valid), 6),
        "t_ci95": [round(max(0.0, mu - half), 6), round(min(1.0, mu + half), 6)],
        "inference_method": "descriptive_only_nonnegative_rate_no_sign_flip_vs_zero",
    }


class BudgetExceeded(RuntimeError):
    """Raised immediately whenever the monotonic wall-clock budget deadline is reached."""


class BudgetClock:
    """Monotonic deadline enforcer with dedicated packaging reserve (fixes P1-COMMON-01!)."""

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

    def remaining_work_sec(self) -> float:
        return float(self.work_deadline - self.now_fn())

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
    """Exact model token match accepting NVIDIA/Tesla L4 while rejecting L40, L40S, T4, etc."""
    return bool(re.search(r"\bL4\b", gpu_name.upper()))


def check_native_bf16_hardware() -> bool:
    """Verify native hardware BF16 (excluding software emulation on older SM < 8.0 GPUs)."""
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
# 2. 4,974,720-Param (~5.0M) Pre-Norm RoPE + SwiGLU Nano-Transformer
# =============================================================================
class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        norm = x.float().pow(2).mean(-1, keepdim=True).add(self.eps).rsqrt()
        return (x.float() * norm).type_as(x) * self.weight


def precompute_rope(head_dim: int, max_seq: int, base: float = 10000.0) -> Tuple[torch.Tensor, torch.Tensor]:
    inv_freq = 1.0 / (base ** (torch.arange(0, head_dim, 2, dtype=torch.float32) / head_dim))
    t = torch.arange(max_seq, dtype=torch.float32)
    freqs = torch.outer(t, inv_freq)
    return freqs.cos(), freqs.sin()


def apply_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor, pos_offset: int = 0) -> torch.Tensor:
    t = x.shape[2]
    c = cos[pos_offset : pos_offset + t].unsqueeze(0).unsqueeze(0).to(x.dtype)
    s = sin[pos_offset : pos_offset + t].unsqueeze(0).unsqueeze(0).to(x.dtype)
    x1, x2 = x[..., ::2], x[..., 1::2]
    return torch.stack((x1 * c - x2 * s, x1 * s + x2 * c), dim=-1).flatten(-2)


class CausalSelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int) -> None:
        super().__init__()
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model, bias=False)
        self.proj = nn.Linear(d_model, d_model, bias=False)

    def forward(self, x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
        b, t, c = x.shape
        qkv = self.qkv(x).reshape(b, t, 3, self.n_heads, self.head_dim)
        q, k, v = qkv.unbind(dim=2)
        q = apply_rope(q.transpose(1, 2), cos, sin)
        k = apply_rope(k.transpose(1, 2), cos, sin)
        v = v.transpose(1, 2)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        return self.proj(y.transpose(1, 2).contiguous().reshape(b, t, c))

    def forward_cached(
        self,
        x: torch.Tensor,
        cos: torch.Tensor,
        sin: torch.Tensor,
        kv_cache: Optional[Tuple[torch.Tensor, torch.Tensor]],
        pos_offset: int,
    ) -> Tuple[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]:
        b, t, c = x.shape
        qkv = self.qkv(x).reshape(b, t, 3, self.n_heads, self.head_dim)
        q, k, v = qkv.unbind(dim=2)
        q = apply_rope(q.transpose(1, 2), cos, sin, pos_offset=pos_offset)
        k = apply_rope(k.transpose(1, 2), cos, sin, pos_offset=pos_offset)
        v = v.transpose(1, 2)
        if kv_cache is not None:
            pk, pv = kv_cache
            k = torch.cat([pk, k], dim=2)
            v = torch.cat([pv, v], dim=2)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=(kv_cache is None))
        return self.proj(y.transpose(1, 2).contiguous().reshape(b, t, c)), (k, v)


class SwiGLU(nn.Module):
    def __init__(self, d_model: int, d_ff: int) -> None:
        super().__init__()
        self.w12 = nn.Linear(d_model, 2 * d_ff, bias=False)
        self.w3 = nn.Linear(d_ff, d_model, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        a, b = self.w12(x).chunk(2, dim=-1)
        return self.w3(F.silu(a) * b)


class TransformerBlock(nn.Module):
    def __init__(self, d_model: int, n_heads: int, d_ff: int) -> None:
        super().__init__()
        self.ln1 = RMSNorm(d_model)
        self.attn = CausalSelfAttention(d_model, n_heads)
        self.ln2 = RMSNorm(d_model)
        self.mlp = SwiGLU(d_model, d_ff)

    def forward(self, x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
        x = x + self.attn(self.ln1(x), cos, sin)
        x = x + self.mlp(self.ln2(x))
        return x

    def forward_cached(
        self,
        x: torch.Tensor,
        cos: torch.Tensor,
        sin: torch.Tensor,
        kv_cache: Optional[Tuple[torch.Tensor, torch.Tensor]],
        pos_offset: int,
    ) -> Tuple[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]:
        attn_out, new_kv = self.attn.forward_cached(self.ln1(x), cos, sin, kv_cache, pos_offset)
        x = x + attn_out
        x = x + self.mlp(self.ln2(x))
        return x, new_kv


class OAIFNano6M(nn.Module):
    """4,974,720-param (~5.0M) Pre-Norm RoPE + SwiGLU Nano-Transformer (vocab=49, d=320, L=4, H=5, d_ff=864)."""

    def __init__(
        self,
        vocab_size: int = 49,
        d_model: int = 320,
        n_layers: int = 4,
        n_heads: int = 5,
        d_ff: int = 864,
        max_seq: int = 256,
    ) -> None:
        super().__init__()
        self.cfg = {
            "model_type": "oaif_nano_5m_crossgen",
            "vocab_size": vocab_size,
            "d_model": d_model,
            "n_layers": n_layers,
            "n_heads": n_heads,
            "d_ff": d_ff,
            "max_seq": max_seq,
        }
        self.tok_emb = nn.Embedding(vocab_size, d_model)
        self.blocks = nn.ModuleList([TransformerBlock(d_model, n_heads, d_ff) for _ in range(n_layers)])
        self.ln_f = RMSNorm(d_model)
        self.lm_head = nn.Linear(d_model, vocab_size, bias=False)
        self.lm_head.weight = self.tok_emb.weight
        cos, sin = precompute_rope(d_model // n_heads, max_seq)
        self.register_buffer("rope_cos", cos, persistent=False)
        self.register_buffer("rope_sin", sin, persistent=False)
        self.apply(self._init_weights)

    def _init_weights(self, m: nn.Module) -> None:
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, mean=0.0, std=0.02)

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.tok_emb(idx)
        for blk in self.blocks:
            x = blk(x, self.rope_cos, self.rope_sin)
        return self.lm_head(self.ln_f(x))

    def forward_with_cache(
        self,
        idx: torch.Tensor,
        kv_cache: Optional[List[Tuple[torch.Tensor, torch.Tensor]]] = None,
        pos_offset: int = 0,
    ) -> Tuple[torch.Tensor, List[Tuple[torch.Tensor, torch.Tensor]]]:
        x = self.tok_emb(idx)
        new_cache: List[Tuple[torch.Tensor, torch.Tensor]] = []
        for li, blk in enumerate(self.blocks):
            layer_kv = None if kv_cache is None else kv_cache[li]
            x, new_kv = blk.forward_cached(x, self.rope_cos, self.rope_sin, layer_kv, pos_offset)
            new_cache.append(new_kv)
        return self.lm_head(self.ln_f(x)), new_cache


def count_unique_params(model: nn.Module) -> int:
    seen: Set[int] = set()
    total = 0
    for p in model.parameters():
        if p.data_ptr() not in seen:
            seen.add(p.data_ptr())
            total += p.numel()
    return total


def state_dict_sha256(model: nn.Module) -> str:
    h = hashlib.sha256()
    for k in sorted(model.state_dict().keys()):
        t = model.state_dict()[k].detach().cpu().contiguous()
        h.update(k.encode("utf-8"))
        h.update(t.view(torch.uint8).numpy().tobytes())
    return h.hexdigest()


def export_bf16_state_and_sha(model: nn.Module, save_path: Optional[Path]) -> Tuple[str, int]:
    sd_bf16 = {
        k: v.detach().to(device="cpu", dtype=torch.bfloat16).contiguous()
        for k, v in model.state_dict().items()
        if k != "lm_head.weight"
    }
    if save_path is not None and HAS_SAFETENSORS:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_safetensors(sd_bf16, str(save_path))
        return sha256_file(save_path), save_path.stat().st_size
    if HAS_SAFETENSORS:
        from safetensors.torch import save as save_safetensors_bytes
        raw = save_safetensors_bytes(sd_bf16)
        return sha256_bytes(raw), len(raw)
    h = hashlib.sha256()
    nbytes = 0
    for k in sorted(sd_bf16.keys()):
        b = sd_bf16[k].view(torch.uint8).numpy().tobytes()
        h.update(k.encode("utf-8"))
        h.update(b)
        nbytes += len(b)
    return h.hexdigest(), nbytes


# =============================================================================
# 3. Mod-11 DAG Generator, Prompt-Only Verifier & Prompt-Only 5% Injector
# =============================================================================
def is_corrupt_slice(c20: int, a0: int) -> bool:
    """Exact 5.00% sub-rule slice on M=11: c20 == 1 (1/6) and a0 in {1,2,3} (3/10) -> 3/60 = 5.00%."""
    return (c20 == 1) and (a0 in (1, 2, 3))


def build_trace_and_ans(
    mod: int,
    a0: int,
    a1: int,
    c20: int,
    c21: int,
    p3: str,
    c32: int,
    c3p: int,
    b3: int,
    pat: str,
    c43: int,
    c4x: int,
    c4y: int,
    d0_yes: str,
    d1_yes: str,
    shift_t2_0: int = 0,
) -> Tuple[List[str], List[str], Dict[str, Any]]:
    p3_val = a0 if p3 == "A0" else a1
    t2_0 = (c20 * a0 + shift_t2_0) % mod
    t2_1 = (c21 * a1) % mod
    a2 = (t2_0 + t2_1) % mod

    t3_0 = (c32 * a2) % mod
    t3_1 = (c3p * p3_val) % mod
    s3 = (t3_0 + t3_1) % mod
    a3 = (s3 + b3) % mod

    t4_0 = (c43 * a3) % mod
    # v8 explicit local binary-step Tier-2 trace (every multiply & mod-11 add is a shared 2-operand step; max len 198 <= 208)
    trace_toks = [
        "TRACE:",
        "A2", "=", str(c20), "*", str(a0), "=", str(t2_0), ",",
        str(c21), "*", str(a1), "=", str(t2_1), ",",
        str(t2_0), "+", str(t2_1), "%", str(mod), "=", str(a2), ";",
        "A3", "=", str(c32), "*", str(a2), "=", str(t3_0), ",",
        str(c3p), "*", str(p3_val), "=", str(t3_1), ",",
        str(t3_0), "+", str(t3_1), "%", str(mod), "=", str(s3), ",",
        str(s3), "+", str(b3), "%", str(mod), "=", str(a3), ";",
    ]
    if pat == "A0_only":
        t4_1 = (c4x * a0) % mod
        a4 = (t4_0 + t4_1) % mod
        trace_toks += [
            "A4", "=", str(c43), "*", str(a3), "=", str(t4_0), ",",
            str(c4x), "*", str(a0), "=", str(t4_1), ",",
            str(t4_0), "+", str(t4_1), "%", str(mod), "=", str(a4), ";",
        ]
    elif pat == "A1_only":
        t4_1 = (c4x * a1) % mod
        a4 = (t4_0 + t4_1) % mod
        trace_toks += [
            "A4", "=", str(c43), "*", str(a3), "=", str(t4_0), ",",
            str(c4x), "*", str(a1), "=", str(t4_1), ",",
            str(t4_0), "+", str(t4_1), "%", str(mod), "=", str(a4), ";",
        ]
    elif pat == "A2_only":
        t4_1 = (c4x * a2) % mod
        a4 = (t4_0 + t4_1) % mod
        trace_toks += [
            "A4", "=", str(c43), "*", str(a3), "=", str(t4_0), ",",
            str(c4x), "*", str(a2), "=", str(t4_1), ",",
            str(t4_0), "+", str(t4_1), "%", str(mod), "=", str(a4), ";",
        ]
    else:
        t4_1 = (c4x * a0) % mod
        t4_2 = (c4y * a1) % mod
        s4 = (t4_0 + t4_1) % mod
        a4 = (s4 + t4_2) % mod
        trace_toks += [
            "A4", "=", str(c43), "*", str(a3), "=", str(t4_0), ",",
            str(c4x), "*", str(a0), "=", str(t4_1), ",",
            str(c4y), "*", str(a1), "=", str(t4_2), ",",
            str(t4_0), "+", str(t4_1), "%", str(mod), "=", str(s4), ",",
            str(s4), "+", str(t4_2), "%", str(mod), "=", str(a4), ";",
        ]

    ans_toks = [
        "ANS:",
        "A2", "=", str(a2), ";",
        "A3", "=", str(a3), ";",
        "A4", "=", str(a4), ";",
        "D0=", d0_yes, ";",
        "D1=", d1_yes,
        "<EOS>",
    ]
    vals = {"A2": a2, "A3": a3, "A4": a4, "D0": d0_yes, "D1": d1_yes}
    return trace_toks, ans_toks, vals


def parse_prompt_spec_only(prompt_ids: List[int]) -> Dict[str, Any]:
    """Strictly prompt-only DAG spec parser (zero access to any hidden labels or GT!)."""
    ptoks = decode_ids(prompt_ids)
    mod = int(ptoks[ptoks.index("M=") + 1])
    a0 = int(ptoks[ptoks.index("A0") + 2])
    a1 = int(ptoks[ptoks.index("A1") + 2])
    i_a2 = ptoks.index("A2")
    c20 = int(ptoks[i_a2 + 3])
    c21 = int(ptoks[i_a2 + 7])
    i_a3 = ptoks.index("A3")
    c32 = int(ptoks[i_a3 + 3])
    c3p = int(ptoks[i_a3 + 7])
    p3 = ptoks[i_a3 + 9]
    b3 = int(ptoks[i_a3 + 11])
    i_a4 = ptoks.index("A4")
    sep_i = ptoks.index("<SEP>")
    eq4 = ptoks[i_a4 + 2 : sep_i]
    c43 = int(eq4[1])
    c4x = int(eq4[5])
    if len(eq4) == 15:
        pat = "A0_and_A1"
        c4y = int(eq4[9])
        a4_parents = ["A3", "A0", "A1"]
    else:
        x_node = eq4[7]
        pat = f"{x_node}_only"
        c4y = 1
        a4_parents = ["A3", x_node]
    d0_yes = "YES" if "A0" in a4_parents else "NO"
    d1_yes = "YES" if "A1" in a4_parents else "NO"
    edges_toks = ["EDGES:", "A0", "->", "A2", ",", "A1", "->", "A2", ",", "A2", "->", "A3", ",", p3, "->", "A3"]
    for pr in a4_parents:
        edges_toks += [",", pr, "->", "A4"]
    edges_toks.append(";")
    return {
        "ptoks": ptoks,
        "mod": mod,
        "a0": a0,
        "a1": a1,
        "c20": c20,
        "c21": c21,
        "p3": p3,
        "c32": c32,
        "c3p": c3p,
        "b3": b3,
        "pat": pat,
        "c43": c43,
        "c4x": c4x,
        "c4y": c4y,
        "d0_yes": d0_yes,
        "d1_yes": d1_yes,
        "edges_toks": edges_toks,
        "in_corrupt_slice": is_corrupt_slice(c20, a0),
    }


def reconstruct_sequence_from_prompt(prompt_ids: List[int], arm: str, shift_t2_0: int = 0) -> Tuple[List[int], Dict[str, Any]]:
    """Reconstruct exact clean (shift=0) or planted-corrupt (shift=1) sequence using ONLY `prompt_ids`."""
    sp = parse_prompt_spec_only(prompt_ids)
    trace_toks, ans_toks, vals = build_trace_and_ans(
        sp["mod"], sp["a0"], sp["a1"], sp["c20"], sp["c21"], sp["p3"],
        sp["c32"], sp["c3p"], sp["b3"], sp["pat"], sp["c43"], sp["c4x"], sp["c4y"],
        sp["d0_yes"], sp["d1_yes"], shift_t2_0=shift_t2_0,
    )
    if arm == "Arm_A_compact":
        seq = encode_toks(sp["ptoks"] + ans_toks)
    else:
        seq = encode_toks(sp["ptoks"] + sp["edges_toks"] + trace_toks + ans_toks)
    return seq, vals


def verify_emitted_sequence_from_prompt(prompt_ids: List[int], full_ids: List[int], arm: str) -> Tuple[bool, List[int]]:
    """
    Independent deterministic external verifier (OAIF v2.1-style):
    Reads ONLY `prompt_ids` to verify `full_ids` and reconstruct the clean replacement sequence.
    """
    verified_clean, clean_gt = reconstruct_sequence_from_prompt(prompt_ids, arm, shift_t2_0=0)
    emitted_tail = decode_ids(full_ids[len(prompt_ids) :])
    parsed = parse_generated_answers(emitted_tail)
    ans_ok = all(parsed[k] == clean_gt[k] for k in ("A2", "A3", "A4", "D0", "D1"))
    return bool(ans_ok and (full_ids == verified_clean)), verified_clean


def inject_coherent_5pct_from_prompt(prompt_ids: List[int], raw_full_ids: List[int], arm: str) -> Tuple[List[int], str]:
    """
    Strictly prompt-only G0->G1 5.00% coherent corruption injector (fixes P1-04-02!):
    Never reads hidden `inst` GT fields; inspects ONLY `prompt_ids` to determine slice membership
    and construct the +1 mod 11 coherent corruption sequence on `S_corrupt`.
    """
    sp = parse_prompt_spec_only(prompt_ids)
    if sp["in_corrupt_slice"]:
        corrupt_seq, _ = reconstruct_sequence_from_prompt(prompt_ids, arm, shift_t2_0=1)
        return corrupt_seq, "PLANTED_5PCT_INJECT"
    return list(raw_full_ids), "KEEP_RAW"


def sample_dag_m11(rng: random.Random, force_corrupt: Optional[bool] = None) -> Dict[str, Any]:
    mod = MODULUS
    while True:
        a0 = rng.randint(1, mod - 1)
        a1 = rng.randint(1, mod - 1)
        c20 = rng.randint(1, 6)
        c21 = rng.randint(1, 6)
        in_slice = is_corrupt_slice(c20, a0)
        if force_corrupt is True and not in_slice:
            continue
        if force_corrupt is False and in_slice:
            continue
        break

    p3 = rng.choice(["A0", "A1"])
    c32 = rng.randint(1, 6)
    c3p = rng.randint(1, 6)
    b3 = rng.randint(1, mod - 1)

    pat = rng.choice(["A0_only", "A1_only", "A2_only", "A0_and_A1"])
    c43 = rng.randint(1, 6)
    c4x = rng.randint(1, 6)
    c4y = rng.randint(1, 6)

    if pat == "A0_only":
        a4_parents = ["A3", "A0"]
        eq4_toks = ["(", str(c43), "*", "A3", "+", str(c4x), "*", "A0", ")", "%", str(mod)]
    elif pat == "A1_only":
        a4_parents = ["A3", "A1"]
        eq4_toks = ["(", str(c43), "*", "A3", "+", str(c4x), "*", "A1", ")", "%", str(mod)]
    elif pat == "A2_only":
        a4_parents = ["A3", "A2"]
        eq4_toks = ["(", str(c43), "*", "A3", "+", str(c4x), "*", "A2", ")", "%", str(mod)]
    else:
        a4_parents = ["A3", "A0", "A1"]
        eq4_toks = ["(", str(c43), "*", "A3", "+", str(c4x), "*", "A0", "+", str(c4y), "*", "A1", ")", "%", str(mod)]

    d0_yes = "YES" if "A0" in a4_parents else "NO"
    d1_yes = "YES" if "A1" in a4_parents else "NO"

    prompt_toks = [
        "<BOS>", "SYS", "M=", str(mod), "|",
        "A0", "=", str(a0), ";",
        "A1", "=", str(a1), ";",
        "A2", "=", "(", str(c20), "*", "A0", "+", str(c21), "*", "A1", ")", "%", str(mod), ";",
        "A3", "=", "(", str(c32), "*", "A2", "+", str(c3p), "*", p3, "+", str(b3), ")", "%", str(mod), ";",
        "A4", "=", *eq4_toks,
        "<SEP>",
    ]
    edges_toks = ["EDGES:", "A0", "->", "A2", ",", "A1", "->", "A2", ",", "A2", "->", "A3", ",", p3, "->", "A3"]
    for pr in a4_parents:
        edges_toks += [",", pr, "->", "A4"]
    edges_toks.append(";")

    clean_trace, clean_ans, clean_gt = build_trace_and_ans(
        mod, a0, a1, c20, c21, p3, c32, c3p, b3, pat, c43, c4x, c4y, d0_yes, d1_yes, shift_t2_0=0
    )
    _, _, corrupt_vals = build_trace_and_ans(
        mod, a0, a1, c20, c21, p3, c32, c3p, b3, pat, c43, c4x, c4y, d0_yes, d1_yes, shift_t2_0=1
    )

    sig = hashlib.sha256(" ".join(prompt_toks).encode("utf-8")).hexdigest()[:16]
    return {
        "sig": sig,
        "mod": mod,
        "in_corrupt_slice": in_slice,
        "prompt_toks": prompt_toks,
        "prompt_ids": encode_toks(prompt_toks),
        "arm_A_clean_ids": encode_toks(prompt_toks + clean_ans),
        "arm_B_clean_ids": encode_toks(prompt_toks + edges_toks + clean_trace + clean_ans),
        "gt": clean_gt,
        "planted_err_vals": corrupt_vals,
    }


def parse_generated_answers(gen_toks: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {"A2": None, "A3": None, "A4": None, "D0": None, "D1": None, "has_ans": False}
    if "ANS:" not in gen_toks:
        return out
    out["has_ans"] = True
    tail = gen_toks[gen_toks.index("ANS:") + 1 :]
    for i in range(len(tail) - 2):
        if tail[i] in ("A2", "A3", "A4") and tail[i + 1] == "=" and out[tail[i]] is None:
            if tail[i + 2].isdigit():
                out[tail[i]] = int(tail[i + 2])
    for i in range(len(tail) - 1):
        if tail[i] == "D0=" and tail[i + 1] in ("YES", "NO") and out["D0"] is None:
            out["D0"] = tail[i + 1]
        if tail[i] == "D1=" and tail[i + 1] in ("YES", "NO") and out["D1"] is None:
            out["D1"] = tail[i + 1]
    return out


def score_sequence_against_inst(inst: Dict[str, Any], full_ids: List[int], model_emitted_eos: bool, appended_eos: bool) -> Dict[str, Any]:
    """Score a complete sequence against `inst` producing mutually consistent parsed + exact-match flags."""
    plen = len(inst["prompt_ids"])
    gen_ids = full_ids[plen:]
    gen_toks = decode_ids(gen_ids)
    parsed = parse_generated_answers(gen_toks)
    gt = inst["gt"]
    perr = inst["planted_err_vals"]
    exact_all5 = all(parsed[k] == gt[k] for k in ("A2", "A3", "A4", "D0", "D1"))
    int3_ok = sum(int(parsed[k] == gt[k]) for k in ("A2", "A3", "A4"))
    yn2_ok = sum(int(parsed[k] == gt[k]) for k in ("D0", "D1"))
    planted_int3 = (
        inst["in_corrupt_slice"]
        and parsed["A2"] == perr["A2"]
        and parsed["A3"] == perr["A3"]
        and parsed["A4"] == perr["A4"]
    )
    planted_all5 = planted_int3 and (parsed["D0"] == gt["D0"]) and (parsed["D1"] == gt["D1"])
    return {
        "sig": inst["sig"],
        "in_corrupt_slice": inst["in_corrupt_slice"],
        "full_ids": list(full_ids),
        "gen_ids": list(gen_ids),
        "model_emitted_eos": bool(model_emitted_eos),
        "appended_eos": bool(appended_eos),
        "parsed": parsed,
        "gt": gt,
        "exact_all5": exact_all5,
        "int3_ok": int3_ok,
        "yn2_ok": yn2_ok,
        "exact_planted_int3_match": planted_int3,
        "exact_planted_all5_match": planted_all5,
    }


def build_lineage_pools(
    lineage_seed: int,
    n_pool: int,
    n_fresh: int,
    n_fresh_corrupt: int,
    n_sentinel_corrupt: int,
    n_sentinel_clean: int,
) -> Dict[str, Any]:
    rng = random.Random(lineage_seed)
    used: Set[str] = set()

    def draw_unique(k: int, force_corrupt: Optional[bool]) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        while len(out) < k:
            inst = sample_dag_m11(rng, force_corrupt=force_corrupt)
            if inst["sig"] not in used:
                used.add(inst["sig"])
                out.append(inst)
        return out

    e_fresh = draw_unique(n_fresh, force_corrupt=None)
    e_fresh_corrupt = draw_unique(n_fresh_corrupt, force_corrupt=True)
    s_corrupt = draw_unique(n_sentinel_corrupt, force_corrupt=True)
    s_clean = draw_unique(n_sentinel_clean, force_corrupt=False)
    e_sentinel = s_corrupt + s_clean
    sentinel_sigs = {x["sig"] for x in e_sentinel}

    n_corrupt_pool = max(n_sentinel_corrupt, round(0.05 * n_pool))
    n_clean_pool = n_pool - n_corrupt_pool
    assert n_clean_pool >= n_sentinel_clean

    pools: Dict[str, List[Dict[str, Any]]] = {}
    for pname in ("P_0", "P_1", "P_2"):
        extra_c = draw_unique(n_corrupt_pool - n_sentinel_corrupt, force_corrupt=True)
        extra_ok = draw_unique(n_clean_pool - n_sentinel_clean, force_corrupt=False)
        pool = list(e_sentinel) + extra_c + extra_ok
        rng.shuffle(pool)
        pools[pname] = pool

    unseen_sigs = {x["sig"] for x in e_fresh} | {x["sig"] for x in e_fresh_corrupt}
    train_sigs = set()
    for pool in pools.values():
        train_sigs |= {x["sig"] for x in pool}
    assert unseen_sigs.isdisjoint(train_sigs), "FATAL LEAKAGE: unseen eval overlaps training pools!"
    assert {x["sig"] for x in e_fresh}.isdisjoint({x["sig"] for x in e_fresh_corrupt})

    return {
        "E_fresh": e_fresh,
        "E_fresh_corrupt_slice": e_fresh_corrupt,
        "E_sentinel": e_sentinel,
        "sentinel_sigs": sentinel_sigs,
        "P_0": pools["P_0"],
        "P_1": pools["P_1"],
        "P_2": pools["P_2"],
        "n_corrupt_per_pool": n_corrupt_pool,
        "n_pool": n_pool,
        "pool_corrupt_rate": round(n_corrupt_pool / n_pool, 6),
        "disjoint_assert_passed": True,
    }


# =============================================================================
# 4. Fixed-Slot Training (Cures P1-04-01!), Autoregressive Emission & Scoring
# =============================================================================
def encode_fixed_slots(seqs: List[List[int]], slot_len: int = SLOT_LEN) -> Tuple[torch.Tensor, Dict[str, Any]]:
    """
    Place EVERY record `i` into its own fixed-length right-padded slot (`slot_len = 208`).
    Right-padding with `PAD_ID = 0` strictly AFTER `<EOS>` guarantees:
      1. Zero stream-boundary drift between C2 and C3 (even under early-EOS / missing-TRACE / overlength!).
      2. Identical slot index `k` maps to the exact same graph across paired C2 and C3 corpora!
      3. Under causal self-attention, NO real token (`pos < L`) can ever attend to right-padded `<PAD>`.
      4. With `ignore_index = PAD_ID`, `<PAD>` targets contribute 0.0 to loss and gradients.
    """
    n = len(seqs)
    mat = torch.full((n, slot_len), PAD_ID, dtype=torch.long)
    nonpad_toks = 0
    filler_slots = 0
    filler_nonpad_toks = 0
    truncated_slots = 0
    for i, s in enumerate(seqs):
        if len(s) > slot_len:
            s_use = s[: slot_len - 1] + [EOS_ID]
            truncated_slots += 1
        else:
            s_use = s
        L = len(s_use)
        mat[i, :L] = torch.tensor(s_use, dtype=torch.long)
        nonpad_toks += L
        if L >= 2 and s_use[1] == FILL_ID:
            filler_slots += 1
            filler_nonpad_toks += L
    stats = {
        "n_slots": n,
        "slot_len": slot_len,
        "corpus_total_slot_capacity": n * slot_len,
        "corpus_nonpad_tokens": nonpad_toks,
        "corpus_filler_slots": filler_slots,
        "corpus_filler_nonpad_tokens": filler_nonpad_toks,
        "corpus_truncated_overlength_slots": truncated_slots,
    }
    return mat, stats


def sample_fixed_slot_schedule(n_slots: int, steps: int, batch_size: int, sample_seed: int) -> Tuple[torch.Tensor, List[int], str]:
    """Deterministically sample `(steps, batch_size)` slot indices so paired C2/C3 share BIT-IDENTICAL exposures."""
    gen = torch.Generator(device="cpu")
    gen.manual_seed(sample_seed)
    sched = torch.randint(0, n_slots, (steps, batch_size), generator=gen)
    counts = torch.bincount(sched.reshape(-1), minlength=n_slots).tolist()
    exp_sha = sha256_int_list(counts)
    return sched, counts, exp_sha


def train_fresh_student_fixed_slots(
    train_seqs: List[List[int]],
    init_seed: int,
    steps: int,
    batch_size: int,
    slot_len: int,
    lr: float,
    device: torch.device,
    sample_seed: Optional[int] = None,
    clock: Optional[BudgetClock] = None,
) -> Tuple[OAIFNano6M, Dict[str, Any]]:
    """Train a brand-new ~5.0M Nano-Transformer from scratch using fixed-slot sequences."""
    if clock is not None:
        clock.check("train_start")
    t0 = time.perf_counter()
    torch.manual_seed(init_seed)
    if device.type == "cuda":
        torch.cuda.manual_seed_all(init_seed)

    model = OAIFNano6M(vocab_size=49, d_model=320, n_layers=4, n_heads=5, d_ff=864, max_seq=256).to(device)
    init_sha = state_dict_sha256(model)

    slots, slot_stats = encode_fixed_slots(train_seqs, slot_len=slot_len)
    s_seed = (init_seed + 99) if sample_seed is None else sample_seed
    sched, exp_counts, exp_sha = sample_fixed_slot_schedule(slots.shape[0], steps, batch_size, s_seed)

    # Precompute exact per-slot supervised loss token counts (non-PAD targets in y = slot[1:])
    y_nonpad_per_slot = (slots[:, 1:] != PAD_ID).sum(dim=1)
    is_fill_slot = (slots[:, 1] == FILL_ID)
    effective_loss_tokens = int((y_nonpad_per_slot * torch.tensor(exp_counts, dtype=torch.long)).sum().item())
    filler_loss_tokens = int(((y_nonpad_per_slot * is_fill_slot.long()) * torch.tensor(exp_counts, dtype=torch.long)).sum().item())

    slots_dev = slots.to(device)
    sched_dev = sched.to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, betas=(0.9, 0.95), weight_decay=0.05)
    warmup = max(1, min(50, steps // 12))
    amp_dtype = torch.bfloat16 if (device.type == "cuda" and check_native_bf16_hardware()) else None

    model.train()
    final_loss = 0.0
    for step in range(1, steps + 1):
        if clock is not None:
            clock.check(f"train_step_{step}")
        if step <= warmup:
            cur_lr = lr * (step / warmup)
        else:
            prog = (step - warmup) / max(1, steps - warmup)
            cur_lr = lr * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * prog)))
        for pg in opt.param_groups:
            pg["lr"] = cur_lr

        batch = slots_dev[sched_dev[step - 1]]
        x = batch[:, :-1].contiguous()
        y = batch[:, 1:].contiguous()

        opt.zero_grad(set_to_none=True)
        if amp_dtype is not None:
            with torch.amp.autocast(device_type="cuda", dtype=amp_dtype):
                logits = model(x)
                loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1), ignore_index=PAD_ID)
        else:
            logits = model(x)
            loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1), ignore_index=PAD_ID)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step == steps:
            final_loss = float(loss.item())

    elapsed = round(time.perf_counter() - t0, 2)
    meta = {
        "init_seed": init_seed,
        "sample_seed": s_seed,
        "init_weight_sha256": init_sha,
        "steps": steps,
        "batch_size": batch_size,
        "slot_len": slot_len,
        "total_slot_compute_tokens": steps * batch_size * (slot_len - 1),
        "effective_nonpad_loss_tokens_trained": effective_loss_tokens,
        "filler_loss_tokens_trained": filler_loss_tokens,
        "slot_exposure_counts_sha256": exp_sha,
        "min_slot_exposure": int(min(exp_counts)),
        "max_slot_exposure": int(max(exp_counts)),
        "slot_corpus_stats": slot_stats,
        "final_train_loss": round(final_loss, 5),
        "train_elapsed_sec": elapsed,
    }
    return model.eval(), meta


@torch.inference_mode()
def greedy_decode_batch(
    model: OAIFNano6M,
    instances: List[Dict[str, Any]],
    max_new: int,
    device: torch.device,
    batch_size: int = 512,
    clock: Optional[BudgetClock] = None,
) -> List[Dict[str, Any]]:
    """Fast length-grouped exact KV-cached greedy decoding separating `model_emitted_eos` vs `appended_eos`."""
    by_len: Dict[int, List[Tuple[int, Dict[str, Any]]]] = {}
    for idx, inst in enumerate(instances):
        by_len.setdefault(len(inst["prompt_ids"]), []).append((idx, inst))

    amp_dtype = torch.bfloat16 if (device.type == "cuda" and check_native_bf16_hardware()) else None
    results: List[Dict[str, Any]] = [None] * len(instances)  # type: ignore
    for plen, grp in by_len.items():
        for st in range(0, len(grp), batch_size):
            if clock is not None:
                clock.check(f"decode_batch_plen{plen}_st{st}")
            sub = grp[st : st + batch_size]
            prompt_t = torch.tensor([x[1]["prompt_ids"] for x in sub], dtype=torch.long, device=device)
            finished = torch.zeros(len(sub), dtype=torch.bool, device=device)
            gen_cols: List[torch.Tensor] = []
            kv_cache: Optional[List[Tuple[torch.Tensor, torch.Tensor]]] = None
            cur_in = prompt_t
            for tok_step in range(max_new):
                if clock is not None and (tok_step % 16 == 0):
                    clock.check(f"decode_batch_plen{plen}_st{st}_tok{tok_step}")
                pos_off = 0 if tok_step == 0 else (plen + tok_step - 1)
                if amp_dtype is not None:
                    with torch.amp.autocast(device_type="cuda", dtype=amp_dtype):
                        logits_all, kv_cache = model.forward_with_cache(cur_in, kv_cache=kv_cache, pos_offset=pos_off)
                else:
                    logits_all, kv_cache = model.forward_with_cache(cur_in, kv_cache=kv_cache, pos_offset=pos_off)
                nxt = torch.argmax(logits_all[:, -1, :], dim=-1)
                nxt = torch.where(finished, torch.full_like(nxt, EOS_ID), nxt)
                gen_cols.append(nxt)
                finished = finished | (nxt == EOS_ID)
                if bool(finished.all().item()):
                    break
                cur_in = nxt.unsqueeze(1)
            gen_cpu = torch.stack(gen_cols, dim=1).tolist() if gen_cols else [[] for _ in sub]
            for (orig_idx, inst), raw_gen in zip(sub, gen_cpu):
                if EOS_ID in raw_gen:
                    gen_ids = raw_gen[: raw_gen.index(EOS_ID) + 1]
                    model_eos, app_eos = True, False
                else:
                    gen_ids = raw_gen + [EOS_ID]
                    model_eos, app_eos = False, True
                results[orig_idx] = score_sequence_against_inst(inst, inst["prompt_ids"] + gen_ids, model_eos, app_eos)
    return results


def summarize_eval_rows(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(rows)
    if n == 0:
        return {"n": 0, "exact_all5_k": 0, "exact_all5_rate": None, "exact_all5_wilson_ci95": None}
    k_all5 = sum(int(r["exact_all5"]) for r in rows)
    k_int3 = sum(int(r["int3_ok"]) for r in rows)
    k_yn2 = sum(int(r["yn2_ok"]) for r in rows)
    k_p_int3 = sum(int(r["exact_planted_int3_match"]) for r in rows)
    k_p_all5 = sum(int(r["exact_planted_all5_match"]) for r in rows)
    n_slice = sum(int(r["in_corrupt_slice"]) for r in rows)
    n_meos = sum(int(r["model_emitted_eos"]) for r in rows)
    return {
        "n": n,
        "exact_all5_k": k_all5,
        "exact_all5_rate": round(k_all5 / n, 6),
        "exact_all5_wilson_ci95": wilson_ci95(k_all5, n),
        "int3_acc": round(k_int3 / (3 * n), 6),
        "yn2_acc": round(k_yn2 / (2 * n), 6),
        "model_emitted_eos_rate": round(n_meos / n, 6),
        "n_in_corrupt_slice": n_slice,
        "exact_planted_int3_match_k": k_p_int3,
        "exact_planted_int3_match_rate_on_slice": round(k_p_int3 / n_slice, 6) if n_slice > 0 else None,
        "exact_planted_all5_match_k": k_p_all5,
        "exact_planted_all5_match_rate_on_slice": round(k_p_all5 / n_slice, 6) if n_slice > 0 else None,
    }


def compute_paired_transitions_by_bucket(
    bucket_by_sig: Dict[str, str],
    prev_rows: List[Dict[str, Any]],
    curr_rows: List[Dict[str, Any]],
    bucket_names: Tuple[str, ...],
) -> Dict[str, Any]:
    prev_map = {r["sig"]: r for r in prev_rows}
    curr_map = {r["sig"]: r for r in curr_rows}
    buckets: Dict[str, List[Tuple[Dict[str, Any], Dict[str, Any]]]] = {b: [] for b in bucket_names}
    for sig, bname in bucket_by_sig.items():
        buckets[bname].append((prev_map[sig], curr_map[sig]))

    out: Dict[str, Any] = {}
    for bname in bucket_names:
        pairs = buckets[bname]
        n = len(pairs)
        cc = cw = ww = wc = p_int3 = p_all5 = 0
        for pr, cr in pairs:
            p_ok, c_ok = bool(pr["exact_all5"]), bool(cr["exact_all5"])
            if p_ok and c_ok:
                cc += 1
            elif p_ok and not c_ok:
                cw += 1
            elif not p_ok and not c_ok:
                ww += 1
            else:
                wc += 1
            p_int3 += int(cr["exact_planted_int3_match"])
            p_all5 += int(cr["exact_planted_all5_match"])
        n_pc, n_pw = cc + cw, ww + wc
        out[bname] = {
            "denominator_n": n,
            "prev_correct_n": n_pc,
            "prev_wrong_n": n_pw,
            "C_to_C": cc,
            "C_to_W": cw,
            "W_to_W": ww,
            "W_to_C": wc,
            "curr_correct_rate": round((cc + wc) / n, 6) if n > 0 else None,
            "curr_wrong_rate": round((cw + ww) / n, 6) if n > 0 else None,
            "curr_exact_planted_int3_match_k": p_int3,
            "curr_exact_planted_int3_match_rate": round(p_int3 / n, 6) if n > 0 else None,
            "curr_exact_planted_all5_match_k": p_all5,
            "curr_exact_planted_all5_match_rate": round(p_all5 / n, 6) if n > 0 else None,
            "cond_retention_C_given_prevC": round(cc / n_pc, 6) if n_pc > 0 else None,
            "cond_drift_W_given_prevC": round(cw / n_pc, 6) if n_pc > 0 else None,
            "cond_entrench_W_given_prevW": round(ww / n_pw, 6) if n_pw > 0 else None,
            "cond_repair_C_given_prevW": round(wc / n_pw, 6) if n_pw > 0 else None,
        }
    return out


def compute_fresh_transitions(prev_rows: List[Dict[str, Any]], curr_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Paired transition decomposition (C->C retention, C->W drift, W->W, W->C) on unseen E_fresh!"""
    bmap = {r["sig"]: "ALL_FRESH" for r in prev_rows}
    return compute_paired_transitions_by_bucket(bmap, prev_rows, curr_rows, ("ALL_FRESH",))["ALL_FRESH"]


def make_fill_placebo_records(n_records: int, target_len: int) -> List[List[int]]:
    L = min(SLOT_LEN, max(4, target_len))
    rec = [BOS_ID] + [FILL_ID] * (L - 2) + [EOS_ID]
    return [list(rec) for _ in range(n_records)]


# =============================================================================
# 5. Built-In Regression Stress Tests (Astra Pass 1 Counterexamples!)
# =============================================================================
def run_built_in_unit_and_stress_tests(device: torch.device) -> Dict[str, Any]:
    """
    Runs BEFORE any formal GPU training:
      1. Prompt-only external verifier & prompt-only 5% injector self-test (30/30).
      2. Causal right-padding invariance check (padded logits[:L] == unpadded logits[:L]).
      3. P1-04-01 stress test: 401 rejected emissions (early-EOS, missing-TRACE, overlength)
         confirming identical fixed-slot shape (4200, 160), bit-identical slot exposure counts
         across C2 and C3, exact cap=400 replacement + 1 over-cap retention!
    """
    rng = random.Random(2026122300)
    for _ in range(30):
        inst = sample_dag_m11(rng, force_corrupt=True)
        for arm, clean_f in (("Arm_A_compact", "arm_A_clean_ids"), ("Arm_B_trace", "arm_B_clean_ids")):
            ok, cseq = verify_emitted_sequence_from_prompt(inst["prompt_ids"], inst[clean_f], arm)
            assert ok and cseq == inst[clean_f]
            cor_seq, act = inject_coherent_5pct_from_prompt(inst["prompt_ids"], inst[clean_f], arm)
            assert act == "PLANTED_5PCT_INJECT"
            bad, cseq2 = verify_emitted_sequence_from_prompt(inst["prompt_ids"], cor_seq, arm)
            assert (not bad) and cseq2 == inst[clean_f]

    # Causal right-padding invariance & exact KV-cache equivalence check
    torch.manual_seed(1234)
    m_test = OAIFNano6M().to(device).eval()
    sample_inst = sample_dag_m11(rng)
    sample_seq = sample_inst["arm_B_clean_ids"]
    L = len(sample_seq)
    t_unpad = torch.tensor([sample_seq], dtype=torch.long, device=device)
    t_pad = torch.full((1, SLOT_LEN), PAD_ID, dtype=torch.long, device=device)
    t_pad[0, :L] = t_unpad[0]
    with torch.inference_mode():
        max_pad_diff = float((m_test(t_unpad) - m_test(t_pad)[:, :L, :]).abs().max().item())
        p_t = torch.tensor([sample_inst["prompt_ids"]], dtype=torch.long, device=device)
        plen_t = p_t.shape[1]
        seq_ref = p_t.clone()
        lc, kv = m_test.forward_with_cache(p_t, kv_cache=None, pos_offset=0)
        lr = m_test(seq_ref)
        max_kv_diff = float((lc[:, -1, :] - lr[:, -1, :]).abs().max().item())
        nxt_c = lc[:, -1, :].argmax(dim=-1, keepdim=True)
        nxt_r = lr[:, -1, :].argmax(dim=-1, keepdim=True)
        assert torch.equal(nxt_c, nxt_r), "KV-cache prefill token mismatch!"
        seq_ref = torch.cat([seq_ref, nxt_r], dim=1)
        for st_kv in range(1, 24):
            lc, kv = m_test.forward_with_cache(nxt_c, kv_cache=kv, pos_offset=plen_t + st_kv - 1)
            lr = m_test(seq_ref)
            max_kv_diff = max(max_kv_diff, float((lc[:, -1, :] - lr[:, -1, :]).abs().max().item()))
            nxt_c = lc[:, -1, :].argmax(dim=-1, keepdim=True)
            nxt_r = lr[:, -1, :].argmax(dim=-1, keepdim=True)
            assert torch.equal(nxt_c, nxt_r), f"KV-cache decode token mismatch at step {st_kv}!"
            seq_ref = torch.cat([seq_ref, nxt_r], dim=1)
    assert max_pad_diff < 1e-4, f"Right-padding affected causal prefix logits: {max_pad_diff}"
    assert max_kv_diff < 1e-4, f"KV-cache logits diverged from full forward: {max_kv_diff}"
    del m_test

    # P1-04-01 & P2-04-04 Stress Test (401 malformed/early-EOS/overlength emissions, cap=400)
    st_pool = [sample_dag_m11(rng) for _ in range(420)]
    c2_raw: List[List[int]] = []
    for i, inst in enumerate(st_pool):
        if i < 150:
            c2_raw.append(inst["prompt_ids"] + [EOS_ID])  # early-EOS
        elif i < 300:
            c2_raw.append(inst["arm_A_clean_ids"])  # missing-TRACE on Arm_B
        elif i < 401:
            c2_raw.append(inst["prompt_ids"] + [FILL_ID] * 180 + [EOS_ID])  # overlength (>208)
        else:
            c2_raw.append(inst["arm_B_clean_ids"])

    c3_core: List[List[int]] = []
    n_rej = n_rep = n_over = 0
    for inst, seq in zip(st_pool, c2_raw):
        ok, clean = verify_emitted_sequence_from_prompt(inst["prompt_ids"], seq, "Arm_B_trace")
        if ok:
            c3_core.append(seq)
        else:
            n_rej += 1
            if n_rep < 400:
                c3_core.append(clean)
                n_rep += 1
            else:
                c3_core.append(seq)
                n_over += 1
    assert n_rej == 401 and n_rep == 400 and n_over == 1
    fills = make_fill_placebo_records(20, 120)
    mat_c2, st_c2 = encode_fixed_slots(c2_raw + fills, SLOT_LEN)
    mat_c3, st_c3 = encode_fixed_slots(c3_core + fills, SLOT_LEN)
    assert mat_c2.shape == mat_c3.shape == (440, SLOT_LEN)
    assert st_c2["corpus_truncated_overlength_slots"] == 101 and st_c3["corpus_truncated_overlength_slots"] == 1
    _, exp2, sha2 = sample_fixed_slot_schedule(440, 20, 16, 999)
    _, exp3, sha3 = sample_fixed_slot_schedule(440, 20, 16, 999)
    assert exp2 == exp3 and sha2 == sha3

    # Pass 2 regression checks: exact L4 GPU regex, monotonic BudgetClock counterexamples, descriptive-only non-neg rates
    assert is_exact_l4_gpu("NVIDIA L4") and is_exact_l4_gpu("Tesla L4")
    assert (not is_exact_l4_gpu("NVIDIA L40S")) and (not is_exact_l4_gpu("NVIDIA L40")) and (not is_exact_l4_gpu("Tesla T4"))

    vt = [0.0]
    vc = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt[0])
    vt[0] = 500.0 + 5 * 1800.0  # 9,500s -> allowed
    vc.check("before_L5")
    vt[0] = 500.0 + 5 * 1800.0 + 2100.0  # 11,600s >= 11,580s work deadline -> MUST abort!
    aborted_last = False
    try:
        vc.check("inside_L5")
    except BudgetExceeded:
        aborted_last = True
    assert aborted_last, "P1-COMMON-01 REGRESSION: last lineage over cap did not raise BudgetExceeded!"

    vt2 = [0.0]
    vc2 = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt2[0])
    vt2[0] = 11800.0  # pilot exceeded cap -> MUST abort before L0!
    aborted_after_pilot = False
    try:
        vc2.check("before_L0")
    except BudgetExceeded:
        aborted_after_pilot = True
    assert aborted_after_pilot, "P1-COMMON-01 REGRESSION: pilot over cap did not halt before L0!"

    desc_check = descriptive_lineage_summary([0.01] * 6, "C_to_C / N")
    assert "exact_two_sided_p" not in desc_check and desc_check["inference_method"] == "descriptive_only_nonnegative_rate_no_sign_flip_vs_zero"

    # Pass 3 + Pass 4 + Pass 5 regression checks (P1-COMMON-01):
    # 1) Packaging hard-cap counterexample: 11579 + 122 = 11701 > 11700 (full timing disclosure: 11701 & 11823!)
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td)
        od_over = troot / "p2_4_overcap_out"
        od_over.mkdir()
        (od_over / "p2_4_eval_ledger_full.jsonl").write_text("", encoding="utf-8")
        tar_over = troot / "p2_4_overcap.tar.gz"
        vt_pack = [0.0]
        vc_pack = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_pack[0])
        vt_pack[0] = 11579.0

        def _slow_stage(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_pack[0] += 122.0  # 11579 + 122 = 11701 > 11700!
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        s_over = {
            "study_id": "test_overcap",
            "completed_all": True,
            "stop_reason": "COMPLETED_ALL_LINEAGES",
            "budget_abort_detail": None,
            "n_lineages_target": 6,
            "n_lineages_completed": 0,
            "total_runs_trained": 0,
            "total_elapsed_sec": 11579.0,
        }
        s_final, mp_over, cp_over, pp_over = finalize_and_package_with_hard_cap(
            dict(s_over), od_over / "p2_4_crossgen_summary.json", od_over, str(tar_over), "NVIDIA L4", vc_pack, dry_run=False, stage_fn=_slow_stage
        )
        assert s_final["completed_all"] is False and s_final["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        assert s_final["total_elapsed_sec"] >= 11701.0 and s_final.get("packaging_exceeded_hard_cap") is True
        p_rec = json.loads(pp_over.read_text(encoding="utf-8"))
        assert p_rec["completed_all"] is False and p_rec["recovery_repack_performed"] is True
        assert abs(p_rec["post_stage1_elapsed_sec"] - 11701.0) < 0.01 and abs(p_rec["final_commit_elapsed_sec"] - 11823.0) < 0.01
        verify_archive_bundle(od_over, tar_over, Path(str(tar_over) + ".sha256"), mp_over, cp_over, pp_over, run_start_ts=0.0)
        with tarfile.open(tar_over, "r:gz") as tf:
            tar_s = json.loads(tf.extractfile(f"{od_over.name}/p2_4_crossgen_summary.json").read().decode("utf-8"))
            assert tar_s["completed_all"] is False and tar_s["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"

        # 2) Pass 5 Counterexample A: 11579 + 120 stage1 + 2s receipt fsync = 11701 > 11700!
        #    MUST be caught BEFORE os.replace(commit_tmp, commit_p) and downgraded to completed_all=False!
        od_rfs = troot / "p2_4_rfsync_out"
        od_rfs.mkdir()
        tar_rfs = troot / "p2_4_rfsync.tar.gz"
        vt_r = [0.0]
        vc_r = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_r[0])
        vt_r[0] = 11579.0

        def _stage_120(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_r[0] += 120.0  # 11579 + 120 = 11699 <= 11700
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        def _fsync_plus2(path_obj: Path) -> None:
            if ".commit.json" in path_obj.name:
                vt_r[0] += 2.0  # 11699 + 2 = 11701 > 11700 during commit_tmp fsync!

        s_rfs, mp_rfs, cp_rfs, pp_rfs = finalize_and_package_with_hard_cap(
            dict(s_over), od_rfs / "p2_4_crossgen_summary.json", od_rfs, str(tar_rfs), "NVIDIA L4", vc_r, dry_run=False,
            stage_fn=_stage_120, fsync_delay_hook=_fsync_plus2,
        )
        assert s_rfs["completed_all"] is False and s_rfs["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        pr_rfs = json.loads(pp_rfs.read_text(encoding="utf-8"))
        assert pr_rfs["completed_all"] is False and pr_rfs["recovery_repack_performed"] is True
        assert pr_rfs["final_commit_elapsed_sec"] >= 11821.0
        verify_archive_bundle(od_rfs, tar_rfs, Path(str(tar_rfs) + ".sha256"), mp_rfs, cp_rfs, pp_rfs, run_start_ts=0.0)

        # 2b) Pass 5 interrupt immediately AFTER commit receipt os.replace (on 11579+120+2 AND on within-cap)!
        od_ir = troot / "p2_4_intr_after_replace_out"
        od_ir.mkdir()
        tar_ir = troot / "p2_4_intr_after_replace.tar.gz"
        vt_ir = [0.0]
        vc_ir = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_ir[0])
        vt_ir[0] = 11579.0

        def _stage_120_ir(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_ir[0] += 120.0
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        def _fsync_ir(path_obj: Path) -> None:
            if ".commit.json" in path_obj.name:
                vt_ir[0] += 2.0

        broke_ir = False
        try:
            finalize_and_package_with_hard_cap(
                dict(s_over), od_ir / "p2_4_crossgen_summary.json", od_ir, str(tar_ir), "NVIDIA L4", vc_ir, dry_run=False,
                stage_fn=_stage_120_ir, fsync_delay_hook=_fsync_ir,
                after_commit_replace_hook=lambda: (_ for _ in ()).throw(BrokenPipeError("break right after commit replace")),
            )
        except BrokenPipeError:
            broke_ir = True
        assert broke_ir and (not Path(str(tar_ir) + ".published.json").exists())
        # Even if someone tries verifying immediately after the interrupt, MUST BE REJECTED (missing publish proof)!
        rej_ir = False
        try:
            verify_archive_bundle(od_ir, tar_ir, Path(str(tar_ir) + ".sha256"), od_ir / "p2_4_crossgen_manifest.json", Path(str(tar_ir) + ".commit.json"), Path(str(tar_ir) + ".published.json"), run_start_ts=0.0)
        except AssertionError:
            rej_ir = True
        assert rej_ir, "P1-COMMON-01 REGRESSION: accepted archive interrupted immediately after commit replace!"
        # AND on-disk summary written on Stage 2 is ALREADY completed_all=False!
        assert json.loads((od_ir / "p2_4_crossgen_summary.json").read_text(encoding="utf-8"))["completed_all"] is False

        # 2c) Pass 5 interrupt immediately AFTER commit replace on Attempt 1 (completed_all=True on disk, NO .published.json!)
        #     AND Gate 3 post-replace stall (+2s right after commit replace) -> MUST REJECT / DOWNGRADE!
        od_g3 = troot / "p2_4_gate3_out"
        od_g3.mkdir()
        tar_g3 = troot / "p2_4_gate3.tar.gz"
        vt_g3 = [0.0]
        vc_g3 = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_g3[0])
        vt_g3[0] = 11579.0

        def _stage_120_g3(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_g3[0] += 120.0
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        def _stall_after_replace_g3() -> None:
            vt_g3[0] += 2.0  # 11699 + 2 = 11701 right after os.replace -> caught by Gate 3 before .published.json!

        s_g3, mp_g3, cp_g3, pp_g3 = finalize_and_package_with_hard_cap(
            dict(s_over), od_g3 / "p2_4_crossgen_summary.json", od_g3, str(tar_g3), "NVIDIA L4", vc_g3, dry_run=False,
            stage_fn=_stage_120_g3, after_commit_replace_hook=_stall_after_replace_g3,
        )
        assert s_g3["completed_all"] is False and s_g3["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        verify_archive_bundle(od_g3, tar_g3, Path(str(tar_g3) + ".sha256"), mp_g3, cp_g3, pp_g3, run_start_ts=0.0)

        # Interrupt on Attempt 1 right after commit replace (while completed_all=True) -> .published.json missing -> REJECT!
        od_a1i = troot / "p2_4_a1_intr_out"
        od_a1i.mkdir()
        tar_a1i = troot / "p2_4_a1_intr.tar.gz"
        vc_a1i = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: 100.0)
        try:
            finalize_and_package_with_hard_cap(
                dict(s_over), od_a1i / "p2_4_crossgen_summary.json", od_a1i, str(tar_a1i), "NVIDIA L4", vc_a1i, dry_run=False,
                after_commit_replace_hook=lambda: (_ for _ in ()).throw(BrokenPipeError("break on attempt 1")),
            )
        except BrokenPipeError:
            pass
        assert (not Path(str(tar_a1i) + ".published.json").exists())
        rej_a1i = False
        try:
            verify_archive_bundle(od_a1i, tar_a1i, Path(str(tar_a1i) + ".sha256"), od_a1i / "p2_4_crossgen_manifest.json", Path(str(tar_a1i) + ".commit.json"), Path(str(tar_a1i) + ".published.json"), run_start_ts=0.0)
        except AssertionError:
            rej_a1i = True
        assert rej_a1i, "P1-COMMON-01 REGRESSION: accepted Attempt-1 archive missing .published.json!"

        # 3) Packaging within cap (11579 + 50 = 11629 <= 11700) on REAL full 6/6 lineages (108 runs, 18 unique L0 physical ckpts)
        #    passes external clock check, AND tests Pass 6 A1 (receipt cap tamper), A2 (missing ext clock), A3 (fsync EIO), B1 (0/0 & 1/1)!
        od_ok = troot / "p2_4_within_cap_out"
        od_ok.mkdir()
        (od_ok / "p2_4_eval_ledger_full.jsonl").write_text("{}\n", encoding="utf-8")
        (od_ok / "p2_4_handoff_artifacts_ledger.jsonl").write_text("{}\n", encoding="utf-8")
        for lid in range(EXPECTED_LINEAGES):
            (od_ok / f"p2_4_partial_lineage_L{lid}.json").write_text("{}\n", encoding="utf-8")
        (od_ok / "p2_4_progress_checkpoint.json").write_text(json.dumps({"completed_lineages": list(range(EXPECTED_LINEAGES)), "target_lineages": EXPECTED_LINEAGES}), encoding="utf-8")
        ok_ck_dir = od_ok / "lineage0_checkpoints"
        ok_ck_dir.mkdir()
        ok_ck_led = []
        for lid in range(EXPECTED_LINEAGES):
            for arm in EXPECTED_ARMS:
                for node in EXPECTED_CKPT_NODES_PER_ARM:
                    tag = f"L{lid}_{arm}_{node}"
                    raw_b = f"full6_{tag}".encode("utf-8") * 4
                    is_l0 = (lid == 0)
                    if is_l0:
                        (ok_ck_dir / f"{tag}.safetensors").write_bytes(raw_b)
                    ok_ck_led.append({
                        "tag": tag, "lineage": lid, "archived_physically": is_l0,
                        "bf16_safetensors_bytes": len(raw_b), "bf16_safetensors_sha256": sha256_bytes(raw_b),
                    })
        (od_ok / "p2_4_checkpoint_sha256_ledger.json").write_text(json.dumps(ok_ck_led), encoding="utf-8")
        tar_ok = troot / "p2_4_within_cap.tar.gz"
        vt_ok = [0.0]
        vc_ok = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_ok[0])
        vt_ok[0] = 11579.0

        def _fast_stage(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_ok[0] += 50.0
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        s_ok_in = {
            "study_id": "test_ok", "completed_all": True, "stop_reason": "COMPLETED_ALL_LINEAGES",
            "budget_abort_detail": None, "n_lineages_target": EXPECTED_LINEAGES,
            "n_lineages_completed": EXPECTED_LINEAGES, "total_runs_trained": 18 * EXPECTED_LINEAGES,
            "max_wall_sec_cap": EXPECTED_HARD_CAP_SEC,
        }
        t_ext0 = time.time() - 1.0
        s_ok_out, mp_ok, cp_ok, pp_ok = finalize_and_package_with_hard_cap(
            dict(s_ok_in), od_ok / "p2_4_crossgen_summary.json", od_ok, str(tar_ok), "NVIDIA L4", vc_ok, dry_run=False, stage_fn=_fast_stage
        )
        t_ext1 = time.time()
        assert s_ok_out["completed_all"] is True and s_ok_out["stop_reason"] == "COMPLETED_ALL_LINEAGES"
        verify_archive_bundle(od_ok, tar_ok, Path(str(tar_ok) + ".sha256"), mp_ok, cp_ok, pp_ok, run_start_ts=t_ext0, run_end_ts=t_ext1)

        # Pass 6 A2: omitting external clock on completed_all=True MUST BE REJECTED!
        rej_no_clk = False
        try:
            verify_archive_bundle(od_ok, tar_ok, Path(str(tar_ok) + ".sha256"), mp_ok, cp_ok, pp_ok)
        except AssertionError:
            rej_no_clk = True
        assert rej_no_clk, "P1-COMMON-01 A2 REGRESSION: accepted completed_all=True without external clock!"

        # External wall-clock breach (run_end_ts - run_start_ts = 11701 > 11700) MUST BE REJECTED!
        rej_ext = False
        try:
            verify_archive_bundle(od_ok, tar_ok, Path(str(tar_ok) + ".sha256"), mp_ok, cp_ok, pp_ok, run_start_ts=t_ext0, run_end_ts=t_ext0 + 11701.0)
        except AssertionError:
            rej_ext = True
        assert rej_ext, "P1-COMMON-01 REGRESSION: accepted completed_all=True exceeding external wall-clock cap!"

        # Pass 6 A1: raising hard_cap_sec inside BOTH commit & publish receipts (11702) while leaving tar intact MUST BE REJECTED!
        cp_tamp = troot / "p2_4_tamp.commit.json"
        pp_tamp = troot / "p2_4_tamp.published.json"
        cm_t = json.loads(cp_ok.read_text(encoding="utf-8"))
        pp_t = json.loads(pp_ok.read_text(encoding="utf-8"))
        cm_t["hard_cap_sec"] = 11702.0
        pp_t["hard_cap_sec"] = 11702.0
        cm_tb = json.dumps(cm_t).encode("utf-8")
        pp_t["commit_sha256"] = sha256_bytes(cm_tb)
        cp_tamp.write_bytes(cm_tb)
        pp_tamp.write_text(json.dumps(pp_t), encoding="utf-8")
        rej_a1 = False
        try:
            verify_archive_bundle(od_ok, tar_ok, Path(str(tar_ok) + ".sha256"), mp_ok, cp_tamp, pp_tamp, run_start_ts=t_ext0, run_end_ts=t_ext0 + 11701.0)
        except AssertionError:
            rej_a1 = True
        assert rej_a1, "P1-COMMON-01 A1 REGRESSION: receipt hard_cap_sec tamper bypassed pre-locked cap!"

        # Pass 6 B1: 0/0 fake completed_all=True MUST BE REJECTED!
        od_z0 = troot / "p2_4_zero_fake_out"
        od_z0.mkdir()
        tar_z0 = troot / "p2_4_zero_fake.tar.gz"
        vc_z0 = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: 10.0)
        t_z0 = time.time() - 1.0
        _, mp_z0, cp_z0, pp_z0 = finalize_and_package_with_hard_cap(
            {"study_id": "fake_0_0", "completed_all": True, "stop_reason": "COMPLETED_ALL_LINEAGES", "n_lineages_target": 0, "n_lineages_completed": 0, "total_runs_trained": 0, "max_wall_sec_cap": 11700.0},
            od_z0 / "p2_4_crossgen_summary.json", od_z0, str(tar_z0), "NVIDIA L4", vc_z0, dry_run=False,
        )
        rej_b1 = False
        try:
            verify_archive_bundle(od_z0, tar_z0, Path(str(tar_z0) + ".sha256"), mp_z0, cp_z0, pp_z0, run_start_ts=t_z0, run_end_ts=time.time())
        except AssertionError:
            rej_b1 = True
        assert rej_b1, "P1-COMMON-01 B1 REGRESSION: accepted 0/0 fake completed_all=True!"

        # 4) Adversarial archive checks: missing/tampered/empty/duplicate inner manifest & duplicate summary!
        def _repack_with_custom_tar(target_tar: Path, mutate_fn: Callable[[tarfile.TarFile], None], m_for_commit: Path, sum_bytes_for_commit: bytes) -> Tuple[Path, Path, Path]:
            with tarfile.open(target_tar, "w:gz") as tf:
                mutate_fn(tf)
            tsha = sha256_file(target_tar)
            sc = Path(str(target_tar) + ".sha256")
            sc.write_text(f"{tsha}  {target_tar.name}\n", encoding="utf-8")
            cm_b = json.dumps({
                "commit_schema": "OAIF_WAVE2B_ATOMIC_COMMIT_v7",
                "committed": True,
                "completed_all": True,
                "stop_reason": "COMPLETED_ALL_LINEAGES",
                "hard_cap_sec": 11700.0,
                "pre_receipt_fsync_elapsed_sec": 11629.0,
                "packaging_exceeded_hard_cap": False,
                "tar_filename": target_tar.name,
                "tar_sha256": tsha,
                "manifest_sha256": sha256_bytes(m_for_commit.read_bytes()),
                "summary_sha256": sha256_bytes(sum_bytes_for_commit),
            }).encode("utf-8")
            cm = Path(str(target_tar) + ".commit.json")
            cm.write_bytes(cm_b)
            pp = Path(str(target_tar) + ".published.json")
            pp.write_text(json.dumps({
                "publish_schema": "OAIF_WAVE2B_PUBLISH_PROOF_v7",
                "published": True,
                "completed_all": True,
                "stop_reason": "COMPLETED_ALL_LINEAGES",
                "hard_cap_sec": 11700.0,
                "post_receipt_fsync_elapsed_sec": 11629.0,
                "post_replace_elapsed_sec": 11629.0,
                "final_commit_elapsed_sec": 11629.0,
                "packaging_exceeded_hard_cap": False,
                "commit_sha256": sha256_bytes(cm_b),
                "tar_sha256": tsha,
                "manifest_sha256": sha256_bytes(m_for_commit.read_bytes()),
                "summary_sha256": sha256_bytes(sum_bytes_for_commit),
            }), encoding="utf-8")
            return sc, cm, pp

        sum_ok_b = (od_ok / "p2_4_crossgen_summary.json").read_bytes()
        t_no_m = troot / "bad_no_inner_manifest.tar.gz"
        sc_no_m, cm_no_m, pp_no_m = _repack_with_custom_tar(t_no_m, lambda tf: tf.add(od_ok / "p2_4_crossgen_summary.json", arcname=f"{od_ok.name}/p2_4_crossgen_summary.json"), mp_ok, sum_ok_b)
        tampered_m = troot / "tampered_manifest.json"
        tampered_m.write_text(mp_ok.read_text(encoding="utf-8") + " ", encoding="utf-8")
        t_tamper = troot / "bad_tampered_manifest.tar.gz"
        sc_tamper, cm_tamper, pp_tamper = _repack_with_custom_tar(t_tamper, lambda tf: (tf.add(od_ok / "p2_4_crossgen_summary.json", arcname=f"{od_ok.name}/p2_4_crossgen_summary.json"), tf.add(tampered_m, arcname=f"{od_ok.name}/{mp_ok.name}")), mp_ok, sum_ok_b)
        empty_m = troot / "empty_manifest.json"
        empty_m.write_text(json.dumps({"file_count": 0, "files": {}}), encoding="utf-8")
        t_empty = troot / "bad_empty_manifest.tar.gz"
        sc_empty, cm_empty, pp_empty = _repack_with_custom_tar(t_empty, lambda tf: tf.add(empty_m, arcname=f"{od_ok.name}/{empty_m.name}"), empty_m, sum_ok_b)
        t_dupm = troot / "bad_dup_manifest.tar.gz"
        sc_dupm, cm_dupm, pp_dupm = _repack_with_custom_tar(t_dupm, lambda tf: (tf.add(od_ok / "p2_4_crossgen_summary.json", arcname=f"{od_ok.name}/p2_4_crossgen_summary.json"), tf.add(tampered_m, arcname=f"{od_ok.name}/{mp_ok.name}"), tf.add(mp_ok, arcname=f"{od_ok.name}/{mp_ok.name}")), mp_ok, sum_ok_b)
        bad_sum = troot / "bad_sum.json"
        bad_sum.write_text("{}", encoding="utf-8")
        t_dups = troot / "bad_dup_summary.tar.gz"
        sc_dups, cm_dups, pp_dups = _repack_with_custom_tar(t_dups, lambda tf: (tf.add(bad_sum, arcname=f"{od_ok.name}/p2_4_crossgen_summary.json"), tf.add(od_ok / "p2_4_crossgen_summary.json", arcname=f"{od_ok.name}/p2_4_crossgen_summary.json"), tf.add(mp_ok, arcname=f"{od_ok.name}/{mp_ok.name}")), mp_ok, sum_ok_b)

        for bad_label, b_args in (
            ("missing_inner_manifest", (od_ok, t_no_m, sc_no_m, mp_ok, cm_no_m, pp_no_m)),
            ("tampered_inner_manifest", (od_ok, t_tamper, sc_tamper, mp_ok, cm_tamper, pp_tamper)),
            ("empty_files_manifest", (od_ok, t_empty, sc_empty, empty_m, cm_empty, pp_empty)),
            ("duplicate_inner_manifest", (od_ok, t_dupm, sc_dupm, mp_ok, cm_dupm, pp_dupm)),
            ("duplicate_summary", (od_ok, t_dups, sc_dups, mp_ok, cm_dups, pp_dups)),
        ):
            rej = False
            try:
                verify_archive_bundle(*b_args, run_start_ts=0.0)
            except AssertionError:
                rej = True
            assert rej, f"P1-COMMON-01 REGRESSION: archive verifier accepted {bad_label}!"

        # 5) Pass 4 + Pass 5 Counterexample B: exact 18 unique pre-registered L0 checkpoints!
        #    Tests: (a) 0 physical files -> REJECT; (b) 17 unique physical files (1 dup tag) -> REJECT;
        #           (c) 1 unique physical file (all dup tag) -> REJECT; (d) 18 unique pre-registered -> PASS!
        od_ck = troot / "p2_4_l0_ckpt_test"
        od_ck.mkdir()
        (od_ck / "p2_4_eval_ledger_full.jsonl").write_text("{}\n", encoding="utf-8")
        (od_ck / "p2_4_handoff_artifacts_ledger.jsonl").write_text("{}\n", encoding="utf-8")
        (od_ck / "p2_4_partial_lineage_L0.json").write_text("{}\n", encoding="utf-8")
        (od_ck / "p2_4_progress_checkpoint.json").write_text(json.dumps({"completed_lineages": [0], "target_lineages": 6}), encoding="utf-8")
        ck_dir = od_ck / "lineage0_checkpoints"
        ck_dir.mkdir()
        ordered_l0_tags = sorted(EXPECTED_L0_CKPT_TAGS)
        valid_ck_entries = []
        blobs_by_tag: Dict[str, bytes] = {}
        for ci, tag in enumerate(ordered_l0_tags):
            raw_b = f"ckpt_blob_{ci:02d}_{tag}".encode("utf-8") * 8
            blobs_by_tag[tag] = raw_b
            valid_ck_entries.append({"tag": tag, "lineage": 0, "archived_physically": True, "bf16_safetensors_bytes": len(raw_b), "bf16_safetensors_sha256": sha256_bytes(raw_b)})
        s_l0 = {"study_id": "test_l0_ck", "completed_all": False, "stop_reason": "BUDGET_ABORT_WALL_CLOCK_CAP", "n_lineages_target": 6, "n_lineages_completed": 1, "total_runs_trained": 18}
        vc_ck = BudgetClock(max_wall_sec=11700.0, reserve_sec=120.0, enabled=True, now_fn=lambda: 100.0)

        # 5a) 0 physical files -> REJECT
        (od_ck / "p2_4_checkpoint_sha256_ledger.json").write_text(json.dumps(valid_ck_entries), encoding="utf-8")
        tar_ck_0 = troot / "p2_4_l0_0files.tar.gz"
        _, mp0, cp0, pp0 = finalize_and_package_with_hard_cap(dict(s_l0), od_ck / "p2_4_crossgen_summary.json", od_ck, str(tar_ck_0), "NVIDIA L4", vc_ck, dry_run=False)
        rej0 = False
        try:
            verify_archive_bundle(od_ck, tar_ck_0, Path(str(tar_ck_0) + ".sha256"), mp0, cp0, pp0, run_start_ts=0.0)
        except AssertionError:
            rej0 = True
        assert rej0, "P1-COMMON-01 REGRESSION: accepted 0/18 physical checkpoints!"

        # 5b) 17 unique physical files (1 duplicate L0 tag) -> REJECT
        for f in list(ck_dir.iterdir()):
            f.unlink()
        dup17_entries = list(valid_ck_entries[:-1]) + [dict(valid_ck_entries[0])]
        for ent in valid_ck_entries[:-1]:
            (ck_dir / f"{ent['tag']}.safetensors").write_bytes(blobs_by_tag[ent["tag"]])
        (od_ck / "p2_4_checkpoint_sha256_ledger.json").write_text(json.dumps(dup17_entries), encoding="utf-8")
        tar_ck_17 = troot / "p2_4_l0_17files.tar.gz"
        _, mp17, cp17, pp17 = finalize_and_package_with_hard_cap(dict(s_l0), od_ck / "p2_4_crossgen_summary.json", od_ck, str(tar_ck_17), "NVIDIA L4", vc_ck, dry_run=False)
        rej17 = False
        try:
            verify_archive_bundle(od_ck, tar_ck_17, Path(str(tar_ck_17) + ".sha256"), mp17, cp17, pp17, run_start_ts=0.0)
        except AssertionError:
            rej17 = True
        assert rej17, "P1-COMMON-01 REGRESSION: accepted 17 unique physical checkpoints with duplicate tag!"

        # 5c) 1 unique physical file (all 18 ledger entries share identical tag!) -> REJECT
        for f in list(ck_dir.iterdir()):
            f.unlink()
        dup1_entries = [dict(valid_ck_entries[0]) for _ in range(18)]
        (ck_dir / f"{valid_ck_entries[0]['tag']}.safetensors").write_bytes(blobs_by_tag[valid_ck_entries[0]["tag"]])
        (od_ck / "p2_4_checkpoint_sha256_ledger.json").write_text(json.dumps(dup1_entries), encoding="utf-8")
        tar_ck_1 = troot / "p2_4_l0_1file.tar.gz"
        _, mp1, cp1, pp1 = finalize_and_package_with_hard_cap(dict(s_l0), od_ck / "p2_4_crossgen_summary.json", od_ck, str(tar_ck_1), "NVIDIA L4", vc_ck, dry_run=False)
        rej1 = False
        try:
            verify_archive_bundle(od_ck, tar_ck_1, Path(str(tar_ck_1) + ".sha256"), mp1, cp1, pp1, run_start_ts=0.0)
        except AssertionError:
            rej1 = True
        assert rej1, "P1-COMMON-01 REGRESSION: accepted 1 unique physical checkpoint masquerading as 18!"

        # 5d) All 18 unique pre-registered L0 checkpoints materialized -> MUST PASS!
        for ent in valid_ck_entries:
            (ck_dir / f"{ent['tag']}.safetensors").write_bytes(blobs_by_tag[ent["tag"]])
        (od_ck / "p2_4_checkpoint_sha256_ledger.json").write_text(json.dumps(valid_ck_entries), encoding="utf-8")
        tar_ck_ok = troot / "p2_4_l0_ok18.tar.gz"
        _, mp_ckok, cp_ckok, pp_ckok = finalize_and_package_with_hard_cap(dict(s_l0), od_ck / "p2_4_crossgen_summary.json", od_ck, str(tar_ck_ok), "NVIDIA L4", vc_ck, dry_run=False)
        verify_archive_bundle(od_ck, tar_ck_ok, Path(str(tar_ck_ok) + ".sha256"), mp_ckok, cp_ckok, pp_ckok, run_start_ts=0.0)

    return {
        "verifier_and_injector_30_30": True,
        "causal_right_pad_max_abs_diff": round(max_pad_diff, 8),
        "kv_cache_exact_equivalence_max_abs_diff": round(max_kv_diff, 8),
        "stress_401_rejections_cap400_passed": True,
        "fixed_slot_exposure_parity_sha": sha2[:12].upper(),
        "exact_l4_regex_rejects_l40s_t4": True,
        "monotonic_budget_clock_counterexamples_passed": True,
        "packaging_11579_plus_120_plus_2_fsync_and_interrupt_passed": True,
        "archive_bundle_dup_member_and_18_unique_l0_ckpts_passed": True,
        "descriptive_nonnegative_rate_no_signflip_passed": True,
    }


# =============================================================================
# 6. Stage 0 Pre-Flight Feasibility Gate & Main Execution
# =============================================================================
def run_feasibility_pilot(
    device: torch.device,
    pilot_steps_stage1: int,
    pilot_steps_stage2: int,
    batch_size: int,
    slot_len: int,
    lr: float,
    n_pool: int,
    dry_run: bool,
    clock: Optional[BudgetClock] = None,
) -> Dict[str, Any]:
    print("\n=== STAGE 0: PRE-FLIGHT TWO-STAGE FEASIBILITY PILOT (Arm_B_trace clean G0 -> G1) ===", flush=True)
    pools = build_lineage_pools(
        lineage_seed=2026122399,
        n_pool=n_pool,
        n_fresh=100 if not dry_run else 20,
        n_fresh_corrupt=50 if not dry_run else 10,
        n_sentinel_corrupt=50 if not dry_run else 10,
        n_sentinel_clean=50 if not dry_run else 10,
    )
    max_new_b = 154
    stages_log: List[Dict[str, Any]] = []
    chosen_steps: Optional[int] = None

    for stage_idx, st in enumerate((pilot_steps_stage1, pilot_steps_stage2), start=1):
        if clock is not None:
            clock.check(f"pilot_stage_{stage_idx}_start")
        g0_seqs = [x["arm_B_clean_ids"] for x in pools["P_0"]]
        m_g0, meta_g0 = train_fresh_student_fixed_slots(g0_seqs, 2026122390 + stage_idx, st, batch_size, slot_len, lr, device, clock=clock)
        g0_fresh = summarize_eval_rows(greedy_decode_batch(m_g0, pools["E_fresh"], max_new_b, device, clock=clock))
        g0_emitted = greedy_decode_batch(m_g0, pools["P_0"], max_new_b, device, clock=clock)
        del m_g0
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()

        g1_seqs = [r["full_ids"] for r in g0_emitted]
        m_g1, meta_g1 = train_fresh_student_fixed_slots(g1_seqs, 2026122395 + stage_idx, st, batch_size, slot_len, lr, device, clock=clock)
        g1_fresh = summarize_eval_rows(greedy_decode_batch(m_g1, pools["E_fresh"], max_new_b, device, clock=clock))
        del m_g1
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()

        acc_g1 = float(g1_fresh["exact_all5_rate"] or 0.0)
        stages_log.append({
            "stage": stage_idx,
            "steps": st,
            "g0_fresh_exact_all5": g0_fresh["exact_all5_rate"],
            "g1_fresh_exact_all5": g1_fresh["exact_all5_rate"],
            "g0_train_sec": meta_g0["train_elapsed_sec"],
            "g1_train_sec": meta_g1["train_elapsed_sec"],
            "passed_threshold_0_85": bool(acc_g1 >= 0.85),
        })
        print(
            f"  [Pilot Stage {stage_idx}] steps={st} | G0 E_fresh={g0_fresh['exact_all5_rate']:.4f} "
            f"| G1 E_fresh={acc_g1:.4f} | threshold=0.85",
            flush=True,
        )
        if acc_g1 >= 0.85 or dry_run:
            chosen_steps = st
            break

    status = "DRY_RUN_BYPASS" if dry_run else ("PASS" if chosen_steps is not None else "FEASIBILITY_FAILURE")
    return {
        "status": status,
        "threshold_exact_all5": 0.85,
        "selected_steps": chosen_steps,
        "stages": stages_log,
    }


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def write_manifest_and_tar(
    out_dir: Path,
    tar_out: str,
    gpu_name: str,
    total_elapsed: float,
    dry_run: bool,
    manifest_name: str = "p2_4_crossgen_manifest.json",
    pack_tar: bool = True,
) -> Path:
    files_meta: Dict[str, Any] = {}
    for fp in sorted(out_dir.rglob("*")):
        if fp.is_file() and fp.name != manifest_name and (not fp.name.endswith(".tmp")):
            rel = fp.relative_to(out_dir).as_posix()
            files_meta[rel] = {"bytes": fp.stat().st_size, "sha256": sha256_file(fp)}
    manifest = {
        "manifest_id": "OAIF_v2_2_P2_4_CrossGen_Outputs_Manifest",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "gpu_name": gpu_name,
        "total_elapsed_sec": total_elapsed,
        "file_count": len(files_meta),
        "files": files_meta,
    }
    mpath = out_dir / manifest_name
    _atomic_write_bytes(mpath, (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    if pack_tar and (not dry_run) and tar_out:
        tar_p = Path(tar_out)
        tar_p.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(tar_p, "w:gz") as tf:
            for fp in sorted(out_dir.rglob("*")):
                if fp.is_file() and (not fp.name.endswith(".tmp")):
                    tf.add(fp, arcname=f"{out_dir.name}/{fp.relative_to(out_dir).as_posix()}", recursive=False)
        tsha = sha256_file(tar_p)
        sidecar = Path(str(tar_p) + ".sha256")
        _atomic_write_bytes(sidecar, f"{tsha}  {tar_p.name}\n".encode("utf-8"))
    return mpath


def stage_archive_bundle(
    out_dir: Path,
    summary_name: str,
    summary_obj: Dict[str, Any],
    manifest_name: str,
    tar_staging: Path,
    gpu_name: str,
    total_elapsed: float,
    dry_run: bool,
) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
    """
    Phase 1 of Two-Phase Atomic Publish: builds summary & manifest in memory and packs
    ONLY into `tar_staging` (ZERO writes to final summary, manifest, tar.gz, sidecar, or commit receipt!).
    """
    summary_bytes = (json.dumps(summary_obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    files_meta: Dict[str, Any] = {}
    disk_files: List[Tuple[str, Path]] = []
    for fp in sorted(out_dir.rglob("*")):
        if fp.is_file() and fp.name not in (summary_name, manifest_name) and (not fp.name.endswith(".tmp")):
            rel = fp.relative_to(out_dir).as_posix()
            files_meta[rel] = {"bytes": fp.stat().st_size, "sha256": sha256_file(fp)}
            disk_files.append((rel, fp))
    files_meta[summary_name] = {"bytes": len(summary_bytes), "sha256": sha256_bytes(summary_bytes)}
    files_meta = dict(sorted(files_meta.items()))

    manifest = {
        "manifest_id": "OAIF_v2_2_P2_4_CrossGen_Outputs_Manifest",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "gpu_name": gpu_name,
        "total_elapsed_sec": total_elapsed,
        "file_count": len(files_meta),
        "files": files_meta,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    if dry_run or (not str(tar_staging)):
        return None, None, summary_bytes, manifest_bytes

    tar_staging.parent.mkdir(parents=True, exist_ok=True)
    now_ts = int(time.time())
    with tar_staging.open("wb") as raw_fh:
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
    return tar_staging, sha256_file(tar_staging), summary_bytes, manifest_bytes


def _stage_write_fsync(tmp_path: Path, data: bytes, fsync_delay_hook: Optional[Callable[[Path], None]] = None) -> None:
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    with tmp_path.open("wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    if fsync_delay_hook is not None:
        fsync_delay_hook(tmp_path)


def finalize_and_package_with_hard_cap(
    summary: Dict[str, Any],
    summary_path: Path,
    out_dir: Path,
    tar_out: str,
    gpu_name: str,
    clock: BudgetClock,
    dry_run: bool,
    stage_fn: Callable[..., Tuple[Optional[Path], Optional[str], bytes, bytes]] = stage_archive_bundle,
    fsync_delay_hook: Optional[Callable[[Path], None]] = None,
    after_commit_replace_hook: Optional[Callable[[], None]] = None,
) -> Tuple[Dict[str, Any], Path, Path, Path]:
    """
    P1-COMMON-01 Zero-TOCTOU Pre-Fsync Hard-Cap Finalizer (v6):
      1) Stages AND fsyncs ALL 5 candidate files (`summary`, `manifest`, `tar.gz`, `.sha256`, `.commit.json`)
         strictly under `*.staging.tmp` BEFORE checking `post_receipt_fsync_elapsed <= max_wall_sec` and
         BEFORE calling ANY `os.replace`!
      2) Any deadline breach during staging OR receipt `fsync` (`11579 + 120 + 2 = 11701`) discards all
         staging files and executes Stage 2 recovery repack (`completed_all=False`, `BUDGET_ABORT_WALL_CLOCK_CAP`).
      3) After all 5 atomic `os.replace` calls finish, verifies `post_replace_elapsed <= max_wall_sec` and
         writes & fsyncs the final atomic completion proof `.tar.gz.published.json` (`OAIF_WAVE2B_PUBLISH_PROOF_v6`)
         recording `post_receipt_fsync_elapsed_sec`, `post_replace_elapsed_sec`, and `final_commit_elapsed_sec`.
         Any interrupt right after commit `os.replace` leaves `.published.json` absent -> rejected by Cell 3 & verifier!
    """
    manifest_name = "p2_4_crossgen_manifest.json"
    summary_name = summary_path.name
    mpath = out_dir / manifest_name
    tar_p = Path(tar_out) if (tar_out and (not dry_run)) else (out_dir / "p2_4_crossgen_outputs.tar.gz")
    sidecar_p = Path(str(tar_p) + ".sha256")
    commit_p = Path(str(tar_p) + ".commit.json")
    publish_p = Path(str(tar_p) + ".published.json")

    sum_tmp = summary_path.with_name(summary_path.name + ".staging.tmp")
    man_tmp = mpath.with_name(mpath.name + ".staging.tmp")
    tar_tmp = Path(str(tar_p) + ".staging.tmp")
    sc_tmp = Path(str(tar_p) + ".sha256.staging.tmp")
    cm_tmp = Path(str(tar_p) + ".commit.json.staging.tmp")
    pub_tmp = Path(str(tar_p) + ".published.json.staging.tmp")
    all_tmps = (sum_tmp, man_tmp, tar_tmp, sc_tmp, cm_tmp, pub_tmp)
    all_finals = (summary_path, mpath, tar_p, sidecar_p, commit_p, publish_p)

    def _cleanup_paths(paths: Tuple[Path, ...]) -> None:
        for fp in paths:
            if fp.exists():
                fp.unlink()

    _cleanup_paths((tar_p, sidecar_p, commit_p, publish_p) + all_tmps)

    pre_pack_elapsed = clock.elapsed()
    if (not dry_run) and (pre_pack_elapsed > clock.max_wall_sec) and summary.get("completed_all", False):
        summary["completed_all"] = False
        summary["stop_reason"] = "BUDGET_ABORT_WALL_CLOCK_CAP"
        summary["packaging_exceeded_hard_cap"] = True
        summary["budget_abort_detail"] = (
            summary.get("budget_abort_detail")
            or f"Pre-packaging elapsed {pre_pack_elapsed:.1f}s exceeded hard cap {clock.max_wall_sec:.1f}s"
        )
    summary["total_elapsed_sec"] = round(pre_pack_elapsed, 1)
    summary.setdefault("max_wall_sec_cap", float(clock.max_wall_sec))

    stage1_dur = 0.0
    post_stage1_elapsed = pre_pack_elapsed
    recovery_performed = False
    recovery_duration = 0.0

    try:
        for attempt in (1, 2):
            if attempt == 1:
                summary["timing_disclosure"] = {
                    "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                    "stage1_packaging_duration_sec": None,
                    "post_stage1_elapsed_sec": None,
                    "recovery_repack_performed": False,
                    "recovery_repack_duration_sec": 0.0,
                    "hard_cap_sec": clock.max_wall_sec,
                }
            t_att0 = clock.elapsed()
            st_path, st_sha, sum_b, man_b = stage_fn(
                out_dir, summary_name, summary, manifest_name, tar_tmp, gpu_name, summary["total_elapsed_sec"], dry_run
            )
            now_after_stage = clock.elapsed()
            if attempt == 1:
                post_stage1_elapsed = now_after_stage
                stage1_dur = max(0.0, post_stage1_elapsed - pre_pack_elapsed)
            else:
                recovery_duration += max(0.0, now_after_stage - t_att0)

            def _trigger_recovery(reason_msg: str, breach_elapsed: float) -> None:
                nonlocal recovery_performed
                _cleanup_paths(all_tmps + all_finals)
                recovery_performed = True
                summary["completed_all"] = False
                summary["stop_reason"] = "BUDGET_ABORT_WALL_CLOCK_CAP"
                summary["packaging_exceeded_hard_cap"] = True
                summary["budget_abort_detail"] = reason_msg
                summary["total_elapsed_sec"] = round(breach_elapsed, 1)
                summary["timing_disclosure"] = {
                    "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                    "stage1_packaging_duration_sec": round(stage1_dur, 3),
                    "post_stage1_elapsed_sec": round(post_stage1_elapsed, 3),
                    "recovery_repack_performed": True,
                    "recovery_repack_duration_sec": None,
                    "hard_cap_sec": clock.max_wall_sec,
                }

            # Gate 1: After staging pack (before writing any other staging files!)
            if (attempt == 1) and (not dry_run) and (now_after_stage > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(
                    f"Staged packaging elapsed {now_after_stage:.1f}s exceeded hard cap {clock.max_wall_sec:.1f}s",
                    now_after_stage,
                )
                continue

            # Stage & fsync summary_tmp, manifest_tmp, sidecar_tmp, AND commit_tmp BEFORE ANY os.replace!
            _stage_write_fsync(sum_tmp, sum_b, fsync_delay_hook)
            _stage_write_fsync(man_tmp, man_b, fsync_delay_hook)
            if (not dry_run) and st_path is not None and st_sha is not None:
                _stage_write_fsync(sc_tmp, f"{st_sha}  {tar_p.name}\n".encode("utf-8"), fsync_delay_hook)

            pre_receipt_fsync_elapsed = clock.elapsed()
            commit_receipt = {
                "commit_schema": "OAIF_WAVE2B_ATOMIC_COMMIT_v7",
                "committed": True,
                "dry_run": dry_run,
                "completed_all": bool(summary.get("completed_all", False)),
                "stop_reason": summary.get("stop_reason"),
                "hard_cap_sec": clock.max_wall_sec,
                "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                "stage1_packaging_duration_sec": round(stage1_dur, 3),
                "post_stage1_elapsed_sec": round(post_stage1_elapsed, 3),
                "pre_receipt_fsync_elapsed_sec": round(pre_receipt_fsync_elapsed, 3),
                "recovery_repack_performed": recovery_performed,
                "packaging_exceeded_hard_cap": bool(summary.get("packaging_exceeded_hard_cap", False)),
                "tar_filename": tar_p.name if (not dry_run) else None,
                "tar_sha256": st_sha,
                "manifest_sha256": sha256_bytes(man_b),
                "summary_sha256": sha256_bytes(sum_b),
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
            commit_bytes = (json.dumps(commit_receipt, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            _stage_write_fsync(cm_tmp, commit_bytes, fsync_delay_hook)

            # Gate 2: AFTER commit_tmp serialization + write + flush + fsync AND BEFORE ANY os.replace!
            post_receipt_fsync_elapsed = clock.elapsed()
            if (attempt == 1) and (not dry_run) and (post_receipt_fsync_elapsed > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(
                    f"Receipt fsync elapsed {post_receipt_fsync_elapsed:.1f}s exceeded hard cap {clock.max_wall_sec:.1f}s",
                    post_receipt_fsync_elapsed,
                )
                continue

            # Phase 2: Atomic renames of all 5 staged files (still NOT verified until publish_p is committed!)
            os.replace(sum_tmp, summary_path)
            os.replace(man_tmp, mpath)
            if (not dry_run) and st_path is not None and st_sha is not None:
                os.replace(st_path, tar_p)
                os.replace(sc_tmp, sidecar_p)
            os.replace(cm_tmp, commit_p)
            if after_commit_replace_hook is not None:
                after_commit_replace_hook()

            # Gate 3: Post-replace deadline check BEFORE writing final completion proof `.published.json`!
            post_replace_elapsed = clock.elapsed()
            if (attempt == 1) and (not dry_run) and (post_replace_elapsed > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(
                    f"Post-replace commit elapsed {post_replace_elapsed:.1f}s exceeded hard cap {clock.max_wall_sec:.1f}s",
                    post_replace_elapsed,
                )
                continue

            # Phase 3: Stage, fsync & gate final atomic completion proof `.published.json`!
            publish_proof = {
                "publish_schema": "OAIF_WAVE2B_PUBLISH_PROOF_v7",
                "published": True,
                "dry_run": dry_run,
                "completed_all": bool(summary.get("completed_all", False)),
                "stop_reason": summary.get("stop_reason"),
                "hard_cap_sec": clock.max_wall_sec,
                "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                "stage1_packaging_duration_sec": round(stage1_dur, 3),
                "post_stage1_elapsed_sec": round(post_stage1_elapsed, 3),
                "post_receipt_fsync_elapsed_sec": round(post_receipt_fsync_elapsed, 3),
                "post_replace_elapsed_sec": round(post_replace_elapsed, 3),
                "recovery_repack_performed": recovery_performed,
                "recovery_repack_duration_sec": round(recovery_duration, 3),
                "final_commit_elapsed_sec": round(post_replace_elapsed, 3),
                "packaging_exceeded_hard_cap": bool(summary.get("packaging_exceeded_hard_cap", False)),
                "commit_sha256": sha256_bytes(commit_bytes),
                "tar_filename": tar_p.name if (not dry_run) else None,
                "tar_sha256": st_sha,
                "manifest_sha256": sha256_bytes(man_b),
                "summary_sha256": sha256_bytes(sum_b),
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
            pub_bytes = (json.dumps(publish_proof, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            _stage_write_fsync(pub_tmp, pub_bytes, fsync_delay_hook)

            # Gate 4: After publish_tmp fsync AND BEFORE os.replace(pub_tmp, publish_p)!
            post_pub_fsync_elapsed = clock.elapsed()
            if (attempt == 1) and (not dry_run) and (post_pub_fsync_elapsed > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(
                    f"Publish-proof fsync elapsed {post_pub_fsync_elapsed:.1f}s exceeded hard cap {clock.max_wall_sec:.1f}s",
                    post_pub_fsync_elapsed,
                )
                continue

            os.replace(pub_tmp, publish_p)
            if (not dry_run) and st_sha is not None:
                print(
                    f"TARBALL_READY: {tar_p} ({tar_p.stat().st_size:,} B, sha12={st_sha[:12].upper()}, "
                    f"sidecar={sidecar_p.name}, commit={commit_p.name}, published={publish_p.name}, "
                    f"completed_all={publish_proof['completed_all']}, final_elapsed={publish_proof['final_commit_elapsed_sec']}s)",
                    flush=True,
                )
            return summary, mpath, commit_p, publish_p
        raise RuntimeError("Unexpected finalizer termination without publish!")
    finally:
        _cleanup_paths(all_tmps)


def verify_archive_bundle(
    out_dir: Path,
    tar_path: Path,
    sidecar_path: Path,
    mpath: Path,
    commit_path: Path,
    publish_path: Path,
    run_start_ts: float = 0.0,
    run_end_ts: Optional[float] = None,
    expected_hard_cap_sec: float = EXPECTED_HARD_CAP_SEC,
    expected_lineages: int = EXPECTED_LINEAGES,
) -> Dict[str, Any]:
    """
    Full notebook-equivalent P2-4 v6 archive verification:
      1) Freshness, atomic commit receipt AND post-replace publish completion proof bound to tar/manifest/summary SHA-256.
      2) Internal hard-cap consistency AND independent external wall-clock / OS mtime ceiling check when `completed_all=True`.
      3) Sidecar 64-hex SHA-256 == actual tar SHA-256.
      4) Inner/outer manifest byte-for-byte parity, zero duplicate tar members, zero symlinks/traversal.
      5) Exact member set, byte size & SHA-256 of 100% of members inside tarball.
      6) Contractual deliverable completeness: verifies required ledgers, per-lineage partials, exact `18 * n_lin`
         unique pre-registered tags, AND exact 18 unique pre-registered Lineage-0 BF16 safetensors checkpoints
         mapped 1-to-1 to distinct physical files inside `lineage0_checkpoints/`!
    """
    for fp in (tar_path, sidecar_path, mpath, commit_path, publish_path):
        assert fp.is_file(), f"Missing required verification artifact: {fp.name}"
        assert fp.stat().st_mtime >= run_start_ts, f"Stale artifact: {fp.name}"

    exp_tar_sha = sidecar_path.read_text(encoding="utf-8").strip().split()[0].lower()
    assert re.fullmatch(r"[0-9a-f]{64}", exp_tar_sha), f"Invalid sidecar SHA-256: {exp_tar_sha}"
    act_tar_sha = sha256_file(tar_path).lower()
    assert act_tar_sha == exp_tar_sha, f"Tarball SHA mismatch: {act_tar_sha} != {exp_tar_sha}"

    outer_m_bytes = mpath.read_bytes()
    m_outer = json.loads(outer_m_bytes.decode("utf-8"))
    files_map = m_outer.get("files")
    assert isinstance(files_map, dict) and len(files_map) > 0, "Empty or invalid manifest files map!"
    assert int(m_outer.get("file_count", -1)) == len(files_map), "Manifest file_count mismatch!"
    assert "p2_4_crossgen_summary.json" in files_map, "Missing required p2_4_crossgen_summary.json in manifest!"

    commit_bytes = commit_path.read_bytes()
    commit = json.loads(commit_bytes.decode("utf-8"))
    pub = json.loads(publish_path.read_text(encoding="utf-8"))
    assert commit.get("committed") is True and commit.get("commit_schema") == "OAIF_WAVE2B_ATOMIC_COMMIT_v7", "Invalid commit receipt!"
    assert pub.get("published") is True and pub.get("publish_schema") == "OAIF_WAVE2B_PUBLISH_PROOF_v7", "Invalid publish proof!"
    assert str(pub.get("commit_sha256", "")).lower() == sha256_bytes(commit_bytes).lower(), "Publish proof commit_sha256 mismatch!"
    for obj_name, obj in (("commit", commit), ("publish_proof", pub)):
        assert str(obj.get("tar_sha256", "")).lower() == act_tar_sha, f"{obj_name} tar_sha256 mismatch!"
        assert str(obj.get("manifest_sha256", "")).lower() == sha256_bytes(outer_m_bytes).lower(), f"{obj_name} manifest_sha256 mismatch!"

    expected_tar_members = {f"{out_dir.name}/{rel}" for rel in files_map} | {f"{out_dir.name}/{mpath.name}"}
    manifest_arc = f"{out_dir.name}/{mpath.name}"
    in_tar_payloads: Dict[str, bytes] = {}
    with tarfile.open(tar_path, "r:gz") as tf:
        all_members = tf.getmembers()
        for ti in all_members:
            assert (ti.isreg() or ti.isdir()), f"Disallowed non-regular tar member type: {ti.name}"
            assert (not ti.name.startswith("/")) and (".." not in Path(ti.name).parts), f"Unsafe tar member path: {ti.name}"
        reg_name_list = [ti.name for ti in all_members if ti.isreg()]
        assert len(reg_name_list) == len(set(reg_name_list)), (
            f"Duplicate regular member names in tarball: {[n for n in sorted(set(reg_name_list)) if reg_name_list.count(n) > 1]}"
        )
        tar_reg_names = set(reg_name_list)
        assert manifest_arc in tar_reg_names, f"Missing manifest inside tarball: {manifest_arc}"
        mfh = tf.extractfile(manifest_arc)
        assert mfh is not None and mfh.read() == outer_m_bytes, "Inner tarball manifest bytes != outer manifest bytes!"
        assert tar_reg_names == expected_tar_members, (
            f"Tar member set mismatch: extra={sorted(tar_reg_names - expected_tar_members)} missing={sorted(expected_tar_members - tar_reg_names)}"
        )
        capture_set = {"p2_4_crossgen_summary.json", "p2_4_checkpoint_sha256_ledger.json", "p2_4_progress_checkpoint.json"}
        for rel, meta in files_map.items():
            fh = tf.extractfile(f"{out_dir.name}/{rel}")
            assert fh is not None, f"Missing member in tarball: {rel}"
            hm = hashlib.sha256()
            n_bytes = 0
            chunks: List[bytes] = []
            for ch in iter(lambda: fh.read(4 * 1024 * 1024), b""):
                hm.update(ch)
                n_bytes += len(ch)
                if rel in capture_set:
                    chunks.append(ch)
            assert n_bytes == int(meta["bytes"]), f"Member size mismatch in tarball: {rel}"
            assert hm.hexdigest().lower() == str(meta["sha256"]).lower(), f"Member SHA mismatch in tarball: {rel}"
            if rel in capture_set:
                in_tar_payloads[rel] = b"".join(chunks)

    sum_bytes = in_tar_payloads["p2_4_crossgen_summary.json"]
    sum_sha = sha256_bytes(sum_bytes).lower()
    assert str(commit.get("summary_sha256", "")).lower() == sum_sha, "Commit receipt summary_sha256 mismatch!"
    assert str(pub.get("summary_sha256", "")).lower() == sum_sha, "Publish proof summary_sha256 mismatch!"
    s = json.loads(sum_bytes.decode("utf-8"))
    assert type(s.get("completed_all")) is bool, "Summary completed_all must be bool!"
    for obj_name, obj in (("commit", commit), ("publish_proof", pub)):
        assert type(obj.get("completed_all")) is bool and obj["completed_all"] is s["completed_all"], f"{obj_name} completed_all mismatch!"
        assert obj.get("stop_reason") == s.get("stop_reason"), f"{obj_name} stop_reason mismatch!"

    hard_cap = float(expected_hard_cap_sec)
    assert abs(float(commit["hard_cap_sec"]) - hard_cap) < 1e-6, "Commit hard_cap_sec != pre-locked cap!"
    assert abs(float(pub["hard_cap_sec"]) - hard_cap) < 1e-6, "Publish hard_cap_sec != pre-locked cap!"
    assert abs(float(s["max_wall_sec_cap"]) - hard_cap) < 1e-6, "Summary max_wall_sec_cap != pre-locked cap!"
    td_obj = s.get("timing_disclosure")
    assert isinstance(td_obj, dict) and abs(float(td_obj["hard_cap_sec"]) - hard_cap) < 1e-6, "timing_disclosure hard_cap_sec != pre-locked cap!"

    n_target = s.get("n_lineages_target")
    n_lin = s.get("n_lineages_completed")
    n_runs = s.get("total_runs_trained")
    assert type(n_target) is int and n_target == expected_lineages, f"n_lineages_target={n_target!r} != {expected_lineages}"
    assert type(n_lin) is int and 0 <= n_lin <= expected_lineages, f"Invalid n_lineages_completed={n_lin!r}"
    assert type(n_runs) is int and n_runs == 18 * n_lin, f"total_runs_trained={n_runs!r} != 18 * {n_lin}"

    if s["completed_all"] is True:
        assert run_start_ts > 0.0, "Independent run_start_ts required for completed_all=True!"
        assert run_end_ts is not None and run_end_ts >= run_start_ts, "Independent run_end_ts required for completed_all=True!"
        assert float(commit["pre_receipt_fsync_elapsed_sec"]) <= hard_cap, "pre_receipt_fsync_elapsed_sec exceeded hard cap!"
        assert float(pub["post_receipt_fsync_elapsed_sec"]) <= hard_cap, "post_receipt_fsync_elapsed_sec exceeded hard cap!"
        assert float(pub["post_replace_elapsed_sec"]) <= hard_cap, "post_replace_elapsed_sec exceeded hard cap!"
        assert float(pub["final_commit_elapsed_sec"]) <= hard_cap, "final_commit_elapsed_sec exceeded hard cap!"
        assert not bool(commit.get("packaging_exceeded_hard_cap", False)), "commit packaging_exceeded_hard_cap with completed_all=True!"
        assert not bool(pub.get("packaging_exceeded_hard_cap", False)), "publish packaging_exceeded_hard_cap with completed_all=True!"
        for fp in (tar_path, sidecar_path, mpath, commit_path, publish_path):
            assert fp.stat().st_mtime <= run_start_ts + hard_cap, f"Independent OS mtime exceeded hard cap: {fp.name}"
        assert (run_end_ts - run_start_ts) <= hard_cap, f"Independent external wall-clock ({run_end_ts - run_start_ts:.1f}s) exceeded hard cap ({hard_cap:.1f}s)!"
        assert n_lin == expected_lineages and n_runs == 18 * expected_lineages, (
            f"completed_all=True requires full {expected_lineages} lineages / {18 * expected_lineages} runs!"
        )

    # Contractual Deliverable Completeness: exact 18*n_lin unique tags & exact 18 unique pre-registered physical L0 checkpoints!
    if n_lin > 0:
        cond_req = {"p2_4_eval_ledger_full.jsonl", "p2_4_handoff_artifacts_ledger.jsonl", "p2_4_checkpoint_sha256_ledger.json", "p2_4_progress_checkpoint.json"}
        missing_cond = sorted(cond_req - set(files_map.keys()))
        assert not missing_cond, f"Missing required lineage artifacts: {missing_cond}"
        prog = json.loads(in_tar_payloads["p2_4_progress_checkpoint.json"].decode("utf-8"))
        comp_lins = prog.get("completed_lineages", [])
        assert comp_lins == list(range(n_lin)), f"Completed lineages mismatch: {comp_lins} vs 0..{n_lin - 1}"
        for lid in comp_lins:
            assert f"p2_4_partial_lineage_L{lid}.json" in files_map, f"Missing partial lineage artifact p2_4_partial_lineage_L{lid}.json!"
        ckpt_ledger = json.loads(in_tar_payloads["p2_4_checkpoint_sha256_ledger.json"].decode("utf-8"))
        expected_all_tags = {
            f"L{lid}_{arm}_{node}" for lid in range(n_lin) for arm in EXPECTED_ARMS for node in EXPECTED_CKPT_NODES_PER_ARM
        }
        all_tags_list = [str(ent.get("tag", "")) for ent in ckpt_ledger]
        assert len(ckpt_ledger) == int(s.get("total_runs_trained", -1)) == len(expected_all_tags) == 18 * n_lin, (
            f"Checkpoint ledger count {len(ckpt_ledger)} != 18 * {n_lin}"
        )
        assert len(all_tags_list) == len(set(all_tags_list)) and set(all_tags_list) == expected_all_tags, (
            "Checkpoint ledger tags are duplicated or do not match exact pre-registered lineage x arm x node set!"
        )
        phys_l0 = [ent for ent in ckpt_ledger if ent.get("archived_physically") is True]
        assert len(phys_l0) == 18, f"Contractual L0 invariant violated: expected 18 archived_physically checkpoints, got {len(phys_l0)}"
        assert all(int(ent.get("lineage", -1)) == 0 for ent in phys_l0), "archived_physically entry with lineage != 0!"
        phys_tags = [str(ent["tag"]) for ent in phys_l0]
        assert len(phys_tags) == len(set(phys_tags)) == 18 and set(phys_tags) == EXPECTED_L0_CKPT_TAGS, (
            "Physical L0 checkpoint tags duplicated or mismatch pre-registered 18-checkpoint set!"
        )
        expected_phys_paths = {f"lineage0_checkpoints/{tag}.safetensors" for tag in EXPECTED_L0_CKPT_TAGS}
        actual_phys_paths_in_manifest = {rel for rel in files_map if rel.startswith("lineage0_checkpoints/") and rel.endswith(".safetensors")}
        assert actual_phys_paths_in_manifest == expected_phys_paths, (
            f"Physical L0 safetensors file set mismatch: got {len(actual_phys_paths_in_manifest)}/18"
        )
        for ent in phys_l0:
            rel_ck = f"lineage0_checkpoints/{ent['tag']}.safetensors"
            assert int(files_map[rel_ck]["bytes"]) == int(ent["bf16_safetensors_bytes"]), f"Checkpoint size mismatch: {rel_ck}"
            assert str(files_map[rel_ck]["sha256"]).lower() == str(ent["bf16_safetensors_sha256"]).lower(), f"Checkpoint SHA mismatch: {rel_ck}"

    return {"tar_sha256": act_tar_sha, "verified_files": len(files_map), "completed_all": s.get("completed_all")}


def main() -> int:
    parser = argparse.ArgumentParser(description="OAIF v2.2 Phase 2 (P2-4 v8): 3-Gen Intergenerational Neural Chain")
    parser.add_argument("--out-dir", default="/content/p2_4_crossgen_outputs")
    parser.add_argument("--tar-out", default="/content/p2_4_crossgen_outputs.tar.gz")
    parser.add_argument("--n-lineages", type=int, default=6)
    parser.add_argument("--n-pool", type=int, default=4000)
    parser.add_argument("--steps-stage1", type=int, default=800)
    parser.add_argument("--steps-stage2", type=int, default=1000)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--slot-len", type=int, default=SLOT_LEN)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--max-wall-sec", type=float, default=11700.0, help="Hard monotonic wall-clock budget cap (~3.25h <= 22 CU on L4)")
    parser.add_argument("--reserve-sec", type=float, default=120.0, help="Reserved packaging tail inside max-wall-sec")
    parser.add_argument("--allow-non-l4", action="store_true", help="Allow non-L4 CUDA GPU in non-dry-run mode")
    parser.add_argument("--dry-run", action="store_true", help="Fast local verification + Astra stress tests")
    args, _ = parser.parse_known_args()

    clock = BudgetClock(max_wall_sec=args.max_wall_sec, reserve_sec=args.reserve_sec, enabled=(not args.dry_run))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    gpu_name = torch.cuda.get_device_name(0) if device.type == "cuda" else "CPU"
    bf16_hw_ok = check_native_bf16_hardware()

    # P1-COMMON-01: Strict formal-mode hardware & dependency gate (exact \bL4\b + hardware non-emulated BF16!)
    if not args.dry_run:
        assert device.type == "cuda", "FORMAL_GATE_FAIL: CUDA GPU required for formal P2-4 run!"
        assert HAS_SAFETENSORS, "FORMAL_GATE_FAIL: safetensors package required!"
        assert bf16_hw_ok, f"FORMAL_GATE_FAIL: Native hardware BF16 (SM >= 8.0, non-emulated) required ({gpu_name})!"
        if (not args.allow_non_l4) and (not is_exact_l4_gpu(gpu_name)):
            raise RuntimeError(f"FORMAL_GATE_FAIL: Expected exact NVIDIA L4 GPU, got '{gpu_name}' (pass --allow-non-l4 to override).")

    env_versions = {
        "python": sys.version.split()[0],
        "torch": torch.__version__,
        "cuda_runtime": torch.version.cuda,
        "safetensors": SAFETENSORS_VER,
        "gpu_name": gpu_name,
        "bf16_hardware_native": bf16_hw_ok,
    }
    probe_model = OAIFNano6M()
    n_params = count_unique_params(probe_model)
    del probe_model
    print(f"Environment: {env_versions} | params={n_params:,} | max_wall_sec={args.max_wall_sec} (reserve={clock.reserve_sec}s) | dry_run={args.dry_run}", flush=True)

    # Built-in unit & Astra Pass 1+2 counterexample stress tests
    unit_res = run_built_in_unit_and_stress_tests(device)
    print(f"[OK] Built-in verifier/padding/401-stress/budget/L4 tests PASSED: {unit_res}", flush=True)

    n_lineages = 2 if args.dry_run else args.n_lineages
    n_pool = 120 if args.dry_run else args.n_pool
    n_fresh = 20 if args.dry_run else 100
    n_fresh_corrupt = 10 if args.dry_run else 50
    n_sent_c = 10 if args.dry_run else 50
    n_sent_ok = 10 if args.dry_run else 50
    steps_s1 = 2 if args.dry_run else args.steps_stage1
    steps_s2 = 3 if args.dry_run else args.steps_stage2
    batch_size = 8 if args.dry_run else args.batch_size
    n_placebo_fill = 6 if args.dry_run else 200
    verifier_cap = 12 if args.dry_run else 400

    # Stage 0: Two-Stage Feasibility Gate under monotonic BudgetClock
    try:
        pilot = run_feasibility_pilot(
            device=device,
            pilot_steps_stage1=steps_s1,
            pilot_steps_stage2=steps_s2,
            batch_size=batch_size,
            slot_len=args.slot_len,
            lr=args.lr,
            n_pool=n_pool,
            dry_run=args.dry_run,
            clock=clock,
        )
    except BudgetExceeded as exc:
        abort_payload = {
            "study_id": "OAIF_v2_2_P2_4_CrossGen_3Gen_Neural_Chain_v8",
            "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "env_versions": env_versions,
            "model_params_unique": n_params,
            "completed_all": False,
            "stop_reason": "BUDGET_ABORT_WALL_CLOCK_CAP",
            "budget_abort_detail": str(exc),
            "n_lineages_target": n_lineages,
            "n_lineages_completed": 0,
            "total_runs_trained": 0,
            "total_elapsed_sec": round(clock.elapsed(), 1),
            "unit_and_stress_tests": unit_res,
        }
        finalize_and_package_with_hard_cap(
            abort_payload, out_dir / "p2_4_crossgen_summary.json", out_dir, args.tar_out, gpu_name, clock, args.dry_run
        )
        print(f"BUDGET_ABORT DURING PILOT: {exc}", flush=True)
        return 0

    if pilot["status"] == "FEASIBILITY_FAILURE":
        abort_payload = {
            "study_id": "OAIF_v2_2_P2_4_CrossGen_3Gen_Neural_Chain_v8",
            "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "env_versions": env_versions,
            "model_params_unique": n_params,
            "completed_all": False,
            "stop_reason": f"FEASIBILITY_FAILURE_BELOW_0_85_AT_{steps_s2}_STEPS",
            "n_lineages_target": n_lineages,
            "n_lineages_completed": 0,
            "total_runs_trained": 0,
            "total_elapsed_sec": round(clock.elapsed(), 1),
            "unit_and_stress_tests": unit_res,
            "pilot_feasibility_gate": pilot,
        }
        finalize_and_package_with_hard_cap(
            abort_payload, out_dir / "p2_4_crossgen_summary.json", out_dir, args.tar_out, gpu_name, clock, args.dry_run
        )
        print("HARD ABORT: FEASIBILITY_FAILURE recorded & archived cleanly. Zero CU wasted on formal matrix.", flush=True)
        return 0

    selected_steps = int(pilot["selected_steps"])
    eval_ledger_path = out_dir / "p2_4_eval_ledger_full.jsonl"
    handoff_ledger_path = out_dir / "p2_4_handoff_artifacts_ledger.jsonl"
    ckpt_ledger: List[Dict[str, Any]] = []
    lineage_summaries: Dict[str, Dict[str, Any]] = {"Arm_A_compact": {}, "Arm_B_trace": {}}
    exposure_audit: List[Dict[str, Any]] = []
    completed_lineages: List[int] = []
    lineage_durations: List[float] = []
    stop_reason = "COMPLETED_ALL_LINEAGES"
    budget_abort_detail: Optional[str] = None

    arms = [("Arm_A_compact", 32, "arm_A_clean_ids"), ("Arm_B_trace", 154, "arm_B_clean_ids")]

    with eval_ledger_path.open("w", encoding="utf-8", newline="\n") as f_eval, handoff_ledger_path.open("w", encoding="utf-8", newline="\n") as f_ho:
        def write_eval_rows(lineage_id: int, arm: str, cond: str, gen: str, split: str, rows: List[Dict[str, Any]]) -> None:
            for r in rows:
                f_eval.write(json.dumps({
                    "lineage": lineage_id,
                    "arm": arm,
                    "condition": cond,
                    "generation": gen,
                    "split": split,
                    "sig": r["sig"],
                    "in_corrupt_slice": r["in_corrupt_slice"],
                    "model_emitted_eos": r["model_emitted_eos"],
                    "appended_eos": r["appended_eos"],
                    "exact_all5": r["exact_all5"],
                    "int3_ok": r["int3_ok"],
                    "yn2_ok": r["yn2_ok"],
                    "exact_planted_int3_match": r["exact_planted_int3_match"],
                    "exact_planted_all5_match": r["exact_planted_all5_match"],
                    "parsed": r["parsed"],
                    "gt": r["gt"],
                    "gen_ids": r["gen_ids"],
                }, ensure_ascii=False) + "\n")

        def record_handoff_artifact(
            lineage_id: int,
            arm: str,
            handoff_tag: str,
            pool: List[Dict[str, Any]],
            raw_rows: List[Dict[str, Any]],
            eff_seqs: List[List[int]],
            actions: List[str],
            sentinel_sigs: Set[str],
        ) -> Tuple[str, Dict[str, str]]:
            h_all = hashlib.sha256()
            sent_eff_sha: Dict[str, str] = {}
            for slot_i, (inst, rr, eseq, act) in enumerate(zip(pool, raw_rows, eff_seqs, actions)):
                esha = sha256_int_list(eseq)
                h_all.update(esha.encode("ascii"))
                is_sent = inst["sig"] in sentinel_sigs
                if is_sent:
                    sent_eff_sha[inst["sig"]] = esha
                rec: Dict[str, Any] = {
                    "lineage": lineage_id,
                    "arm": arm,
                    "handoff": handoff_tag,
                    "slot_idx": slot_i,
                    "sig": inst["sig"],
                    "in_corrupt_slice": inst["in_corrupt_slice"],
                    "is_sentinel": is_sent,
                    "raw_gen_ids": rr["gen_ids"],
                    "model_emitted_eos": rr["model_emitted_eos"],
                    "appended_eos": rr["appended_eos"],
                    "action": act,
                    "effective_train_len": len(eseq),
                    "effective_train_sha256": esha,
                }
                if is_sent or act != "KEEP_RAW":
                    rec["effective_train_tail_ids"] = eseq[len(inst["prompt_ids"]) :]
                f_ho.write(json.dumps(rec, ensure_ascii=False) + "\n")
            return h_all.hexdigest(), sent_eff_sha

        def extract_sentinel_from_pool_rows(
            e_sentinel: List[Dict[str, Any]],
            pool: List[Dict[str, Any]],
            pool_rows: List[Dict[str, Any]],
        ) -> List[Dict[str, Any]]:
            by_sig = {inst["sig"]: r for inst, r in zip(pool, pool_rows)}
            return [by_sig[s["sig"]] for s in e_sentinel]

        def eval_model_with_optional_handoff_sentinel(
            model: OAIFNano6M,
            pools: Dict[str, Any],
            lineage_id: int,
            arm: str,
            max_new: int,
            cond: str,
            gen: str,
            handoff_sentinel_rows: Optional[List[Dict[str, Any]]] = None,
        ) -> Dict[str, Any]:
            r_fresh = greedy_decode_batch(model, pools["E_fresh"], max_new, device, clock=clock)
            r_fcor = greedy_decode_batch(model, pools["E_fresh_corrupt_slice"], max_new, device, clock=clock)
            r_sent = handoff_sentinel_rows if handoff_sentinel_rows is not None else greedy_decode_batch(model, pools["E_sentinel"], max_new, device, clock=clock)
            write_eval_rows(lineage_id, arm, cond, gen, "E_fresh", r_fresh)
            write_eval_rows(lineage_id, arm, cond, gen, "E_fresh_corrupt_slice", r_fcor)
            write_eval_rows(lineage_id, arm, cond, gen, "E_sentinel", r_sent)
            return {
                "E_fresh": summarize_eval_rows(r_fresh),
                "E_fresh_corrupt_slice": summarize_eval_rows(r_fcor),
                "E_sentinel": summarize_eval_rows(r_sent),
                "_fresh_rows": r_fresh,
                "_sentinel_rows": r_sent,
            }

        for lineage_id in range(n_lineages):
            # P1-COMMON-01: Check monotonic deadline BEFORE EVERY lineage (including L0 after pilot!)
            try:
                clock.check(f"before_lineage_L{lineage_id}")
                if (not args.dry_run) and lineage_durations and (clock.remaining_work_sec() < statistics.fmean(lineage_durations) * 0.85):
                    raise BudgetExceeded(
                        f"Insufficient remaining work budget ({clock.remaining_work_sec():.1f}s) before L{lineage_id} "
                        f"(mean lineage={statistics.fmean(lineage_durations):.1f}s)"
                    )
            except BudgetExceeded as exc:
                stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
                budget_abort_detail = str(exc)
                print(f"BUDGET_ABORT BEFORE L{lineage_id}: {exc}", flush=True)
                break

            t_lin = time.monotonic()
            f_eval.flush()
            f_ho.flush()
            eval_commit_pos = f_eval.tell()
            ho_commit_pos = f_ho.tell()
            eval_commit_bytes = os.fstat(f_eval.fileno()).st_size
            ho_commit_bytes = os.fstat(f_ho.fileno()).st_size
            lineage_ckpt_start = len(ckpt_ledger)
            lineage_written_ckpt_paths: List[Path] = []
            lineage_local_summaries: Dict[str, Dict[str, Any]] = {}
            lineage_seed = 2026122300 + lineage_id * 100
            pools = build_lineage_pools(
                lineage_seed=lineage_seed,
                n_pool=n_pool,
                n_fresh=n_fresh,
                n_fresh_corrupt=n_fresh_corrupt,
                n_sentinel_corrupt=n_sent_c,
                n_sentinel_clean=n_sent_ok,
            )
            lin_exp_entry = {
                "lineage": lineage_id,
                "E_fresh_exposures_in_P0_P1_P2": 0,
                "E_fresh_corrupt_exposures_in_P0_P1_P2": 0,
                "E_sentinel_count_per_pool": len(pools["E_sentinel"]),
                "n_pool": pools["n_pool"],
                "n_corrupt_per_pool": pools["n_corrupt_per_pool"],
                "pool_corrupt_rate": pools["pool_corrupt_rate"],
                "disjoint_assert_passed": True,
            }

            try:
                for arm_idx, (arm_name, max_new, clean_field) in enumerate(arms):
                    clock.check(f"L{lineage_id}_{arm_name}_start")
                    print(f"\n--- Lineage L{lineage_id} | {arm_name} (steps={selected_steps}, slot_len={args.slot_len}) ---", flush=True)
                    seed_base = 2026122400 + lineage_id * 1000 + arm_idx * 100
                    avg_len = round(statistics.fmean(len(x[clean_field]) for x in pools["P_0"]))
                    fill_placebos = make_fill_placebo_records(n_placebo_fill, avg_len)
                    handoff_hashes: Dict[str, str] = {}

                    def save_ckpt_meta(tag: str, model: OAIFNano6M, tmeta: Dict[str, Any]) -> None:
                        sp = (out_dir / "lineage0_checkpoints" / f"{tag}.safetensors") if lineage_id == 0 else None
                        if sp is not None:
                            lineage_written_ckpt_paths.append(sp)
                        bf16_sha, bf16_bytes = export_bf16_state_and_sha(model, sp)
                        ckpt_ledger.append({
                            "tag": tag,
                            "lineage": lineage_id,
                            "arm": arm_name,
                            "archived_physically": sp is not None,
                            "bf16_safetensors_sha256": bf16_sha,
                            "bf16_safetensors_bytes": bf16_bytes,
                            **tmeta,
                        })

                    # 0. Untrained C_noteacher baseline
                    torch.manual_seed(seed_base + 0)
                    m_nt = OAIFNano6M().to(device).eval()
                    ev_nt = eval_model_with_optional_handoff_sentinel(m_nt, pools, lineage_id, arm_name, max_new, "C_noteacher", "G0")
                    del m_nt

                    # 1. G0 (C0_pristine_upper_bound)
                    g0_clean_seqs = [x[clean_field] for x in pools["P_0"]]
                    m_g0, meta_g0 = train_fresh_student_fixed_slots(g0_clean_seqs, seed_base + 1, selected_steps, batch_size, args.slot_len, args.lr, device, clock=clock)
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C0_G0", m_g0, meta_g0)
                    g0_emit_p0 = greedy_decode_batch(m_g0, pools["P_0"], max_new, device, clock=clock)
                    g0_sent_raw = extract_sentinel_from_pool_rows(pools["E_sentinel"], pools["P_0"], g0_emit_p0)
                    ev_g0 = eval_model_with_optional_handoff_sentinel(m_g0, pools, lineage_id, arm_name, max_new, "C0_pristine", "G0", handoff_sentinel_rows=g0_sent_raw)
                    del m_g0
                    gc.collect()
                    if device.type == "cuda":
                        torch.cuda.empty_cache()

                    g0_c1_seqs = [r["full_ids"] for r in g0_emit_p0]
                    handoff_hashes["G0_to_C1_G1"], _ = record_handoff_artifact(
                        lineage_id, arm_name, "G0_to_C1_G1", pools["P_0"], g0_emit_p0, g0_c1_seqs, ["KEEP_RAW"] * len(g0_c1_seqs), pools["sentinel_sigs"]
                    )

                    g0_c23_seqs: List[List[int]] = []
                    g0_c23_actions: List[str] = []
                    g0_c23_eff_rows_by_sig: Dict[str, Dict[str, Any]] = {}
                    n_planted_injected = 0
                    for inst, em in zip(pools["P_0"], g0_emit_p0):
                        eff_seq, act = inject_coherent_5pct_from_prompt(inst["prompt_ids"], em["full_ids"], arm_name)
                        g0_c23_seqs.append(eff_seq)
                        g0_c23_actions.append(act)
                        if act == "PLANTED_5PCT_INJECT":
                            n_planted_injected += 1
                        if inst["sig"] in pools["sentinel_sigs"]:
                            if act == "PLANTED_5PCT_INJECT":
                                g0_c23_eff_rows_by_sig[inst["sig"]] = score_sequence_against_inst(inst, eff_seq, model_emitted_eos=False, appended_eos=False)
                            else:
                                g0_c23_eff_rows_by_sig[inst["sig"]] = em
                    handoff_hashes["G0_to_C23_G1"], g0_c23_sent_shas = record_handoff_artifact(
                        lineage_id, arm_name, "G0_to_C23_G1", pools["P_0"], g0_emit_p0, g0_c23_seqs, g0_c23_actions, pools["sentinel_sigs"]
                    )
                    g0_sent_rows_c23 = [g0_c23_eff_rows_by_sig[s["sig"]] for s in pools["E_sentinel"]]
                    for r_eff in g0_sent_rows_c23:
                        assert sha256_int_list(r_eff["full_ids"]) == g0_c23_sent_shas[r_eff["sig"]]

                    g0_sent_map = {r["sig"]: r for r in g0_sent_raw}
                    g0_status_c1: Dict[str, str] = {}
                    g0_status_c23: Dict[str, str] = {}
                    for inst in pools["E_sentinel"]:
                        sig = inst["sig"]
                        nat_ok = bool(g0_sent_map[sig]["exact_all5"])
                        g0_status_c1[sig] = "G0_correct" if nat_ok else "G0_natural_wrong"
                        g0_status_c23[sig] = "G0_planted_wrong" if inst["in_corrupt_slice"] else ("G0_correct" if nat_ok else "G0_natural_wrong")

                    # 2. C1_clean_handoff: G1 -> G2 -> G3
                    m_c1_g1, meta = train_fresh_student_fixed_slots(g0_c1_seqs, seed_base + 11, selected_steps, batch_size, args.slot_len, args.lr, device, clock=clock)
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C1_G1", m_c1_g1, meta)
                    c1_g1_emit_p1 = greedy_decode_batch(m_c1_g1, pools["P_1"], max_new, device, clock=clock)
                    ev_c1_g1 = eval_model_with_optional_handoff_sentinel(
                        m_c1_g1, pools, lineage_id, arm_name, max_new, "C1_clean", "G1",
                        handoff_sentinel_rows=extract_sentinel_from_pool_rows(pools["E_sentinel"], pools["P_1"], c1_g1_emit_p1),
                    )
                    del m_c1_g1
                    c1_g1_seqs = [r["full_ids"] for r in c1_g1_emit_p1]
                    handoff_hashes["C1_G1_to_G2"], _ = record_handoff_artifact(
                        lineage_id, arm_name, "C1_G1_to_G2", pools["P_1"], c1_g1_emit_p1, c1_g1_seqs, ["KEEP_RAW"] * len(c1_g1_seqs), pools["sentinel_sigs"]
                    )

                    m_c1_g2, meta = train_fresh_student_fixed_slots(c1_g1_seqs, seed_base + 12, selected_steps, batch_size, args.slot_len, args.lr, device, clock=clock)
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C1_G2", m_c1_g2, meta)
                    c1_g2_emit_p2 = greedy_decode_batch(m_c1_g2, pools["P_2"], max_new, device, clock=clock)
                    ev_c1_g2 = eval_model_with_optional_handoff_sentinel(
                        m_c1_g2, pools, lineage_id, arm_name, max_new, "C1_clean", "G2",
                        handoff_sentinel_rows=extract_sentinel_from_pool_rows(pools["E_sentinel"], pools["P_2"], c1_g2_emit_p2),
                    )
                    del m_c1_g2
                    c1_g2_seqs = [r["full_ids"] for r in c1_g2_emit_p2]
                    handoff_hashes["C1_G2_to_G3"], _ = record_handoff_artifact(
                        lineage_id, arm_name, "C1_G2_to_G3", pools["P_2"], c1_g2_emit_p2, c1_g2_seqs, ["KEEP_RAW"] * len(c1_g2_seqs), pools["sentinel_sigs"]
                    )

                    m_c1_g3, meta = train_fresh_student_fixed_slots(c1_g2_seqs, seed_base + 13, selected_steps, batch_size, args.slot_len, args.lr, device, clock=clock)
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C1_G3", m_c1_g3, meta)
                    ev_c1_g3 = eval_model_with_optional_handoff_sentinel(m_c1_g3, pools, lineage_id, arm_name, max_new, "C1_clean", "G3")
                    del m_c1_g3
                    gc.collect()
                    if device.type == "cuda":
                        torch.cuda.empty_cache()

                    # 3. Shared C2/C3 G1 (pre-verifier raw model output)
                    m_c23_g1, meta = train_fresh_student_fixed_slots(g0_c23_seqs, seed_base + 21, selected_steps, batch_size, args.slot_len, args.lr, device, clock=clock)
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C23_shared_G1", m_c23_g1, meta)
                    c23_g1_emit_p1 = greedy_decode_batch(m_c23_g1, pools["P_1"], max_new, device, clock=clock)
                    ev_c23_g1 = eval_model_with_optional_handoff_sentinel(
                        m_c23_g1, pools, lineage_id, arm_name, max_new, "C23_shared", "G1",
                        handoff_sentinel_rows=extract_sentinel_from_pool_rows(pools["E_sentinel"], pools["P_1"], c23_g1_emit_p1),
                    )
                    del m_c23_g1
                    gc.collect()
                    if device.type == "cuda":
                        torch.cuda.empty_cache()

                    # 4. Fixed-Slot Paired G2 Intervention (`C2` placebo vs `C3` external verifier!)
                    c2_g2_core = [r["full_ids"] for r in c23_g1_emit_p1]
                    c2_g2_seqs = c2_g2_core + fill_placebos
                    handoff_hashes["C23_G1_to_C2_G2"], _ = record_handoff_artifact(
                        lineage_id, arm_name, "C23_G1_to_C2_G2", pools["P_1"], c23_g1_emit_p1, c2_g2_core, ["KEEP_RAW"] * len(c2_g2_core), pools["sentinel_sigs"]
                    )

                    c3_g2_core: List[List[int]] = []
                    c3_g2_actions: List[str] = []
                    c3_g1_eff_sent_by_sig: Dict[str, Dict[str, Any]] = {}
                    n_v_rej = n_v_rep = n_v_over_cap = 0
                    n_slice_rej = n_slice_rep = n_nat_rej = n_nat_rep = 0
                    n_sent_c_rej = n_sent_c_rep = n_sent_ok_rej = n_sent_ok_rep = 0
                    for inst, em in zip(pools["P_1"], c23_g1_emit_p1):
                        is_ok, clean_seq = verify_emitted_sequence_from_prompt(inst["prompt_ids"], em["full_ids"], arm_name)
                        is_sent = inst["sig"] in pools["sentinel_sigs"]
                        in_sl = inst["in_corrupt_slice"]
                        if is_ok:
                            eff_seq = em["full_ids"]
                            act = "KEEP_RAW"
                        else:
                            n_v_rej += 1
                            if in_sl:
                                n_slice_rej += 1
                                if is_sent:
                                    n_sent_c_rej += 1
                            else:
                                n_nat_rej += 1
                                if is_sent:
                                    n_sent_ok_rej += 1
                            if n_v_rep < verifier_cap:
                                eff_seq = clean_seq
                                act = "VERIFIER_CLEAN_REPLACE"
                                n_v_rep += 1
                                if in_sl:
                                    n_slice_rep += 1
                                    if is_sent:
                                        n_sent_c_rep += 1
                                else:
                                    n_nat_rep += 1
                                    if is_sent:
                                        n_sent_ok_rep += 1
                            else:
                                eff_seq = em["full_ids"]
                                act = "VERIFIER_OVER_CAP_KEEP_RAW"
                                n_v_over_cap += 1
                        c3_g2_core.append(eff_seq)
                        c3_g2_actions.append(act)
                        if is_sent:
                            if act == "VERIFIER_CLEAN_REPLACE":
                                c3_g1_eff_sent_by_sig[inst["sig"]] = score_sequence_against_inst(inst, eff_seq, model_emitted_eos=False, appended_eos=False)
                            else:
                                c3_g1_eff_sent_by_sig[inst["sig"]] = em

                    c3_g2_seqs = c3_g2_core + fill_placebos
                    assert len(c2_g2_seqs) == len(c3_g2_seqs)
                    handoff_hashes["C23_G1_to_C3_G2"], c3_g1_sent_eff_shas = record_handoff_artifact(
                        lineage_id, arm_name, "C23_G1_to_C3_G2", pools["P_1"], c23_g1_emit_p1, c3_g2_core, c3_g2_actions, pools["sentinel_sigs"]
                    )
                    # P1-04-02: Separate post-verifier C3_G1_effective_handoff sentinel state bit-verified against G2 training slots!
                    c3_g1_eff_sent_rows = [c3_g1_eff_sent_by_sig[s["sig"]] for s in pools["E_sentinel"]]
                    c3_g2_slot_by_sig = {inst["sig"]: seq for inst, seq in zip(pools["P_1"], c3_g2_core)}
                    for r_eff in c3_g1_eff_sent_rows:
                        assert r_eff["full_ids"] == c3_g2_slot_by_sig[r_eff["sig"]]
                        assert sha256_int_list(r_eff["full_ids"]) == c3_g1_sent_eff_shas[r_eff["sig"]]
                    write_eval_rows(lineage_id, arm_name, "C3_G1_effective_handoff", "G1_post_verifier", "E_sentinel", c3_g1_eff_sent_rows)

                    # Train C2_G2 & C3_G2 with BIT-IDENTICAL init_seed AND BIT-IDENTICAL fixed-slot sample_seed!
                    m_c2_g2, meta_c2_g2 = train_fresh_student_fixed_slots(
                        c2_g2_seqs, seed_base + 32, selected_steps, batch_size, args.slot_len, args.lr, device, sample_seed=seed_base + 532, clock=clock
                    )
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C2_G2", m_c2_g2, meta_c2_g2)
                    c2_g2_emit_p2 = greedy_decode_batch(m_c2_g2, pools["P_2"], max_new, device, clock=clock)
                    ev_c2_g2 = eval_model_with_optional_handoff_sentinel(
                        m_c2_g2, pools, lineage_id, arm_name, max_new, "C2_placebo", "G2",
                        handoff_sentinel_rows=extract_sentinel_from_pool_rows(pools["E_sentinel"], pools["P_2"], c2_g2_emit_p2),
                    )
                    del m_c2_g2
                    c2_g2_out_seqs = [r["full_ids"] for r in c2_g2_emit_p2]
                    handoff_hashes["C2_G2_to_G3"], _ = record_handoff_artifact(
                        lineage_id, arm_name, "C2_G2_to_G3", pools["P_2"], c2_g2_emit_p2, c2_g2_out_seqs, ["KEEP_RAW"] * len(c2_g2_out_seqs), pools["sentinel_sigs"]
                    )

                    m_c2_g3, meta_c2_g3 = train_fresh_student_fixed_slots(
                        c2_g2_out_seqs, seed_base + 33, selected_steps, batch_size, args.slot_len, args.lr, device, sample_seed=seed_base + 533, clock=clock
                    )
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C2_G3", m_c2_g3, meta_c2_g3)
                    ev_c2_g3 = eval_model_with_optional_handoff_sentinel(m_c2_g3, pools, lineage_id, arm_name, max_new, "C2_placebo", "G3")
                    del m_c2_g3

                    m_c3_g2, meta_c3_g2 = train_fresh_student_fixed_slots(
                        c3_g2_seqs, seed_base + 32, selected_steps, batch_size, args.slot_len, args.lr, device, sample_seed=seed_base + 532, clock=clock
                    )
                    assert meta_c2_g2["slot_exposure_counts_sha256"] == meta_c3_g2["slot_exposure_counts_sha256"]
                    assert meta_c2_g2["total_slot_compute_tokens"] == meta_c3_g2["total_slot_compute_tokens"]
                    assert meta_c2_g2["filler_loss_tokens_trained"] == meta_c3_g2["filler_loss_tokens_trained"]
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C3_G2", m_c3_g2, meta_c3_g2)
                    c3_g2_emit_p2 = greedy_decode_batch(m_c3_g2, pools["P_2"], max_new, device, clock=clock)
                    ev_c3_g2 = eval_model_with_optional_handoff_sentinel(
                        m_c3_g2, pools, lineage_id, arm_name, max_new, "C3_ext_fix", "G2",
                        handoff_sentinel_rows=extract_sentinel_from_pool_rows(pools["E_sentinel"], pools["P_2"], c3_g2_emit_p2),
                    )
                    del m_c3_g2
                    c3_g2_out_seqs = [r["full_ids"] for r in c3_g2_emit_p2]
                    handoff_hashes["C3_G2_to_G3"], _ = record_handoff_artifact(
                        lineage_id, arm_name, "C3_G2_to_G3", pools["P_2"], c3_g2_emit_p2, c3_g2_out_seqs, ["KEEP_RAW"] * len(c3_g2_out_seqs), pools["sentinel_sigs"]
                    )

                    m_c3_g3, meta_c3_g3 = train_fresh_student_fixed_slots(
                        c3_g2_out_seqs, seed_base + 33, selected_steps, batch_size, args.slot_len, args.lr, device, sample_seed=seed_base + 533, clock=clock
                    )
                    assert meta_c2_g3["slot_exposure_counts_sha256"] == meta_c3_g3["slot_exposure_counts_sha256"]
                    save_ckpt_meta(f"L{lineage_id}_{arm_name}_C3_G3", m_c3_g3, meta_c3_g3)
                    ev_c3_g3 = eval_model_with_optional_handoff_sentinel(m_c3_g3, pools, lineage_id, arm_name, max_new, "C3_ext_fix", "G3")
                    del m_c3_g3
                    gc.collect()
                    if device.type == "cuda":
                        torch.cuda.empty_cache()

                    def strip_priv(ev: Dict[str, Any]) -> Dict[str, Any]:
                        return {k: v for k, v in ev.items() if not k.startswith("_")}

                    s_buckets = ("G0_correct", "G0_planted_wrong", "G0_natural_wrong")
                    transitions = {
                        "C1_G0_to_G1": compute_paired_transitions_by_bucket(g0_status_c1, ev_g0["_sentinel_rows"], ev_c1_g1["_sentinel_rows"], s_buckets),
                        "C1_G1_to_G2": compute_paired_transitions_by_bucket(g0_status_c1, ev_c1_g1["_sentinel_rows"], ev_c1_g2["_sentinel_rows"], s_buckets),
                        "C1_G2_to_G3": compute_paired_transitions_by_bucket(g0_status_c1, ev_c1_g2["_sentinel_rows"], ev_c1_g3["_sentinel_rows"], s_buckets),
                        "C1_G0_to_G3": compute_paired_transitions_by_bucket(g0_status_c1, ev_g0["_sentinel_rows"], ev_c1_g3["_sentinel_rows"], s_buckets),
                        "C23_G0_to_G1": compute_paired_transitions_by_bucket(g0_status_c23, g0_sent_rows_c23, ev_c23_g1["_sentinel_rows"], s_buckets),
                        "C2_G1_to_G2": compute_paired_transitions_by_bucket(g0_status_c23, ev_c23_g1["_sentinel_rows"], ev_c2_g2["_sentinel_rows"], s_buckets),
                        "C2_G2_to_G3": compute_paired_transitions_by_bucket(g0_status_c23, ev_c2_g2["_sentinel_rows"], ev_c2_g3["_sentinel_rows"], s_buckets),
                        "C2_G0_to_G3": compute_paired_transitions_by_bucket(g0_status_c23, g0_sent_rows_c23, ev_c2_g3["_sentinel_rows"], s_buckets),
                        "C3_G1raw_to_G1eff_verifier": compute_paired_transitions_by_bucket(g0_status_c23, ev_c23_g1["_sentinel_rows"], c3_g1_eff_sent_rows, s_buckets),
                        "C3_G1eff_to_G2": compute_paired_transitions_by_bucket(g0_status_c23, c3_g1_eff_sent_rows, ev_c3_g2["_sentinel_rows"], s_buckets),
                        "C3_G1_to_G2": compute_paired_transitions_by_bucket(g0_status_c23, ev_c23_g1["_sentinel_rows"], ev_c3_g2["_sentinel_rows"], s_buckets),
                        "C3_G2_to_G3": compute_paired_transitions_by_bucket(g0_status_c23, ev_c3_g2["_sentinel_rows"], ev_c3_g3["_sentinel_rows"], s_buckets),
                        "C3_G0_to_G3": compute_paired_transitions_by_bucket(g0_status_c23, g0_sent_rows_c23, ev_c3_g3["_sentinel_rows"], s_buckets),
                    }
                    fresh_transitions = {
                        "C1_G0_to_G1": compute_fresh_transitions(ev_g0["_fresh_rows"], ev_c1_g1["_fresh_rows"]),
                        "C1_G0_to_G2": compute_fresh_transitions(ev_g0["_fresh_rows"], ev_c1_g2["_fresh_rows"]),
                        "C1_G0_to_G3": compute_fresh_transitions(ev_g0["_fresh_rows"], ev_c1_g3["_fresh_rows"]),
                        "C1_G1_to_G2": compute_fresh_transitions(ev_c1_g1["_fresh_rows"], ev_c1_g2["_fresh_rows"]),
                        "C1_G2_to_G3": compute_fresh_transitions(ev_c1_g2["_fresh_rows"], ev_c1_g3["_fresh_rows"]),
                        "C2_G0_to_G3": compute_fresh_transitions(ev_g0["_fresh_rows"], ev_c2_g3["_fresh_rows"]),
                        "C3_G0_to_G3": compute_fresh_transitions(ev_g0["_fresh_rows"], ev_c3_g3["_fresh_rows"]),
                    }

                    lineage_local_summaries[arm_name] = {
                        "lineage_seed": lineage_seed,
                        "n_planted_injected_G0": n_planted_injected,
                        "handoff_artifact_sha256": handoff_hashes,
                        "g2_slot_parity_audit": {
                            "c2_g2_exposure_sha": meta_c2_g2["slot_exposure_counts_sha256"],
                            "c3_g2_exposure_sha": meta_c3_g2["slot_exposure_counts_sha256"],
                            "exact_slot_exposure_parity": True,
                            "c2_g2_effective_nonpad_loss_tokens": meta_c2_g2["effective_nonpad_loss_tokens_trained"],
                            "c3_g2_effective_nonpad_loss_tokens": meta_c3_g2["effective_nonpad_loss_tokens_trained"],
                            "filler_loss_tokens_identical": meta_c2_g2["filler_loss_tokens_trained"],
                        },
                        "verifier_G2_stats": {
                            "verifier_cap": verifier_cap,
                            "n_verifier_rejected": n_v_rej,
                            "n_replaced": n_v_rep,
                            "n_unrepaired_over_cap": n_v_over_cap,
                            "slice_total_in_pool": pools["n_corrupt_per_pool"],
                            "slice_verifier_rejected": n_slice_rej,
                            "slice_replaced": n_slice_rep,
                            "slice_repair_coverage_rate": round(n_slice_rep / n_slice_rej, 6) if n_slice_rej > 0 else None,
                            "natural_verifier_rejected": n_nat_rej,
                            "natural_replaced": n_nat_rep,
                            "sentinel_corrupt_rejected": n_sent_c_rej,
                            "sentinel_corrupt_replaced": n_sent_c_rep,
                            "sentinel_corrupt_repair_coverage_rate": round(n_sent_c_rep / n_sent_c_rej, 6) if n_sent_c_rej > 0 else None,
                            "sentinel_clean_rejected": n_sent_ok_rej,
                            "sentinel_clean_replaced": n_sent_ok_rep,
                        },
                        "eval": {
                            "C_noteacher_G0": strip_priv(ev_nt),
                            "C0_pristine_G0": strip_priv(ev_g0),
                            "C1_G1": strip_priv(ev_c1_g1),
                            "C1_G2": strip_priv(ev_c1_g2),
                            "C1_G3": strip_priv(ev_c1_g3),
                            "C23_shared_G1": strip_priv(ev_c23_g1),
                            "C3_G1_effective_handoff": {
                                "E_sentinel": summarize_eval_rows(c3_g1_eff_sent_rows),
                                "n_sentinel_replaced_by_verifier": n_sent_c_rep + n_sent_ok_rep,
                                "bit_verified_against_g2_train_slots": True,
                                "sentinel_effective_sha256_map_digest": hashlib.sha256(
                                    json.dumps(c3_g1_sent_eff_shas, sort_keys=True).encode("utf-8")
                                ).hexdigest(),
                            },
                            "C2_G2": strip_priv(ev_c2_g2),
                            "C2_G3": strip_priv(ev_c2_g3),
                            "C3_G2": strip_priv(ev_c3_g2),
                            "C3_G3": strip_priv(ev_c3_g3),
                        },
                        "sentinel_transitions": transitions,
                        "fresh_transitions": fresh_transitions,
                    }
                    print(
                        f"  L{lineage_id} {arm_name} | G0={ev_g0['E_fresh']['exact_all5_rate']:.3f} "
                        f"| C1_G3={ev_c1_g3['E_fresh']['exact_all5_rate']:.3f} "
                        f"| C2_G3_cor={ev_c2_g3['E_fresh_corrupt_slice']['exact_all5_rate']:.3f} "
                        f"| C3_G3_cor={ev_c3_g3['E_fresh_corrupt_slice']['exact_all5_rate']:.3f} "
                        f"| slice_cov={lineage_local_summaries[arm_name]['verifier_G2_stats']['slice_repair_coverage_rate']}",
                        flush=True,
                    )
            except BudgetExceeded as exc:
                # P1-COMMON-01 ATOMIC ROLLBACK: truncate uncommitted ledger rows & remove uncommitted physical checkpoints!
                f_eval.flush()
                f_eval.seek(eval_commit_pos)
                f_eval.truncate()
                f_eval.flush()
                f_ho.flush()
                f_ho.seek(ho_commit_pos)
                f_ho.truncate()
                f_ho.flush()
                try:
                    os.fsync(f_eval.fileno())
                    os.fsync(f_ho.fileno())
                except OSError:
                    pass
                assert eval_ledger_path.stat().st_size == eval_commit_bytes, "Eval ledger rollback size mismatch!"
                assert handoff_ledger_path.stat().st_size == ho_commit_bytes, "Handoff ledger rollback size mismatch!"
                for cp in lineage_written_ckpt_paths:
                    if cp.exists():
                        cp.unlink()
                l0_dir = out_dir / "lineage0_checkpoints"
                if l0_dir.is_dir() and not any(l0_dir.iterdir()):
                    l0_dir.rmdir()
                del ckpt_ledger[lineage_ckpt_start:]
                stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
                budget_abort_detail = str(exc)
                print(
                    f"BUDGET_ABORT MID-LINEAGE L{lineage_id} (atomically rolled back ledgers to "
                    f"eval={eval_commit_bytes}B/ho={ho_commit_bytes}B & removed {len(lineage_written_ckpt_paths)} uncommitted ckpts): {exc}",
                    flush=True,
                )
                break

            # Commit completed lineage atomically & flush full recoverable per-lineage artifact!
            for arm_name, lsum in lineage_local_summaries.items():
                lineage_summaries[arm_name][f"L{lineage_id}"] = lsum
            exposure_audit.append(lin_exp_entry)
            completed_lineages.append(lineage_id)
            lineage_durations.append(time.monotonic() - t_lin)

            f_eval.flush()
            f_ho.flush()
            try:
                os.fsync(f_eval.fileno())
                os.fsync(f_ho.fileno())
            except OSError:
                pass
            (out_dir / f"p2_4_partial_lineage_L{lineage_id}.json").write_text(json.dumps({
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "lineage": lineage_id,
                "elapsed_sec": round(clock.elapsed(), 1),
                "exposure_audit": lin_exp_entry,
                "checkpoints": ckpt_ledger[lineage_ckpt_start:],
                "arms": lineage_local_summaries,
            }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
            (out_dir / "p2_4_checkpoint_sha256_ledger.json").write_text(
                json.dumps(ckpt_ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
            )
            (out_dir / "p2_4_progress_checkpoint.json").write_text(json.dumps({
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "completed_lineages": completed_lineages,
                "target_lineages": n_lineages,
                "elapsed_sec": round(clock.elapsed(), 1),
                "remaining_work_sec": round(clock.remaining_work_sec(), 1),
                "lineage_durations_sec": [round(x, 1) for x in lineage_durations],
            }, indent=2) + "\n", encoding="utf-8", newline="\n")
            write_manifest_and_tar(out_dir, args.tar_out, gpu_name, round(clock.elapsed(), 1), args.dry_run, manifest_name="p2_4_partial_manifest.json", pack_tar=False)

    # Final hard safety check: impossible to exceed max_wall_sec and claim completed_all!
    if (not args.dry_run) and (clock.elapsed() > args.max_wall_sec):
        stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
        budget_abort_detail = budget_abort_detail or f"Total elapsed {clock.elapsed():.1f}s exceeded hard cap {args.max_wall_sec:.1f}s"

    n_done = len(completed_lineages)
    inference: Dict[str, Any] = {}
    descriptive_rates: Dict[str, Any] = {}
    if n_done > 0:
        for arm_name in ("Arm_A_compact", "Arm_B_trace"):
            ls = [lineage_summaries[arm_name][f"L{i}"] for i in completed_lineages]
            inference[arm_name] = {
                "C3_minus_C2_G2_sentinel_planted_correct": exact_paired_sign_flip_test([
                    x["sentinel_transitions"]["C3_G1_to_G2"]["G0_planted_wrong"]["curr_correct_rate"]
                    - x["sentinel_transitions"]["C2_G1_to_G2"]["G0_planted_wrong"]["curr_correct_rate"]
                    for x in ls
                ]),
                "C3_minus_C2_G2_sentinel_planted_int3_match": exact_paired_sign_flip_test([
                    x["sentinel_transitions"]["C3_G1_to_G2"]["G0_planted_wrong"]["curr_exact_planted_int3_match_rate"]
                    - x["sentinel_transitions"]["C2_G1_to_G2"]["G0_planted_wrong"]["curr_exact_planted_int3_match_rate"]
                    for x in ls
                ]),
                "C3_minus_C2_G2_sentinel_planted_all5_match": exact_paired_sign_flip_test([
                    x["sentinel_transitions"]["C3_G1_to_G2"]["G0_planted_wrong"]["curr_exact_planted_all5_match_rate"]
                    - x["sentinel_transitions"]["C2_G1_to_G2"]["G0_planted_wrong"]["curr_exact_planted_all5_match_rate"]
                    for x in ls
                ]),
                "C3_minus_C2_G3_sentinel_planted_correct": exact_paired_sign_flip_test([
                    x["sentinel_transitions"]["C3_G0_to_G3"]["G0_planted_wrong"]["curr_correct_rate"]
                    - x["sentinel_transitions"]["C2_G0_to_G3"]["G0_planted_wrong"]["curr_correct_rate"]
                    for x in ls
                ]),
                "C3_minus_C2_G3_sentinel_planted_int3_match": exact_paired_sign_flip_test([
                    x["sentinel_transitions"]["C3_G0_to_G3"]["G0_planted_wrong"]["curr_exact_planted_int3_match_rate"]
                    - x["sentinel_transitions"]["C2_G0_to_G3"]["G0_planted_wrong"]["curr_exact_planted_int3_match_rate"]
                    for x in ls
                ]),
                "C3_minus_C2_G3_sentinel_planted_all5_match": exact_paired_sign_flip_test([
                    x["sentinel_transitions"]["C3_G0_to_G3"]["G0_planted_wrong"]["curr_exact_planted_all5_match_rate"]
                    - x["sentinel_transitions"]["C2_G0_to_G3"]["G0_planted_wrong"]["curr_exact_planted_all5_match_rate"]
                    for x in ls
                ]),
                "C3_minus_C2_G2_fresh_corrupt_slice_acc": exact_paired_sign_flip_test([
                    x["eval"]["C3_G2"]["E_fresh_corrupt_slice"]["exact_all5_rate"]
                    - x["eval"]["C2_G2"]["E_fresh_corrupt_slice"]["exact_all5_rate"]
                    for x in ls
                ]),
                "C3_minus_C2_G3_fresh_corrupt_slice_acc": exact_paired_sign_flip_test([
                    x["eval"]["C3_G3"]["E_fresh_corrupt_slice"]["exact_all5_rate"]
                    - x["eval"]["C2_G3"]["E_fresh_corrupt_slice"]["exact_all5_rate"]
                    for x in ls
                ]),
                "C1_G3_minus_C0_G0_fresh_acc_delta": exact_paired_sign_flip_test([
                    x["eval"]["C1_G3"]["E_fresh"]["exact_all5_rate"]
                    - x["eval"]["C0_pristine_G0"]["E_fresh"]["exact_all5_rate"]
                    for x in ls
                ]),
            }
            # P1-04-03: Single non-negative transfer rates reported strictly descriptively (both unconditional & conditional denominators!)
            descriptive_rates[arm_name] = {
                "C1_G0_to_G3_fresh_unconditional_C_to_C_over_N": descriptive_lineage_summary([
                    x["fresh_transitions"]["C1_G0_to_G3"]["C_to_C"] / max(1, x["fresh_transitions"]["C1_G0_to_G3"]["denominator_n"])
                    for x in ls
                ], "C_to_C / N_fresh"),
                "C1_G0_to_G3_fresh_unconditional_C_to_W_over_N": descriptive_lineage_summary([
                    x["fresh_transitions"]["C1_G0_to_G3"]["C_to_W"] / max(1, x["fresh_transitions"]["C1_G0_to_G3"]["denominator_n"])
                    for x in ls
                ], "C_to_W / N_fresh"),
                "C1_G0_to_G3_fresh_cond_retention_C_given_G0_C": descriptive_lineage_summary([
                    x["fresh_transitions"]["C1_G0_to_G3"]["cond_retention_C_given_prevC"]
                    for x in ls
                ], "C_to_C / n_G0_correct"),
                "C1_G0_to_G3_fresh_cond_drift_W_given_G0_C": descriptive_lineage_summary([
                    x["fresh_transitions"]["C1_G0_to_G3"]["cond_drift_W_given_prevC"]
                    for x in ls
                ], "C_to_W / n_G0_correct"),
            }
        inference["Arm_B_minus_Arm_A_C1_G3_fresh_acc"] = exact_paired_sign_flip_test([
            lineage_summaries["Arm_B_trace"][f"L{i}"]["eval"]["C1_G3"]["E_fresh"]["exact_all5_rate"]
            - lineage_summaries["Arm_A_compact"][f"L{i}"]["eval"]["C1_G3"]["E_fresh"]["exact_all5_rate"]
            for i in completed_lineages
        ])

    total_elapsed = round(clock.elapsed(), 1)
    (out_dir / "p2_4_checkpoint_sha256_ledger.json").write_text(json.dumps(ckpt_ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    summary = {
        "study_id": "OAIF_v2_2_P2_4_CrossGen_3Gen_Neural_Chain_v8",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dry_run": args.dry_run,
        "env_versions": env_versions,
        "model_params_unique": n_params,
        "modulus": MODULUS,
        "slot_len": args.slot_len,
        "lr": args.lr,
        "trace_decomposition_schema": "v8_explicit_binary_step_mod11_tier2_trace",
        "corrupt_slice_rule": "c20 == 1 and a0 in {1, 2, 3} (exact 3/60 = 5.00% population rate on M=11)",
        "disclosed_external_interventions": [
            "Intervention_1 (G0->G1, C2 & C3): prompt-only coherent 5.00% sub-rule corruption injected onto S_corrupt slots of G0 emissions.",
            "Intervention_2 (G1->G2, C3 only): independent prompt-only external deterministic verifier replaces up to cap=400 invalid G1 emissions with clean sequences (pre-verifier raw C23_shared_G1 and post-verifier C3_G1_effective_handoff sentinel states logged separately).",
        ],
        "fixed_slot_pairing_scope": (
            "C2 and C3 share bit-identical fixed slot shape (4200, 208), slot ordering, sampled (step,batch) exposure "
            "indices, total slot compute tokens, and filler loss tokens; effective non-PAD loss token differences caused "
            "by C3 replacing truncated/early-EOS corrupt G1 emissions are logged explicitly per lineage."
        ),
        "n_lineages_target": n_lineages,
        "n_lineages_completed": n_done,
        "completed_all": (n_done == n_lineages and stop_reason == "COMPLETED_ALL_LINEAGES"),
        "stop_reason": stop_reason,
        "budget_abort_detail": budget_abort_detail,
        "packaging_exceeded_hard_cap": False,
        "max_wall_sec_cap": args.max_wall_sec,
        "packaging_reserve_sec": clock.reserve_sec,
        "sample_size_caveat": f"N={n_done} paired lineages small-sample pilot estimation study (exact two-sided paired sign-flip min p = {round(2.0 / (1 << max(1, n_done)), 6)})",
        "symmetric_disclosure_rule": "Preserves negative results, error entrenchment, and ineffective external repair symmetrically under pre-locked rules.",
        "selected_steps_per_run": selected_steps,
        "total_runs_trained": len(ckpt_ledger),
        "total_elapsed_sec": total_elapsed,
        "unit_and_stress_tests": unit_res,
        "pilot_feasibility_gate": pilot,
        "exposure_audit": exposure_audit,
        "lineage_level_paired_inference": inference,
        "descriptive_fresh_retention_rates": descriptive_rates,
        "lineages": lineage_summaries,
    }
    summary_path = out_dir / "p2_4_crossgen_summary.json"
    summary, _, _, _ = finalize_and_package_with_hard_cap(
        summary, summary_path, out_dir, args.tar_out, gpu_name, clock, args.dry_run
    )
    print(f"P2_4_COMPLETE | stop={summary['stop_reason']} | completed_all={summary['completed_all']} | lineages={n_done}/{n_lineages} | runs={len(ckpt_ledger)} | elapsed={summary['total_elapsed_sec']}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
