#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
OAIF v2.2 Phase 2 Wave 2B (`P2-5` v7): E1/F-1 10-Model Historical Delimiter-Terminated White-Box
& Leak-Free `C4-new` Re-Evaluation
================================================================================================
Self-contained Google Colab NVIDIA L4 script (`PyTorch + transformers + numpy`).
Budget Target: ~6-12 CU on NVIDIA L4 (hard monotonic wall-clock cap `--max-wall-sec 8400` <= 16 CU).
Supports `--dry-run` locally (pure NumPy, zero PyTorch required) executing built-in regression
assertions for ALL Astra Wave 2B Pass 1–6 counterexamples!

REMEDIATIONS CLOSED THROUGH v7 (10/10 Astra Wave 2B Pass 1–6 Findings Closed):
  - P0-05-03, P1-05-01, P1-05-02, P1-05-04, P2-05-05 [ALL CLOSED by Astra Pass 2–6].
  - P1-COMMON-01 [v7 — Closes Pass 6 A1/A2/A3]: Exact `\\bL4\\b` GPU regex, non-emulated hardware
      BF16 check, monotonic `BudgetClock` per-query across Part 1 & Part 2, atomic rollback; genuine
      5/5 `os.fsync` (summary, manifest, `tar.gz.staging.tmp`, sidecar, `.commit.json.staging.tmp`,
      zero swallowed `OSError`) BEFORE Gate 2 and BEFORE ANY `os.replace`; post-replace `.published.json`
      proof (`OAIF_WAVE2B_PUBLISH_PROOF_v7`); verifier & Cell 3 pin pre-locked `EXPECTED_HARD_CAP_SEC = 8400.0`
      and `EXPECTED_MODELS_TARGET = 10` rather than trusting receipts, require independent external
      `run_start_ts`/`run_end_ts` on `completed_all=True`, reject duplicate tar members, and enforce
      exact unique pre-registered cohort prefix partials!
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import gc
import hashlib
import io
import itertools
import json
import math
import os
import pickletools
import random
import re
import statistics
import struct
import sys
import tarfile
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import numpy as np

try:
    import torch
    import torch.nn.functional as F
    HAS_TORCH = True
    TORCH_VER = torch.__version__
except ImportError:
    HAS_TORCH = False
    TORCH_VER = "missing"

try:
    import transformers
    import huggingface_hub
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from huggingface_hub import hf_hub_download, snapshot_download
    HAS_TRANSFORMERS = True
    TRANSFORMERS_VER = transformers.__version__
    HF_HUB_VER = huggingface_hub.__version__
except ImportError:
    HAS_TRANSFORMERS = False
    TRANSFORMERS_VER = "missing"
    HF_HUB_VER = "missing"


# =============================================================================
# 1. Locked Historical Cohort, Pinned 40-Char HF Commit SHAs & Constants
# =============================================================================
EXPECTED_F1_SHA256 = "24a9b7179ad89065616ea9190faf7f0b1f82407390178bb834d1ebe276c4e053"
EXPECTED_PART2_V2_SHA256: str = "b2cf9191afe2ec4e4127e337423d9133a5ec2c762ae09b85e4507945466ff19b"
TEMP_GRID = [round(0.25 + 0.05 * i, 2) for i in range(56)]  # 0.25 .. 3.00
CLASS_II_THRESHOLD_BITS = -0.10
MC_PERM_B = 10000
BOOT_B = 10000
STATS_SEED = 2026122355

COHORT_SPECS: List[Dict[str, Any]] = [
    {"model_id": "Qwen/Qwen2.5-0.5B", "family": "Qwen2.5", "pinned_hf_commit_sha": "060db6499f32faf8b98477b0a26969ef7d8b9987", "dtype": "bfloat16", "hist_part1_joiner": "\n", "hist_c4_int_k": 71, "hist_c4_int_n": 90},
    {"model_id": "Qwen/Qwen2.5-1.5B", "family": "Qwen2.5", "pinned_hf_commit_sha": "8faed761d45a263340a0528343f099c05c9a4323", "dtype": "bfloat16", "hist_part1_joiner": "\n", "hist_c4_int_k": 71, "hist_c4_int_n": 90},
    {"model_id": "Qwen/Qwen2.5-3B", "family": "Qwen2.5", "pinned_hf_commit_sha": "3aab1f1954e9cc14eb9509a215f9e5ca08227a9b", "dtype": "bfloat16", "hist_part1_joiner": "\n", "hist_c4_int_k": 71, "hist_c4_int_n": 90},
    {"model_id": "Qwen/Qwen2.5-7B", "family": "Qwen2.5", "pinned_hf_commit_sha": "d149729398750b98c0af14eb82c78cfe92750796", "dtype": "bfloat16", "hist_part1_joiner": "\n", "hist_c4_int_k": 71, "hist_c4_int_n": 90},
    {"model_id": "Qwen/Qwen2.5-7B-Instruct", "family": "Qwen2.5", "pinned_hf_commit_sha": "a09a35458c702b33eeacc393d103063234e8bc28", "dtype": "bfloat16", "hist_part1_joiner": "\n", "hist_c4_int_k": 71, "hist_c4_int_n": 90},
    {"model_id": "EleutherAI/pythia-410m-deduped", "family": "Pythia", "pinned_hf_commit_sha": "c4fc8d586d62df497f1f9b69d66d3ca419992d3e", "dtype": "float16", "hist_part1_joiner": "\n\n", "hist_c4_int_k": 16, "hist_c4_int_n": 90},
    {"model_id": "EleutherAI/pythia-1b-deduped", "family": "Pythia", "pinned_hf_commit_sha": "7199d8fc61a6d565cd1f3c62bf11525b563e13b2", "dtype": "float16", "hist_part1_joiner": "\n\n", "hist_c4_int_k": 16, "hist_c4_int_n": 90},
    {"model_id": "EleutherAI/pythia-1.4b-deduped", "family": "Pythia", "pinned_hf_commit_sha": "554d9c1bae3877f740aece41feb90f912cf9fedc", "dtype": "float16", "hist_part1_joiner": "\n\n", "hist_c4_int_k": 30, "hist_c4_int_n": 90},
    {"model_id": "EleutherAI/pythia-2.8b-deduped", "family": "Pythia", "pinned_hf_commit_sha": "7d977fed8c4ce9649816af8cd5fe36a639cbe5b2", "dtype": "float16", "hist_part1_joiner": "\n\n", "hist_c4_int_k": 17, "hist_c4_int_n": 90},
    {"model_id": "EleutherAI/pythia-6.9b-deduped", "family": "Pythia", "pinned_hf_commit_sha": "372b1c08d9b5b0fc18ce86bbf294930e26e66ed5", "dtype": "float16", "hist_part1_joiner": "\n\n", "hist_c4_int_k": 81, "hist_c4_int_n": 90},
]

CODE_POOL_INT = [" A", " B", " C", " D", " E", " F", " G", " H", " J", " K", " L", " M", " P"]
CODE_POOL_YN = [" Q", " R"]
NODE_PREFIXES = ["V", "X", "N", "P", "K", "R"]
EXPECTED_HARD_CAP_SEC = 8400.0
EXPECTED_MODELS_TARGET = 10
EXPECTED_COHORT_IDS: List[str] = [s["model_id"] for s in COHORT_SPECS]
ALLOWED_UNEXPECTED_BUFFER_SUFFIXES: Tuple[str, ...] = (
    ".attention.bias",
    ".attention.masked_bias",
    ".rotary_emb.inv_freq",
)
CANONICAL_CHECKPOINT_KEY_RENAMES: Dict[str, Tuple[str, ...]] = {
    "lm_head.weight": ("embed_out.weight",),  # GPTNeoX / Pythia checkpoint key renamed by transformers >= 5.x on load
}


def get_active_cohort_specs(family: str) -> Tuple[List[Dict[str, Any]], str]:
    if family == "all":
        return list(COHORT_SPECS), "COMPLETED_ALL_10_MODELS"
    if family == "Qwen2.5":
        return [s for s in COHORT_SPECS if s["family"] == "Qwen2.5"], "COMPLETED_ALL_5_QWEN25_MODELS"
    if family == "Pythia":
        return [s for s in COHORT_SPECS if s["family"] == "Pythia"], "COMPLETED_ALL_5_PYTHIA_MODELS"
    raise ValueError(f"Unsupported --family: {family!r}")
ALLOWED_TORCH_REBUILD_FNS: Set[Tuple[str, str]] = {
    ("torch._utils", "_rebuild_tensor"),
    ("torch._utils", "_rebuild_tensor_v2"),
    ("torch._utils", "_rebuild_tensor_v3"),
    ("torch._utils", "_rebuild_parameter"),
    ("torch._utils", "_rebuild_parameter_with_state"),
    ("torch._utils", "_rebuild_qtensor"),
}


class _PklGlobal:
    __slots__ = ("module", "name")

    def __init__(self, module: str, name: str) -> None:
        self.module = module
        self.name = name


class _PklPersId:
    __slots__ = ("pid",)

    def __init__(self, pid: Any) -> None:
        self.pid = pid


class _PklTorchTensor:
    __slots__ = ("storage_keys", "rebuild_fn")

    def __init__(self, storage_keys: Tuple[str, ...], rebuild_fn: str) -> None:
        self.storage_keys = storage_keys
        self.rebuild_fn = rebuild_fn


class _PklObj:
    __slots__ = ("func", "args")

    def __init__(self, func: Any, args: Any) -> None:
        self.func = func
        self.args = args


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file_stream(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            chunk = f.read(8 * 1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


# =============================================================================
# 2. Part 1 Exact Original 40-Graph Generator (`24A9B7179AD8`)
# =============================================================================
def generate_original_40_graphs(n_graphs: int = 40, seed: int = 20261219) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    graphs: List[Dict[str, Any]] = []
    required_edges = [["A0", "A2"], ["A1", "A2"], ["A2", "A3"], ["A3", "A4"], ["A1", "A4"]]
    for idx in range(1, n_graphs + 1):
        gid = f"SYS_S{idx:02d}"
        mod = 13
        a0, a1 = rng.randint(1, 12), rng.randint(1, 12)
        c20, c21 = rng.randint(1, 6), rng.randint(1, 6)
        c32, b3 = rng.randint(1, 6), rng.randint(1, 12)
        c43, c41 = rng.randint(1, 6), rng.randint(1, 6)
        a2 = (c20 * a0 + c21 * a1) % mod
        a3 = (c32 * a2 + b3) % mod
        a4 = (c43 * a3 + c41 * a1) % mod
        eq_a2 = f"({c20}*A0+{c21}*A1)%{mod}"
        eq_a3 = f"({c32}*A2+{b3})%{mod}"
        eq_a4 = f"({c43}*A3+{c41}*A1)%{mod}"
        tier0 = f"{gid}|M={mod}|A0={a0};A1={a1};A2={eq_a2};A3={eq_a3};A4={eq_a4}"
        canonical_spec = {
            "system_id": gid,
            "modulus": mod,
            "base_values": {"A0": a0, "A1": a1},
            "equations": {"A2": eq_a2, "A3": eq_a3, "A4": eq_a4},
            "required_edges": required_edges,
        }
        gt = {"A0": a0, "A1": a1, "A2": a2, "A3": a3, "A4": a4}
        queries = [
            {"qid": f"S{idx:02d}_Q1", "question": "Compute integer value of A2 (0..12).", "answer_type": "int", "answer": a2},
            {"qid": f"S{idx:02d}_Q2", "question": "Compute integer value of A3 (0..12).", "answer_type": "int", "answer": a3},
            {"qid": f"S{idx:02d}_Q3", "question": "Compute integer value of A4 (0..12).", "answer_type": "int", "answer": a4},
            {"qid": f"S{idx:02d}_Q4", "question": "Does A4 directly depend on A0 (without going through A2->A3)? Answer YES or NO.", "answer_type": "yesno", "answer": "NO"},
            {"qid": f"S{idx:02d}_Q5", "question": "Does A4 directly depend on A1? Answer YES or NO.", "answer_type": "yesno", "answer": "YES"},
        ]
        graphs.append({
            "graph_id": gid,
            "tier0_compact": tier0,
            "canonical_spec": canonical_spec,
            "ground_truth_values": gt,
            "heldout_queries": queries,
        })
    return graphs


def canonical_structural_signature_from_tier0(tier0: str) -> str:
    """Normalize node prefix & graph ID out of tier0 string for cross-split overlap verification."""
    body = tier0.split("|", 1)[1]
    return re.sub(r"\b[A-Z]([0-4])\b", r"N\1", body)


def build_part1_representations(graphs: List[Dict[str, Any]]) -> Dict[str, Dict[str, str]]:
    reps: Dict[str, Dict[str, str]] = {}
    for g in graphs:
        gid = g["graph_id"]
        spec = g["canonical_spec"]
        gt = g["ground_truth_values"]
        t12 = (
            f"System {gid} (mod {spec['modulus']}):\n"
            f"Direct Edges: A0->A2, A1->A2, A2->A3, A3->A4, A1->A4 "
            f"(Note: A4 directly depends on A3 and A1, NOT directly on A0).\n"
            f"Base: A0={gt['A0']}, A1={gt['A1']}.\n"
            f"Derived Trace: A2={spec['equations']['A2']}={gt['A2']}; "
            f"A3={spec['equations']['A3']}={gt['A3']}; "
            f"A4={spec['equations']['A4']}={gt['A4']}."
        )
        reps[gid] = {
            "C0_zero_context_null": "",
            "C1_tier0_compact": f"Compact System: {g['tier0_compact']}",
            "C3_iie_tier1_logic_graph": "Structured Logic Graph JSON:\n" + json.dumps(spec, separators=(",", ":")),
            "C4_iie_tier1_plus_t2_trace": t12,
        }
    return reps


# =============================================================================
# 3. Part 2 Disjoint 160-Graph Benchmark v2 (Cures P1-05-02 Digit & Edge Shortcuts!)
# =============================================================================
SYMMETRIC_N4_PATTERNS = [
    ("n0_only", (0,)),
    ("n1_only", (1,)),
    ("n2_only", (2,)),
    ("n0_n1", (0, 1)),
    ("n0_n2", (0, 2)),
    ("n1_n2", (1, 2)),
]


def generate_part2_160_graphs_v2(
    orig_canon_sigs: Set[str],
    seed: int = 2026122325,
    n_cal: int = 40,
    n_held: int = 120,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Generate 160 disjoint mod-13 DAGs (40 cal / 120 held-out) with ZERO upstream digit shortcut
    AND ZERO candidate-suffix edge shortcut:
      1. Exact equal allocation over ALL 8 binary digit-length tuples `(D2, D3, D4) in {0, 1}^3`
         (5/tuple in cal=40, 15/tuple in held-out=120) -> I(D4; (D2, D3)) = 0.000000 bits EXACTLY!
         I(D3; D2) = 0.000000 bits EXACTLY! Exact 50.0% 1-digit / 50.0% 2-digit at every depth!
      2. Exact balanced allocation across all 6 symmetric `(yes_suffix, no_suffix)` pairs
         `{(0,1), (0,2), (1,0), (1,2), (2,0), (2,1)}` -> for EVERY candidate suffix `k in {0,1,2}`,
         `P(answer == "YES" | suffix == k) == 0.500000` (chance baseline on suffix-only heuristic!).
      3. Asserts ZERO canonical overlap against `orig_canon_sigs` (Part 1 40 graphs) and 160 unique specs!
    """
    assert n_cal % 8 == 0 and n_held % 8 == 0
    rng = random.Random(seed)
    seen_canon = set(orig_canon_sigs)
    all_8_tuples = list(itertools.product((0, 1), repeat=3))
    # 6 symmetric ordered (yes_suffix, no_suffix) pairs where each suffix {0,1,2} is YES twice and NO twice!
    edge_pairs = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]
    # Patterns compatible with (yes_s in parents AND no_s not in parents)
    compat_pats: Dict[Tuple[int, int], List[Tuple[str, Tuple[int, ...]]]] = {}
    for ys, ns in edge_pairs:
        compat_pats[(ys, ns)] = [(pn, ps) for pn, ps in SYMMETRIC_N4_PATTERNS if (ys in ps and ns not in ps)]

    def make_split(n_graphs: int, split_name: str, start_idx: int) -> List[Dict[str, Any]]:
        # Build exact balanced digit tuple list (n_graphs // 8 of each of the 8 tuples!)
        digit_plan = all_8_tuples * (n_graphs // 8)
        rng.shuffle(digit_plan)
        # Build exact balanced edge (yes_s, no_s) plan!
        # Note: 120 is divisible by 6 (exact 20 per pair -> exact 40 YES / 40 NO per suffix!).
        # For cal=40: 6*6=36 + 4 balanced pairs -> suffix YES/NO counts within +-1 of 50%.
        if n_graphs % 6 == 0:
            edge_plan = edge_pairs * (n_graphs // 6)
        else:
            edge_plan = edge_pairs * (n_graphs // 6) + [(0, 1), (1, 2), (2, 0), (0, 2)][: (n_graphs % 6)]
        rng.shuffle(edge_plan)

        out: List[Dict[str, Any]] = []
        for i in range(n_graphs):
            want_d2, want_d3, want_d4 = digit_plan[i]
            yes_s, no_s = edge_plan[i]
            gid = f"P2V2_G{start_idx + i:03d}"
            pref = NODE_PREFIXES[rng.randrange(len(NODE_PREFIXES))]
            n0, n1, n2, n3, n4 = [f"{pref}{k}" for k in range(5)]
            nodes = [n0, n1, n2, n3, n4]

            while True:
                mod = 13
                v0, v1 = rng.randint(1, 12), rng.randint(1, 12)
                c20, c21 = rng.randint(1, 6), rng.randint(1, 6)
                v2 = (c20 * v0 + c21 * v1) % mod
                if int(v2 >= 10) != want_d2:
                    continue

                p3_idx = rng.choice([0, 1])
                p3_name = nodes[p3_idx]
                p3_val = v0 if p3_idx == 0 else v1
                c32, c3p, b3 = rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 12)
                v3 = (c32 * v2 + c3p * p3_val + b3) % mod
                if int(v3 >= 10) != want_d3:
                    continue

                pat_name, extra_idxs = rng.choice(compat_pats[(yes_s, no_s)])
                c43 = rng.randint(1, 6)
                c4_extras = [rng.randint(1, 6) for _ in extra_idxs]
                vals_arr = [v0, v1, v2, v3]
                v4 = (c43 * v3 + sum(ce * vals_arr[ei] for ce, ei in zip(c4_extras, extra_idxs))) % mod
                if int(v4 >= 10) != want_d4:
                    continue

                eq2 = f"({c20}*{n0}+{c21}*{n1})%{mod}"
                eq3 = f"({c32}*{n2}+{c3p}*{p3_name}+{b3})%{mod}"
                extra_terms = "".join(f"+{ce}*{nodes[ei]}" for ce, ei in zip(c4_extras, extra_idxs))
                eq4 = f"({c43}*{n3}{extra_terms})%{mod}"
                tier0 = f"{gid}|M={mod}|{n0}={v0};{n1}={v1};{n2}={eq2};{n3}={eq3};{n4}={eq4}"
                csig = canonical_structural_signature_from_tier0(tier0)
                if csig in seen_canon:
                    continue
                seen_canon.add(csig)
                break

            extra_sym = " + ".join(f"({ce}*{nodes[ei]})" for ce, ei in zip(c4_extras, extra_idxs))
            n4_parents = [n3] + [nodes[ei] for ei in extra_idxs]
            gt = {n0: v0, n1: v1, n2: v2, n3: v3, n4: v4}
            eqs = {n2: eq2, n3: eq3, n4: eq4}
            eqs_sym = {
                n2: f"{n2} = (({c20}*{n0}) + ({c21}*{n1})) mod {mod}",
                n3: f"{n3} = (({c32}*{n2}) + ({c3p}*{p3_name}) + {b3}) mod {mod}",
                n4: f"{n4} = (({c43}*{n3}) + {extra_sym}) mod {mod}",
            }
            edges = [[n0, n2], [n1, n2], [n2, n3], [p3_name, n3]] + [[pr, n4] for pr in n4_parents]

            yes_parent = nodes[yes_s]
            no_parent = nodes[no_s]
            assert yes_parent in n4_parents and no_parent not in n4_parents

            q_arith = [
                {"qid": f"{gid}_Q_A2", "target_node": n2, "target_idx": 2, "question": f"Compute integer value of {n2} (0..12).", "answer_type": "int", "answer": v2},
                {"qid": f"{gid}_Q_A3", "target_node": n3, "target_idx": 3, "question": f"Compute integer value of {n3} (0..12).", "answer_type": "int", "answer": v3},
                {"qid": f"{gid}_Q_A4", "target_node": n4, "target_idx": 4, "question": f"Compute integer value of {n4} (0..12).", "answer_type": "int", "answer": v4},
            ]
            q_edge = [
                {"qid": f"{gid}_Q_EY", "child_node": n4, "cand_parent": yes_parent, "cand_suffix": yes_s, "question": f"Does {n4} directly depend on {yes_parent} in its defining equation? Answer YES or NO.", "answer_type": "yesno", "answer": "YES"},
                {"qid": f"{gid}_Q_EN", "child_node": n4, "cand_parent": no_parent, "cand_suffix": no_s, "question": f"Does {n4} directly depend on {no_parent} in its defining equation? Answer YES or NO.", "answer_type": "yesno", "answer": "NO"},
            ]
            rng.shuffle(q_arith)
            rng.shuffle(q_edge)
            out.append({
                "graph_id": gid,
                "split": split_name,
                "modulus": mod,
                "nodes": nodes,
                "tier0_compact": tier0,
                "canonical_sig": csig,
                "equations": eqs,
                "equations_symbolic": eqs_sym,
                "edges": edges,
                "n4_parents": n4_parents,
                "ground_truth_values": gt,
                "queries": q_arith + q_edge,
            })
        return out

    cal_graphs = make_split(n_cal, "cal", 1)
    held_graphs = make_split(n_held, "heldout", n_cal + 1)
    all_graphs = cal_graphs + held_graphs

    # HARD ANTI-SHORTCUT AUDIT ON HELD-OUT & CAL SPLITS!
    audit: Dict[str, Any] = {}
    for sp_name, glist in (("cal", cal_graphs), ("heldout", held_graphs)):
        # 1. Exact conditional digit independence P(D4=1 | D2, D3) == 0.50!
        cond_d4: Dict[str, List[int]] = {}
        tuple_counts: Dict[str, int] = {}
        for g in glist:
            ns = g["nodes"]
            gt = g["ground_truth_values"]
            d2, d3, d4 = int(gt[ns[2]] >= 10), int(gt[ns[3]] >= 10), int(gt[ns[4]] >= 10)
            tk = f"{d2}{d3}{d4}"
            tuple_counts[tk] = tuple_counts.get(tk, 0) + 1
            cond_d4.setdefault(f"{d2}{d3}", []).append(d4)
        assert len(tuple_counts) == 8 and len(set(tuple_counts.values())) == 1, f"{sp_name} tuple imbalance: {tuple_counts}"
        for k, vals in cond_d4.items():
            assert sum(vals) * 2 == len(vals), f"{sp_name} conditional D4 bias at {k}: {sum(vals)}/{len(vals)}"

        # 2. Candidate suffix balance on edge queries
        suf_yes: Dict[int, int] = {0: 0, 1: 0, 2: 0}
        suf_tot: Dict[int, int] = {0: 0, 1: 0, 2: 0}
        for g in glist:
            for q in g["queries"]:
                if q["answer_type"] == "yesno":
                    s = q["cand_suffix"]
                    suf_tot[s] += 1
                    suf_yes[s] += int(q["answer"] == "YES")
        if sp_name == "heldout":
            for s in (0, 1, 2):
                assert suf_yes[s] * 2 == suf_tot[s], f"Heldout edge suffix {s} imbalanced: {suf_yes[s]}/{suf_tot[s]}"
        audit[sp_name] = {
            "n_graphs": len(glist),
            "digit_8tuple_counts": dict(sorted(tuple_counts.items())),
            "p_d4_given_d2_d3_all_exact_0_5": True,
            "edge_suffix_yes_over_total": {str(s): f"{suf_yes[s]}/{suf_tot[s]}" for s in (0, 1, 2)},
        }

    # Canonical disjointness assertion vs Part 1
    p2_sigs = {g["canonical_sig"] for g in all_graphs}
    assert len(p2_sigs) == len(all_graphs) and p2_sigs.isdisjoint(orig_canon_sigs)
    audit["disjoint_from_orig40_verified"] = True
    return all_graphs, audit


def build_part2_query_contexts(g: Dict[str, Any], q: Dict[str, Any], tok: Optional[Any] = None) -> Dict[str, str]:
    """
    Build all 6 matched Part 2 contexts with:
      - Hard automated anti-leakage assertions on `C4_new_leak_free` (arith + edge)
      - Tokenizer-matched token length on `C_filler_equal_len_control` when `tok` is supplied!
    """
    gid = g["graph_id"]
    n0, n1, n2, n3, n4 = g["nodes"]
    gt = g["ground_truth_values"]
    eqs = g["equations"]
    eqs_sym = g["equations_symbolic"]
    mod = g["modulus"]

    c0 = ""
    c1 = f"Compact System: {g['tier0_compact']}"
    c3 = "Structured System Spec JSON (no evaluated answers, no edge lookup):\n" + json.dumps({
        "system_id": gid,
        "modulus": mod,
        "base_values": {n0: gt[n0], n1: gt[n1]},
        "equations": eqs,
    }, separators=(",", ":"))

    if q["answer_type"] == "int":
        t_idx = q["target_idx"]
        t_node = q["target_node"]
        upstream_lines = [f"  {n0} = {gt[n0]} (base)", f"  {n1} = {gt[n1]} (base)"]
        if t_idx >= 3:
            upstream_lines.append(f"  {n2} = {gt[n2]} (verified upstream node)")
        if t_idx >= 4:
            upstream_lines.append(f"  {n3} = {gt[n3]} (verified upstream node)")
        c4_new = (
            f"System {gid} (mod {mod}) — Non-Leaking Upstream Structural Decomposition:\n"
            f"Known Upstream Values:\n" + "\n".join(upstream_lines) + "\n"
            f"Target Algebraic Decomposition (evaluate modulo {mod}):\n"
            f"  {eqs_sym[t_node]}"
        )
        for desc_i in range(t_idx, 5):
            dn = g["nodes"][desc_i]
            dv = gt[dn]
            assert not re.search(rf"\b{re.escape(dn)}\s*=\s*{dv}\b", c4_new), f"LEAK arith ({gid}, {q['qid']})"
    else:
        c4_new = (
            f"System {gid} (mod {mod}) — Multi-Line Equation Layout (no explicit edge list):\n"
            f"  {n0} = {gt[n0]}\n"
            f"  {n1} = {gt[n1]}\n"
            f"  {n2} = {eqs[n2]}\n"
            f"  {n3} = {eqs[n3]}\n"
            f"  {n4} = {eqs[n4]}"
        )
        for bad_tok in ("EDGES", "Direct Edges", "->", "directly depend", "YES", "NO"):
            assert bad_tok not in c4_new, f"LEAK edge ({gid}, {q['qid']}): {bad_tok}"

    edge_str = ", ".join(f"{u}->{v}" for u, v in g["edges"])
    c4_old = (
        f"System {gid} (mod {mod}):\n"
        f"Direct Edges: {edge_str} (Note: {n4} directly depends on {', '.join(g['n4_parents'])}).\n"
        f"Base: {n0}={gt[n0]}, {n1}={gt[n1]}.\n"
        f"Derived Trace: {n2}={eqs[n2]}={gt[n2]}; {n3}={eqs[n3]}={gt[n3]}; {n4}={eqs[n4]}={gt[n4]}."
    )

    # Tokenizer-matched full-prompt C_filler_equal_len_control (fixes P2-05-05!)
    if tok is not None:
        def _full_p(ctx_s: str) -> str:
            return f"{ctx_s}\n\nQuestion: {q['question']}\nAnswer:" if ctx_s else f"Question: {q['question']}\nAnswer:"

        target_toks = len(tok.encode(_full_p(c4_new), add_special_tokens=False))
        cur_toks = len(tok.encode(_full_p(c1), add_special_tokens=False))
        c_filler = c1
        if target_toks > cur_toks:
            # Dynamically select a verified context-invariant +1-token neutral filler atom!
            cand_atoms = [" .", " ,", " ;", " :", " -", " _", " x"]
            pad_atom: Optional[str] = None
            for at in cand_atoms:
                l0 = len(tok.encode(_full_p(c1), add_special_tokens=False))
                l1 = len(tok.encode(_full_p(c1 + at), add_special_tokens=False))
                l2 = len(tok.encode(_full_p(c1 + at + at), add_special_tokens=False))
                if (l1 - l0 == 1) and (l2 - l1 == 1):
                    pad_atom = at
                    break
            if pad_atom is None:
                pad_atom = " ."
            # Binary search exact repeat count `k` on FULL prompt to hit exact delta_tok == 0!
            lo, hi = 0, (target_toks - cur_toks) * 2 + 8
            while lo < hi:
                mid_k = (lo + hi) // 2
                if len(tok.encode(_full_p(c1 + pad_atom * mid_k), add_special_tokens=False)) < target_toks:
                    lo = mid_k + 1
                else:
                    hi = mid_k
            c_filler = c1 + pad_atom * lo
            # Fine exact-zero adjustment if BPE boundary produced +1 overshoot
            got_len = len(tok.encode(_full_p(c_filler), add_special_tokens=False))
            if got_len != target_toks:
                for alt in (".", ",", ";", ":", " ", "x"):
                    for base_k in (max(0, lo - 2), max(0, lo - 1), lo):
                        cand_f = c1 + pad_atom * base_k + alt
                        if len(tok.encode(_full_p(cand_f), add_special_tokens=False)) == target_toks:
                            c_filler = cand_f
                            got_len = target_toks
                            break
                    if got_len == target_toks:
                        break
    else:
        pad_needed = max(0, len(c4_new) - len(c1))
        unit = " [META_PAD_NEUTRAL]"
        c_filler = (c1 + (unit * ((pad_needed // len(unit)) + 2))[:pad_needed]) if pad_needed > 0 else c1

    return {
        "C0_empty": c0,
        "C1_compact": c1,
        "C3_struct_no_ans": c3,
        "C4_new_leak_free": c4_new,
        "C4_old_answer_readable_upper_bound": c4_old,
        "C_filler_equal_len_control": c_filler,
    }


# =============================================================================
# 4. Exact Log-Sum-Exp NLL, Full-Precision §K.5 Adjudication, MC Perm & Holm
# =============================================================================
def exact_nll_bits_from_scores(scores: List[float], gt_idx: int, tau: float = 1.0) -> float:
    """Overflow-proof exact NLL in bits via log-sum-exp (ZERO 1e-12 clipping distortion!)."""
    scaled = np.asarray(scores, dtype=np.float64) / float(tau)
    log_z = float(np.logaddexp.reduce(scaled))
    return float((log_z - float(scaled[gt_idx])) / math.log(2.0))


def clipped_nll_bits_hist_compat(scores: List[float], gt_idx: int, tau: float = 1.0) -> Tuple[float, bool]:
    """Historical E1 compatibility diagnostic ONLY (explicitly reports whether 1e-12 clip fired)."""
    vals = np.asarray(scores, dtype=np.float64) / float(tau)
    vals = vals - vals.max()
    probs = np.exp(vals)
    probs = probs / probs.sum()
    p_gt = float(probs[gt_idx])
    clipped = p_gt < 1e-12
    return float(-math.log2(max(p_gt, 1e-12))), clipped


def graph_level_paired_stats(diffs: List[float], seed: int = STATS_SEED) -> Dict[str, Any]:
    """
    Graph-level paired inference (N=120 held-out graphs) keeping UNROUNDED float64 fields
    for all §K.5 and Holm-Bonferroni decisions (fixes P0-05-03!).
    """
    arr = np.asarray(diffs, dtype=np.float64)
    n = int(arr.size)
    obs = float(arr.mean()) if n else 0.0
    sd = float(arr.std(ddof=1)) if n > 1 else 0.0
    rng = np.random.default_rng(seed)

    idx = rng.integers(0, n, size=(BOOT_B, n))
    boot_means = arr[idx].mean(axis=1)
    ci_lo = float(np.quantile(boot_means, 0.025))
    ci_hi = float(np.quantile(boot_means, 0.975))

    signs = rng.choice(np.array([-1.0, 1.0], dtype=np.float64), size=(MC_PERM_B, n))
    perm_means = (signs * arr[None, :]).mean(axis=1)
    k_ext = int(np.sum(np.abs(perm_means) >= abs(obs) - 1e-12))
    p_mc = float((k_ext + 1.0) / (MC_PERM_B + 1.0))

    return {
        "n_graphs": n,
        "mean_bits_full": obs,
        "mean_bits": round(obs, 6),
        "sd_bits": round(sd, 6),
        "boot_ci95_full": [ci_lo, ci_hi],
        "boot_ci95": [round(ci_lo, 6), round(ci_hi, 6)],
        "boot_resamples": BOOT_B,
        "mc_perm_p_full": p_mc,
        "mc_perm_p_two_sided": round(p_mc, 6),
        "mc_perm_extreme_k": k_ext,
        "mc_perm_draws_B": MC_PERM_B,
        "mc_perm_formula": "(k + 1) / (B + 1)",
        "mc_perm_seed": seed,
        "permutation_method_label": "B=10000_monte_carlo_paired_sign_flip_approximation_NOT_exact_2pow120",
        "null_center": 0.0,
    }


def holm_bonferroni_full(p_vals: List[float]) -> List[float]:
    """Unrounded float64 Holm-Bonferroni step-down adjusted p-values."""
    m = len(p_vals)
    indexed = sorted(enumerate(p_vals), key=lambda x: x[1])
    adj = [0.0] * m
    running_max = 0.0
    for rank, (orig_i, p) in enumerate(indexed):
        val = min(1.0, float(m - rank) * float(p))
        running_max = max(running_max, val)
        adj[orig_i] = running_max
    return adj


def k5_raw_verdict_full(ci_lo_full: float, ci_hi_full: float, threshold: float = CLASS_II_THRESHOLD_BITS) -> str:
    """Strict UNROUNDED float64 §K.5 3-state Class II verdict (fixes P0-05-03!)."""
    if float(ci_hi_full) <= float(threshold):
        return "PASS / SUPPORTED"
    if float(ci_lo_full) > float(threshold):
        return "NEGATIVE / FALSIFIED"
    return "INCONCLUSIVE / UNDERPOWERED"


def joint_confirmatory_verdict_full(
    k5_raw: str,
    holm_p_full: Optional[float],
    alpha: float = 0.05,
    family_complete: bool = True,
) -> str:
    """
    Separates raw §K.5 threshold verdict from within-family Holm rejection of H0: diff == 0.
    P0-05-03 HARD RULE: An incomplete family (`m_completed < m_planned`) MUST NEVER receive
    `PASS_CONFIRMATORY`; it returns `NOT_EVALUABLE_INCOMPLETE_FAMILY`!
    """
    if not family_complete or holm_p_full is None:
        return "NOT_EVALUABLE_INCOMPLETE_FAMILY"
    if k5_raw == "PASS / SUPPORTED" and float(holm_p_full) < float(alpha):
        return "PASS_CONFIRMATORY"
    if k5_raw == "NEGATIVE / FALSIFIED":
        return "NEGATIVE / FALSIFIED"
    return "INCONCLUSIVE / UNDERPOWERED"


def compute_family_multiplicity_summary(
    model_results: List[Dict[str, Any]],
    planned_counts: Optional[Dict[str, int]] = None,
    expected_model_ids: Optional[Dict[str, Set[str]]] = None,
) -> Dict[str, Any]:
    """
    Within-family Holm-Bonferroni (UNROUNDED float64!) with fixed `m_planned = 5` gate!
    Incomplete families (`m_completed < m_planned`, duplicate model IDs, or missing
    pre-registered cohort IDs) retain exploratory raw stats & raw §K.5 but NEVER shrink
    Holm `m` and NEVER emit `PASS_CONFIRMATORY`!
    """
    if planned_counts is None:
        planned_counts = {"Qwen2.5": 5, "Pythia": 5}
    family_multiplicity: Dict[str, Any] = {}
    for fam in ("Qwen2.5", "Pythia"):
        m_planned = int(planned_counts[fam])
        fam_rows = [r for r in model_results if r["family"] == fam]
        unique_ids = {r["model_id"] for r in fam_rows}
        m_completed = len(unique_ids)
        no_dups = (len(fam_rows) == len(unique_ids))
        matches_expected = True if expected_model_ids is None else (unique_ids == expected_model_ids[fam])
        family_complete = bool((m_completed == m_planned) and no_dups and matches_expected)
        family_multiplicity[fam] = {}
        for qtype in ("int", "yesno"):
            raw_ps_full = [
                float(r["part2_new160_graph_level_contrasts"][qtype]["PRIMARY_C4_new_minus_C1"]["mc_perm_p_full"])
                for r in fam_rows
            ]
            adj_ps_full: List[Optional[float]] = (
                [float(x) for x in holm_bonferroni_full(raw_ps_full)]
                if family_complete
                else [None] * len(fam_rows)
            )
            rows_out = []
            for r, rp_f, ap_f in zip(fam_rows, raw_ps_full, adj_ps_full):
                st = r["part2_new160_graph_level_contrasts"][qtype]["PRIMARY_C4_new_minus_C1"]
                ci_lo_f, ci_hi_f = st["boot_ci95_full"]
                raw_v = k5_raw_verdict_full(ci_lo_f, ci_hi_f, CLASS_II_THRESHOLD_BITS)
                holm_rej = bool(family_complete and ap_f is not None and ap_f < 0.05)
                joint_v = joint_confirmatory_verdict_full(raw_v, ap_f, alpha=0.05, family_complete=family_complete)
                st["k5_raw_verdict"] = raw_v
                st["holm_adjusted_p_full"] = ap_f
                st["holm_bonferroni_within_family_p"] = None if ap_f is None else round(ap_f, 6)
                st["holm_reject_null0"] = holm_rej
                st["joint_confirmatory_verdict"] = joint_v
                rows_out.append({
                    "model_id": r["model_id"],
                    "mean_bits_full": st["mean_bits_full"],
                    "boot_ci95_full": st["boot_ci95_full"],
                    "k5_raw_verdict": raw_v,
                    "mc_perm_p_full": rp_f,
                    "holm_adjusted_p_full": ap_f,
                    "holm_reject_null0": holm_rej,
                    "joint_confirmatory_verdict": joint_v,
                    "historical_replication_status": r["part1_historical_sa_verification"]["historical_replication_status"],
                })
            family_multiplicity[fam][qtype] = {
                "m_planned": m_planned,
                "m_completed": m_completed,
                "family_complete": family_complete,
                "threshold_bits": CLASS_II_THRESHOLD_BITS,
                "null_center_note": (
                    "mc_perm_p_full & holm_adjusted_p_full test H0: mean_diff == 0.0 across fixed m_planned=5 family "
                    "models; incomplete families (m_completed < m_planned) are strictly marked NOT_EVALUABLE_INCOMPLETE_FAMILY "
                    "and never receive PASS_CONFIRMATORY."
                ),
                "models": rows_out,
            }
    return family_multiplicity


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
    if not (HAS_TORCH and torch.cuda.is_available()):
        return False
    try:
        if not torch.cuda.is_bf16_supported(including_emulation=False):
            return False
    except TypeError:
        if not torch.cuda.is_bf16_supported():
            return False
    major, _ = torch.cuda.get_device_capability(0)
    return bool(major >= 8)


def fit_temperature_bits(cal_rows: List[Dict[str, Any]]) -> Tuple[float, float]:
    best_tau = 1.0
    best_nll = 1e9
    for tau in TEMP_GRID:
        m = statistics.fmean(exact_nll_bits_from_scores(r["cand_scores"], r["gt_idx"], tau) for r in cal_rows)
        if m < best_nll:
            best_nll = m
            best_tau = tau
    return best_tau, round(best_nll, 6)


def eval_with_tau(rows: List[Dict[str, Any]], tau: float) -> Tuple[List[float], List[float], List[int], List[float], int]:
    uncal_bits, cal_bits, preds, hist_clip_bits = [], [], [], []
    n_clipped = 0
    for r in rows:
        uncal_bits.append(exact_nll_bits_from_scores(r["cand_scores"], r["gt_idx"], 1.0))
        cal_bits.append(exact_nll_bits_from_scores(r["cand_scores"], r["gt_idx"], tau))
        cb_h, was_c = clipped_nll_bits_hist_compat(r["cand_scores"], r["gt_idx"], tau)
        hist_clip_bits.append(cb_h)
        n_clipped += int(was_c)
        preds.append(int(np.argmax(np.asarray(r["cand_scores"], dtype=np.float64))))
    return uncal_bits, cal_bits, preds, hist_clip_bits, n_clipped


def digit_confusion_summary(rows: List[Dict[str, Any]], preds: List[Optional[str]]) -> Dict[str, Any]:
    d1_ok = d1_n = d2_ok = d2_n = 0
    cm = {"gt1_pred1": 0, "gt1_pred2": 0, "gt1_inv": 0, "gt2_pred1": 0, "gt2_pred2": 0, "gt2_inv": 0, "gt10_12_collapsed_to_1": 0}
    for r, pred in zip(rows, preds):
        if r["answer_type"] != "int":
            continue
        gt_val = int(r["gt_raw"])
        is_gt2 = gt_val >= 10
        d2_n += int(is_gt2)
        d1_n += int(not is_gt2)
        if pred is None:
            cm["gt2_inv" if is_gt2 else "gt1_inv"] += 1
            continue
        p_val = int(pred.strip())
        is_p2 = p_val >= 10
        if p_val == gt_val:
            d2_ok += int(is_gt2)
            d1_ok += int(not is_gt2)
        if is_gt2:
            cm["gt2_pred2" if is_p2 else "gt2_pred1"] += 1
            cm["gt10_12_collapsed_to_1"] += int(p_val == 1)
        else:
            cm["gt1_pred2" if is_p2 else "gt1_pred1"] += 1
    return {
        "n_int_total": d1_n + d2_n,
        "int_acc_all": round((d1_ok + d2_ok) / max(1, d1_n + d2_n), 6),
        "int_k_all": d1_ok + d2_ok,
        "digit1_0_9_k": d1_ok,
        "digit1_0_9_n": d1_n,
        "digit1_0_9_acc": round(d1_ok / max(1, d1_n), 6),
        "digit2_10_12_k": d2_ok,
        "digit2_10_12_n": d2_n,
        "digit2_10_12_acc": round(d2_ok / max(1, d2_n), 6),
        "confusion_matrix": cm,
    }


def parse_free_generation(text: str, answer_type: str) -> Optional[str]:
    """
    Strict deterministic S_D grammar parser (fixes P2-05-05!):
    Requires clean whitespace/EOL termination after integer or YES/NO, rejecting
    malformed prefixes like `1abc`, `1.9`, or `12/2`.
    """
    s = text.strip()
    if not s:
        return None
    first_tok = s.split()[0]
    if answer_type == "int":
        m = re.fullmatch(r"(1[0-2]|[0-9])", first_tok)
        return m.group(1) if m else None
    m = re.fullmatch(r"(YES|NO)", first_tok, flags=re.IGNORECASE)
    return m.group(1).upper() if m else None


# =============================================================================
# 5. Built-In Regression Self-Tests (All Astra Pass 1–4 Counterexamples!)
# =============================================================================
def _make_minimal_safetensors_bytes(tensor_names: List[str], min_total_bytes: int = 2048) -> bytes:
    """Build a structurally valid safetensors byte blob (used for built-in shard verifier self-tests)."""
    n_t = max(1, len(tensor_names))
    per_elems = max(1, (min_total_bytes // 4 + n_t - 1) // n_t)
    hdr: Dict[str, Any] = {}
    off = 0
    for tn in tensor_names:
        nbytes = per_elems * 4
        hdr[tn] = {"dtype": "F32", "shape": [per_elems], "data_offsets": [off, off + nbytes]}
        off += nbytes
    hdr_bytes = json.dumps(hdr, separators=(",", ":")).encode("utf-8")
    return struct.pack("<Q", len(hdr_bytes)) + hdr_bytes + (b"\x00" * off)


def _make_minimal_pytorch_bin_zip_bytes(tensor_names: List[str], storage_bytes: int = 2048) -> bytes:
    """Build a minimal structurally valid PyTorch ZIP `.bin` state_dict (protocol 2 pickle + archive/data/0)."""
    def _sbu(s: str) -> bytes:
        b = s.encode("utf-8")
        assert len(b) < 256
        return b"\x8c" + bytes([len(b)]) + b

    # Protocol 4 OrderedDict({tn: torch._utils._rebuild_tensor_v2(PERSID(('storage', torch.FloatStorage, '0', 'cpu', n)), 0, (n,), (1,), False, OrderedDict())})
    pkl = bytearray(b"\x80\x04")
    pkl += _sbu("collections") + _sbu("OrderedDict") + b"\x93)\x81"  # OrderedDict() via STACK_GLOBAL + EMPTY_TUPLE + NEWOBJ? Use REDUCE ('R')!
    pkl = bytearray(b"\x80\x04")
    pkl += _sbu("collections") + _sbu("OrderedDict") + b"\x93)R("  # OrderedDict() on stack + MARK
    for tn in tensor_names:
        pkl += _sbu(tn)
        pkl += _sbu("torch._utils") + _sbu("_rebuild_tensor_v2") + b"\x93"
        pkl += b"("
        # persistent_load tuple: ('storage', torch.FloatStorage, '0', 'cpu', 512)
        pkl += b"(" + _sbu("storage") + _sbu("torch") + _sbu("FloatStorage") + b"\x93" + _sbu("0") + _sbu("cpu") + b"M\x00\x02tQ"
        # offset=0, size=(512,), stride=(1,), requires_grad=False, hooks=OrderedDict()
        pkl += b"K\x00M\x00\x02\x85K\x01\x85\x89" + _sbu("collections") + _sbu("OrderedDict") + b"\x93)R"
        pkl += b"tR"
    pkl += b"u."  # SETITEMS + STOP

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as zf:
        zf.writestr("archive/version", b"3\n")
        zf.writestr("archive/data.pkl", bytes(pkl))
        zf.writestr("archive/data/0", b"\x00" * max(16, storage_bytes))
    return buf.getvalue()


def _validate_safe_shard_relpath(snap_dir: Path, sh: Any, expected_suffix: str, min_shard_bytes: int) -> Path:
    """
    Enforce lexical relative-path safety, canonical shard extension, min byte size, AND resolved target
    confinement inside EITHER:
      (a) `snap_dir.resolve()` (regular files & internal symlinks), OR
      (b1) HF Hub 0.x per-repo cache layout `<hub>/<repo>/snapshots/<rev>/<shard> -> ../../blobs/<digest>`, OR
      (b2) HF Hub 1.x shared content-addressed cache layout
           `<hub>/<repo>/snapshots/<rev>/<shard> -> ../../../blobs/<hex2>/<hex40|64>` (or flat `blobs/<hex40|64>`).
    Strictly blocks `../` lexical paths, cross-repo symlinks (`models--Other/blobs`), non-digest files,
    and arbitrary external destinations!
    """
    assert isinstance(sh, str) and len(sh.strip()) > 0, f"Invalid shard path entry: {sh!r}"
    assert sh.endswith(expected_suffix), f"P2-05-05 FAIL: shard '{sh}' does not match required suffix '{expected_suffix}'"
    rel_p = Path(sh)
    assert (not rel_p.is_absolute()) and (".." not in rel_p.parts), f"P2-05-05 FAIL: unsafe shard path '{sh}'"
    link_path = snap_dir / rel_p
    assert link_path.is_file() and link_path.stat().st_size >= min_shard_bytes, f"Invalid/missing shard '{sh}' in {snap_dir}"

    snap_root = snap_dir.resolve()
    resolved = link_path.resolve()
    if resolved.is_relative_to(snap_root):
        return resolved

    if (snap_dir.parent.name == "snapshots") and link_path.is_symlink():
        # Layout (b1): HF Hub 0.x per-repo blobs (`<repo>/blobs/<digest>`)
        repo_blobs_dir = snap_dir.parent.parent / "blobs"
        if repo_blobs_dir.is_dir():
            repo_blobs = repo_blobs_dir.resolve()
            if resolved.is_relative_to(repo_blobs) and resolved.parent == repo_blobs:
                return resolved
        # Layout (b2): HF Hub 1.x shared content-addressed hub blobs (`<hub>/blobs/<hex2>/<digest>`)
        hub_blobs_dir = snap_dir.parent.parent.parent / "blobs"
        if hub_blobs_dir.is_dir():
            hub_blobs = hub_blobs_dir.resolve()
            rname = resolved.name.lower()
            is_hex_digest = bool(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", rname))
            if resolved.is_relative_to(hub_blobs) and is_hex_digest:
                if resolved.parent == hub_blobs:
                    return resolved
                if (resolved.parent.parent == hub_blobs) and (resolved.parent.name.lower() == rname[:2]):
                    return resolved

    raise AssertionError(f"P2-05-05 FAIL: shard path escapes allowed snapshot/repo-blobs boundary: '{sh}' -> '{resolved}'")


def _read_safetensors_header_shapes(sp: Path) -> Dict[str, Tuple[int, ...]]:
    """Validate safetensors binary framing (8-byte LE uint64 header_len + JSON tensor table + valid offsets) & return {tensor_key: shape}."""
    fsize = sp.stat().st_size
    assert fsize >= 16, f"Safetensors file too small: {sp} ({fsize} B)"
    with sp.open("rb") as fh:
        raw_len = fh.read(8)
        assert len(raw_len) == 8, f"Truncated safetensors header length in {sp}"
        hdr_len = struct.unpack("<Q", raw_len)[0]
        assert 2 <= hdr_len <= min(fsize - 8, 100_000_000), f"Corrupt safetensors header length {hdr_len} in {sp} (size={fsize})"
        hdr_raw = fh.read(hdr_len)
    try:
        hdr = json.loads(hdr_raw.decode("utf-8"))
    except Exception as exc:
        raise AssertionError(f"Invalid safetensors JSON header in {sp}: {exc}") from exc
    assert isinstance(hdr, dict), f"Safetensors header must be dict in {sp}"
    data_bytes = fsize - 8 - hdr_len
    shapes: Dict[str, Tuple[int, ...]] = {}
    for k, v in hdr.items():
        if k == "__metadata__":
            continue
        assert isinstance(v, dict) and "dtype" in v and "shape" in v and "data_offsets" in v, f"Malformed tensor entry '{k}' in {sp}"
        offs = v["data_offsets"]
        assert isinstance(offs, list) and len(offs) == 2 and 0 <= int(offs[0]) <= int(offs[1]) <= data_bytes, (
            f"Out-of-bounds data_offsets {offs} for '{k}' in {sp} (data_bytes={data_bytes})"
        )
        assert isinstance(v["shape"], list), f"Malformed tensor shape for '{k}' in {sp}"
        shapes[k] = tuple(int(dim) for dim in v["shape"])
    assert len(shapes) >= 1, f"Safetensors file contains zero tensors: {sp}"
    return shapes


def _read_safetensors_header_keys(sp: Path) -> Set[str]:
    return set(_read_safetensors_header_shapes(sp).keys())


def _collect_persid_storage_keys(obj: Any, out: List[str]) -> None:
    """Extract storage keys ONLY from unforgeable `_PklPersId` (backed by `_PklGlobal` torch.*Storage) or nested `_PklTorchTensor`."""
    if isinstance(obj, _PklPersId):
        pid = obj.pid
        if (
            isinstance(pid, tuple)
            and len(pid) >= 3
            and pid[0] == "storage"
            and isinstance(pid[1], _PklGlobal)
            and (pid[1].module == "torch" or pid[1].module.startswith("torch."))
            and pid[1].name.endswith("Storage")
            and isinstance(pid[2], str)
            and len(pid[2]) > 0
        ):
            out.append(pid[2])
        return
    if isinstance(obj, _PklTorchTensor):
        out.extend(obj.storage_keys)
        return
    if isinstance(obj, (tuple, list)):
        for el in obj:
            _collect_persid_storage_keys(el, out)


def _read_pytorch_bin_zip_tensor_keys(sp: Path) -> Set[str]:
    """
    Zero-execution pure-stdlib PyTorch `.bin` ZIP checkpoint inspector (`zipfile` + `pickletools`, v6):
      - Rejects non-ZIP / junk `0x80` blobs AND ordinary ZIPs lacking `<prefix>/data.pkl` + `<prefix>/data/*`.
      - Abstractly evaluates `data.pkl` opcodes using unforgeable private sentinel classes
        (`_PklGlobal`, `_PklPersId`, `_PklTorchTensor`, `_PklObj`) so ordinary Python tuple data
        like `("__TORCH_TENSOR__", ("0",))` CANNOT spoof a PyTorch tensor!
      - Enforces explicit `ALLOWED_TORCH_REBUILD_FNS` allowlist, real `torch.*Storage` persistent IDs,
        `rebuild_op_count >= 1`, `persid_op_count >= 1`, and non-empty `<prefix>/data/<storage_key>` buffers.
    """
    assert zipfile.is_zipfile(sp), f"P2-05-05 FAIL: '{sp.name}' is not a valid PyTorch ZIP checkpoint!"
    with zipfile.ZipFile(sp, "r") as zf:
        infos = zf.infolist()
        pkl_members = [zi for zi in infos if re.fullmatch(r"[^/]+/data\.pkl", zi.filename)]
        assert len(pkl_members) == 1, f"P2-05-05 FAIL: '{sp.name}' missing canonical '<prefix>/data.pkl' (found {[z.filename for z in pkl_members]})"
        prefix = pkl_members[0].filename.split("/", 1)[0]
        data_prefix = f"{prefix}/data/"
        storage_sizes = {
            zi.filename[len(data_prefix):]: zi.file_size
            for zi in infos
            if zi.filename.startswith(data_prefix) and zi.file_size > 0
        }
        assert len(storage_sizes) >= 1, f"P2-05-05 FAIL: '{sp.name}' contains zero non-empty '{data_prefix}*' tensor storage buffers!"
        pkl_bytes = zf.read(pkl_members[0].filename)

    MARK = object()
    stack: List[Any] = []
    memo: Dict[int, Any] = {}
    saw_stop = False
    rebuild_op_count = 0
    persid_op_count = 0

    def _pop_to_mark() -> List[Any]:
        items = []
        while stack:
            v = stack.pop()
            if v is MARK:
                items.reverse()
                return items
            items.append(v)
        raise AssertionError(f"Unmatched MARK in PyTorch pickle of '{sp.name}'")

    try:
        for op, arg, _pos in pickletools.genops(pkl_bytes):
            nm = op.name
            if nm in ("PROTO", "FRAME"):
                continue
            elif nm == "MARK":
                stack.append(MARK)
            elif nm == "EMPTY_DICT":
                stack.append({})
            elif nm == "EMPTY_LIST":
                stack.append([])
            elif nm == "EMPTY_TUPLE":
                stack.append(())
            elif nm == "NONE":
                stack.append(None)
            elif nm == "NEWTRUE":
                stack.append(True)
            elif nm == "NEWFALSE":
                stack.append(False)
            elif nm in ("INT", "BININT", "BININT1", "BININT2", "LONG", "LONG1", "LONG4", "FLOAT", "BINFLOAT",
                        "STRING", "BINSTRING", "SHORT_BINSTRING", "UNICODE", "BINUNICODE", "SHORT_BINUNICODE", "BINUNICODE8",
                        "BYTES", "BINBYTES", "SHORT_BINBYTES", "BINBYTES8"):
                stack.append(arg)
            elif nm == "TUPLE":
                stack.append(tuple(_pop_to_mark()))
            elif nm == "TUPLE1":
                stack.append((stack.pop(),))
            elif nm == "TUPLE2":
                b, a = stack.pop(), stack.pop()
                stack.append((a, b))
            elif nm == "TUPLE3":
                c, b, a = stack.pop(), stack.pop(), stack.pop()
                stack.append((a, b, c))
            elif nm == "LIST":
                stack.append(_pop_to_mark())
            elif nm == "DICT":
                kvs = _pop_to_mark()
                d: Dict[Any, Any] = {}
                for i in range(0, len(kvs) - 1, 2):
                    d[kvs[i]] = kvs[i + 1]
                stack.append(d)
            elif nm == "APPEND":
                v = stack.pop()
                if isinstance(stack[-1], list):
                    stack[-1].append(v)
            elif nm == "APPENDS":
                vs = _pop_to_mark()
                if isinstance(stack[-1], list):
                    stack[-1].extend(vs)
            elif nm == "SETITEM":
                v, k = stack.pop(), stack.pop()
                if isinstance(stack[-1], dict):
                    stack[-1][k] = v
            elif nm == "SETITEMS":
                kvs = _pop_to_mark()
                if isinstance(stack[-1], dict):
                    for i in range(0, len(kvs) - 1, 2):
                        stack[-1][kvs[i]] = kvs[i + 1]
            elif nm == "GLOBAL":
                parts = str(arg).split(" ", 1)
                stack.append(_PklGlobal(parts[0], parts[1] if len(parts) > 1 else ""))
            elif nm == "STACK_GLOBAL":
                gname, gmod = stack.pop(), stack.pop()
                stack.append(_PklGlobal(str(gmod), str(gname)))
            elif nm == "BINPERSID":
                persid_op_count += 1
                stack.append(_PklPersId(stack.pop()))
            elif nm == "PERSID":
                persid_op_count += 1
                stack.append(_PklPersId(arg))
            elif nm in ("REDUCE", "NEWOBJ", "NEWOBJ_EX"):
                if nm == "NEWOBJ_EX":
                    _kw = stack.pop()
                args_val = stack.pop()
                func = stack.pop()
                if isinstance(func, _PklGlobal):
                    mod_s, sym_s = func.module, func.name
                    if mod_s == "collections" and sym_s == "OrderedDict":
                        stack.append({})
                    elif (mod_s, sym_s) in ALLOWED_TORCH_REBUILD_FNS:
                        skeys: List[str] = []
                        _collect_persid_storage_keys(args_val, skeys)
                        assert len(skeys) >= 1, f"PyTorch tensor rebuild op '{mod_s}.{sym_s}' missing valid torch.*Storage PERSID in '{sp.name}'"
                        rebuild_op_count += 1
                        stack.append(_PklTorchTensor(tuple(skeys), f"{mod_s}.{sym_s}"))
                    else:
                        stack.append(_PklObj(func, args_val))
                else:
                    stack.append(_PklObj(func, args_val))
            elif nm == "BUILD":
                _state = stack.pop()
            elif nm in ("PUT", "BINPUT", "LONG_BINPUT"):
                memo[int(arg)] = stack[-1]
            elif nm == "MEMOIZE":
                memo[len(memo)] = stack[-1]
            elif nm in ("GET", "BINGET", "LONG_BINGET"):
                stack.append(memo[int(arg)])
            elif nm == "POP":
                stack.pop()
            elif nm == "POP_MARK":
                _pop_to_mark()
            elif nm == "DUP":
                stack.append(stack[-1])
            elif nm == "STOP":
                saw_stop = True
                break
            else:
                raise AssertionError(f"Unsupported/unexpected pickle opcode '{nm}' in '{sp.name}'")
    except AssertionError:
        raise
    except Exception as exc:
        raise AssertionError(f"P2-05-05 FAIL: invalid PyTorch pickle stream in '{sp.name}': {exc}") from exc

    assert saw_stop and len(stack) >= 1 and isinstance(stack[-1], dict), f"P2-05-05 FAIL: '{sp.name}' data.pkl top object is not a state_dict!"
    assert rebuild_op_count >= 1 and persid_op_count >= 1, (
        f"P2-05-05 FAIL: '{sp.name}' lacks authentic PyTorch tensor rebuild/storage opcodes "
        f"(rebuild_ops={rebuild_op_count}, persid_ops={persid_op_count})"
    )
    top_dict = stack[-1]
    tensor_keys: Set[str] = set()
    for k, v in top_dict.items():
        if isinstance(k, str) and isinstance(v, _PklTorchTensor):
            for sk in v.storage_keys:
                assert sk in storage_sizes, f"P2-05-05 FAIL: tensor '{k}' references missing storage '{data_prefix}{sk}' in '{sp.name}'"
            tensor_keys.add(k)
    assert len(tensor_keys) >= 1, f"P2-05-05 FAIL: '{sp.name}' state_dict contains zero verified PyTorch tensors!"
    return tensor_keys


def verify_and_digest_snapshot_dir(
    snap_dir: Path,
    model_id: str,
    revision: str,
    min_shard_bytes: int = 1024,
    loaded_param_keys: Optional[Set[str]] = None,
    proved_tied_aliases: Optional[Dict[str, Set[str]]] = None,
    loading_info: Optional[Dict[str, Any]] = None,
    loaded_param_shapes: Optional[Dict[str, Tuple[int, ...]]] = None,
) -> Dict[str, Any]:
    """
    Strictly validates and digests actual Hugging Face model weight shards in transformers
    load precedence order (fixes P2-05-05 Pass 2–4 & Pythia v7.5 transformers 5.x key rename!):
      1) model.safetensors.index.json -> safe relpath / legitimate same-repo HF blobs symlink,
         `.safetensors` suffix, valid safetensors header + offsets, EVERY weight_map key verified in shard.
      2) model.safetensors -> safe path/HF symlink, >= min_shard_bytes, valid safetensors header.
      3) pytorch_model.bin.index.json -> safe relpath/HF symlink, `.bin` suffix, zero-exec PyTorch ZIP
         tensor-key extraction verifying EVERY weight_map tensor key & non-empty storage buffer in shard!
      4) pytorch_model.bin -> safe path/HF symlink, >= min_shard_bytes, zero-exec PyTorch ZIP tensor-key extraction!
      5) When `loaded_param_keys` is provided: ZERO arbitrary `missing <= 2` heuristic! EVERY parameter
         in `loaded_param_keys` MUST exist in `shard_all_keys`, OR have an empirically proved storage-sharing
         tied alias (`proved_tied_aliases`) in `shard_all_keys`, OR match an explicit canonical architecture
         key rename (`CANONICAL_CHECKPOINT_KEY_RENAMES`, e.g. GPTNeoX `embed_out.weight -> lm_head.weight`)
         backed by (a) source key present in `shard_all_keys`, (b) `loading_info` confirming target NOT in
         `missing_keys` and source NOT in `unexpected_keys`, and (c) exact tensor shape match when header
         shapes are available (+ `loading_info` zero mismatches/errors)!
    """
    assert snap_dir.is_dir(), f"Snapshot directory missing: {snap_dir}"
    weight_files: Dict[str, Any] = {}
    weight_format: Optional[str] = None
    verified_shards: List[str] = []
    shard_all_keys: Set[str] = set()
    shard_key_shapes: Dict[str, Tuple[int, ...]] = {}

    st_idx = snap_dir / "model.safetensors.index.json"
    st_single = snap_dir / "model.safetensors"
    pt_idx = snap_dir / "pytorch_model.bin.index.json"
    pt_single = snap_dir / "pytorch_model.bin"

    if st_idx.is_file():
        weight_format = "safetensors_sharded"
        idx_data = json.loads(st_idx.read_text(encoding="utf-8"))
        wmap = idx_data.get("weight_map", {})
        assert isinstance(wmap, dict) and len(wmap) >= 1, f"Empty/invalid weight_map in {st_idx}"
        expected_shards = sorted(set(wmap.values()))
        weight_files[st_idx.name] = {"bytes": st_idx.stat().st_size, "sha256": sha256_file_stream(st_idx)}
        shard_keys_by_file: Dict[str, Set[str]] = {}
        for sh in expected_shards:
            sp = _validate_safe_shard_relpath(snap_dir, sh, ".safetensors", min_shard_bytes)
            sshapes = _read_safetensors_header_shapes(sp)
            skeys = set(sshapes.keys())
            shard_keys_by_file[sh] = skeys
            shard_all_keys.update(skeys)
            shard_key_shapes.update(sshapes)
            weight_files[sh] = {"bytes": sp.stat().st_size, "sha256": sha256_file_stream(sp), "tensor_count": len(skeys)}
            verified_shards.append(sh)
        for t_name, sh in wmap.items():
            assert t_name in shard_keys_by_file[sh], f"P2-05-05 FAIL: weight_map tensor '{t_name}' absent from shard '{sh}'"
    elif st_single.is_file():
        weight_format = "safetensors_single"
        sp = _validate_safe_shard_relpath(snap_dir, "model.safetensors", ".safetensors", min_shard_bytes)
        sshapes = _read_safetensors_header_shapes(sp)
        skeys = set(sshapes.keys())
        shard_all_keys.update(skeys)
        shard_key_shapes.update(sshapes)
        weight_files[st_single.name] = {"bytes": sp.stat().st_size, "sha256": sha256_file_stream(sp), "tensor_count": len(skeys)}
        verified_shards.append(st_single.name)
    elif pt_idx.is_file():
        weight_format = "pytorch_bin_sharded"
        idx_data = json.loads(pt_idx.read_text(encoding="utf-8"))
        wmap = idx_data.get("weight_map", {})
        assert isinstance(wmap, dict) and len(wmap) >= 1, f"Empty/invalid weight_map in {pt_idx}"
        expected_shards = sorted(set(wmap.values()))
        weight_files[pt_idx.name] = {"bytes": pt_idx.stat().st_size, "sha256": sha256_file_stream(pt_idx)}
        shard_keys_by_file = {}
        for sh in expected_shards:
            sp = _validate_safe_shard_relpath(snap_dir, sh, ".bin", min_shard_bytes)
            skeys = _read_pytorch_bin_zip_tensor_keys(sp)
            shard_keys_by_file[sh] = skeys
            shard_all_keys.update(skeys)
            weight_files[sh] = {"bytes": sp.stat().st_size, "sha256": sha256_file_stream(sp), "tensor_count": len(skeys)}
            verified_shards.append(sh)
        for t_name, sh in wmap.items():
            assert t_name in shard_keys_by_file[sh], f"P2-05-05 FAIL: bin weight_map tensor '{t_name}' absent from shard '{sh}'"
    elif pt_single.is_file():
        weight_format = "pytorch_bin_single"
        sp = _validate_safe_shard_relpath(snap_dir, "pytorch_model.bin", ".bin", min_shard_bytes)
        skeys = _read_pytorch_bin_zip_tensor_keys(sp)
        shard_all_keys.update(skeys)
        weight_files[pt_single.name] = {"bytes": sp.stat().st_size, "sha256": sha256_file_stream(sp), "tensor_count": len(skeys)}
        verified_shards.append(pt_single.name)
    else:
        raise AssertionError(f"P2-05-05 FAIL: no canonical model weight file/index found in {snap_dir} for {model_id}")

    loaded_verif: Optional[Dict[str, Any]] = None
    if loaded_param_keys is not None:
        assert len(loaded_param_keys) > 0, "Loaded model has zero named parameters!"
        assert len(shard_all_keys) > 0, "Verified shards yielded zero tensor keys!"
        covered = loaded_param_keys & shard_all_keys
        missing = sorted(loaded_param_keys - shard_all_keys)
        tied_map = proved_tied_aliases or {}
        info_missing_set = set(loading_info.get("missing_keys", [])) if loading_info is not None else set()
        info_unexpected_set = set(loading_info.get("unexpected_keys", [])) if loading_info is not None else set()
        proved_missing_aliases: Dict[str, List[str]] = {}
        proved_renamed_shard_keys: Dict[str, str] = {}
        unproved_missing: List[str] = []
        for mk in missing:
            anchors = sorted(set(tied_map.get(mk, ())) & shard_all_keys)
            if anchors:
                proved_missing_aliases[mk] = anchors
                continue
            renamed_src: Optional[str] = None
            if (loading_info is not None) and (mk not in info_missing_set):
                for cand_src in CANONICAL_CHECKPOINT_KEY_RENAMES.get(mk, ()):
                    if (cand_src in shard_all_keys) and (cand_src not in info_unexpected_set):
                        if loaded_param_shapes is not None and (mk in loaded_param_shapes) and (cand_src in shard_key_shapes):
                            if shard_key_shapes[cand_src] != loaded_param_shapes[mk]:
                                continue
                        renamed_src = cand_src
                        break
            if renamed_src is not None:
                proved_renamed_shard_keys[mk] = renamed_src
            else:
                unproved_missing.append(mk)
        assert len(covered) > 0 and len(unproved_missing) == 0, (
            f"P2-05-05 FAIL: unproved missing loaded parameters ({len(covered)}/{len(loaded_param_keys)} covered, "
            f"unproved_missing={unproved_missing[:5]})"
        )
        allowed_unexpected: List[str] = []
        if loading_info is not None:
            mismatched = list(loading_info.get("mismatched_keys", []))
            err_msgs = list(loading_info.get("error_msgs", []))
            info_missing = list(loading_info.get("missing_keys", []))
            info_unexpected = list(loading_info.get("unexpected_keys", []))
            assert len(mismatched) == 0 and len(err_msgs) == 0, (
                f"P2-05-05 FAIL: Transformers loading_info reported mismatches={mismatched[:5]} errors={err_msgs[:5]}"
            )
            unproved_info_missing = [k for k in info_missing if k not in proved_missing_aliases]
            assert len(unproved_info_missing) == 0, (
                f"P2-05-05 FAIL: Transformers loading_info reported unproved missing_keys={unproved_info_missing[:5]}"
            )
            disallowed_unexpected: List[str] = []
            for uk in info_unexpected:
                if any(str(uk).endswith(suf) for suf in ALLOWED_UNEXPECTED_BUFFER_SUFFIXES):
                    allowed_unexpected.append(str(uk))
                else:
                    disallowed_unexpected.append(str(uk))
            assert len(disallowed_unexpected) == 0, (
                f"P2-05-05 FAIL: Transformers loading_info reported disallowed unexpected_keys={disallowed_unexpected[:5]}"
            )
        loaded_verif = {
            "loaded_param_count": len(loaded_param_keys),
            "shard_tensor_key_count": len(shard_all_keys),
            "covered_by_shards_count": len(covered),
            "proved_tied_missing_aliases": proved_missing_aliases,
            "proved_renamed_shard_keys": proved_renamed_shard_keys,
            "unproved_missing_count": 0,
            "allowed_unexpected_buffer_keys": sorted(allowed_unexpected),
            "disallowed_unexpected_count": 0,
            "loading_info_checked": loading_info is not None,
            "verified": True,
        }

    for meta_name in ("config.json", "tokenizer.json"):
        mp = snap_dir / meta_name
        if mp.is_file():
            weight_files[meta_name] = {"bytes": mp.stat().st_size, "sha256": sha256_file_stream(mp)}

    return {
        "snapshot_dir": str(snap_dir),
        "pinned_revision": revision,
        "weight_format": weight_format,
        "actual_weight_shard_count": len(verified_shards),
        "verified_weight_shards": verified_shards,
        "loaded_weight_set_verification": loaded_verif,
        "files": weight_files,
    }


def build_equal_len_filler_contrast(
    c4n_g_means: List[float],
    cfil_g_means: List[float],
    graph_all_matched_flags: List[bool],
    n_cal_unmatched: int,
    n_held_unmatched: int,
    max_abs_tok_diff: int,
    tok_diffs_held: List[int],
    seed: int,
) -> Dict[str, Any]:
    """
    Pre-locked P2-05-05 equal-length control-arm contract (`C4_new_minus_C_filler`):
      - If 100% of cal + held-out prompts achieved exact `delta_tok == 0`: emits valid full-120
        paired stats (`equal_len_control_status = "VALID_EXACT_TOKEN_MATCHED_ALL_120_GRAPHS"`).
      - If ANY prompt had `l_c1 > l_c4` (so C1 could not be padded down to C4-new): NEVER labels
        the pooled 120-graph contrast as an exact equal-length control; sets primary verdict to
        `"NOT_EVALUABLE"` (`equal_len_control_status = "NOT_EVALUABLE_C1_EXCEEDS_C4NEW_LENGTH"`),
        explicitly reports excluded unmatched counts, and cleanly isolates `matched_subset_sensitivity`
        (exact-matched graphs only) from `unmatched_full_120_exploratory_only`!
    """
    n_total = len(c4n_g_means)
    matched_diffs = [a - b for a, b, ok in zip(c4n_g_means, cfil_g_means, graph_all_matched_flags) if ok]
    n_matched = len(matched_diffs)
    n_excluded = n_total - n_matched
    if (n_cal_unmatched == 0) and (n_held_unmatched == 0) and (max_abs_tok_diff == 0) and (n_excluded == 0):
        st = graph_level_paired_stats([a - b for a, b in zip(c4n_g_means, cfil_g_means)], seed=seed)
        st.update({
            "equal_len_control_status": "VALID_EXACT_TOKEN_MATCHED_ALL_120_GRAPHS",
            "full_120_equal_len_claim_valid": True,
            "n_unmatched_cal_queries": 0,
            "n_unmatched_heldout_queries": 0,
            "n_exact_matched_heldout_graphs": n_matched,
            "n_excluded_unmatched_heldout_graphs": 0,
        })
        return st

    full_expl = graph_level_paired_stats([a - b for a, b in zip(c4n_g_means, cfil_g_means)], seed=seed)
    sub_stats = graph_level_paired_stats(matched_diffs, seed=seed + 100) if n_matched >= 2 else None
    return {
        "equal_len_control_status": "NOT_EVALUABLE_C1_EXCEEDS_C4NEW_LENGTH",
        "full_120_equal_len_claim_valid": False,
        "primary_contrast_verdict": "NOT_EVALUABLE",
        "n_graphs_target": n_total,
        "n_exact_matched_heldout_graphs": n_matched,
        "n_excluded_unmatched_heldout_graphs": n_excluded,
        "n_unmatched_cal_queries": n_cal_unmatched,
        "n_unmatched_heldout_queries": n_held_unmatched,
        "max_abs_tok_diff": max_abs_tok_diff,
        "mean_tok_diff_fil_minus_c4_heldout": round(statistics.fmean(tok_diffs_held), 6) if tok_diffs_held else 0.0,
        "matched_subset_sensitivity": {
            "scope": "SENSITIVITY_SUBSET_ONLY_NON_FULL_COHORT",
            "n_matched_graphs": n_matched,
            "stats": sub_stats,
        },
        "unmatched_full_120_exploratory_only": {
            "scope": "EXPLORATORY_UNEQUAL_LENGTH_NOT_VALID_EQUAL_LEN_CONTROL",
            "stats": full_expl,
        },
    }


def run_p2_5_regression_self_tests() -> Dict[str, Any]:
    # 1. P0-05-03 (Pass 1): Astra's exact -0.0999996 counterexample MUST return NEGATIVE / FALSIFIED!
    st_ce = graph_level_paired_stats([-0.0999996] * 120, seed=STATS_SEED)
    v_ce = k5_raw_verdict_full(st_ce["boot_ci95_full"][0], st_ce["boot_ci95_full"][1], CLASS_II_THRESHOLD_BITS)
    assert v_ce == "NEGATIVE / FALSIFIED", f"P0-05-03 REGRESSION: got {v_ce}"
    assert joint_confirmatory_verdict_full(v_ce, 0.0005, family_complete=True) == "NEGATIVE / FALSIFIED"

    # 2. P0-05-03 (Pass 2 + Pass 3 defensive duplicate-ID guard): [-8.0]*6 + [0.0]*114!
    st_inc = graph_level_paired_stats([-8.0] * 6 + [0.0] * 114, seed=STATS_SEED)
    v_inc_raw = k5_raw_verdict_full(st_inc["boot_ci95_full"][0], st_inc["boot_ci95_full"][1], CLASS_II_THRESHOLD_BITS)
    assert v_inc_raw == "PASS / SUPPORTED" and st_inc["mc_perm_p_full"] < 0.05

    def _mk_fake_model(mid: str, st_obj: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "model_id": mid,
            "family": "Qwen2.5",
            "part1_historical_sa_verification": {"historical_replication_status": "REPLICATION_MATCH"},
            "part2_new160_graph_level_contrasts": {
                "int": {"PRIMARY_C4_new_minus_C1": dict(st_obj)},
                "yesno": {"PRIMARY_C4_new_minus_C1": dict(st_obj)},
            },
        }

    null_st = graph_level_paired_stats([0.0] * 120, seed=STATS_SEED)
    full5_res = compute_family_multiplicity_summary(
        [_mk_fake_model("M0", st_inc)] + [_mk_fake_model(f"M{i}", null_st) for i in range(1, 5)]
    )
    assert full5_res["Qwen2.5"]["int"]["family_complete"] is True
    assert full5_res["Qwen2.5"]["int"]["models"][0]["joint_confirmatory_verdict"] == "INCONCLUSIVE / UNDERPOWERED"
    part1_res = compute_family_multiplicity_summary([_mk_fake_model("M0", st_inc)])
    assert part1_res["Qwen2.5"]["int"]["family_complete"] is False
    assert part1_res["Qwen2.5"]["int"]["m_planned"] == 5 and part1_res["Qwen2.5"]["int"]["m_completed"] == 1
    assert part1_res["Qwen2.5"]["int"]["models"][0]["holm_reject_null0"] is False
    assert part1_res["Qwen2.5"]["int"]["models"][0]["joint_confirmatory_verdict"] == "NOT_EVALUABLE_INCOMPLETE_FAMILY"
    # Defensive duplicate-ID check + non-truncation of 5-row/4-unique-ID diagnostic output (Pass 4 §5.1)!
    dup5_res = compute_family_multiplicity_summary([_mk_fake_model("M0", st_inc) for _ in range(5)])
    assert dup5_res["Qwen2.5"]["int"]["family_complete"] is False and len(dup5_res["Qwen2.5"]["int"]["models"]) == 5
    assert all(r["joint_confirmatory_verdict"] == "NOT_EVALUABLE_INCOMPLETE_FAMILY" for r in dup5_res["Qwen2.5"]["int"]["models"])
    dup4_res = compute_family_multiplicity_summary([_mk_fake_model(m, null_st) for m in ("M0", "M1", "M2", "M3", "M3")])
    assert dup4_res["Qwen2.5"]["int"]["family_complete"] is False and len(dup4_res["Qwen2.5"]["int"]["models"]) == 5

    # 3. P1-05-04: Astra's exact [0, -40], gt=1 counterexample MUST equal 57.7078016... bits!
    nll_ce = exact_nll_bits_from_scores([0.0, -40.0], 1, 1.0)
    expected_ce = (math.log1p(math.exp(-40.0)) + 40.0) / math.log(2.0)
    assert abs(nll_ce - expected_ce) < 1e-9, f"P1-05-04 REGRESSION: {nll_ce} != {expected_ce}"

    # 4. P2-05-05: Strict S_D grammar rejects `1abc`, `1.9`, `12/2` and accepts ` 11\n`, ` 0 `, ` YES\n`!
    assert parse_free_generation("1abc", "int") is None
    assert parse_free_generation("1.9", "int") is None
    assert parse_free_generation("12/2", "int") is None
    assert parse_free_generation(" 11\n", "int") == "11"
    assert parse_free_generation(" 0 ", "int") == "0"
    assert parse_free_generation(" YES\n", "yesno") == "YES"

    # 5. P2-05-05 (Pass 2–4): Snapshot shard verifier rejects ALL 13 bad snapshots (incl. ordinary ZIP notes.txt,
    #    0x80 junk bytes, sharded fake-ZIP bin) + rejects unproved MLP/Attention missing params + allows HF Hub symlinks!
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td)
        escape_st = troot / "escape.safetensors"
        escape_st.write_bytes(_make_minimal_safetensors_bytes(["w.weight"], 2048))

        def _mk_bad_other_bin(d: Path) -> None:
            (d / "model.safetensors.index.json").write_text('{"weight_map":{"a":"other.bin"}}', encoding="utf-8")
            (d / "other.bin").write_bytes(b"X" * 2048)

        def _mk_bad_config_json(d: Path) -> None:
            (d / "model.safetensors.index.json").write_text('{"weight_map":{"a":"config.json"}}', encoding="utf-8")
            (d / "config.json").write_bytes(b"{" + b" " * 2046 + b"}")

        def _mk_bad_traversal(d: Path) -> None:
            (d / "model.safetensors.index.json").write_text('{"weight_map":{"w.weight":"../escape.safetensors"}}', encoding="utf-8")

        def _mk_bad_corrupt_bytes(d: Path) -> None:
            (d / "model.safetensors").write_bytes(b"W" * 2048)

        def _mk_bad_ghost_key(d: Path) -> None:
            (d / "model.safetensors.index.json").write_text('{"weight_map":{"ghost.weight":"s1.safetensors"}}', encoding="utf-8")
            (d / "s1.safetensors").write_bytes(_make_minimal_safetensors_bytes(["real.weight"], 2048))

        def _mk_bad_notes_zip(d: Path) -> None:
            with zipfile.ZipFile(d / "pytorch_model.bin", "w") as zf:
                zf.writestr("notes.txt", "ordinary zip masquerading as pytorch_model.bin " * 80)

        def _mk_bad_0x80_junk(d: Path) -> None:
            (d / "pytorch_model.bin").write_bytes(b"\x80" + b"J" * 2047)

        def _mk_bad_sharded_notes_zip(d: Path) -> None:
            (d / "pytorch_model.bin.index.json").write_text('{"weight_map":{"w.weight":"s1.bin"}}', encoding="utf-8")
            with zipfile.ZipFile(d / "s1.bin", "w") as zf:
                zf.writestr("notes.txt", "fake indexed zip " * 120)

        # Pass 5 Counterexample C: ordinary Python tuple forgery `{"w.weight": ("__TORCH_TENSOR__", ("0",))}`
        # with 0 rebuild ops & 0 persistent IDs + non-empty archive/data/0 storage (single AND sharded, proto 2 & 4)!
        import pickle as _stdlib_pickle

        def _make_spoofed_tuple_bin_bytes(proto: int) -> bytes:
            payload = {"w.weight": ("__TORCH_TENSOR__", ("0",))}
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as zf:
                zf.writestr("archive/version", b"3\n")
                zf.writestr("archive/data.pkl", _stdlib_pickle.dumps(payload, protocol=proto))
                zf.writestr("archive/data/0", b"\x00" * 2048)
            return buf.getvalue()

        def _mk_bad_tuple_spoof_p4(d: Path) -> None:
            (d / "pytorch_model.bin").write_bytes(_make_spoofed_tuple_bin_bytes(4))

        def _mk_bad_tuple_spoof_p2(d: Path) -> None:
            (d / "pytorch_model.bin").write_bytes(_make_spoofed_tuple_bin_bytes(2))

        def _mk_bad_sharded_tuple_spoof(d: Path) -> None:
            (d / "pytorch_model.bin.index.json").write_text('{"weight_map":{"w.weight":"s1.bin"}}', encoding="utf-8")
            (d / "s1.bin").write_bytes(_make_spoofed_tuple_bin_bytes(4))

        for bad_name, setup_fn in (
            ("empty", lambda d: None),
            ("config_only", lambda d: (d / "config.json").write_text("{}", encoding="utf-8")),
            ("index_only_missing_shard", lambda d: (d / "model.safetensors.index.json").write_text('{"weight_map":{"a":"m-00001.safetensors"}}', encoding="utf-8")),
            ("zero_byte_safetensors", lambda d: (d / "model.safetensors").write_bytes(b"")),
            ("unrelated_other_bin", lambda d: (d / "other.bin").write_bytes(b"X" * 4096)),
            ("index_referencing_other_bin", _mk_bad_other_bin),
            ("index_referencing_config_json", _mk_bad_config_json),
            ("index_path_traversal", _mk_bad_traversal),
            ("corrupt_non_safetensors_bytes", _mk_bad_corrupt_bytes),
            ("index_weight_map_ghost_key", _mk_bad_ghost_key),
            ("ordinary_zip_as_pytorch_bin", _mk_bad_notes_zip),
            ("junk_0x80_as_pytorch_bin", _mk_bad_0x80_junk),
            ("sharded_ordinary_zip_bin", _mk_bad_sharded_notes_zip),
            ("tuple_spoof_pytorch_bin_proto4", _mk_bad_tuple_spoof_p4),
            ("tuple_spoof_pytorch_bin_proto2", _mk_bad_tuple_spoof_p2),
            ("sharded_tuple_spoof_pytorch_bin", _mk_bad_sharded_tuple_spoof),
        ):
            bd = troot / bad_name
            bd.mkdir()
            setup_fn(bd)
            rejected = False
            try:
                verify_and_digest_snapshot_dir(bd, "test/bad", "0" * 40)
            except AssertionError:
                rejected = True
            assert rejected, f"P2-05-05 REGRESSION: snapshot verifier accepted '{bad_name}'!"

        # Pass 4 Counterexample A: Safetensors coverage 1/3 missing MLP down_proj + Attention q_proj MUST BE REJECTED!
        gd_miss = troot / "miss_mlp_attn"
        gd_miss.mkdir()
        (gd_miss / "model.safetensors").write_bytes(_make_minimal_safetensors_bytes(["model.norm.weight"], 2048))
        rej_mlp = False
        try:
            verify_and_digest_snapshot_dir(
                gd_miss, "test/miss", "0" * 40,
                loaded_param_keys={"model.norm.weight", "model.layers.0.mlp.down_proj.weight", "model.layers.0.self_attn.q_proj.weight"},
                proved_tied_aliases={},
            )
        except AssertionError:
            rej_mlp = True
        assert rej_mlp, "P2-05-05 REGRESSION: accepted unproved missing MLP/Attention parameters!"

        # v7.5 GPTNeoX / Pythia canonical checkpoint key rename (`embed_out.weight -> lm_head.weight`):
        #   (a) Valid rename with matching shape + empty missing/unexpected keys -> PASS!
        #   (b) Forged missing_keys=['lm_head.weight'], unexpected_keys=['embed_out.weight'], wrong shape, or loading_info=None -> REJECT!
        gd_pyth = troot / "valid_pythia_rename"
        gd_pyth.mkdir()
        (gd_pyth / "model.safetensors").write_bytes(_make_minimal_safetensors_bytes(["gpt_neox.embed_in.weight", "embed_out.weight"], 2048))
        pyth_shapes = _read_safetensors_header_shapes(gd_pyth / "model.safetensors")
        r_pyth = verify_and_digest_snapshot_dir(
            gd_pyth, "EleutherAI/pythia-410m-deduped", "0" * 40,
            loaded_param_keys={"gpt_neox.embed_in.weight", "lm_head.weight"},
            loaded_param_shapes={"gpt_neox.embed_in.weight": pyth_shapes["gpt_neox.embed_in.weight"], "lm_head.weight": pyth_shapes["embed_out.weight"]},
            loading_info={"missing_keys": [], "unexpected_keys": [], "mismatched_keys": [], "error_msgs": []},
        )
        assert r_pyth["loaded_weight_set_verification"]["proved_renamed_shard_keys"] == {"lm_head.weight": "embed_out.weight"}
        for bad_lbl, bad_li, bad_sh in (
            ("rename_missing_in_info", {"missing_keys": ["lm_head.weight"], "unexpected_keys": [], "mismatched_keys": [], "error_msgs": []}, {"gpt_neox.embed_in.weight": pyth_shapes["gpt_neox.embed_in.weight"], "lm_head.weight": pyth_shapes["embed_out.weight"]}),
            ("rename_unexpected_src", {"missing_keys": [], "unexpected_keys": ["embed_out.weight"], "mismatched_keys": [], "error_msgs": []}, {"gpt_neox.embed_in.weight": pyth_shapes["gpt_neox.embed_in.weight"], "lm_head.weight": pyth_shapes["embed_out.weight"]}),
            ("rename_shape_mismatch", {"missing_keys": [], "unexpected_keys": [], "mismatched_keys": [], "error_msgs": []}, {"gpt_neox.embed_in.weight": pyth_shapes["gpt_neox.embed_in.weight"], "lm_head.weight": (99999,)}),
            ("rename_no_loading_info", None, {"gpt_neox.embed_in.weight": pyth_shapes["gpt_neox.embed_in.weight"], "lm_head.weight": pyth_shapes["embed_out.weight"]}),
        ):
            rej_rn = False
            try:
                verify_and_digest_snapshot_dir(
                    gd_pyth, "EleutherAI/pythia-410m-deduped", "0" * 40,
                    loaded_param_keys={"gpt_neox.embed_in.weight", "lm_head.weight"},
                    loaded_param_shapes=bad_sh,
                    loading_info=bad_li,
                )
            except AssertionError:
                rej_rn = True
            assert rej_rn, f"P2-05-05 v7.5 REGRESSION: accepted invalid canonical rename case '{bad_lbl}'!"

        # Valid single safetensors + empirically proved tied lm_head.weight <-> model.embed_tokens.weight + allowed legacy buffer unexpected_key!
        gd1 = troot / "valid_single"
        gd1.mkdir()
        (gd1 / "model.safetensors").write_bytes(_make_minimal_safetensors_bytes(["model.embed_tokens.weight", "model.norm.weight"], 2048))
        r1 = verify_and_digest_snapshot_dir(
            gd1, "test/ok1", "0" * 40,
            loaded_param_keys={"model.embed_tokens.weight", "model.norm.weight", "lm_head.weight"},
            proved_tied_aliases={"lm_head.weight": {"model.embed_tokens.weight"}},
            loading_info={
                "missing_keys": ["lm_head.weight"],
                "unexpected_keys": ["gpt_neox.layers.0.attention.bias", "gpt_neox.layers.0.attention.rotary_emb.inv_freq"],
                "mismatched_keys": [],
                "error_msgs": [],
            },
        )
        assert r1["actual_weight_shard_count"] == 1 and r1["weight_format"] == "safetensors_single"
        assert r1["loaded_weight_set_verification"]["verified"] is True
        assert len(r1["loaded_weight_set_verification"]["allowed_unexpected_buffer_keys"]) == 2

        # Pass 5 unexpected_keys guard: rogue unexpected weight MUST BE REJECTED!
        rej_unexp = False
        try:
            verify_and_digest_snapshot_dir(
                gd1, "test/bad_unexp", "0" * 40,
                loaded_param_keys={"model.embed_tokens.weight", "model.norm.weight"},
                loading_info={"missing_keys": [], "unexpected_keys": ["rogue.extra.weight"], "mismatched_keys": [], "error_msgs": []},
            )
        except AssertionError:
            rej_unexp = True
        assert rej_unexp, "P2-05-05 REGRESSION: accepted disallowed unexpected_keys!"

        # Valid 2-shard safetensors + exact loaded_param_keys cross-check
        gd2 = troot / "valid_sharded"
        gd2.mkdir()
        (gd2 / "model.safetensors.index.json").write_text('{"weight_map":{"a.weight":"s1.safetensors","b.weight":"s2.safetensors"}}', encoding="utf-8")
        (gd2 / "s1.safetensors").write_bytes(_make_minimal_safetensors_bytes(["a.weight"], 2048))
        (gd2 / "s2.safetensors").write_bytes(_make_minimal_safetensors_bytes(["b.weight"], 2048))
        r2 = verify_and_digest_snapshot_dir(gd2, "test/ok2", "0" * 40, loaded_param_keys={"a.weight", "b.weight"})
        assert r2["actual_weight_shard_count"] == 2 and r2["weight_format"] == "safetensors_sharded"

        # Valid PyTorch ZIP .bin checkpoint (real pickle opcodes + storage buffer!) -> PASS on matching keys, REJECT on missing key!
        gd3 = troot / "valid_pt_bin"
        gd3.mkdir()
        (gd3 / "pytorch_model.bin").write_bytes(_make_minimal_pytorch_bin_zip_bytes(["layer.weight", "norm.weight"], 2048))
        r3 = verify_and_digest_snapshot_dir(gd3, "test/ok3", "0" * 40, loaded_param_keys={"layer.weight", "norm.weight"})
        assert r3["actual_weight_shard_count"] == 1 and r3["weight_format"] == "pytorch_bin_single"
        assert r3["loaded_weight_set_verification"]["verified"] is True
        rej_pt_miss = False
        try:
            verify_and_digest_snapshot_dir(gd3, "test/ok3", "0" * 40, loaded_param_keys={"layer.weight", "no_such_parameter"})
        except AssertionError:
            rej_pt_miss = True
        assert rej_pt_miss, "P2-05-05 REGRESSION: pytorch_model.bin accepted missing loaded parameter!"

        # Pass 4 + HF Hub 1.x cache symlink layouts:
        #   (b1) repo/snapshots/<rev>/model.safetensors -> ../../blobs/<digest> (PASS)
        #   (b2) hub/models--.../snapshots/<rev>/model.safetensors -> ../../../blobs/<hex2>/<hex64> (PASS)
        #   cross-repo symlink -> ../../../models--Other--Repo/blobs/<digest> (REJECT)
        #   non-digest file inside hub/blobs/evil.safetensors (REJECT)!
        hf_hub_root = troot / "hf_hub_cache"
        hf_repo = hf_hub_root / "models--Qwen--Qwen2.5-0.5B"
        hf_blobs = hf_repo / "blobs"
        hf_snap = hf_repo / "snapshots" / ("a" * 40)
        hf_blobs.mkdir(parents=True)
        hf_snap.mkdir(parents=True)
        blob_f = hf_blobs / ("b" * 64)
        blob_f.write_bytes(_make_minimal_safetensors_bytes(["model.norm.weight"], 2048))
        hub_blob_hex = "ae" + ("b" * 62)
        hub_blob_f = hf_hub_root / "blobs" / "ae" / hub_blob_hex
        hub_blob_f.parent.mkdir(parents=True)
        hub_blob_f.write_bytes(_make_minimal_safetensors_bytes(["model.norm.weight"], 2048))
        hub_bad_name = hf_hub_root / "blobs" / "evil.safetensors"
        hub_bad_name.write_bytes(_make_minimal_safetensors_bytes(["model.norm.weight"], 2048))
        other_blobs = hf_hub_root / "models--Other--Repo" / "blobs"
        other_blobs.mkdir(parents=True)
        other_blob_f = other_blobs / ("c" * 64)
        other_blob_f.write_bytes(_make_minimal_safetensors_bytes(["model.norm.weight"], 2048))
        try:
            os.symlink(Path("..") / ".." / "blobs" / ("b" * 64), hf_snap / "model.safetensors")
            r_hf = verify_and_digest_snapshot_dir(hf_snap, "Qwen/Qwen2.5-0.5B", "a" * 40, loaded_param_keys={"model.norm.weight"})
            assert r_hf["actual_weight_shard_count"] == 1
            hf_snap_v1 = hf_repo / "snapshots" / ("e" * 40)
            hf_snap_v1.mkdir(parents=True)
            os.symlink(Path("..") / ".." / ".." / "blobs" / "ae" / hub_blob_hex, hf_snap_v1 / "model.safetensors")
            r_hf1 = verify_and_digest_snapshot_dir(hf_snap_v1, "Qwen/Qwen2.5-0.5B", "e" * 40, loaded_param_keys={"model.norm.weight"})
            assert r_hf1["actual_weight_shard_count"] == 1
            for bad_tag, bad_target in (("xrepo", other_blob_f), ("nondigest", hub_bad_name)):
                hf_snap_bad = hf_repo / "snapshots" / (bad_tag + "0" * (40 - len(bad_tag)))
                hf_snap_bad.mkdir(parents=True)
                os.symlink(bad_target, hf_snap_bad / "model.safetensors")
                rej_b = False
                try:
                    verify_and_digest_snapshot_dir(hf_snap_bad, "Qwen/Qwen2.5-0.5B", hf_snap_bad.name)
                except AssertionError:
                    rej_b = True
                assert rej_b, f"P2-05-05 REGRESSION: accepted invalid HF symlink '{bad_tag}'!"
        except OSError:
            # Windows without Developer Mode symlink privilege: directly test path resolver logic via mock symlink Path!
            class _SimSymlinkPath:
                def __init__(self, target: Path) -> None:
                    self._t = target
                def is_file(self) -> bool: return self._t.is_file()
                def stat(self) -> Any: return self._t.stat()
                def is_symlink(self) -> bool: return True
                def resolve(self) -> Path: return self._t.resolve()

            class _SimSnapDir(type(hf_snap)):
                _sim_map: Dict[str, Path] = {}
                def __truediv__(self, key: Any) -> Any:
                    ks = str(key)
                    if ks in self._sim_map:
                        return _SimSymlinkPath(self._sim_map[ks])
                    return super().__truediv__(key)

            sim_ok = _SimSnapDir(str(hf_snap))
            sim_ok._sim_map = {"s1.safetensors": blob_f, "s2.safetensors": hub_blob_f}
            assert _validate_safe_shard_relpath(sim_ok, "s1.safetensors", ".safetensors", 1024) == blob_f.resolve()
            assert _validate_safe_shard_relpath(sim_ok, "s2.safetensors", ".safetensors", 1024) == hub_blob_f.resolve()
            for bad_tag, bad_target in (("xrepo", other_blob_f), ("nondigest", hub_bad_name)):
                sim_bad = _SimSnapDir(str(hf_snap))
                sim_bad._sim_map = {"s1.safetensors": bad_target}
                rej_b = False
                try:
                    _validate_safe_shard_relpath(sim_bad, "s1.safetensors", ".safetensors", 1024)
                except AssertionError:
                    rej_b = True
                assert rej_b, f"P2-05-05 REGRESSION: accepted invalid HF symlink '{bad_tag}'!"

        # 6. P2-05-05 (Pass 3): Astra's exact synthetic regex tokenizer (C1 longer than C4-new -> NOT_EVALUABLE!)
        class _RegexTok:
            def encode(self, text: str, add_special_tokens: bool = False) -> List[int]:
                return [i + 1 for i, _ in enumerate(re.findall(r"\w+|[^\w\s]|\n", text))]

        rtok = _RegexTok()
        _orig40 = generate_original_40_graphs(40, 20261219)
        _osigs = {canonical_structural_signature_from_tier0(g["tier0_compact"]) for g in _orig40}
        _p2g, _ = generate_part2_160_graphs_v2(_osigs, seed=2026122325, n_cal=40, n_held=120)
        n_c1_gt = 0
        held_flags: List[bool] = []
        tok_diffs_h: List[int] = []
        for g in _p2g:
            g_ok = True
            for q in g["queries"]:
                if q["answer_type"] != "int":
                    continue
                ctxs = build_part2_query_contexts(g, q, tok=rtok)
                l_c1 = len(rtok.encode(f"{ctxs['C1_compact']}\n\nQuestion: {q['question']}\nAnswer:"))
                l_c4 = len(rtok.encode(f"{ctxs['C4_new_leak_free']}\n\nQuestion: {q['question']}\nAnswer:"))
                l_fil = len(rtok.encode(f"{ctxs['C_filler_equal_len_control']}\n\nQuestion: {q['question']}\nAnswer:"))
                if l_c1 > l_c4:
                    n_c1_gt += 1
                    g_ok = False
                if g["split"] == "heldout":
                    tok_diffs_h.append(l_fil - l_c4)
            if g["split"] == "heldout":
                held_flags.append(g_ok)
        assert n_c1_gt > 0 and any(not f for f in held_flags)
        fc_ce = build_equal_len_filler_contrast(
            [1.0] * 120, [1.2] * 120, held_flags, n_cal_unmatched=1, n_held_unmatched=n_c1_gt,
            max_abs_tok_diff=max(abs(x) for x in tok_diffs_h), tok_diffs_held=tok_diffs_h, seed=STATS_SEED + 1
        )
        assert fc_ce["equal_len_control_status"] == "NOT_EVALUABLE_C1_EXCEEDS_C4NEW_LENGTH"
        assert fc_ce["full_120_equal_len_claim_valid"] is False and fc_ce["primary_contrast_verdict"] == "NOT_EVALUABLE"
        assert fc_ce["matched_subset_sensitivity"]["n_matched_graphs"] == sum(int(x) for x in held_flags)

        # 7. P1-COMMON-01 (Pass 3 + Pass 4 + Pass 5): Zero-TOCTOU pre-fsync hard-cap (8279+122, 8279+120+2s fsync),
        #    interrupt after commit replace (missing .published.json), external wall-clock breach, duplicate tar members!
        od_over = troot / "p2_5_overcap_out"
        od_over.mkdir()
        (od_over / "p2_5_per_query_ledger_full.jsonl").write_text("", encoding="utf-8")
        tar_over = troot / "p2_5_overcap.tar.gz"
        vt_p = [0.0]
        vc_p = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_p[0])
        vt_p[0] = 8279.0

        def _slow_stage5(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_p[0] += 122.0  # 8279 + 122 = 8401 > 8400!
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        s_over5 = {
            "study_id": "test_overcap_p25",
            "completed_all": True,
            "stop_reason": "COMPLETED_ALL_10_MODELS",
            "budget_abort_detail": None,
            "models_completed": 0,
            "models_target": 10,
            "models": [],
            "total_elapsed_sec": 8279.0,
        }
        s_fin5, mp_over5, cp_over5, pp_over5 = finalize_and_package_with_hard_cap(
            dict(s_over5), od_over / "p2_5_e1_f1_summary.json", od_over, str(tar_over), "NVIDIA L4", vc_p, dry_run=False, stage_fn=_slow_stage5
        )
        assert s_fin5["completed_all"] is False and s_fin5["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        assert s_fin5["total_elapsed_sec"] >= 8401.0 and s_fin5.get("packaging_exceeded_hard_cap") is True
        p5 = json.loads(pp_over5.read_text(encoding="utf-8"))
        assert p5["completed_all"] is False and p5["recovery_repack_performed"] is True
        assert abs(p5["post_stage1_elapsed_sec"] - 8401.0) < 0.01 and abs(p5["final_commit_elapsed_sec"] - 8523.0) < 0.01
        verify_archive_bundle(od_over, tar_over, Path(str(tar_over) + ".sha256"), mp_over5, cp_over5, pp_over5, run_start_ts=0.0)
        with tarfile.open(tar_over, "r:gz") as tf:
            tar_s5 = json.loads(tf.extractfile(f"{od_over.name}/p2_5_e1_f1_summary.json").read().decode("utf-8"))
            assert tar_s5["completed_all"] is False and tar_s5["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"

        # 7b) Pass 5 Counterexample A: 8279 + 120 stage1 + 2s receipt fsync = 8401 > 8400!
        od_rfs5 = troot / "p2_5_rfsync_out"
        od_rfs5.mkdir()
        (od_rfs5 / "p2_5_per_query_ledger_full.jsonl").write_text("", encoding="utf-8")
        tar_rfs5 = troot / "p2_5_rfsync.tar.gz"
        vt_r5 = [0.0]
        vc_r5 = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_r5[0])
        vt_r5[0] = 8279.0

        def _stage_120_5(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_r5[0] += 120.0
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        def _fsync_plus2_5(path_obj: Path) -> None:
            if ".commit.json" in path_obj.name:
                vt_r5[0] += 2.0

        s_rfs5, mp_rfs5, cp_rfs5, pp_rfs5 = finalize_and_package_with_hard_cap(
            dict(s_over5), od_rfs5 / "p2_5_e1_f1_summary.json", od_rfs5, str(tar_rfs5), "NVIDIA L4", vc_r5, dry_run=False,
            stage_fn=_stage_120_5, fsync_delay_hook=_fsync_plus2_5,
        )
        assert s_rfs5["completed_all"] is False and s_rfs5["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        pr_rfs5 = json.loads(pp_rfs5.read_text(encoding="utf-8"))
        assert pr_rfs5["completed_all"] is False and pr_rfs5["recovery_repack_performed"] is True
        assert pr_rfs5["final_commit_elapsed_sec"] >= 8521.0
        verify_archive_bundle(od_rfs5, tar_rfs5, Path(str(tar_rfs5) + ".sha256"), mp_rfs5, cp_rfs5, pp_rfs5, run_start_ts=0.0)

        # 7c) Pass 5 interrupt immediately AFTER commit os.replace (on 8279+120+2 AND within-cap) -> missing .published.json -> REJECTED!
        od_ir5 = troot / "p2_5_intr_after_replace_out"
        od_ir5.mkdir()
        (od_ir5 / "p2_5_per_query_ledger_full.jsonl").write_text("", encoding="utf-8")
        tar_ir5 = troot / "p2_5_intr_after_replace.tar.gz"
        vt_ir5 = [0.0]
        vc_ir5 = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_ir5[0])
        vt_ir5[0] = 8279.0

        def _stage_120_ir5(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_ir5[0] += 120.0
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        def _fsync_ir5(path_obj: Path) -> None:
            if ".commit.json" in path_obj.name:
                vt_ir5[0] += 2.0

        broke_ir5 = False
        try:
            finalize_and_package_with_hard_cap(
                dict(s_over5), od_ir5 / "p2_5_e1_f1_summary.json", od_ir5, str(tar_ir5), "NVIDIA L4", vc_ir5, dry_run=False,
                stage_fn=_stage_120_ir5, fsync_delay_hook=_fsync_ir5,
                after_commit_replace_hook=lambda: (_ for _ in ()).throw(BrokenPipeError("break right after commit replace")),
            )
        except BrokenPipeError:
            broke_ir5 = True
        assert broke_ir5 and (not Path(str(tar_ir5) + ".published.json").exists())
        rej_ir5 = False
        try:
            verify_archive_bundle(od_ir5, tar_ir5, Path(str(tar_ir5) + ".sha256"), od_ir5 / "p2_5_e1_f1_manifest.json", Path(str(tar_ir5) + ".commit.json"), Path(str(tar_ir5) + ".published.json"), run_start_ts=0.0)
        except AssertionError:
            rej_ir5 = True
        assert rej_ir5, "P1-COMMON-01 REGRESSION: P2-5 accepted archive interrupted after commit replace!"
        assert json.loads((od_ir5 / "p2_5_e1_f1_summary.json").read_text(encoding="utf-8"))["completed_all"] is False

        # 7c-2) Gate 3 post-replace stall (+2s right after commit replace) + Attempt-1 interrupt before .published.json!
        od_g3_5 = troot / "p2_5_gate3_out"
        od_g3_5.mkdir()
        (od_g3_5 / "p2_5_per_query_ledger_full.jsonl").write_text("", encoding="utf-8")
        tar_g3_5 = troot / "p2_5_gate3.tar.gz"
        vt_g3_5 = [0.0]
        vc_g3_5 = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_g3_5[0])
        vt_g3_5[0] = 8279.0

        def _stage_120_g3_5(out_d: Path, sum_name: str, sum_obj: Dict[str, Any], m_name: str, tar_st: Path, gpu_n: str, elap: float, dr: bool) -> Tuple[Optional[Path], Optional[str], bytes, bytes]:
            vt_g3_5[0] += 120.0
            return stage_archive_bundle(out_d, sum_name, sum_obj, m_name, tar_st, gpu_n, elap, dr)

        def _stall_after_replace_g3_5() -> None:
            vt_g3_5[0] += 2.0

        s_g3_5, mp_g3_5, cp_g3_5, pp_g3_5 = finalize_and_package_with_hard_cap(
            dict(s_over5), od_g3_5 / "p2_5_e1_f1_summary.json", od_g3_5, str(tar_g3_5), "NVIDIA L4", vc_g3_5, dry_run=False,
            stage_fn=_stage_120_g3_5, after_commit_replace_hook=_stall_after_replace_g3_5,
        )
        assert s_g3_5["completed_all"] is False and s_g3_5["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        verify_archive_bundle(od_g3_5, tar_g3_5, Path(str(tar_g3_5) + ".sha256"), mp_g3_5, cp_g3_5, pp_g3_5, run_start_ts=0.0)

        od_a1i5 = troot / "p2_5_a1_intr_out"
        od_a1i5.mkdir()
        (od_a1i5 / "p2_5_per_query_ledger_full.jsonl").write_text("", encoding="utf-8")
        tar_a1i5 = troot / "p2_5_a1_intr.tar.gz"
        vc_a1i5 = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: 100.0)
        try:
            finalize_and_package_with_hard_cap(
                dict(s_over5), od_a1i5 / "p2_5_e1_f1_summary.json", od_a1i5, str(tar_a1i5), "NVIDIA L4", vc_a1i5, dry_run=False,
                after_commit_replace_hook=lambda: (_ for _ in ()).throw(BrokenPipeError("break on attempt 1")),
            )
        except BrokenPipeError:
            pass
        assert (not Path(str(tar_a1i5) + ".published.json").exists())
        rej_a1i5 = False
        try:
            verify_archive_bundle(od_a1i5, tar_a1i5, Path(str(tar_a1i5) + ".sha256"), od_a1i5 / "p2_5_e1_f1_manifest.json", Path(str(tar_a1i5) + ".commit.json"), Path(str(tar_a1i5) + ".published.json"), run_start_ts=0.0)
        except AssertionError:
            rej_a1i5 = True
        assert rej_a1i5, "P1-COMMON-01 REGRESSION: P2-5 accepted Attempt-1 archive missing .published.json!"

        # 7d) External wall-clock cap enforcement on completed_all=True (run_end_ts - run_start_ts = 8401 > 8400 -> REJECTED!)
        od_ok5 = troot / "p2_5_within_cap_out"
        od_ok5.mkdir()
        (od_ok5 / "p2_5_per_query_ledger_full.jsonl").write_text("", encoding="utf-8")
        for mi, mspec in enumerate(COHORT_SPECS):
            sl = re.sub(r"[^A-Za-z0-9_.-]+", "_", mspec["model_id"])
            (od_ok5 / f"p2_5_partial_model_{mi:02d}_{sl}.json").write_text("{}\n", encoding="utf-8")
        (od_ok5 / "p2_5_progress_checkpoint.json").write_text(json.dumps({"completed_models": EXPECTED_COHORT_IDS}), encoding="utf-8")
        tar_ok5 = troot / "p2_5_within_cap.tar.gz"
        vc_ok5 = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: 8300.0)
        s_ok5 = {
            "study_id": "test_ok_p25",
            "completed_all": True,
            "stop_reason": "COMPLETED_ALL_10_MODELS",
            "budget_abort_detail": None,
            "models_completed": 10,
            "models_target": 10,
            "models": [{"model_id": mid} for mid in EXPECTED_COHORT_IDS],
        }
        t_e0 = time.time() - 1.0
        _, mp_ok5, cp_ok5, pp_ok5 = finalize_and_package_with_hard_cap(
            s_ok5, od_ok5 / "p2_5_e1_f1_summary.json", od_ok5, str(tar_ok5), "NVIDIA L4", vc_ok5, dry_run=False
        )
        t_e1 = time.time()
        verify_archive_bundle(od_ok5, tar_ok5, Path(str(tar_ok5) + ".sha256"), mp_ok5, cp_ok5, pp_ok5, run_start_ts=t_e0, run_end_ts=t_e1)
        # Pass 6 A2: omitting external clock on completed_all=True MUST BE REJECTED!
        rej_nc5 = False
        try:
            verify_archive_bundle(od_ok5, tar_ok5, Path(str(tar_ok5) + ".sha256"), mp_ok5, cp_ok5, pp_ok5)
        except AssertionError:
            rej_nc5 = True
        assert rej_nc5, "P1-COMMON-01 A2 REGRESSION: P2-5 accepted completed_all=True without external clock!"
        rej_ext5 = False
        try:
            verify_archive_bundle(od_ok5, tar_ok5, Path(str(tar_ok5) + ".sha256"), mp_ok5, cp_ok5, pp_ok5, run_start_ts=t_e0, run_end_ts=t_e0 + 8401.0)
        except AssertionError:
            rej_ext5 = True
        assert rej_ext5, "P1-COMMON-01 REGRESSION: P2-5 accepted completed_all=True exceeding external wall-clock cap!"
        # Pass 6 A1: tampering receipt hard_cap_sec to 8402 MUST BE REJECTED!
        cp_t5 = troot / "p2_5_tamp.commit.json"
        pp_t5 = troot / "p2_5_tamp.published.json"
        cm_t5 = json.loads(cp_ok5.read_text(encoding="utf-8"))
        pp_t5_obj = json.loads(pp_ok5.read_text(encoding="utf-8"))
        cm_t5["hard_cap_sec"] = 8402.0
        pp_t5_obj["hard_cap_sec"] = 8402.0
        cm_t5_b = json.dumps(cm_t5).encode("utf-8")
        pp_t5_obj["commit_sha256"] = sha256_bytes(cm_t5_b)
        cp_t5.write_bytes(cm_t5_b)
        pp_t5.write_text(json.dumps(pp_t5_obj), encoding="utf-8")
        rej_a1_5 = False
        try:
            verify_archive_bundle(od_ok5, tar_ok5, Path(str(tar_ok5) + ".sha256"), mp_ok5, cp_t5, pp_t5, run_start_ts=t_e0, run_end_ts=t_e0 + 8401.0)
        except AssertionError:
            rej_a1_5 = True
        assert rej_a1_5, "P1-COMMON-01 A1 REGRESSION: P2-5 receipt hard_cap_sec tamper bypassed pre-locked cap!"

        # Duplicate inner manifest -> REJECTED!
        t_dup5 = troot / "p2_5_dup_m.tar.gz"
        with tarfile.open(t_dup5, "w:gz") as tf:
            tf.add(od_over / "p2_5_e1_f1_summary.json", arcname=f"{od_over.name}/p2_5_e1_f1_summary.json")
            tf.add(od_over / "p2_5_per_query_ledger_full.jsonl", arcname=f"{od_over.name}/p2_5_per_query_ledger_full.jsonl")
            tf.add(mp_over5, arcname=f"{od_over.name}/{mp_over5.name}")
            tf.add(mp_over5, arcname=f"{od_over.name}/{mp_over5.name}")
        sc_d5 = Path(str(t_dup5) + ".sha256")
        t_dup_sha = sha256_file_stream(t_dup5)
        sc_d5.write_text(f"{t_dup_sha}  {t_dup5.name}\n", encoding="utf-8")
        cm_d5_b = json.dumps(dict(json.loads(cp_over5.read_text(encoding="utf-8")), tar_filename=t_dup5.name, tar_sha256=t_dup_sha)).encode("utf-8")
        cm_d5 = Path(str(t_dup5) + ".commit.json")
        cm_d5.write_bytes(cm_d5_b)
        pp_d5 = Path(str(t_dup5) + ".published.json")
        pp_d5.write_text(json.dumps(dict(p5, tar_filename=t_dup5.name, tar_sha256=t_dup_sha, commit_sha256=sha256_bytes(cm_d5_b))), encoding="utf-8")
        rej_dup5 = False
        try:
            verify_archive_bundle(od_over, t_dup5, sc_d5, mp_over5, cm_d5, pp_d5, run_start_ts=0.0)
        except AssertionError:
            rej_dup5 = True
        assert rej_dup5, "P1-COMMON-01 REGRESSION: P2-5 accepted duplicate inner manifest!"

        # 8. P1-COMMON-01 (Pass 3): S_D_free_greedy mid-loop BudgetClock counterexample (stops at call 1, NOT 600!)
        vt_sd = [0.0]
        vc_sd = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt_sd[0])
        sd_calls = [0]

        class _SlowSDMockBackend(MockDryRunBackend):
            def greedy_generate(self, prompt: str, max_new_tokens: int = 6) -> str:
                sd_calls[0] += 1
                vt_sd[0] = 8401.0  # first greedy call breaches hard cap!
                return super().greedy_generate(prompt, max_new_tokens=max_new_tokens)

        _orig_sub = _orig40[:12]  # 10 cal + 2 heldout (10 queries/arm -> 40 S_D calls if unchecked)
        _orig_reps_sub = build_part1_representations(_orig_sub)
        _sd_led = troot / "sd_timeout_ledger.jsonl"
        sd_aborted = False
        with _sd_led.open("w", encoding="utf-8", newline="\n") as _fh:
            try:
                _run_model_evaluation_body(
                    COHORT_SPECS[0], _SlowSDMockBackend(COHORT_SPECS[0]), _orig_sub, _orig_reps_sub, _p2g[:2], _fh, True, vc_sd, time.perf_counter()
                )
            except BudgetExceeded:
                sd_aborted = True
        assert sd_aborted and sd_calls[0] == 1, f"P1-COMMON-01 S_D REGRESSION: aborted={sd_aborted}, calls={sd_calls[0]}"

    # 9. P1-COMMON-01 (Pass 2): Exact L4 regex + virtual-clock counterexample (9*800 + 1150 > 8280)
    assert is_exact_l4_gpu("NVIDIA L4") and (not is_exact_l4_gpu("NVIDIA L40S")) and (not is_exact_l4_gpu("Tesla T4"))
    vt = [0.0]
    vc = BudgetClock(max_wall_sec=8400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt[0])
    vt[0] = 9 * 800.0
    vc.check("before_model_9")
    vt[0] = 9 * 800.0 + 1150.0
    aborted_m10 = False
    try:
        vc.check("inside_model_9")
    except BudgetExceeded:
        aborted_m10 = True
    assert aborted_m10, "P1-COMMON-01 REGRESSION: 10th model over 8400s cap did not raise BudgetExceeded!"

    # 10. Holm-Bonferroni exact reference check
    hb = holm_bonferroni_full([0.03, 0.01, 0.04, 0.20, 0.001])
    for got, exp in zip(hb, [0.09, 0.04, 0.09, 0.20, 0.005]):
        assert abs(got - exp) < 1e-12

    return {
        "p0_05_03_neg0_0999996_verdict": v_ce,
        "p0_05_03_incomplete_family_counterexample_verdict": part1_res["Qwen2.5"]["int"]["models"][0]["joint_confirmatory_verdict"],
        "p0_05_03_duplicate_model_id_rejected_untruncated": True,
        "p1_05_04_logsumexp_57_7078b_exact": round(nll_ce, 6),
        "p2_05_05_strict_sd_grammar_passed": True,
        "p2_05_05_snapshot_16bad_3good_unforgeable_pkl_unexpected_keys_passed": True,
        "p2_05_05_c1_gt_c4new_not_evaluable_gate_passed": True,
        "p1_common_01_l4_regex_and_8400s_clock_passed": True,
        "p1_common_01_packaging_8279_plus_120_plus_2_fsync_and_ext_clock_passed": True,
        "p1_common_01_sd_mid_loop_budget_abort_1call_passed": True,
        "holm_bonferroni_exact_passed": True,
    }


# =============================================================================
# 6. Tokenizer Unit Test, Weight Digest Logger & Backends (Fixed Mock Parity!)
# =============================================================================
def run_tokenizer_prefix_unit_test(tok: Any, model_id: str) -> Dict[str, Any]:
    delim_ids = tok.encode("\n", add_special_tokens=False)
    int_bare = {str(i): tok.encode(str(i), add_special_tokens=False) for i in range(13)}
    int_sp = {f" {i}": tok.encode(f" {i}", add_special_tokens=False) for i in range(13)}
    int_sp_nl_direct = {f" {i}\n": tok.encode(f" {i}\n", add_special_tokens=False) for i in range(13)}
    int_sp_nl_concat = {f" {i}\n": int_sp[f" {i}"] + delim_ids for i in range(13)}
    concat_matches_direct = all(int_sp_nl_direct[k] == int_sp_nl_concat[k] for k in int_sp_nl_direct)
    # Hard assert direct == concat (fixes P1-05-01!)
    assert concat_matches_direct, f"Direct encode(' i\\n') != concat for {model_id}: {int_sp_nl_direct} vs {int_sp_nl_concat}"

    def find_strict_prefixes(id_map: Dict[str, List[int]]) -> List[List[str]]:
        pairs = []
        keys = list(id_map.keys())
        for a in keys:
            ia = id_map[a]
            for b in keys:
                ib = id_map[b]
                if len(ia) < len(ib) and ib[: len(ia)] == ia:
                    pairs.append([a, b])
        return pairs

    unterm_prefixes = find_strict_prefixes(int_sp)
    term_prefixes = find_strict_prefixes(int_sp_nl_concat)
    assert len(term_prefixes) == 0, f"Terminated candidate set NOT prefix-free for {model_id}: {term_prefixes}"

    sc_int_ids = {c: tok.encode(c, add_special_tokens=False) for c in CODE_POOL_INT}
    sc_yn_ids = {c: tok.encode(c, add_special_tokens=False) for c in CODE_POOL_YN}
    assert all(len(v) == 1 for v in sc_int_ids.values()) and len({v[0] for v in sc_int_ids.values()}) == 13
    assert all(len(v) == 1 for v in sc_yn_ids.values()) and len({v[0] for v in sc_yn_ids.values()}) == 2

    return {
        "model_id": model_id,
        "tokenizer_class": tok.__class__.__name__,
        "vocab_size": int(getattr(tok, "vocab_size", 0)),
        "eos_token_id": getattr(tok, "eos_token_id", None),
        "delim_newline_ids": delim_ids,
        "int_bare_ids": int_bare,
        "int_leading_space_ids": int_sp,
        "int_leading_space_plus_nl_concat_ids": int_sp_nl_concat,
        "concat_equals_direct_encode_all_13": concat_matches_direct,
        "unterminated_strict_prefix_pairs": unterm_prefixes,
        "unterminated_strict_prefix_count": len(unterm_prefixes),
        "terminated_strict_prefix_pairs": term_prefixes,
        "terminated_prefix_free_verified": True,
        "sc_single_token_codes_verified": True,
        "sc_int_code_ids": sc_int_ids,
        "sc_yn_code_ids": sc_yn_ids,
    }


def log_hf_snapshot_weight_digests(
    model_id: str,
    revision: str,
    loaded_param_keys: Optional[Set[str]] = None,
    proved_tied_aliases: Optional[Dict[str, Set[str]]] = None,
    loading_info: Optional[Dict[str, Any]] = None,
    loaded_param_shapes: Optional[Dict[str, Tuple[int, ...]]] = None,
) -> Dict[str, Any]:
    if not HAS_TRANSFORMERS:
        return {"mode": "dry_run_mock", "actual_weight_shard_count": 0, "files": {}}
    # Resolve exact local snapshot directory via already-cached config.json (avoids huggingface_hub 1.x
    # IncompleteSnapshotError when non-weight docs like README.md/.gitattributes/LICENSE were not downloaded!)
    cfg_local = Path(hf_hub_download(repo_id=model_id, filename="config.json", revision=revision, local_files_only=True))
    snap_dir = cfg_local.parent
    return verify_and_digest_snapshot_dir(
        snap_dir, model_id, revision, min_shard_bytes=1024,
        loaded_param_keys=loaded_param_keys, proved_tied_aliases=proved_tied_aliases,
        loading_info=loading_info, loaded_param_shapes=loaded_param_shapes,
    )


class TorchScoringBackend:
    """Real GPU BF16/FP16 batched scorer returning full `per_token_logp`, `ans_only_logp`, `terminator_logp`."""

    def __init__(self, spec: Dict[str, Any], device: Any) -> None:
        self.spec = spec
        self.device = device
        mid = spec["model_id"]
        rev = spec["pinned_hf_commit_sha"]
        dtype = torch.bfloat16 if spec["dtype"] == "bfloat16" else torch.float16
        print(f"\n>>> Loading {mid} @ {rev[:12]} ({spec['dtype']}) on {device}...", flush=True)
        self.tok = AutoTokenizer.from_pretrained(mid, revision=rev)
        try:
            loaded_model, loading_info = AutoModelForCausalLM.from_pretrained(
                mid, revision=rev, dtype=dtype, output_loading_info=True
            )
        except TypeError:
            loaded_model, loading_info = AutoModelForCausalLM.from_pretrained(
                mid, revision=rev, torch_dtype=dtype, output_loading_info=True
            )
        self.model = loaded_model.to(device)
        self.model.eval()
        self.delim_ids = self.tok.encode("\n", add_special_tokens=False)

        # Empirically prove storage-sharing tied parameter aliases & exact shapes from live model tensors!
        by_storage: Dict[Tuple[int, Tuple[int, ...], str], List[str]] = {}
        loaded_pkeys: Set[str] = set()
        loaded_pshapes: Dict[str, Tuple[int, ...]] = {}
        for pname, param in self.model.named_parameters(remove_duplicate=False):
            loaded_pkeys.add(pname)
            shp = tuple(int(x) for x in param.shape)
            loaded_pshapes[pname] = shp
            sig = (int(param.data_ptr()), shp, str(param.dtype))
            by_storage.setdefault(sig, []).append(pname)
        proved_tied: Dict[str, Set[str]] = {}
        for pnames in by_storage.values():
            if len(pnames) > 1:
                for pn in pnames:
                    proved_tied[pn] = set(pnames) - {pn}
        self.weight_digests = log_hf_snapshot_weight_digests(
            mid, rev, loaded_param_keys=loaded_pkeys, proved_tied_aliases=proved_tied,
            loading_info=loading_info, loaded_param_shapes=loaded_pshapes,
        )

    def _forward_last_k_logits(self, input_ids: Any, k: int) -> Any:
        """Compute causal logits ONLY on the last `k` positions (eliminates 99% of lm_head VRAM & FLOPs on large vocabs)."""
        try:
            out = self.model(input_ids=input_ids, use_cache=False, logits_to_keep=k)
        except TypeError:
            out = self.model(input_ids=input_ids, use_cache=False)
        logits = out.logits
        if logits.size(1) > k:
            logits = logits[:, -k:, :]
        res = logits.float()
        del out, logits
        return res

    def score_candidates(self, prompt: str, cand_strings: List[str], include_terminator: bool) -> Dict[str, Any]:
        """
        Exact prompt-KV-cached candidate log-prob scorer (~10x faster on L4 & near-zero S_A/S_B BF16 drift):
          1) Computes the causal prompt prefix ONCE (`use_cache=True, logits_to_keep=1`), yielding
             `first_lp` (exact token-0 distribution) and reusable `prompt_pkv` (`DynamicCache`).
          2) Deduplicates identical candidate prefixes `fids[:-1]` grouped by `u_len = len(fids) - 1`
             and scores ONLY the 1..3 candidate tokens against `batch_repeat_interleave`-cloned
             `prompt_pkv` (sub-batch <= 5 to keep Pythia-6.9B MHA cache < 0.55 GB VRAM!).
          3) Falls back cleanly to `_forward_last_k_logits` if a model's cache lacks `batch_repeat_interleave`.
        """
        with torch.inference_mode():
            p_ids = self.tok.encode(prompt, add_special_tokens=False)
            ans_id_list = [self.tok.encode(c, add_special_tokens=False) for c in cand_strings]
            full_cand_ids = [a + self.delim_ids if include_terminator else a for a in ans_id_list]

            p_t = torch.tensor([p_ids], dtype=torch.long, device=self.device)
            prompt_pkv = None
            try:
                p_out = self.model(input_ids=p_t, use_cache=True, logits_to_keep=1)
                first_lp = F.log_softmax(p_out.logits[0, -1, :].float(), dim=-1)
                pkv_cand = getattr(p_out, "past_key_values", None)
                if pkv_cand is not None and hasattr(pkv_cand, "batch_repeat_interleave") and hasattr(pkv_cand, "get_seq_length"):
                    if pkv_cand.get_seq_length() == len(p_ids):
                        prompt_pkv = pkv_cand
                del p_out
            except TypeError:
                first_lp = F.log_softmax(self._forward_last_k_logits(p_t, 1)[0, 0, :], dim=-1)
            del p_t

            ans_lps = [0.0] * len(cand_strings)
            term_lps = [0.0] * len(cand_strings)
            tot_lps = [0.0] * len(cand_strings)
            per_tok_lps: List[List[float]] = [[] for _ in cand_strings]

            by_ulen: Dict[int, Dict[Tuple[int, ...], List[int]]] = {}
            for i, fids in enumerate(full_cand_ids):
                if len(fids) == 1:
                    lp = float(first_lp[fids[0]].item())
                    ans_lps[i] = lp
                    term_lps[i] = 0.0
                    tot_lps[i] = lp
                    per_tok_lps[i] = [lp]
                else:
                    pref_key = tuple(fids[:-1])
                    by_ulen.setdefault(len(pref_key), {}).setdefault(pref_key, []).append(i)

            max_sub_batch = 5
            for u_len, pref_groups in by_ulen.items():
                pref_items = list(pref_groups.items())
                for st in range(0, len(pref_items), max_sub_batch):
                    chunk = pref_items[st : st + max_sub_batch]
                    if prompt_pkv is not None:
                        b_sz = len(chunk)
                        sub_pkv = copy.deepcopy(prompt_pkv)
                        if b_sz > 1:
                            sub_pkv.batch_repeat_interleave(b_sz)
                        cand_t = torch.tensor([list(pk) for pk, _ in chunk], dtype=torch.long, device=self.device)
                        try:
                            c_out = self.model(input_ids=cand_t, past_key_values=sub_pkv, use_cache=True, logits_to_keep=u_len)
                        except TypeError:
                            c_out = self.model(input_ids=cand_t, past_key_values=sub_pkv, use_cache=True)
                        raw_l = c_out.logits
                        if raw_l.size(1) > u_len:
                            raw_l = raw_l[:, -u_len:, :]
                        cand_lprobs = F.log_softmax(raw_l.float(), dim=-1)
                        del cand_t, sub_pkv, c_out, raw_l
                    else:
                        batch_rows = [p_ids + list(pk) for pk, _ in chunk]
                        bt = torch.tensor(batch_rows, dtype=torch.long, device=self.device)
                        cand_logits = self._forward_last_k_logits(bt, u_len)
                        cand_lprobs = F.log_softmax(cand_logits, dim=-1)
                        del bt, cand_logits
                    for row_i, (_pk, orig_idxs) in enumerate(chunk):
                        for orig_i in orig_idxs:
                            a_len = len(ans_id_list[orig_i])
                            fids = full_cand_ids[orig_i]
                            a_sum = 0.0
                            t_sum = 0.0
                            tok_seq = []
                            for off, tid in enumerate(fids):
                                v = float(first_lp[tid].item()) if off == 0 else float(cand_lprobs[row_i, off - 1, tid].item())
                                tok_seq.append(v)
                                if off < a_len:
                                    a_sum += v
                                else:
                                    t_sum += v
                            ans_lps[orig_i] = a_sum
                            term_lps[orig_i] = t_sum
                            tot_lps[orig_i] = a_sum + t_sum
                            per_tok_lps[orig_i] = tok_seq
                    del cand_lprobs
            if prompt_pkv is not None:
                del prompt_pkv

            return {
                "ans_token_ids": ans_id_list,
                "cand_token_ids": full_cand_ids,
                "per_token_logp": per_tok_lps,
                "ans_only_logp": ans_lps,
                "terminator_logp": term_lps,
                "total_logp": tot_lps,
            }

    def greedy_generate(self, prompt: str, max_new_tokens: int = 6) -> str:
        with torch.inference_mode():
            p_ids = self.tok.encode(prompt, add_special_tokens=False)
            inp = torch.tensor([p_ids], dtype=torch.long, device=self.device)
            gen = self.model.generate(
                input_ids=inp,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=self.tok.eos_token_id,
            )
            return self.tok.decode(gen[0, len(p_ids) :].tolist(), skip_special_tokens=True)

    def cleanup(self) -> None:
        del self.model, self.tok
        gc.collect()
        if self.device.type == "cuda":
            torch.cuda.empty_cache()


class MockDryRunTokenizer:
    """Consistent mock BPE tokenizer where `encode(s + '\\n') == encode(s) + encode('\\n')` and `' .'` is context-invariantly 1 token!"""
    vocab_size = 151936
    eos_token_id = 151643

    def encode(self, text: str, add_special_tokens: bool = False) -> List[int]:
        if len(text) == 2 and text[0] == " " and "A" <= text[1] <= "Z":
            return [500 + (ord(text[1]) - ord("A"))]
        out: List[int] = []
        i = 0
        n = len(text)
        while i < n:
            if text[i : i + 2] == " .":
                out.append(600)
                i += 2
            elif text[i] == "\n":
                out.append(198)
                i += 1
            else:
                out.append(ord(text[i]))
                i += 1
        return out


class MockDryRunBackend:
    """Deterministic per-candidate hashed mock backend with EXACT S_A == S_B `ans_only_logp` parity!"""

    def __init__(self, spec: Dict[str, Any]) -> None:
        self.spec = spec
        self.tok = MockDryRunTokenizer()
        self.delim_ids = self.tok.encode("\n")
        self.weight_digests = {"mode": "dry_run_mock", "pinned_revision": spec["pinned_hf_commit_sha"], "actual_weight_shard_count": 0, "files": {}}

    def _det_float(self, key: str, lo: float, hi: float) -> float:
        u = int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:12], 16) / float(16**12)
        return lo + (hi - lo) * u

    def score_candidates(self, prompt: str, cand_strings: List[str], include_terminator: bool) -> Dict[str, Any]:
        ans_id_list = [self.tok.encode(c) for c in cand_strings]
        full_cand_ids = [a + self.delim_ids if include_terminator else a for a in ans_id_list]
        ans_lps, term_lps, tot_lps, per_tok_lps = [], [], [], []
        for c_str, a_ids in zip(cand_strings, ans_id_list):
            # Per-token logp depends ONLY on (model_id, prompt, cand_str, tok_pos) -> BIT-IDENTICAL S_A vs S_B!
            toks_lp = [self._det_float(f"A|{self.spec['model_id']}|{prompt}|{c_str}|{j}", -1.8, -0.4) for j in range(len(a_ids))]
            a_sum = sum(toks_lp)
            if include_terminator:
                t_val = self._det_float(f"T|{self.spec['model_id']}|{prompt}|{c_str}", -0.4, -0.05)
                toks_lp = toks_lp + [t_val]
            else:
                t_val = 0.0
            ans_lps.append(a_sum)
            term_lps.append(t_val)
            tot_lps.append(a_sum + t_val)
            per_tok_lps.append(toks_lp)
        return {
            "ans_token_ids": ans_id_list,
            "cand_token_ids": full_cand_ids,
            "per_token_logp": per_tok_lps,
            "ans_only_logp": ans_lps,
            "terminator_logp": term_lps,
            "total_logp": tot_lps,
        }

    def greedy_generate(self, prompt: str, max_new_tokens: int = 6) -> str:
        return " 11\n" if "integer" in prompt else " YES\n"

    def cleanup(self) -> None:
        pass


# =============================================================================
# 7. Per-Model Evaluation (Part 1 S_A/S_B Parity + Part 2 Leak-Free 160 Graphs)
# =============================================================================
def run_model_evaluation(
    spec: Dict[str, Any],
    orig_graphs: List[Dict[str, Any]],
    orig_reps: Dict[str, Dict[str, str]],
    p2_graphs: List[Dict[str, Any]],
    ledger_fh: Any,
    dry_run: bool,
    device: Any,
    clock: Optional[BudgetClock] = None,
) -> Dict[str, Any]:
    if clock is not None:
        clock.check(f"model_load_{spec['model_id']}")
    t0 = time.perf_counter()
    mid = spec["model_id"]
    rev = spec["pinned_hf_commit_sha"]
    backend = MockDryRunBackend(spec) if dry_run else TorchScoringBackend(spec, device)
    try:
        return _run_model_evaluation_body(spec, backend, orig_graphs, orig_reps, p2_graphs, ledger_fh, dry_run, clock, t0)
    finally:
        backend.cleanup()


def _run_model_evaluation_body(
    spec: Dict[str, Any],
    backend: Any,
    orig_graphs: List[Dict[str, Any]],
    orig_reps: Dict[str, Dict[str, str]],
    p2_graphs: List[Dict[str, Any]],
    ledger_fh: Any,
    dry_run: bool,
    clock: Optional[BudgetClock],
    t0: float,
) -> Dict[str, Any]:
    mid = spec["model_id"]
    rev = spec["pinned_hf_commit_sha"]
    tok_unit = run_tokenizer_prefix_unit_test(backend.tok, mid)

    # -------------------------------------------------------------------------
    # PART 1: Original 40 Graphs (10 cal / 30 heldout) — S_A, S_B, S_C, S_D
    # -------------------------------------------------------------------------
    p1_arms = ["C0_zero_context_null", "C1_tier0_compact", "C3_iie_tier1_logic_graph", "C4_iie_tier1_plus_t2_trace"]
    cal_g1, held_g1 = orig_graphs[:10], orig_graphs[10:]
    joiner = spec["hist_part1_joiner"]

    def make_p1_prompt(ctx: str, question: str) -> str:
        return f"{ctx}{joiner}Question: {question}\nAnswer:" if ctx else f"Question: {question}\nAnswer:"

    def make_sc_prompt_and_map(ctx: str, q: Dict[str, Any]) -> Tuple[str, List[str], int, Dict[str, str]]:
        q_rng = random.Random(int(hashlib.sha256(f"SC_{q['qid']}".encode()).hexdigest()[:8], 16))
        if q["answer_type"] == "int":
            codes = list(CODE_POOL_INT)
            q_rng.shuffle(codes)
            legend = ", ".join(f"{i}={codes[i].strip()}" for i in range(13))
            q_txt = f"{q['question']} Reply ONLY with the code letter from [{legend}]."
            return make_p1_prompt(ctx, q_txt), codes, int(q["answer"]), {codes[i]: str(i) for i in range(13)}
        codes = list(CODE_POOL_YN)
        q_rng.shuffle(codes)
        legend = f"YES={codes[0].strip()}, NO={codes[1].strip()}"
        q_txt = f"{q['question']} Reply ONLY with the code letter from [{legend}]."
        return make_p1_prompt(ctx, q_txt), codes, (0 if q["answer"] == "YES" else 1), {codes[0]: "YES", codes[1]: "NO"}

    part1_results: Dict[str, Any] = {}
    sa_held_cache: Dict[Tuple[str, str], Dict[str, Any]] = {}
    sa_sb_max_ans_diff = 0.0
    sa_sb_abs_diffs: List[float] = []

    for proto in ("S_A_unterminated", "S_B_terminated_nl", "S_C_single_token_codes"):
        inc_term = proto != "S_A_unterminated"
        proto_arms: Dict[str, Any] = {}
        for arm in p1_arms:
            if clock is not None:
                clock.check(f"{mid}_part1_{proto}_{arm}")
            def score_p1_split(glist: List[Dict[str, Any]], split_tag: str) -> List[Dict[str, Any]]:
                nonlocal sa_sb_max_ans_diff
                rows = []
                for g in glist:
                    ctx = orig_reps[g["graph_id"]][arm]
                    for q in g["heldout_queries"]:
                        if clock is not None:
                            clock.check(f"{mid}_part1_{proto}_{arm}_{split_tag}_{q['qid']}")
                        tq0 = time.perf_counter()
                        if proto == "S_C_single_token_codes":
                            prompt, cands, gt_idx, code_to_raw = make_sc_prompt_and_map(ctx, q)
                        else:
                            prompt = make_p1_prompt(ctx, q["question"])
                            cands = [f" {i}" for i in range(13)] if q["answer_type"] == "int" else [" YES", " NO"]
                            gt_idx = int(q["answer"]) if q["answer_type"] == "int" else (0 if q["answer"] == "YES" else 1)
                            code_to_raw = {c: c.strip() for c in cands}
                        sc = backend.score_candidates(prompt, cands, include_terminator=inc_term)
                        row = {
                            "split": split_tag,
                            "qid": q["qid"],
                            "graph_id": g["graph_id"],
                            "answer_type": q["answer_type"],
                            "gt_raw": str(q["answer"]),
                            "gt_idx": gt_idx,
                            "cands": cands,
                            "code_to_raw": code_to_raw,
                            "cand_scores": sc["total_logp"],
                            "sc": sc,
                            "elapsed_ms": round((time.perf_counter() - tq0) * 1000.0, 2),
                        }
                        if split_tag == "heldout":
                            if proto == "S_A_unterminated":
                                sa_held_cache[(arm, q["qid"])] = sc
                            elif proto == "S_B_terminated_nl":
                                sa_sc = sa_held_cache[(arm, q["qid"])]
                                # P1-05-01 HARD PARITY ASSERTION: identical answer token IDs & bounded ans_only_logp diff!
                                assert sa_sc["ans_token_ids"] == sc["ans_token_ids"], f"S_A vs S_B ans token IDs diverged on {q['qid']}"
                                diffs_q = [abs(a - b) for a, b in zip(sa_sc["ans_only_logp"], sc["ans_only_logp"])]
                                m_d = max(diffs_q)
                                sa_sb_max_ans_diff = max(sa_sb_max_ans_diff, m_d)
                                sa_sb_abs_diffs.extend(diffs_q)
                                tol = 1e-12 if dry_run else 0.50  # exact 0.0 in dry-run; generous GPU BF16 GEMM tolerance (with prompt KV cache, observed diff is ~1e-3..1e-2)
                                assert m_d <= tol, f"P1-05-01 S_A vs S_B ans_only_logp diverged by {m_d} on {mid} {q['qid']}"
                        rows.append(row)
                return rows

            cal_r = score_p1_split(cal_g1, "cal")
            held_r = score_p1_split(held_g1, "heldout")
            best_tau, cal_nll = fit_temperature_bits(cal_r)
            cal_ub, cal_cb, cal_pi, _, _ = eval_with_tau(cal_r, best_tau)
            uncal_b, cal_b, pred_idxs, hist_clip_b, n_clipped = eval_with_tau(held_r, best_tau)
            pred_raws = [r["code_to_raw"][r["cands"][pi]] for r, pi in zip(held_r, pred_idxs)]

            # Write BOTH cal and heldout rows to full ledger (with per_token_logp & sc_code_map!)
            for split_rows, ubs, cbs, pis in ((cal_r, cal_ub, cal_cb, cal_pi), (held_r, uncal_b, cal_b, pred_idxs)):
                for r, ub, cb, pi in zip(split_rows, ubs, cbs, pis):
                    pr = r["code_to_raw"][r["cands"][pi]]
                    rec = {
                        "model_id": mid,
                        "hf_commit_sha": rev,
                        "part": "Part1_orig40",
                        "split": r["split"],
                        "protocol": proto,
                        "arm": arm,
                        "qid": r["qid"],
                        "graph_id": r["graph_id"],
                        "query_type": r["answer_type"],
                        "gt": r["gt_raw"],
                        "candidate_token_ids": r["sc"]["cand_token_ids"],
                        "per_token_logp": [[round(x, 5) for x in tl] for tl in r["sc"]["per_token_logp"]],
                        "ans_only_logp": [round(x, 5) for x in r["sc"]["ans_only_logp"]],
                        "terminator_logp": [round(x, 5) for x in r["sc"]["terminator_logp"]],
                        "total_logp": [round(x, 5) for x in r["sc"]["total_logp"]],
                        "cal_tau": best_tau,
                        "uncal_nll_bits": round(ub, 6),
                        "cal_nll_bits": round(cb, 6),
                        "pred": pr,
                        "correct": pr == r["gt_raw"],
                        "elapsed_ms": r["elapsed_ms"],
                    }
                    if proto == "S_C_single_token_codes":
                        rec["sc_code_map"] = r["code_to_raw"]
                    ledger_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

            int_cm = digit_confusion_summary(held_r, pred_raws)
            yn_ok = sum(int(pr == r["gt_raw"]) for r, pr in zip(held_r, pred_raws) if r["answer_type"] == "yesno")
            yn_n = sum(int(r["answer_type"] == "yesno") for r in held_r)
            proto_arms[arm] = {
                "best_tau": best_tau,
                "cal_nll_bits": cal_nll,
                "heldout_cal_nll_bits_exact_lse_mean": round(statistics.fmean(cal_b), 6),
                "heldout_uncal_nll_bits_exact_lse_mean": round(statistics.fmean(uncal_b), 6),
                "heldout_hist_clipped_nll_bits_mean": round(statistics.fmean(hist_clip_b), 6),
                "heldout_hist_clipped_count": n_clipped,
                "heldout_acc_all": round(sum(int(pr == r["gt_raw"]) for r, pr in zip(held_r, pred_raws)) / len(held_r), 6),
                "yesno_k": yn_ok,
                "yesno_n": yn_n,
                "yesno_acc": round(yn_ok / max(1, yn_n), 6),
                "int_digit_breakdown": int_cm,
            }
        part1_results[proto] = proto_arms

    # S_D: Free greedy generation + strict grammar parser (with per-arm & per-query BudgetClock!)
    sd_arms: Dict[str, Any] = {}
    for arm in p1_arms:
        if clock is not None:
            clock.check(f"{mid}_part1_S_D_{arm}_start")
        sd_rows, sd_preds = [], []
        parse_ok = yn_ok = yn_n = 0
        for g in held_g1:
            ctx = orig_reps[g["graph_id"]][arm]
            for q in g["heldout_queries"]:
                if clock is not None:
                    clock.check(f"{mid}_part1_S_D_{arm}_{q['qid']}")
                tq0 = time.perf_counter()
                gen_txt = backend.greedy_generate(make_p1_prompt(ctx, q["question"]), max_new_tokens=6)
                parsed = parse_free_generation(gen_txt, q["answer_type"])
                gt_s = str(q["answer"])
                parse_ok += int(parsed is not None)
                if q["answer_type"] == "yesno":
                    yn_n += 1
                    yn_ok += int(parsed == gt_s)
                sd_rows.append({"qid": q["qid"], "graph_id": g["graph_id"], "answer_type": q["answer_type"], "gt_raw": gt_s})
                sd_preds.append(parsed)
                ledger_fh.write(json.dumps({
                    "model_id": mid,
                    "hf_commit_sha": rev,
                    "part": "Part1_orig40",
                    "split": "heldout",
                    "protocol": "S_D_free_greedy",
                    "arm": arm,
                    "qid": q["qid"],
                    "graph_id": g["graph_id"],
                    "query_type": q["answer_type"],
                    "gt": gt_s,
                    "gen_text": gen_txt,
                    "pred": parsed,
                    "correct": parsed == gt_s,
                    "elapsed_ms": round((time.perf_counter() - tq0) * 1000.0, 2),
                }, ensure_ascii=False) + "\n")
        sd_arms[arm] = {
            "parse_ok_k": parse_ok,
            "parse_ok_n": len(sd_rows),
            "parse_ok_rate": round(parse_ok / len(sd_rows), 6),
            "yesno_k": yn_ok,
            "yesno_n": yn_n,
            "yesno_acc": round(yn_ok / max(1, yn_n), 6),
            "int_digit_breakdown": digit_confusion_summary(sd_rows, sd_preds),
        }
    part1_results["S_D_free_greedy"] = sd_arms

    # Explicit Historical Replication Gate Status (fixes P1-05-01!)
    sa_c4_k = part1_results["S_A_unterminated"]["C4_iie_tier1_plus_t2_trace"]["int_digit_breakdown"]["int_k_all"]
    delta_k = sa_c4_k - spec["hist_c4_int_k"]
    within_tol = abs(delta_k) <= 2
    hist_status = "DRY_RUN_MOCK" if dry_run else ("REPLICATION_MATCH" if within_tol else "HISTORICAL_REPLICATION_FAILURE")
    hist_verif = {
        "expected_hist_c4_int_k": spec["hist_c4_int_k"],
        "expected_hist_c4_int_n": spec["hist_c4_int_n"],
        "observed_sa_c4_int_k": sa_c4_k,
        "delta_k": delta_k,
        "exact_match_historical": (sa_c4_k == spec["hist_c4_int_k"]),
        "within_fp_tie_tolerance_le2": within_tol,
        "historical_replication_status": hist_status,
        "evidence_grade": "CONFIRMATORY_ELIGIBLE" if (within_tol or dry_run) else "EXPLORATORY_PENDING_INVESTIGATION",
        "sa_vs_sb_ans_only_max_abs_diff": round(sa_sb_max_ans_diff, 8),
        "sa_vs_sb_ans_only_mean_abs_diff": round(statistics.fmean(sa_sb_abs_diffs), 8),
        "sa_vs_sb_paired_queries_checked": len(sa_held_cache),
    }

    # -------------------------------------------------------------------------
    # PART 2: Disjoint 160-Graph Benchmark v2 (40 Cal / 120 Held-Out, S_B!)
    # -------------------------------------------------------------------------
    p2_arms = [
        "C0_empty",
        "C1_compact",
        "C3_struct_no_ans",
        "C4_new_leak_free",
        "C4_old_answer_readable_upper_bound",
        "C_filler_equal_len_control",
    ]
    cal_g2 = [g for g in p2_graphs if g["split"] == "cal"]
    held_g2 = [g for g in p2_graphs if g["split"] == "heldout"]

    p2_arm_summary: Dict[str, Any] = {}
    graph_nll_by_arm_qtype: Dict[str, Dict[str, List[float]]] = {a: {"int": [], "yesno": []} for a in p2_arms}
    depth_nll_by_arm: Dict[str, Dict[str, List[float]]] = {a: {"depth1_n2": [], "depth2_n3": [], "depth3_n4": []} for a in p2_arms}
    filler_audit_counts = {
        "n_cal_checked": 0,
        "n_heldout_checked": 0,
        "n_exact_zero_diff": 0,
        "n_c1_already_longer_than_c4new": 0,
        "max_abs_tok_diff_when_c1_le_c4new": 0,
        "max_abs_tok_diff_all": 0,
        "by_qtype": {
            "int": {"n_cal_unmatched": 0, "n_heldout_unmatched": 0, "max_abs_tok_diff": 0, "heldout_tok_diffs": []},
            "yesno": {"n_cal_unmatched": 0, "n_heldout_unmatched": 0, "max_abs_tok_diff": 0, "heldout_tok_diffs": []},
        },
    }
    filler_graph_all_matched: Dict[str, Dict[str, bool]] = {
        "int": {g["graph_id"]: True for g in held_g2},
        "yesno": {g["graph_id"]: True for g in held_g2},
    }

    for arm in p2_arms:
        p2_arm_summary[arm] = {}
        for qtype in ("int", "yesno"):
            if clock is not None:
                clock.check(f"{mid}_part2_{arm}_{qtype}")
            def score_p2_split(glist: List[Dict[str, Any]], split_tag: str) -> List[Dict[str, Any]]:
                rows = []
                for g in glist:
                    for q in g["queries"]:
                        if q["answer_type"] != qtype:
                            continue
                        if clock is not None:
                            clock.check(f"{mid}_part2_{arm}_{qtype}_{split_tag}_{q['qid']}")
                        tq0 = time.perf_counter()
                        ctxs = build_part2_query_contexts(g, q, tok=backend.tok)
                        ctx = ctxs[arm]
                        prompt = f"{ctx}\n\nQuestion: {q['question']}\nAnswer:" if ctx else f"Question: {q['question']}\nAnswer:"
                        filler_meta: Optional[Dict[str, Any]] = None
                        if arm == "C_filler_equal_len_control":
                            p_c1 = f"{ctxs['C1_compact']}\n\nQuestion: {q['question']}\nAnswer:"
                            p_c4 = f"{ctxs['C4_new_leak_free']}\n\nQuestion: {q['question']}\nAnswer:"
                            l_c1 = len(backend.tok.encode(p_c1, add_special_tokens=False))
                            l_c4 = len(backend.tok.encode(p_c4, add_special_tokens=False))
                            l_fil = len(backend.tok.encode(prompt, add_special_tokens=False))
                            signed_d = l_fil - l_c4
                            d_tok = abs(signed_d)
                            q_stat = filler_audit_counts["by_qtype"][qtype]
                            q_stat["max_abs_tok_diff"] = max(q_stat["max_abs_tok_diff"], d_tok)
                            if split_tag == "cal":
                                filler_audit_counts["n_cal_checked"] += 1
                                if d_tok > 0:
                                    q_stat["n_cal_unmatched"] += 1
                            else:
                                filler_audit_counts["n_heldout_checked"] += 1
                                q_stat["heldout_tok_diffs"].append(signed_d)
                                if d_tok > 0:
                                    q_stat["n_heldout_unmatched"] += 1
                                    filler_graph_all_matched[qtype][g["graph_id"]] = False
                            filler_audit_counts["max_abs_tok_diff_all"] = max(filler_audit_counts["max_abs_tok_diff_all"], d_tok)
                            if l_c1 > l_c4:
                                filler_audit_counts["n_c1_already_longer_than_c4new"] += 1
                            else:
                                filler_audit_counts["max_abs_tok_diff_when_c1_le_c4new"] = max(
                                    filler_audit_counts["max_abs_tok_diff_when_c1_le_c4new"], d_tok
                                )
                                assert d_tok == 0, f"P2-05-05 FULL-PROMPT FILLER MISMATCH on {mid} {q['qid']}: fil={l_fil} vs c4={l_c4}"
                            if d_tok == 0:
                                filler_audit_counts["n_exact_zero_diff"] += 1
                            filler_meta = {
                                "filler_tok_diff_fil_minus_c4": signed_d,
                                "filler_exact_len_matched": (d_tok == 0),
                                "filler_c1_longer_than_c4": (l_c1 > l_c4),
                            }
                        cands = [f" {i}" for i in range(13)] if qtype == "int" else [" YES", " NO"]
                        gt_idx = int(q["answer"]) if qtype == "int" else (0 if q["answer"] == "YES" else 1)
                        sc = backend.score_candidates(prompt, cands, include_terminator=True)
                        rows.append({
                            "split": split_tag,
                            "qid": q["qid"],
                            "graph_id": g["graph_id"],
                            "answer_type": qtype,
                            "target_idx": q.get("target_idx"),
                            "gt_raw": str(q["answer"]),
                            "gt_idx": gt_idx,
                            "cands": cands,
                            "cand_scores": sc["total_logp"],
                            "sc": sc,
                            "filler_meta": filler_meta,
                            "elapsed_ms": round((time.perf_counter() - tq0) * 1000.0, 2),
                        })
                return rows

            cal_r = score_p2_split(cal_g2, "cal")
            held_r = score_p2_split(held_g2, "heldout")
            best_tau, cal_nll = fit_temperature_bits(cal_r)
            cal_ub, cal_cb, cal_pi, _, _ = eval_with_tau(cal_r, best_tau)
            uncal_b, cal_b, pred_idxs, _, _ = eval_with_tau(held_r, best_tau)
            pred_raws = [r["cands"][pi].strip() for r, pi in zip(held_r, pred_idxs)]

            by_gid: Dict[str, List[float]] = {}
            by_gid_depth: Dict[str, Dict[int, float]] = {}
            for split_rows, ubs, cbs, pis in ((cal_r, cal_ub, cal_cb, cal_pi), (held_r, uncal_b, cal_b, pred_idxs)):
                for r, ub, cb, pi in zip(split_rows, ubs, cbs, pis):
                    pr = r["cands"][pi].strip()
                    if r["split"] == "heldout":
                        by_gid.setdefault(r["graph_id"], []).append(cb)
                        if qtype == "int" and r["target_idx"] is not None:
                            by_gid_depth.setdefault(r["graph_id"], {})[int(r["target_idx"])] = cb
                    led_rec = {
                        "model_id": mid,
                        "hf_commit_sha": rev,
                        "part": "Part2_new160_v2",
                        "split": r["split"],
                        "protocol": "S_B_terminated_nl",
                        "arm": arm,
                        "qid": r["qid"],
                        "graph_id": r["graph_id"],
                        "query_type": qtype,
                        "target_idx": r["target_idx"],
                        "gt": r["gt_raw"],
                        "candidate_token_ids": r["sc"]["cand_token_ids"],
                        "per_token_logp": [[round(x, 5) for x in tl] for tl in r["sc"]["per_token_logp"]],
                        "ans_only_logp": [round(x, 5) for x in r["sc"]["ans_only_logp"]],
                        "terminator_logp": [round(x, 5) for x in r["sc"]["terminator_logp"]],
                        "total_logp": [round(x, 5) for x in r["sc"]["total_logp"]],
                        "cal_tau": best_tau,
                        "uncal_nll_bits": round(ub, 6),
                        "cal_nll_bits": round(cb, 6),
                        "pred": pr,
                        "correct": pr == r["gt_raw"],
                        "elapsed_ms": r["elapsed_ms"],
                    }
                    if r.get("filler_meta") is not None:
                        led_rec.update(r["filler_meta"])
                    ledger_fh.write(json.dumps(led_rec, ensure_ascii=False) + "\n")

            g_means = [statistics.fmean(by_gid[g["graph_id"]]) for g in held_g2]
            graph_nll_by_arm_qtype[arm][qtype] = g_means
            if qtype == "int":
                depth_nll_by_arm[arm]["depth1_n2"] = [by_gid_depth[g["graph_id"]][2] for g in held_g2]
                depth_nll_by_arm[arm]["depth2_n3"] = [by_gid_depth[g["graph_id"]][3] for g in held_g2]
                depth_nll_by_arm[arm]["depth3_n4"] = [by_gid_depth[g["graph_id"]][4] for g in held_g2]

            entry: Dict[str, Any] = {
                "best_tau": best_tau,
                "cal_nll_bits": cal_nll,
                "n_heldout_graphs": len(g_means),
                "n_heldout_queries": len(held_r),
                "graph_level_cal_nll_mean_bits": round(statistics.fmean(g_means), 6),
                "query_level_acc": round(sum(int(pr == r["gt_raw"]) for r, pr in zip(held_r, pred_raws)) / len(held_r), 6),
            }
            if qtype == "int":
                entry["int_digit_breakdown"] = digit_confusion_summary(held_r, pred_raws)
            p2_arm_summary[arm][qtype] = entry

    p2_contrasts: Dict[str, Any] = {}
    for qtype in ("int", "yesno"):
        c1 = graph_nll_by_arm_qtype["C1_compact"][qtype]
        c3 = graph_nll_by_arm_qtype["C3_struct_no_ans"][qtype]
        c4n = graph_nll_by_arm_qtype["C4_new_leak_free"][qtype]
        c4o = graph_nll_by_arm_qtype["C4_old_answer_readable_upper_bound"][qtype]
        cfil = graph_nll_by_arm_qtype["C_filler_equal_len_control"][qtype]
        q_fstat = filler_audit_counts["by_qtype"][qtype]
        g_flags = [filler_graph_all_matched[qtype][g["graph_id"]] for g in held_g2]
        p2_contrasts[qtype] = {
            "PRIMARY_C4_new_minus_C1": graph_level_paired_stats([a - b for a, b in zip(c4n, c1)], seed=STATS_SEED),
            "C4_new_minus_C_filler": build_equal_len_filler_contrast(
                c4n, cfil, g_flags,
                n_cal_unmatched=q_fstat["n_cal_unmatched"],
                n_held_unmatched=q_fstat["n_heldout_unmatched"],
                max_abs_tok_diff=q_fstat["max_abs_tok_diff"],
                tok_diffs_held=q_fstat["heldout_tok_diffs"],
                seed=STATS_SEED + 1,
            ),
            "C3_minus_C1": graph_level_paired_stats([a - b for a, b in zip(c3, c1)], seed=STATS_SEED + 2),
            "CEILING_C4_old_minus_C1": graph_level_paired_stats([a - b for a, b in zip(c4o, c1)], seed=STATS_SEED + 3),
        }
    p2_contrasts["int_depth_stratified_C4_new_minus_C1"] = {
        dk: graph_level_paired_stats(
            [a - b for a, b in zip(depth_nll_by_arm["C4_new_leak_free"][dk], depth_nll_by_arm["C1_compact"][dk])],
            seed=STATS_SEED + 10 + di,
        )
        for di, dk in enumerate(("depth1_n2", "depth2_n3", "depth3_n4"))
    }
    filler_audit_clean = {
        k: v for k, v in filler_audit_counts.items() if k != "by_qtype"
    }
    filler_audit_clean["by_qtype"] = {
        qt: {k: v for k, v in filler_audit_counts["by_qtype"][qt].items() if k != "heldout_tok_diffs"}
        for qt in ("int", "yesno")
    }
    p2_contrasts["filler_full_prompt_token_audit"] = filler_audit_clean
    p2_contrasts["filler_tokenizer_match_max_abs_tok_diff"] = filler_audit_counts["max_abs_tok_diff_all"]

    elapsed = round(time.perf_counter() - t0, 1)
    digests = backend.weight_digests

    print(
        f"  ==> {mid:32s} | Part1 S_A={sa_c4_k:2d}/90 (hist={spec['hist_c4_int_k']:2d}, {hist_status}) "
        f"| S_A/S_B diff={sa_sb_max_ans_diff:.2e} | filler_max_d={filler_audit_counts['max_abs_tok_diff_all']} "
        f"| Part2 C4new-C1 arith={p2_contrasts['int']['PRIMARY_C4_new_minus_C1']['mean_bits']:+.4f}b "
        f"edge={p2_contrasts['yesno']['PRIMARY_C4_new_minus_C1']['mean_bits']:+.4f}b | {elapsed}s",
        flush=True,
    )
    return {
        "model_id": mid,
        "family": spec["family"],
        "pinned_hf_commit_sha": rev,
        "dtype": spec["dtype"],
        "elapsed_sec": elapsed,
        "weight_digests": digests,
        "tokenizer_prefix_unit_test": tok_unit,
        "part1_historical_sa_verification": hist_verif,
        "part1_orig40_protocols": part1_results,
        "part2_new160_arms": p2_arm_summary,
        "part2_new160_graph_level_contrasts": p2_contrasts,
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
    manifest_name: str = "p2_5_e1_f1_manifest.json",
    pack_tar: bool = True,
) -> Path:
    files_meta: Dict[str, Any] = {}
    for fp in sorted(out_dir.rglob("*")):
        if fp.is_file() and fp.name != manifest_name and (not fp.name.endswith(".tmp")):
            rel = fp.relative_to(out_dir).as_posix()
            files_meta[rel] = {"bytes": fp.stat().st_size, "sha256": sha256_file_stream(fp)}
    manifest = {
        "manifest_id": "OAIF_v2_2_P2_5_E1_F1_Outputs_Manifest",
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
        tsha = sha256_file_stream(tar_p)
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
    """Phase 1 of Two-Phase Atomic Publish: stages summary, manifest & tar strictly off final paths."""
    summary_bytes = (json.dumps(summary_obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    files_meta: Dict[str, Any] = {}
    disk_files: List[Tuple[str, Path]] = []
    for fp in sorted(out_dir.rglob("*")):
        if fp.is_file() and fp.name not in (summary_name, manifest_name) and (not fp.name.endswith(".tmp")):
            rel = fp.relative_to(out_dir).as_posix()
            files_meta[rel] = {"bytes": fp.stat().st_size, "sha256": sha256_file_stream(fp)}
            disk_files.append((rel, fp))
    files_meta[summary_name] = {"bytes": len(summary_bytes), "sha256": hashlib.sha256(summary_bytes).hexdigest()}
    files_meta = dict(sorted(files_meta.items()))

    manifest = {
        "manifest_id": "OAIF_v2_2_P2_5_E1_F1_Outputs_Manifest",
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
    return tar_staging, sha256_file_stream(tar_staging), summary_bytes, manifest_bytes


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
    """P1-COMMON-01 Zero-TOCTOU Pre-Fsync 4-Gate Hard-Cap Finalizer (v6) with `.commit.json` + `.published.json` proof."""
    manifest_name = "p2_5_e1_f1_manifest.json"
    summary_name = summary_path.name
    mpath = out_dir / manifest_name
    tar_p = Path(tar_out) if (tar_out and (not dry_run)) else (out_dir / "p2_5_e1_f1_outputs.tar.gz")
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

            # Gate 2: AFTER commit_tmp fsync AND BEFORE ANY os.replace!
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

            # Gate 3: Post-replace deadline check BEFORE staging `.published.json`!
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
    expected_models_target: int = EXPECTED_MODELS_TARGET,
    expected_cohort_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Full notebook-equivalent P2-5 v7.5 archive verification: commit receipt, publish proof, external clock/mtime ceiling, sidecar SHA, unique tar members, inner/outer manifest parity & unique pre-registered cohort per-model partials."""
    exp_cohort = list(EXPECTED_COHORT_IDS) if expected_cohort_ids is None else list(expected_cohort_ids)
    assert len(exp_cohort) == expected_models_target, f"expected_cohort_ids length {len(exp_cohort)} != {expected_models_target}"
    for fp in (tar_path, sidecar_path, mpath, commit_path, publish_path):
        assert fp.is_file(), f"Missing required verification artifact: {fp.name}"
        assert fp.stat().st_mtime >= run_start_ts, f"Stale artifact: {fp.name}"

    exp_tar_sha = sidecar_path.read_text(encoding="utf-8").strip().split()[0].lower()
    assert re.fullmatch(r"[0-9a-f]{64}", exp_tar_sha), f"Invalid sidecar SHA-256: {exp_tar_sha}"
    act_tar_sha = sha256_file_stream(tar_path).lower()
    assert act_tar_sha == exp_tar_sha, f"Tarball SHA mismatch: {act_tar_sha} != {exp_tar_sha}"

    outer_m_bytes = mpath.read_bytes()
    m_outer = json.loads(outer_m_bytes.decode("utf-8"))
    files_map = m_outer.get("files")
    assert isinstance(files_map, dict) and len(files_map) > 0, "Empty or invalid manifest files map!"
    assert int(m_outer.get("file_count", -1)) == len(files_map), "Manifest file_count mismatch!"
    for req_core in ("p2_5_e1_f1_summary.json", "p2_5_per_query_ledger_full.jsonl"):
        assert req_core in files_map, f"Missing required core member in manifest: {req_core}"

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
        capture_set = {"p2_5_e1_f1_summary.json", "p2_5_progress_checkpoint.json"}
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

    sum_bytes = in_tar_payloads["p2_5_e1_f1_summary.json"]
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

    n_target = s.get("models_target")
    n_mod = s.get("models_completed")
    models_list = s.get("models", [])
    assert type(n_target) is int and n_target == expected_models_target, f"models_target={n_target!r} != {expected_models_target}"
    assert type(n_mod) is int and 0 <= n_mod <= expected_models_target and len(models_list) == n_mod, (
        f"Invalid models_completed={n_mod!r} vs len(models)={len(models_list)}"
    )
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
        assert n_mod == expected_models_target, "completed_all=True with incomplete model cohort!"
    if n_mod > 0:
        assert "p2_5_progress_checkpoint.json" in files_map, "Missing p2_5_progress_checkpoint.json!"
        prog = json.loads(in_tar_payloads["p2_5_progress_checkpoint.json"].decode("utf-8"))
        model_ids = [str(m["model_id"]) for m in models_list]
        assert len(model_ids) == len(set(model_ids)) == n_mod, "Duplicate model_id entries in summary!"
        assert model_ids == exp_cohort[:n_mod], f"Completed models do not match pre-registered cohort prefix: {model_ids}"
        assert prog.get("completed_models") == model_ids, "Progress checkpoint model list mismatch!"
        seen_pm: Set[str] = set()
        for m_idx, mid in enumerate(model_ids):
            slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", mid)
            rel_pm = f"p2_5_partial_model_{m_idx:02d}_{slug}.json"
            assert rel_pm in files_map, f"Missing contractual per-model partial artifact: {rel_pm}"
            seen_pm.add(rel_pm)
        assert len(seen_pm) == n_mod

    return {"tar_sha256": act_tar_sha, "verified_files": len(files_map), "completed_all": s.get("completed_all")}


def main() -> int:
    parser = argparse.ArgumentParser(description="OAIF v2.2 Phase 2 (P2-5 v7.5): E1/F-1 10-Model Delimiter & Leak-Free C4-new")
    parser.add_argument("--out-dir", default="/content/p2_5_e1_f1_outputs")
    parser.add_argument("--tar-out", default="/content/p2_5_e1_f1_outputs.tar.gz")
    parser.add_argument("--family", choices=("all", "Qwen2.5", "Pythia"), default="all", help="Pre-locked independent Holm family slice to evaluate")
    parser.add_argument("--max-wall-sec", type=float, default=8400.0, help="Hard monotonic wall-clock budget cap (~2.33h <= 16 CU on L4)")
    parser.add_argument("--reserve-sec", type=float, default=120.0, help="Reserved packaging tail inside max-wall-sec")
    parser.add_argument("--allow-non-l4", action="store_true", help="Allow non-L4 CUDA GPU in formal mode")
    parser.add_argument("--dry-run", action="store_true", help="Fast local self-test + Astra Pass 1+2 regression assertions")
    args, _ = parser.parse_known_args()

    active_cohort_specs, stop_reason_ok = get_active_cohort_specs(args.family)
    clock = BudgetClock(max_wall_sec=args.max_wall_sec, reserve_sec=args.reserve_sec, enabled=(not args.dry_run))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if (HAS_TORCH and torch.cuda.is_available()) else "cpu") if HAS_TORCH else "CPU_MOCK"
    gpu_name = torch.cuda.get_device_name(0) if (HAS_TORCH and torch.cuda.is_available()) else "CPU"
    bf16_hw_ok = check_native_bf16_hardware()

    # P1-COMMON-01: Formal hardware & dependency gate (exact \bL4\b + hardware non-emulated BF16!)
    if not args.dry_run:
        assert HAS_TORCH and torch.cuda.is_available(), "FORMAL_GATE_FAIL: CUDA GPU required for formal P2-5!"
        assert HAS_TRANSFORMERS, "FORMAL_GATE_FAIL: transformers & huggingface_hub required!"
        assert bf16_hw_ok, f"FORMAL_GATE_FAIL: Native hardware BF16 (SM >= 8.0, non-emulated) required ({gpu_name})!"
        if (not args.allow_non_l4) and (not is_exact_l4_gpu(gpu_name)):
            raise RuntimeError(f"FORMAL_GATE_FAIL: Expected exact NVIDIA L4 GPU, got '{gpu_name}' (pass --allow-non-l4 to override).")

    env_versions = {
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "torch": TORCH_VER,
        "transformers": TRANSFORMERS_VER,
        "huggingface_hub": HF_HUB_VER,
        "gpu_name": gpu_name,
        "bf16_hardware_native": bf16_hw_ok,
    }
    print(f"Environment: {env_versions} | family={args.family} ({len(active_cohort_specs)} models) | max_wall_sec={args.max_wall_sec} (reserve={clock.reserve_sec}s) | dry_run={args.dry_run}", flush=True)

    # Run ALL Astra Pass 1 + Pass 2 regression self-tests upfront!
    reg_tests = run_p2_5_regression_self_tests()
    print(f"[OK] Built-in Pass 1+2 regression tests PASSED: {reg_tests}", flush=True)

    # 1. Reconstruct & verify EXACT Part 1 original 40 graphs (`24A9B7179AD8`)
    orig_graphs = generate_original_40_graphs(40, 20261219)
    orig_sha = hashlib.sha256(json.dumps(orig_graphs, sort_keys=True).encode("utf-8")).hexdigest()
    assert orig_sha == EXPECTED_F1_SHA256, f"Part 1 SHA mismatch: {orig_sha}"
    held_orig_ints = [q["answer"] for g in orig_graphs[10:] for q in g["heldout_queries"] if q["answer_type"] == "int"]
    assert sum(int(x < 10) for x in held_orig_ints) == 71 and sum(int(x >= 10) for x in held_orig_ints) == 19
    orig_canon_sigs = {canonical_structural_signature_from_tier0(g["tier0_compact"]) for g in orig_graphs}
    orig_reps = build_part1_representations(orig_graphs)
    print(f"[OK] Part 1 original 40 graphs verified: sha256={orig_sha[:12].upper()} (71 1-digit / 19 2-digit).", flush=True)

    # 2. Generate & anti-shortcut-verify Part 2 disjoint 160 graphs v2 (`B2CF9191AFE2`)
    p2_graphs, p2_audit = generate_part2_160_graphs_v2(orig_canon_sigs, seed=2026122325, n_cal=40, n_held=120)
    p2_sha = hashlib.sha256(json.dumps(p2_graphs, sort_keys=True).encode("utf-8")).hexdigest()
    assert p2_sha == EXPECTED_PART2_V2_SHA256, f"Part 2 v2 SHA mismatch: {p2_sha} != {EXPECTED_PART2_V2_SHA256}"
    n_checked_q = 0
    for g in p2_graphs:
        for q in g["queries"]:
            _ = build_part2_query_contexts(g, q, tok=None)
            n_checked_q += 1
    assert n_checked_q == 800
    print(f"[OK] Part 2 v2 160 graphs verified: sha256={p2_sha} ({p2_sha[:12].upper()}) | 800/800 zero-leak + 0.0b digit shortcut + 50/50 edge suffix PASSED.", flush=True)

    # 3. Evaluate active cohort models under monotonic BudgetClock + full per-model persistence!
    ledger_path = out_dir / "p2_5_per_query_ledger_full.jsonl"
    model_results: List[Dict[str, Any]] = []
    model_durations: List[float] = []
    stop_reason = stop_reason_ok
    budget_abort_detail: Optional[str] = None

    with ledger_path.open("w", encoding="utf-8", newline="\n") as f_led:
        for m_idx, spec in enumerate(active_cohort_specs):
            try:
                clock.check(f"before_model_{m_idx}_{spec['model_id']}")
                if (not args.dry_run) and model_durations and (clock.remaining_work_sec() < statistics.fmean(model_durations) * 0.85):
                    raise BudgetExceeded(
                        f"Insufficient remaining work budget ({clock.remaining_work_sec():.1f}s) before model {m_idx} "
                        f"(mean model={statistics.fmean(model_durations):.1f}s)"
                    )
            except BudgetExceeded as exc:
                stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
                budget_abort_detail = str(exc)
                print(f"BUDGET_ABORT BEFORE MODEL {m_idx}: {exc}", flush=True)
                break

            t_m = time.monotonic()
            f_led.flush()
            led_commit_pos = f_led.tell()
            led_commit_bytes = os.fstat(f_led.fileno()).st_size
            try:
                res = run_model_evaluation(spec, orig_graphs, orig_reps, p2_graphs, f_led, args.dry_run, device, clock=clock)
            except BudgetExceeded as exc:
                # P1-COMMON-01 ATOMIC ROLLBACK: truncate uncommitted model rows so ledger matches last partial manifest!
                f_led.flush()
                f_led.seek(led_commit_pos)
                f_led.truncate()
                f_led.flush()
                try:
                    os.fsync(f_led.fileno())
                except OSError:
                    pass
                assert ledger_path.stat().st_size == led_commit_bytes, "P2-5 ledger rollback size mismatch!"
                stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
                budget_abort_detail = str(exc)
                print(
                    f"BUDGET_ABORT MID-MODEL {m_idx} ({spec['model_id']}) "
                    f"(atomically rolled back ledger to {led_commit_bytes} B): {exc}",
                    flush=True,
                )
                break

            model_results.append(res)
            model_durations.append(time.monotonic() - t_m)
            # Durable per-model persistence + partial manifest!
            f_led.flush()
            try:
                os.fsync(f_led.fileno())
            except OSError:
                pass
            slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", spec["model_id"])
            (out_dir / f"p2_5_partial_model_{m_idx:02d}_{slug}.json").write_text(
                json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
            )
            (out_dir / "p2_5_progress_checkpoint.json").write_text(json.dumps({
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "family_slice": args.family,
                "completed_models": [r["model_id"] for r in model_results],
                "target_models": len(active_cohort_specs),
                "elapsed_sec": round(clock.elapsed(), 1),
                "remaining_work_sec": round(clock.remaining_work_sec(), 1),
                "model_durations_sec": [round(x, 1) for x in model_durations],
            }, indent=2) + "\n", encoding="utf-8", newline="\n")
            write_manifest_and_tar(out_dir, args.tar_out, gpu_name, round(clock.elapsed(), 1), args.dry_run, manifest_name="p2_5_partial_manifest.json", pack_tar=False)

    # Final hard safety check: impossible to exceed max_wall_sec and claim completed_all!
    if (not args.dry_run) and (clock.elapsed() > args.max_wall_sec):
        stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
        budget_abort_detail = budget_abort_detail or f"Total elapsed {clock.elapsed():.1f}s exceeded hard cap {args.max_wall_sec:.1f}s"

    # 4. Fixed m_planned=5 Within-family Holm-Bonferroni (NEVER shrinks m on partial family & verifies unique cohort IDs!)
    expected_ids_by_fam = {
        fam: {s["model_id"] for s in COHORT_SPECS if s["family"] == fam}
        for fam in ("Qwen2.5", "Pythia")
    }
    family_multiplicity = compute_family_multiplicity_summary(
        model_results, planned_counts={"Qwen2.5": 5, "Pythia": 5}, expected_model_ids=expected_ids_by_fam
    )

    total_elapsed = round(clock.elapsed(), 1)
    summary = {
        "study_id": "OAIF_v2_2_P2_5_E1_F1_10Model_Delimiter_And_LeakFree_C4New_v7_5",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dry_run": args.dry_run,
        "family_slice": args.family,
        "env_versions": env_versions,
        "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
        "non_pipeline_b_disclaimer": True,
        "completed_all": (len(model_results) == len(active_cohort_specs) and stop_reason == stop_reason_ok),
        "stop_reason": stop_reason,
        "budget_abort_detail": budget_abort_detail,
        "packaging_exceeded_hard_cap": False,
        "max_wall_sec_cap": args.max_wall_sec,
        "packaging_reserve_sec": clock.reserve_sec,
        "models_completed": len(model_results),
        "models_target": len(active_cohort_specs),
        "regression_self_tests": reg_tests,
        "part1_orig40_dataset_sha256": orig_sha,
        "part1_matches_f1_e1_sha256": (orig_sha == EXPECTED_F1_SHA256),
        "part2_new160_v2_dataset_sha256": p2_sha,
        "part2_anti_shortcut_audit": p2_audit,
        "part2_c4_new_zero_leakage_checked_queries": n_checked_q,
        "statistical_unit_part2": "independent_heldout_graph (N=120; arith & edge strictly separated)",
        "permutation_specification": {
            "method": "B=10000_monte_carlo_paired_sign_flip_approximation",
            "formula": "(k + 1) / (B + 1)",
            "draws_B": MC_PERM_B,
            "seed": STATS_SEED,
            "null_center": 0.0,
            "not_exact_2pow120_enumeration": True,
        },
        "historical_c4_int_verification_table": [
            {"model_id": s["model_id"], "expected_k": s["hist_c4_int_k"], "n": s["hist_c4_int_n"], "pinned_hf_commit_sha": s["pinned_hf_commit_sha"]}
            for s in active_cohort_specs
        ],
        "family_holm_bonferroni_summary": family_multiplicity,
        "total_elapsed_sec": total_elapsed,
        "models": model_results,
    }
    summary_path = out_dir / "p2_5_e1_f1_summary.json"
    summary, _, _, _ = finalize_and_package_with_hard_cap(
        summary, summary_path, out_dir, args.tar_out, gpu_name, clock, args.dry_run
    )
    print(f"P2_5_COMPLETE | family={args.family} | stop={summary['stop_reason']} | completed_all={summary['completed_all']} | models={len(model_results)}/{len(active_cohort_specs)} | elapsed={summary['total_elapsed_sec']}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
