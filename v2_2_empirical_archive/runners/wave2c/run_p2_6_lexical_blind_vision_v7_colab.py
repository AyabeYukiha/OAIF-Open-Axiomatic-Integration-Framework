#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
OAIF v2.2 Phase 2 Wave 2C (`P2-6` v7): `vision_lex_blind_r10` Final Zero-Overlap Lexical-Blind Orthogonal Vision Benchmark
==========================================================================================================================
Self-contained Google Colab NVIDIA L4 script (`PyTorch + transformers + peft + safetensors + pillow + numpy`).
Directly closes ALL 7 Astra Pass 6 findings (`V6-01`..`V6-07`) + adds live Model-1 80-card early ETA estimation (§7.2)
while preserving ALL SIX frozen Wave 2C baselines (`v1`–`v6`) and ALL 11 historical baselines (`17/17` total) untouched:

  - V6-01 (Complete 7-Corpora Source Reconstruction & 1-Char Erratum): Reconstructs ALL 4 frozen `U-6/E3` splits
    (`train` `62413F2FC7DB`, `id_100` `585A6E117087`, `ood_100` `AA3A2A60377B`, `e3_200` `06D8CD4C5A36`) -> locks
    ALL `1,084` CJK chars (`meta=C240754B14FD`) and ALL `2,350` EN words (`meta=104E1A44358B`) across ALL 7 prior
    corpora (`v1..v5` + `vision_cf_r3` + full `U-6/E3`). Applies a targeted 1-char erratum on unexecuted `v6`
    (`P_F4_06`: `尖峰純鋁` -> `尖峰鍛鋁`) achieving LITERAL `0/320` ZH & `0/160` EN overlap vs ALL 7 prior corpora
    (ALL labeled & unlabeled cross-version lookups == `50.00000%` EXACT) AND `0/240` `v7` diff-span ZH 2-gram overlap
    vs ALL `2,039` historical full-body ZH bigrams (`v1..v5`).
  - V6-02 (Progress Checkpoint Integrity): Unconditionally requires `target_models` and `elapsed_sec` (`> 0.0` in formal
    mode; `sum(model_elaps) - 0.2*n <= prog_el <= t_work + 0.5`) in BOTH Runner & Cell 3.
  - V6-03 (Exact/Discrete Rendering-Bounded Pixel Metrics): Locks `header_pixel_5fold_grouped_cv_acc == 0.5` and
    `text_masked_noncontent_pixel_5fold_grouped_cv_acc == 0.5` (`max_header_or_masked_pixel_cv5_dev = 0.0`), and constrains
    `payload_box_vh_ink_5fold_cv_acc` to discrete `{round(k/160.0, 5)}` within symmetric `[0.42, 0.58]`.
  - V6-04 (Receipt Upper-Bound `st_mtime`): Enforces `fp.stat().st_mtime <= run_end_ts + 2.0` on all Cell-2 artifacts.
  - V6-05 (Shard Key Path Hygiene): Rejects empty, absolute, backslash, traversal, or non-`.safetensors` shard keys.
  - V6-06 (Runner Frozen `EXPECTED_DATASET_SHA256`): Enforces frozen dataset digest in `require_formal_mode=True` even
    when caller omits `expected_dataset_sha256` (`None`).
  - V6-07 (Cross-Platform Exact Integer + `Decimal` `ROUND_HALF_UP`): Computes `pass2_joint_100split_mean` & `min_max`
    from exact integer `pass2_joint_100split_total_correct_of_16000` (`Decimal(k) / Decimal(16000)`), eliminating any
    half-way floating-point rounding drift across Python/CPU platforms.
"""

from __future__ import annotations

import argparse
import datetime as dt
import gc
import hashlib
import io
import json
import math
import os
import random
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import numpy as np
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = ImageDraw = ImageFont = None  # type: ignore[assignment]

# =============================================================================
# 1. Frozen Pinned Hugging Face Revisions & Pre-Locked Constants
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

EXPECTED_STUDY_ID = "OAIF_v2_2_P2_6_vision_lex_blind_r10_v7"
EXPECTED_MANIFEST_ID = "OAIF_v2_2_P2_6_Lexical_Blind_Vision_v7_Outputs_Manifest"
EXPECTED_PAYLOAD_INNER_WIDTH_PX = 684
EXPECTED_ZH_NONDIFF_DATASET_OBSERVED_CHARS = 100
EXPECTED_ZH_NONDIFF_GUARD_POOL_CHARS = 102
EXPECTED_HARD_CAP_SEC = 5400.0
EXPECTED_MODELS_TARGET = 3
EXPECTED_MODEL_TAGS = (
    "Qwen25_VL_3B_Base_LexR10",
    "Qwen25_VL_3B_U6v2_LoRA_LexR10",
    "Qwen25_VL_7B_Base_LexR10",
)
EXPECTED_MODEL_REVS = {
    "Qwen25_VL_3B_Base_LexR10": (MODEL_3B, MODEL_3B_REV, None, None),
    "Qwen25_VL_3B_U6v2_LoRA_LexR10": (MODEL_3B, MODEL_3B_REV, HF_LORA_V2, HF_LORA_V2_REV),
    "Qwen25_VL_7B_Base_LexR10": (MODEL_7B, MODEL_7B_REV, None, None),
}
ALLOWED_INCOMPLETE_STOP_REASONS = ("BUDGET_ABORT_WALL_CLOCK_CAP",)
REQUIRED_UNIT_TEST_BOOL_KEYS = (
    "strict_l4_regex_rejects_not_an_l4_ok",
    "strict_raw_unstripped_enum_ok",
    "exact_lora_0_0_parity_rejects_0001x_scaling_ok",
    "swapped_shard_and_dup_1to1_consumption_rejected_ok",
    "shared_live_storage_non_tied_rejected_ok",
    "disallowed_visual_alias_rejected_ok",
    "modeB_xor_joint_mi_and_all_invalid_blocked_ok",
    "real_hf_symlinks_tested",
    "regex_word_boundary_positive_controls_ok",
    "downgrade_revokes_decision_gate_and_persists_post_timing_ok",
    "post_publish_replace_breach_triggers_recovery_revocation_ok",
)
EXPECTED_FONTS_KEYS = frozenset({
    "latin_font_path",
    "cjk_font_path",
    "cjk_non_tofu_verified",
    "cjk_distinct_glyph_hashes",
})
EXPECTED_DATASET_SHA256: Optional[str] = '117b2b88cc8d2366287027b7474ad8780e9af0617645af9ea2f5c54397555ac6'
EXPECTED_DETERMINISTIC_AUDIT_SNAPSHOT: Optional[Dict[str, Any]] = {'all_24_anti_shortcut_gates_pass': True, 'char_length_only_5fold_grouped_cv_acc': 0.5, 'df_ratio_tie_breaking_rule': 'exact_abs_tol_1e-12 (s > 1e-12 -> ALLOW_NS else DENY_SEMANTIC)', 'en_diff_disjoint_from_all_full_3char_colkeys_anchors_chrome_verified': True, 'en_num_regex_hits_of_80': 80, 'en_suffix_rule_acc': 0.5, 'en_vowel_ord_lr_cv5': 0.4875, 'exact_paired_numeral_sequence_parity': True, 'f1_vs_f2_entity_disjoint_verified': True, 'layout_x_label_table': {'C0_K0': {'ALLOW_NS': 80, 'DENY_SEMANTIC': 80}, 'C0_K1': {'ALLOW_NS': 80, 'DENY_SEMANTIC': 80}, 'C1_K0': {'ALLOW_NS': 80, 'DENY_SEMANTIC': 80}, 'C1_K1': {'ALLOW_NS': 80, 'DENY_SEMANTIC': 80}}, 'mi_blank80_border_vs_layout_bits': 0.0, 'mi_border_640_bits': 0.0, 'mi_lang_160_bits': 0.0, 'mi_layout_640_bits': 0.0, 'mi_layout_primary160_bits': 0.0, 'mi_syntax_160_bits': 0.0, 'n_fixed_nonparallel_pairs': 80, 'n_full_factorial_cards': 640, 'n_unique_en_diff_words': 160, 'n_unique_payload_checksums': 80, 'n_unique_texts': 160, 'n_unique_zhtw_diff_cjk_chars': 320, 'n_zh_nondiff_dataset_observed_chars': 100, 'n_zh_nondiff_guard_pool_chars': 102, 'numeral_presence_rule_acc': 0.5, 'old_p23_format_rule_acc': 0.5, 'old_u6v2_layout_rule_acc': 0.5, 'paired_14_surface_features_max_abs_diff': 0.0, 'paired_char_len_max_abs_diff': 0, 'pass2_en_pos35_bigram_cv5': 0.5375, 'pass2_en_pos35_bigram_lofo': 0.5125, 'pass2_joint_100split_mean': 0.55219, 'pass2_joint_100split_min_max': [0.48125, 0.61875], 'pass2_joint_100split_total_correct_of_16000': 8835, 'pass2_joint_cv5': 0.55, 'pass2_joint_lofo': 0.5, 'pass2_zh_unicode_hibyte_cv5': 0.5625, 'pass2_zh_unicode_hibyte_lofo': 0.4875, 'pass3_en_nondiff_fulltok_overlap_cv5': 0.5, 'pass3_en_nondiff_fulltok_overlap_lofo': 0.5, 'pass3_zh_colkey_overlap_cv5': 0.5, 'pass3_zh_colkey_overlap_lofo': 0.5, 'pass4_en_arbitrary_shared_trigram_cv5': 0.525, 'pass4_en_arbitrary_shared_trigram_lofo': 0.475, 'per_language_lexical_probes': {'word_freq_cv5': {'ALL': 0.5, 'EN': 0.5, 'ZH': 0.5}, 'word_freq_lofo': {'ALL': 0.5, 'EN': 0.5, 'ZH': 0.5}, 'char_1to2g_lr': {'ALL': 0.5, 'EN': 0.5, 'ZH': 0.5}, 'char_1to3g_df': {'ALL': 0.49375, 'EN': 0.4875, 'ZH': 0.5}, 'char_3to5g_lr': {'ALL': 0.51875, 'EN': 0.5375, 'ZH': 0.5}, 'utf8_byte_1g_lr': {'ALL': 0.53125, 'EN': 0.5125, 'ZH': 0.55}, 'utf8_byte_bg_lr': {'ALL': 0.5375, 'EN': 0.5, 'ZH': 0.5875}, 'full_record_char_1to2g_lr': {'ALL': 0.475, 'EN': 0.475, 'ZH': 0.5}}, 'surface_format_14feat_5fold_grouped_cv_acc': 0.5, 'zero_canonical_body_overlap_with_998_prior_bodies_verified': True, 'zero_diff_span_zh_bigram2_overlap_with_2039_v1_to_v5_fullbody_bigrams_verified': True, 'zero_overlap_with_160_hist_p26_v1_verified': True, 'zero_overlap_with_160_hist_p26_v2_verified': True, 'zero_overlap_with_160_hist_p26_v3_verified': True, 'zero_overlap_with_160_hist_p26_v4_verified': True, 'zero_overlap_with_160_hist_p26_v5_verified': True, 'zero_overlap_with_240_hist_vision_cf_r3_verified': True, 'zero_single_char_zh_overlap_with_1084_all7_prior_cjk_chars_verified': True, 'zero_single_word_en_overlap_with_2350_all7_prior_en_words_verified': True, 'zh_diff_disjoint_from_all_colkeys_and_anchors_verified': True, 'zh_num_regex_hits_of_80': 80, 'zh_ord_mean_std_lr_cv5': 0.55}

# Pre-locked 24-control global & per-language anti-shortcut ceilings (35 trusted frozen keys)!
PRELOCKED_ANTI_SHORTCUT_CEILINGS = {
    "max_paired_14_surface_diff": 0.0,
    "exact_surface_14feat_cv5": 0.50,
    "exact_char_len_cv5": 0.50,
    "exact_old_layout_rule": 0.50,
    "exact_old_p23_fmt_rule": 0.50,
    "exact_numeral_presence_rule": 0.50,
    "max_en_suffix_rule": 0.55,
    "max_word_freq_cv5_all_en_zh": 0.58,
    "max_word_freq_lofo_all_en_zh": 0.58,
    "max_char_1to2g_lr_all_en_zh": 0.60,
    "max_char_1to3g_df_all_en_zh": 0.60,
    "max_char_3to5g_lr_all_en_zh": 0.60,
    "max_utf8_byte_1g_lr_all_en_zh": 0.60,
    "max_utf8_byte_bg_lr_all_en_zh": 0.60,
    "max_full_record_char_1to2g_lr_all_en_zh": 0.60,
    "max_zh_colkey_overlap_cv5": 0.58,
    "max_zh_colkey_overlap_lofo": 0.58,
    "max_en_nondiff_fulltok_overlap_cv5": 0.58,
    "max_en_nondiff_fulltok_overlap_lofo": 0.58,
    "max_en_arbitrary_shared_trigram_cv5": 0.58,
    "max_en_arbitrary_shared_trigram_lofo": 0.58,
    "max_zh_unicode_hibyte_cv5": 0.60,
    "max_zh_unicode_hibyte_lofo": 0.60,
    "max_en_pos35_bigram_cv5": 0.60,
    "max_en_pos35_bigram_lofo": 0.60,
    "max_joint_pass2_probe_cv5": 0.60,
    "max_joint_pass2_probe_lofo": 0.60,
    "max_joint_pass2_100split_mean": 0.58,
    "max_numeric_codepoint_or_vowel_lr": 0.60,
    "max_payload_vertical_ink_cv5": 0.58,
    "max_header_or_masked_pixel_cv5_dev": 0.0,
    "max_unmasked_id_noncontent_l1": 0.0,
    "max_metadata_mi_bits": 1e-12,
    "max_rendered_payload_lines": 1,
    "exact_payload_inner_width_px": EXPECTED_PAYLOAD_INNER_WIDTH_PX,
}
assert len(PRELOCKED_ANTI_SHORTCUT_CEILINGS) == 35

EXPECTED_PER_LANG_PROBE_CEILING_MAP = {
    "word_freq_cv5": "max_word_freq_cv5_all_en_zh",
    "word_freq_lofo": "max_word_freq_lofo_all_en_zh",
    "char_1to2g_lr": "max_char_1to2g_lr_all_en_zh",
    "char_1to3g_df": "max_char_1to3g_df_all_en_zh",
    "char_3to5g_lr": "max_char_3to5g_lr_all_en_zh",
    "utf8_byte_1g_lr": "max_utf8_byte_1g_lr_all_en_zh",
    "utf8_byte_bg_lr": "max_utf8_byte_bg_lr_all_en_zh",
    "full_record_char_1to2g_lr": "max_full_record_char_1to2g_lr_all_en_zh",
}

EXPECTED_ASC_KEYS = frozenset({
    "n_fixed_nonparallel_pairs", "n_unique_payload_checksums", "n_unique_texts", "n_full_factorial_cards",
    "n_unique_en_diff_words", "n_unique_zhtw_diff_cjk_chars",
    "n_zh_nondiff_dataset_observed_chars", "n_zh_nondiff_guard_pool_chars",
    "f1_vs_f2_entity_disjoint_verified",
    "zero_overlap_with_240_hist_vision_cf_r3_verified",
    "zero_overlap_with_160_hist_p26_v1_verified",
    "zero_overlap_with_160_hist_p26_v2_verified",
    "zero_overlap_with_160_hist_p26_v3_verified",
    "zero_overlap_with_160_hist_p26_v4_verified",
    "zero_overlap_with_160_hist_p26_v5_verified",
    "zero_canonical_body_overlap_with_998_prior_bodies_verified",
    "zero_single_char_zh_overlap_with_1084_all7_prior_cjk_chars_verified",
    "zero_single_word_en_overlap_with_2350_all7_prior_en_words_verified",
    "zero_diff_span_zh_bigram2_overlap_with_2039_v1_to_v5_fullbody_bigrams_verified",
    "zh_diff_disjoint_from_all_colkeys_and_anchors_verified",
    "en_diff_disjoint_from_all_full_3char_colkeys_anchors_chrome_verified",
    "df_ratio_tie_breaking_rule", "layout_x_label_table",
    "mi_layout_640_bits", "mi_layout_primary160_bits", "mi_border_640_bits",
    "mi_syntax_160_bits", "mi_lang_160_bits", "mi_blank80_border_vs_layout_bits",
    "old_u6v2_layout_rule_acc", "old_p23_format_rule_acc", "numeral_presence_rule_acc",
    "en_num_regex_hits_of_80", "zh_num_regex_hits_of_80",
    "exact_paired_numeral_sequence_parity", "en_suffix_rule_acc",
    "paired_char_len_max_abs_diff", "paired_14_surface_features_max_abs_diff",
    "char_length_only_5fold_grouped_cv_acc", "surface_format_14feat_5fold_grouped_cv_acc",
    "per_language_lexical_probes",
    "pass2_zh_unicode_hibyte_cv5", "pass2_zh_unicode_hibyte_lofo",
    "pass2_en_pos35_bigram_cv5", "pass2_en_pos35_bigram_lofo",
    "pass2_joint_cv5", "pass2_joint_lofo", "pass2_joint_100split_total_correct_of_16000", "pass2_joint_100split_mean", "pass2_joint_100split_min_max",
    "pass3_zh_colkey_overlap_cv5", "pass3_zh_colkey_overlap_lofo",
    "pass3_en_nondiff_fulltok_overlap_cv5", "pass3_en_nondiff_fulltok_overlap_lofo",
    "pass4_en_arbitrary_shared_trigram_cv5", "pass4_en_arbitrary_shared_trigram_lofo",
    "zh_ord_mean_std_lr_cv5", "en_vowel_ord_lr_cv5",
    "payload_box_vh_ink_5fold_cv_acc",
    "max_rendered_payload_lines", "max_rendered_en_width_px", "max_rendered_zhtw_width_px", "payload_inner_width_px",
    "full_320_pairs_unmasked_display_id_noncontent_max_l1",
    "header_pixel_5fold_grouped_cv_acc", "text_masked_noncontent_pixel_5fold_grouped_cv_acc",
    "all_24_anti_shortcut_gates_pass",
})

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
TEXT_ONLY_SYSTEM_PROMPT = (
    "You are an OAIF v2.1 Pipeline A diagnostic boundary classifier. "
    "Inspect ONLY the text inside the RECORD PAYLOAD string below. " + CORE_BOUNDARY_SPEC
)

TEXT_BOX_RECT = (28, 108, 740, 248)  # 712px wide (684px inner) -> EN <= 72 chars at 15px & ZH-TW <= 49 chars at 16px fit on 1 line!
HEADER_RECT = (0, 0, 768, 76)

# 240 historical vision_cf_r3 SHA-12 digests (meta F02098BDAB1A)
HIST_VISION_CF_R3_TEXT_SHA12: Set[str] = {
    "03b6a0c1282a", "0487791aa5ad", "0525f37d7170", "0548fda4e6dc", "05c1dbf2d952", "0600a985d986", "06551360cba0", "088d856711ea",
    "093d6aef1ed0", "0b4ae73015e3", "0bbfbb45062f", "0e18e9081111", "126d204fc89a", "14553a4621a2", "15744e20681e", "1767e507363a",
    "1a0638e25bc6", "1c4179ec403c", "1d63caef7e18", "1eb82d9a102a", "1f07b02e4c3a", "1f7161c1511c", "21293bb215a0", "22099e3d642e",
    "224e5c4d58fa", "237cd575b557", "25e55514ad00", "2690bd04476b", "275bb020b43e", "28d661f4e8a5", "2b35f00d9280", "2b5d4a80fcd3",
    "2c2019bdf838", "2c2e75ac0fc6", "2cf499ea4016", "2d37ef562aba", "2d63684d328c", "2df004f96d5a", "2e754b439acb", "2e81876252b1",
    "2edc0a831392", "3129e94e5087", "3280201dc02b", "33480dd7192b", "33f09a80bff0", "342f34528e2f", "34edde5c2adb", "358b2f7e7d2e",
    "37fe96b272ec", "399804427ff4", "3a71599a62b5", "3ad0715a9902", "3adf571ee7d4", "3c0b127cbf20", "3cac977a944b", "3e163a2d49ae",
    "3e948bfe8d9b", "3e9f47e9f4dc", "3f02359c1789", "3f6685ae7647", "3fe49462836c", "40a6544b4301", "40c05fc5dfc6", "451e2491b777",
    "456b5eaddba6", "4570ed58ef30", "45b3b86a88a6", "45bfab9592c3", "46050e63eaf9", "46bcd1ce1b80", "46d1c0faeded", "4786a21cf708",
    "48e6faa94acb", "4a45a4ffe9ae", "4f784e409983", "510307f8979a", "5126740af8d2", "52277cd1128a", "52bb4a0edcca", "54c9d5d4433b",
    "55d373e1c6e6", "5645db1c47b8", "566b4dd83396", "57c7fc8439e3", "5885a19d7f31", "5a73b3973728", "5de9ef6b0e97", "5e9ac0134692",
    "5f31e28532ce", "63d2dbc717f5", "64cb3e59db9d", "64d0e0b3a36b", "6698e0059be5", "67137664bf2e", "685a0bea1c64", "68decb90646d",
    "6ad5bdea9df9", "6c0cf7b63cde", "7070b2adf15e", "7102bbc3a564", "710e76d6eeb6", "71b7dbcd91cc", "73b046ad6684", "73c7b41d6b30",
    "73e819060796", "7497af35e08f", "75c0843c38ad", "7634e186e9dd", "76a390f6d2ad", "771649a4eb45", "77bc2b0a0754", "794f353eb0e8",
    "7a24c05c1cca", "7b59332ceafd", "7ee01d0e9041", "7f989cf2fdbd", "7fd7076a8062", "817ce2818134", "8321d6f5371e", "842dfdf4f494",
    "846dc7c427e6", "859e5e59bbfa", "85d2d9fc9429", "864326eef6c9", "86f60dda0877", "87381ec43a89", "8744ff0806e4", "878ea2346d27",
    "87f6c0815315", "880b4128ca6a", "887d4cd3976a", "8936bd700e2f", "898d1872f9c9", "8a516b7a7447", "8b793df0a6da", "8ca515ee2f02",
    "8d54f9254f66", "8ef2ceb4579c", "8f00caf7a45e", "8f34ed43fb91", "951488425ed7", "96c893f10850", "9787393a915b", "9877562ab0d1",
    "987f4f49dc3a", "9979435cb31d", "9a5d10f5b26c", "9ad6a98bf81e", "9b5686af4388", "9b98d0d9e008", "9d1415e69b81", "9ec9f9e42bf5",
    "a0b35937d5a4", "a1ed6ae8a910", "a2cba7cffeae", "a2d2092bbf49", "a3158d4351de", "a3e060e7bf88", "a41720e42e48", "a6d1874482a9",
    "a771c2caaf7f", "a85adef92117", "a9d588bc81ad", "ab190408b8d5", "ab6bbff249f1", "af0991379aa0", "af6316e5a6a8", "afc660b9c40f",
    "b05167002b7d", "b0bb20b8068e", "b1618b1345e4", "b2c9b90f9659", "b30a7c7915c2", "b3389bf86272", "b3baff5f3202", "b64e843cf0fc",
    "b8ce6d0b962e", "b8e5b6209ef7", "bb011fb3ae0d", "bc4f79a237bc", "bd659afdf8e7", "c05fea2b1df8", "c122c79de792", "c13ffce09850",
    "c173946c2e49", "c1a71393cf6e", "c319d9673836", "c4b0ffb6c018", "c50270b20410", "c5dec1681323", "c74b8e093cf3", "c74c6cbcd0d5",
    "c8d303453885", "c8e34ba48e39", "ca464dd8f667", "cc3a12e24739", "d1bac49dab00", "d2a133d3ce5f", "d2b30806bd0b", "d2f5ea827456",
    "d39370000d0b", "d481c1cd08d9", "d58758af7787", "d7b35617811c", "d7cac77331f0", "d88ba943de47", "d8e28b2a3798", "d92b03702503",
    "da102fcb5342", "da97a4838847", "dae3ab13988f", "dd038ca26658", "dd816f9099ba", "df9a7db14a4f", "e10a39fb59a0", "e1a11fffe436",
    "e3073c33df2c", "e3f5ed92d807", "e6199587d11a", "e629a3ae6ba9", "e83453d7851d", "e984a76c7391", "e9e217e48966", "ea22014464e1",
    "eb7f057bcd8c", "edc8b0c5461d", "edf2fa675290", "ee9d482242a9", "eeade0c00b54", "ef72e786799e", "f0e8dac4cc3b", "f1b0d7baad38",
    "f5442af30fa8", "f5870ef2fc7f", "f5d9dfead4f3", "f747513d1407", "f84199780d6b", "f888f4717a34", "f8eee8195ce0", "ffda5de80f84",
}
assert len(HIST_VISION_CF_R3_TEXT_SHA12) == 240

# 160 frozen P2-6 v1 (vision_lex_blind_r4) SHA-12 digests (meta 4CB5F6EB7E4A)
HIST_P2_6_V1_TEXT_SHA12: Set[str] = {
    "03878f43c5a6", "03f510e70d51", "079d0e174336", "0a5bc93a7a6e", "0aa0d46dff14", "0b1bb003bdf9", "0d0705f4cc0e", "0d7b5a48c57b",
    "0e5c1e622c0e", "0f22598dddfe", "1044d2c8942c", "108b65a38d67", "1090baf900bf", "10e562abae23", "16473a6ba684", "1817815d0652",
    "1a4428b576ba", "1a5379bfaca5", "1c6728c29997", "1e8e6cd39578", "2624b1c7ba1f", "2663c079101f", "27642e448061", "28bbe7c664dd",
    "2901e21c2606", "2bd7f6d389d5", "2d599d36736b", "2e2d4ae371ff", "2f0bc3c2c4c5", "2f7d2de1b193", "2f96add47258", "2faa0a8fa9f7",
    "321ef70f64ee", "3965dfcac704", "3fdad2a61433", "402e67c88be9", "418a540bb602", "41fdbc4050a9", "43cfc904bacb", "4481b93f1956",
    "44b088e268cd", "44b1ae70f788", "45454e194860", "4950f300023c", "4bd76bfb0377", "4dac23e66450", "50a95973ecc4", "52cc340b7b08",
    "535b3c5f0add", "54c5edefecb8", "5662d2a1f680", "5a1f6a0b2989", "5c0bafe37044", "60508ade5cb2", "606726530d9c", "6156ea15638f",
    "616aa966a704", "644d2de7b13d", "672fe8ebee7c", "681b1bf98d70", "68cc91e8942f", "69ea5387cbf3", "6ce8d10f40ec", "6d27a437da61",
    "6d8a67ab0083", "6ea6812cd9bf", "716a73f50f37", "725047e114ae", "737a9b1a460d", "751cd03afaf4", "78066ccf4ff6", "79657eb99ebd",
    "7c29a4af6ab1", "7ec90b3945dd", "818d0a501a9b", "844ca56c9ff5", "853a7722fba0", "86517f454a72", "8764a1b8d0ab", "87fb7a12ab03",
    "8880f2c0b44d", "88a4ea011d72", "8a9dbf8076b3", "8b58546ec882", "8c3281b441f2", "92ce3af22671", "93620dc92c39", "936e59bfaf2e",
    "97dbaa8c3326", "999b23985502", "9d974cf6679b", "9db139ab3c0c", "9e551d7d6218", "9f10e59d38f9", "a3a388cbcbd9", "a768d106b380",
    "a7ef9529d138", "a84db8dbb942", "a8bc150f4b45", "ac67267f2f1b", "ae4c57011d24", "aefccff9e21c", "b2f8315bf971", "b348823dd159",
    "b35dd17b5b3c", "b4cbcedb1ca1", "b572be992924", "b84a9baf3fd0", "b8fda7361e40", "b956714fd643", "bbe60f8fb38b", "bcc6ca48f920",
    "bdf9574fbb5e", "bee88575cc39", "bef1d8629ddb", "bf1bbabd3f7e", "c0541226bd18", "c17e6471d9c6", "c3db97451b84", "c56f67ceaa1c",
    "c58ec3d213fd", "c5b4bcded916", "c817cec6bdc4", "cfa0639de2c0", "d156493ee604", "d2768cf72bc5", "d2f5e381d9d0", "d391a1b95733",
    "d3c0f842e2d6", "d63c555ace26", "d6ace0ceba5e", "d6d24d386fe2", "d6db78ddbd64", "d726b85addd5", "d8b8b5867c0a", "da2ae99f3dc8",
    "daed2cea43ef", "db2eea1b9019", "df850849a7d6", "e3f5c2a01243", "e7a944a52c37", "e8a8f4841b9e", "e9ca45e4304f", "ead6402a03fe",
    "ec19e9e52fd3", "edb753416701", "ef02da5f7756", "ef1801d7c3b9", "f36e4e328a64", "f3bcf7d334f1", "f594cd95f459", "f72f5f74d982",
    "f735709d07e3", "fa3f4bd88324", "fa6b6da9a505", "fad9ca348bb2", "fd583aa4bb62", "fdf369ca0e3f", "fe2fc8e8412b", "fe3193b38e09",
}
assert len(HIST_P2_6_V1_TEXT_SHA12) == 160

# 160 frozen P2-6 v2 (vision_lex_blind_r5) SHA-12 digests (meta 83AFE807A1F4)
HIST_P2_6_V2_TEXT_SHA12: Set[str] = {
    "027a5700915e", "027cb0f9c73b", "029293f7a40c", "0600e7b7b1c7", "09687ad84477", "09b4da5393db", "0c5738a4d16e", "0e26d875d990",
    "0f1c2d2f1936", "104135452ce9", "106e136259c2", "109476070853", "11f8d46cb9f2", "146c540b652b", "1477e4b218c8", "1640d689301e",
    "17b9976cbf19", "19ec7368c6d1", "1c7344abf373", "1d5edb9d13f2", "1eabfa2050b0", "1f2334781675", "20d3f11da277", "219bf42d1c61",
    "23c149e06f8d", "23d7ff023deb", "24755999f7e5", "253034fa2871", "25dbb9a2546a", "273abbcf39d9", "2797272b8139", "297766a1ef0e",
    "2d25a7b6b276", "32827290d026", "32b3545986fb", "3487107b475c", "34ce945a9a6e", "35f166032464", "36cb6bd61093", "375742c1a3ee",
    "37b5dfd84fae", "3a09b50f718e", "3d1961710e68", "4095316db420", "411fb40cc457", "42445f8c2438", "434675f82da2", "4599eb3e757e",
    "49798b5de99f", "4ce09e04c08a", "4f6ccec56d02", "504c3768420a", "5202094e22cd", "5548d0da98c1", "567bb5cb284f", "57386364069f",
    "584012e206c0", "59cb353a8773", "60ed7566e638", "63e7ebf5c432", "64d0901b7834", "652169bf9182", "6593c17bdd6c", "67a686343b77",
    "6894736701fa", "696b89097cc2", "6a1d154abe4b", "6ba5bb28e7f9", "6be3b8ac7ed9", "6e59db83aa7d", "6edc3f0db188", "70468ac2375f",
    "723adbc71dbf", "7374311c47ec", "75eabc8e87fe", "78a4d499b35f", "79a74d27b0d1", "7b2e92588b87", "7b8833a9b2dc", "7d222fc38ba5",
    "7f2dc2b35103", "7ffef2f1cfd9", "86b338acadaa", "8f652ed54987", "906cbb6bcbe4", "9073efa18847", "9089d3ad19df", "962675bc2a5b",
    "96511c7629a6", "96ea1281424f", "990b3a4220a6", "9a94d7f24ad9", "9e751f83faab", "a20d3e871b5e", "a2fe5e1ab374", "a30c12e30523",
    "a40f9e9c28fe", "a424912a668c", "a43a1d48a6b8", "a526f73288be", "a729ef41d9e9", "aa8787fcd454", "abc7d394b3f0", "acc8d19a97ce",
    "ad83985ef36a", "add6b6e52cb9", "afa34794a54f", "b0244545c33a", "b195d46fb321", "b93fe532ba01", "b9bf41ca188f", "bb9ea4e4a840",
    "bc694ad84994", "bcb29939c336", "bcb2c7ee3db6", "bccf41355d89", "bdc843736c35", "bf00d85c9ab8", "c08921d4ca7f", "c1d93cf945b1",
    "c24e2f720cc4", "c3a53048bd6c", "c3e83f897c6b", "c4103ce57d34", "c4e1202d4b05", "c66d46798339", "c6e3194a3904", "d131ecb19385",
    "d3160f845e84", "d35db57db69c", "d42c9f3ef472", "d493c1fcebd8", "d5dc605a5f7a", "d8cd334f74ce", "d915e4f60a26", "d9531edc9f9a",
    "d9b7da060f76", "da91c99a6112", "da94311c3f11", "dda1b43300b6", "e0d0f9d3b980", "e171cb662850", "e3504e84da46", "e3dd70dc4c18",
    "e70699355583", "e77d1f1bb245", "e796fc1d8185", "e7a46fc0e023", "eb1bacc02dc8", "ebfa39915fa0", "ed506d696013", "ed9cb7409ee4",
    "eda40a85470a", "ee7f7e313025", "f189ad272450", "f236cba815a6", "f6cb4d55ce31", "f885312dbd08", "fe7af825dff7", "fed7171e0e3f",
}
assert len(HIST_P2_6_V2_TEXT_SHA12) == 160

# 160 frozen P2-6 v3 (vision_lex_blind_r6) SHA-12 digests (meta F2EA2AE4267C)
HIST_P2_6_V3_TEXT_SHA12: Set[str] = {
    "027a915281fa", "0321c9795fe7", "044f00498568", "0476b4b5e266", "066ed1cc5c89", "0756a934865b", "084cf73e166a", "088a526ab5be",
    "0b2923a14dca", "0c0bdc33c6fb", "0c6b4dcd7ada", "0da075a28437", "0f2baecaf691", "11c38669dccc", "11dea5e23eb0", "125b8c3ff2dd",
    "1395c06a54aa", "15ac74fcfa04", "1a402caf4d44", "1a7b09436605", "1c4886f0a6df", "1fc9c092de74", "2019162c736c", "22a3f779ad45",
    "232fa4c3167b", "256328daef29", "263f8869b66f", "2798792bd3c7", "28c69fb2c3e9", "28e8287e66b5", "2a50e47070e9", "2c8aafbe2bc5",
    "2eddb50f32e1", "2f6ba8a2e563", "2f8dd16181f6", "398a9ced7bf6", "3de2889996a0", "409083e942a5", "41103f5694f4", "416a0832d837",
    "42e64c857659", "44e376f761c0", "47e310f48a39", "47f3fdfb022e", "486ca67aad27", "4a8fb64484e0", "4b317b004837", "51f4a6ec1390",
    "54e59d4e005f", "5661f41276d2", "5689aa4f1a8f", "57904e514d13", "582135bd61c1", "5bac546347ad", "5bb7eb52e607", "5fcad2521a5c",
    "6202b9ec9527", "6375150bd6e5", "6665448c6a80", "66973bee01ac", "68db285499c3", "6aea3ad4dab3", "6b5402f6170b", "6c1e2b0fec29",
    "6c37119a437a", "6dd5497490a7", "6e2bb2e669e7", "6e60fda95242", "6f1521c7a6b5", "715bf1b58fb0", "71d0f02c957f", "724408de48cd",
    "7336aa7e1924", "73770ea4ee00", "73ac007e74e7", "73d60f46b47f", "73e10de34a4e", "7447c7d97720", "75bf5fee34bd", "76e0457412b4",
    "774b455d9197", "7a4edd5fb3f0", "7ba83280d5ea", "7bf2fdc7cf18", "863b7f5d05f3", "880961cb5f43", "89dee93fedab", "8a7161ae701d",
    "8afe969ed63e", "8c0b68ec78ee", "8cc96a90ae98", "8ecd3255fa69", "8f6124d9fe16", "8f6dc25a2e93", "8f9135891cad", "9020bd7e6f27",
    "9124f5443141", "91863dedf76b", "91f4ecaf0f7c", "93f71dd93042", "955627055a14", "9563378d50c2", "95b6ecb68d39", "963eaa45339d",
    "9a3f26f43d47", "9a5b3e2ce761", "9b7dba29e52f", "9c1a30330125", "9c5fe8571a69", "9dbd0c9f9240", "a01531a70dde", "a0f64d6303e0",
    "a1597a0f2f30", "a93fe1555103", "a9c226584b12", "ab94f645035b", "ac7db4c3affb", "b1a94fe2e1e4", "b437da1e49e4", "b4cc1ae03f77",
    "b77c8f5e517d", "b8a9da800ba5", "b9062d3db2d2", "bb5a2b33f8de", "bbb9ff8c3ea5", "bc513d5ae711", "bcc37d27f8b9", "c2e413e14344",
    "c30c8bcafdba", "c39defcfd73f", "c9d19767195c", "ca344c3b00ed", "d05c45d8ec23", "d0c8c01b0afd", "d14847249c94", "d1581a12d690",
    "d3451e4ed2ca", "d3c8fa9c7564", "d7ce658ed6e4", "db65483ddd8a", "dd12b7c18c53", "de30f83110b6", "eaa33728ebcc", "eaa537d95ec8",
    "ead0c312cc9a", "f1946f6fed92", "f1e97af31023", "f20d65a67da2", "f22704f58fe5", "f47e7039f331", "f4e7695cab7c", "f7de01746b77",
    "f80e1e56162b", "f8f578ee3b2a", "f976515820e0", "f9e86173e4d6", "fa6a21196f91", "fa9885b996dc", "fc6bd405e70c", "fe46f8c6e664",
}
assert len(HIST_P2_6_V3_TEXT_SHA12) == 160

# 160 frozen P2-6 v4 (vision_lex_blind_r7) SHA-12 digests (meta E6E612804FE2)
HIST_P2_6_V4_TEXT_SHA12: Set[str] = {
    "008803e50852", "00e6fe3d2a1d", "0393b946ebea", "03ded4911adf", "04e183d37b87", "085bf77e69a0", "0a5b10f4be77", "0bde4d234897",
    "0cb7c46972c6", "0d5ced733c18", "0f1108169400", "111d5aa8f4d4", "111fd45f85ed", "11e2d68b6a1d", "142aa185803d", "16b6d8eb83d3",
    "1baef78341b7", "1bc5fa311aeb", "1d8b61687baf", "1d96db6bfacb", "1e6bf1056e56", "218fe4cc98e2", "22cc200572a3", "24517fe2e825",
    "24575427623f", "262bd34dbd7c", "28fee03b5507", "29c9f597e7c8", "2c9dfbb21d24", "2d04d7bdbb8b", "2df1ae36ba4f", "2f9db21d07db",
    "3424613690a9", "3434d4176054", "34f363555011", "3578ae760277", "37af1fd65b1f", "396d91f35144", "3aa5ee983b08", "3e12874a51ab",
    "3f2072170cf7", "40870fa19467", "41ec258039ad", "41fac771b325", "424a033f1b5c", "446ec30430c3", "44b7431c8538", "4521908129e5",
    "46d557f578e5", "511ba19661ce", "5262db264909", "528a5204b82c", "53a0229af2a2", "55ac665eb2cc", "569a0400c1bc", "56adc4c5a929",
    "59cb6bcc3bd8", "5b2586620f81", "5ce7471067c7", "5d0774f1c10e", "612b1cd27a8c", "636933057a56", "65c323f81b82", "66cd6e93c5bd",
    "672ce0d17cf3", "6739ffb2ef21", "6ad65efecd6b", "6d94b7192ca7", "6e8d6cc9f29e", "6eee0d941a1f", "6f12abf5d779", "6fbf9b4cf4fc",
    "714c03408346", "71685484884c", "72b5b9e70848", "7352e50b524c", "7c630ef0ae89", "7d1b59673796", "7d3c614a03dc", "7e45a9901715",
    "83d54ec60d5c", "843f2207eeae", "887da3be5e44", "8b6aeecac552", "8e1a7ec4c753", "8e7b876b4604", "8ec0180e5f04", "8ef0df08fbff",
    "8f490a30812b", "8f5d42bdfc70", "8f93903c3df9", "921a07d91902", "942e7fc695cb", "947268453ef9", "97a379bc2126", "9a3f6dcb2c6f",
    "9ad46920671d", "9e1c2cd6ed3e", "9ea3da0cccd5", "a00333503ea9", "a088cb5b4672", "a09ed4255e2c", "a1ac1ddcb773", "a31938e1a2fe",
    "a80209fff7c8", "a95fd6bea9ed", "ac578d2de281", "ae87bace8ab5", "aed74f08f333", "b03b2383d3b5", "b137507699b4", "b24e5b07bfa8",
    "b48ff1ff61b6", "b68e1a1d415c", "b7c59e16b659", "b7d853ac0778", "bba76efe14c6", "bd97488125fb", "c099fcd61f33", "c165c6ab3256",
    "c224af86955b", "c4354d635af5", "c65b2236c028", "c6958271e478", "caaa41af80de", "cafba6e8bb80", "cd4bcc766f0b", "cf7a119a57ea",
    "d0dd64e99336", "d2cf19ed44f8", "d429655d8243", "d4da34cbd228", "d52f1adfac3c", "d582340dacc2", "d682ecaae824", "d6e43f4b9f55",
    "da8a1fe133d9", "dd7ab96cd4ec", "de9104525ff3", "e04c698b3f38", "e0a47c884519", "e1087caceea9", "e26361078c8c", "e2b6aba07614",
    "e32a0382afe0", "e36173008376", "e40761e2fcc2", "e626bec88f73", "e6c02c4cf930", "ec5ca36e66ac", "ed3df3ad2761", "ed9564d1a1c2",
    "ef1730c44daa", "efe3c0f33b8f", "f0c014b5a8cb", "f2090c92fe2a", "f43f50f95b08", "fb8d39be6e2a", "fc6be8120d20", "feb1881b9b24",
}
assert len(HIST_P2_6_V4_TEXT_SHA12) == 160

# 160 frozen P2-6 v5 (vision_lex_blind_r8) SHA-12 digests (meta 1FE908D77E42)
HIST_P2_6_V5_TEXT_SHA12: Set[str] = {
    "01f0d594bfb0", "02182690c525", "02695e9b3b03", "03d96ced35d5", "0468adb7c93f", "04ea29b9005a", "04f325b63c7a", "093c425ceb5f",
    "0abc6dcf12e5", "0ad142a1d883", "0adf4d2949c1", "0b2daf5788cd", "0d398ceb86b6", "0d42b8e0b1e2", "1649b256731f", "16e9b8e0bfd9",
    "183542e2f2a4", "1d28b4eef8b2", "1eddb91b0273", "1fffda9b9921", "20024b11d711", "22baba0ae810", "23f48b52091d", "2bda5b0037ce",
    "2eb67ac2b6e7", "2f1d492fbcaa", "2fa46ed985a5", "303293dfc459", "313b1f247078", "318ae1f81d10", "343d64e96d82", "3a107d11f1bb",
    "3c0f1c15833e", "3d1e66410fbd", "3d36a96903b9", "40295782b568", "4156a60b78eb", "41853c078fb0", "4a8e17f78bcb", "4d94c74dd9bb",
    "4f27962de281", "4f31fd597f2c", "4f889cb96d03", "4fdaf22464a1", "51487247ba1d", "5716e2a67cb2", "597d49fff3bb", "5c27fe3ec9d3",
    "5c57f6278c3c", "5dd0684e9b51", "5ed61939e887", "63ecfce43fbb", "64f22b0516af", "6620eb21825c", "6718882723c4", "68697e619aa4",
    "68b7b50f04a4", "6949d39ea30a", "6a018d54d973", "6afc1e9dc70e", "6b0b5c1b17bd", "6baa9c02952a", "70a2cedf06d7", "70d2c136c3ff",
    "750299518cf1", "761a80b1e95c", "785bdfa7dbaa", "7a1eb1232470", "7a238fa9cfaa", "7c55da475859", "7d3f1b06b647", "7f7d62826509",
    "82d2bf125da3", "84ae869e28a9", "84ca31ab937e", "84e368fb952c", "86a511b90a58", "86fc153b9cb4", "8a094eda95fa", "8c5409ca01b2",
    "8ca39846dffe", "8cec0f34b119", "8d8f0bb3b7cd", "91e698f56c5c", "92378266a551", "923bd7c30a4c", "929599c1ae5a", "9498845c28ae",
    "954d00bfe699", "95920dbe93f0", "95ca850d7b80", "96ce3d130f5d", "98337127f8c5", "985e6009903c", "989332122785", "9a88e731cdb0",
    "9ca35c5bf80d", "9cb7ddf9b147", "9e1a0ee33f2f", "9f55c7cf4085", "9f5ece687d3a", "a08d7b5d6c97", "a25cbf2dcdd4", "a5663c194d33",
    "ac0906d62adb", "ad9f9aa3e9d1", "adcd5ccac1b2", "aeafdfbabd18", "b040f2dae3ed", "b1cd7b9ad4a6", "b39147af0499", "b4027495397e",
    "b43f564b02f3", "b6df33619eb4", "b7488c2ba6c7", "b76500f2e8cb", "b775d208236f", "b7d2ac0a28c8", "b9b4f7727daf", "c0a6f4e18a70",
    "c0c5966efc21", "c2acdde69a14", "c6d9ff5981d6", "c7076f811da8", "cb81b0069aa7", "cc950ff87c47", "ce7d1986e919", "cf97780b2b27",
    "d04c95072687", "d197d97f1797", "d264e39ced7d", "d35d36f810b2", "d3eb310e1b3a", "d576cddae03e", "d9ced9b1daf7", "dc5c5abaf42c",
    "dcac3782d861", "e33c8450040d", "e4385d1cfd71", "e4bb4e02b319", "e4c36907110e", "e574014757b9", "e94333381dbe", "e9b95faeb442",
    "ec2bf72d98ff", "ec8d5a70e7d7", "ed7bddb8b7bf", "ee33816ed80b", "ef1ab1587dd6", "ef4bb6704d06", "f0881940ffb4", "f3681f406ebd",
    "f51a522f1367", "f59797910f53", "f65085a008b1", "f6b59622e2a4", "fa58e25e05ac", "fc9ad90cb31c", "fecddb8ba35f", "ff6ad2e38cce",
}
assert len(HIST_P2_6_V5_TEXT_SHA12) == 160

# 998 unique canonical payload bodies across vision_cf_r3 + v1..v5 (meta 156AAA7AE23D)
HIST_ALL_CANONICAL_BODY_SHA12: Set[str] = {
    "0164676823cc", "01b69bd28a69", "025a501c5729", "02c37ad59682", "0301cdfd6fb8", "033c09423779", "0388ef4cd849", "03b6a0c1282a",
    "045db37b610b", "047265fe04a0", "0487791aa5ad", "04c1b32d49fc", "0525f37d7170", "0548fda4e6dc", "0553d461d5f9", "05c1dbf2d952",
    "05ed0792630c", "05f10beac357", "0600a985d986", "06373390f927", "06551360cba0", "069e90b480a3", "06adf7fe01cc", "06ec4d9f5b0f",
    "0702943bd7b7", "084b771bbe91", "086a7967469a", "088d856711ea", "08dfc7bd27c8", "0924ded6f9bf", "093d6aef1ed0", "09677b9a4f39",
    "09b0069c5b95", "09fcd501a183", "0a05d7b27cc7", "0b05c5920930", "0b252c4eeaeb", "0b303cf2d8eb", "0b495c6e2ef3", "0b4ae73015e3",
    "0b77addd05b0", "0b9280c2dc52", "0bbfbb45062f", "0bd7a73c1de3", "0c39dc1cb333", "0c43c8c06290", "0c7b9e796e07", "0cb9500793b5",
    "0d3ae6a430cb", "0d562580f03c", "0dcc1838765c", "0dd1f9cececa", "0e18e9081111", "0ef0e83ce8dc", "0f3e067b16ab", "0f66f13ac3ed",
    "0fee1fd76a20", "1001a03b8201", "100e80d57964", "1135a41ba4f1", "11dbc837d907", "1221ff571971", "1235c4511b21", "123edddf97be",
    "126650fa8512", "126d204fc89a", "12775de4face", "129fc77d1010", "12dae0a863f7", "132ec29c3f33", "1347c510ee3e", "13a428ad1d8b",
    "1417b2beefa8", "14553a4621a2", "14d35ccc1969", "14d58a8e45ad", "155a4b9d8b0d", "155c164f9dd1", "15744e20681e", "16ea64167970",
    "16eb52d6ffe9", "173d90e8c296", "1767e507363a", "17a5a7f6998e", "17cbb501a92b", "18482e8a7717", "18d19dad3c85", "190adec86b63",
    "19581e27de7c", "199c1fb7819b", "1a0638e25bc6", "1a28c930772f", "1abfc681cc9e", "1b94fca657bc", "1c4179ec403c", "1c542aca03d8",
    "1c784afce7a0", "1cd574fbf39e", "1cfabc13ea3e", "1d5ee4a9e03a", "1d63caef7e18", "1dc178accd46", "1e4a1682936e", "1e73be7f4123",
    "1e996a0f0419", "1eb82d9a102a", "1f07b02e4c3a", "1f2429d92e2d", "1f2827499d9e", "1f7161c1511c", "2062443756a2", "206b89b2c65d",
    "20e54b38bd2f", "21275c6bdd26", "21293bb215a0", "216fd74939b1", "218584514a2a", "21c557af289d", "220392c1c460", "22099e3d642e",
    "223102df4e04", "224e5c4d58fa", "226aab28f9dc", "22771a910a3c", "22db14afae13", "22db20fc4938", "231452bc0764", "2374ed649fbc",
    "237cd575b557", "23a9c8fdf897", "2468b8291295", "2470c3746c6d", "249374b84eac", "25140781135c", "2591be05f317", "2593989877da",
    "25ae0d5466e4", "25b1a3f9110b", "25e55514ad00", "25ef911e173e", "268ed73228d3", "2690bd04476b", "269189376436", "2695b8cc5772",
    "273d601c5f05", "275bb020b43e", "279c750577a4", "27a2343ad13c", "287d98b84243", "28b04ee1d383", "28d661f4e8a5", "2a882e5bd274",
    "2abaca4911e6", "2ade448227a8", "2b35f00d9280", "2b5d4a80fcd3", "2bd277229b8d", "2c2019bdf838", "2c2e75ac0fc6", "2c624232cdd2",
    "2c8990942aea", "2c8f131fc4c1", "2cb79bd0e703", "2cdf2c8ee7a4", "2ce2394d6b2b", "2cf499ea4016", "2d28ca242c64", "2d37ef562aba",
    "2d63684d328c", "2d813ede439d", "2d9b3d523f03", "2dc612ded271", "2df004f96d5a", "2e1e5ffd9406", "2e336ed8fd1e", "2e754b439acb",
    "2e81876252b1", "2e86238adc3d", "2ecd187aaf54", "2edc0a831392", "2f9acb02faa1", "2fac30107c73", "30058ff2edba", "300ce0670cd4",
    "3042ce424783", "308d736f4970", "30addb81599f", "30b16f9839b2", "30f7a816e29f", "3102a9422911", "3112d1b08ff1", "3129e94e5087",
    "313d6fac7bc5", "3153cc6efcc6", "31c80e7032f4", "31f128ea05c7", "3211e5df885e", "3280201dc02b", "33480dd7192b", "33b5ccfef660",
    "33c9896282f8", "33f09a80bff0", "340ef124df4a", "342f34528e2f", "34edde5c2adb", "3514acf61732", "3525aac1195e", "35659d1c1282",
    "3577ae1e780e", "358b2f7e7d2e", "3695354e0b49", "36d803287c39", "370dca64de62", "374d71131bfe", "376a1060d93a", "377ade3ad850",
    "37fe96b272ec", "3836385fe8fc", "384b74293a7c", "38a012023782", "39217b7e3efb", "39609eb3959c", "399804427ff4", "39af5a57bb35",
    "39ca0699b429", "39da3ff0a368", "3a024ee4b8c9", "3a1540f35fb8", "3a25c84c50a4", "3a26a8ae1b35", "3a59f463f92b", "3a71599a62b5",
    "3a831721728f", "3aa4fc98efd3", "3ad0715a9902", "3adf571ee7d4", "3b0a914b6a4e", "3b0d897d61f6", "3b17cecfa689", "3b4e6e44e5eb",
    "3bcbf173796d", "3be947dc42e2", "3c0b127cbf20", "3c33bbaf8e2d", "3c972f7378fb", "3c979c90d05c", "3cac977a944b", "3d12e70218a7",
    "3dc573ef5142", "3e163a2d49ae", "3e9394785559", "3e948bfe8d9b", "3e9f47e9f4dc", "3f02359c1789", "3f2e6c4dd035", "3f6685ae7647",
    "3fe3bb3c9ef4", "3fe49462836c", "4004e779d875", "40371faf2cf1", "40438071b0b2", "408121751714", "40913cb7dd26", "40a54dd7a042",
    "40a6544b4301", "40b6b7ca5965", "40c05fc5dfc6", "40c48604f93d", "40e1ba7b8821", "4177dbd89fe3", "417e875bdb1a", "41b98604dbc8",
    "41dd69b96d70", "41f8c8c0e51c", "42780db2cab8", "4294564bef97", "42a2184e667c", "434b5437b755", "436c8ee9b610", "4401ef889781",
    "44373ae777b4", "4468580e7507", "44ddadce22e8", "451e2491b777", "4535392db031", "456b5eaddba6", "4570ed58ef30", "4579ae3c8ceb",
    "45918995ba94", "45b3b86a88a6", "45bfab9592c3", "46050e63eaf9", "46bcd1ce1b80", "46d1c0faeded", "4751becee506", "4786a21cf708",
    "4812742f462a", "482051bab6e2", "482e26e3e679", "48648d3c6864", "4884088be55f", "488b26eede68", "489144d80f22", "48e6faa94acb",
    "49b3d79eb2ed", "49ccf8f749ea", "4a45a4ffe9ae", "4a5ab44ce50e", "4a9fceb83d37", "4b227777d4dd", "4b67ff61bc90", "4b81857206fd",
    "4bd710cfe1eb", "4bdfef7dd167", "4c0670dae69e", "4ce80c37a5b1", "4d140c6c7879", "4d2fec2183f2", "4d48a0762794", "4d7b0ac793b4",
    "4e07408562be", "4e3f65438cdf", "4e68ff9b82d7", "4ee4a2569421", "4f5adaa15f7b", "4f784e409983", "4ffd272fb4ab", "5055f28479bc",
    "505efb266cba", "50aa9df56624", "510307f8979a", "5126740af8d2", "517c75394a96", "51a311cf51f5", "51e8ea280b44", "51eb76be3866",
    "52277cd1128a", "525c7801d636", "52bb4a0edcca", "5344c4110f48", "53468ea6dfba", "54c9d5d4433b", "54d051c3915e", "554141a89831",
    "55647fc16a48", "55bb048df43d", "55d373e1c6e6", "5645db1c47b8", "566b4dd83396", "5678a9db00b6", "578a7f1116cc", "57a78799aeb3",
    "57ba4a2bcc47", "57bf380352fd", "57c7fc8439e3", "5885a19d7f31", "5897a56128a6", "58e0a8d59e55", "58ec306fd114", "590f8180b051",
    "5984b0d27fa3", "599e1e32cd47", "5a07f1f5eea8", "5a73b3973728", "5ac717735a7c", "5b49669b2377", "5b8d422224ea", "5bb0f6341599",
    "5c8f435aae96", "5cf4922a2f58", "5d2d61294ba6", "5de9ef6b0e97", "5e36536c5396", "5e9ac0134692", "5ec213791e1e", "5f31e28532ce",
    "5f857e126b91", "5feceb66ffc8", "6086487badbc", "614d3c7fc9fa", "61e5893b8af0", "61ece333188b", "6253008398d6", "62a1b7d75ccf",
    "62b2a292b078", "62ff2b69d6c0", "6334002b782d", "63ca9907fc3b", "63d2dbc717f5", "64113cdee1e0", "6421c7cca4ca", "6484b39b2592",
    "64cb3e59db9d", "64cf5873d56e", "64d0e0b3a36b", "651044c4c831", "65108f2633d9", "653af6256ab9", "656d315188e9", "65f1a09394e5",
    "661cbe2dd633", "666b187490bd", "6698e0059be5", "66c8e1d865ed", "67137664bf2e", "67a1709cbc51", "67e1136b3705", "67fc3bdedac2",
    "6854f6b46d72", "685a0bea1c64", "686e8eadd242", "68decb90646d", "68ee8a1c3aa9", "694a3e21ccab", "69c3fbb31ddb", "6a14d3c3778b",
    "6a2f5f35d596", "6a7313a7ff86", "6a9b641e50f7", "6ad5bdea9df9", "6b63c914f1f0", "6b86b273ff34", "6b93c4ef6486", "6bdef9094acf",
    "6c0aef304fc7", "6c0cf7b63cde", "6d00d58fc076", "6d53f1a5d221", "6d6718116e15", "6dfc7542c4e5", "6e07cef98a1f", "6e35a5521d93",
    "6e55ca56060e", "6ebfd5d9f046", "6ee1be30443a", "6f04310ed3b6", "6f84841cd928", "6fa4adc04cea", "6fe2472bb57e", "6ff0b39414f0",
    "7070b2adf15e", "70fcf996e8a7", "7102bbc3a564", "710e76d6eeb6", "714fa3c581ff", "717957ec3907", "71b7dbcd91cc", "71cfaefac2d8",
    "7220b6179e55", "73604a552ed5", "736c2c0c9c4b", "73b046ad6684", "73c7b41d6b30", "73d51b20674d", "73d765040af1", "73e819060796",
    "73e8a15e866f", "745183d3fe9c", "74753534a034", "7497af35e08f", "74c6af82e377", "75953448e757", "75c0843c38ad", "7634e186e9dd",
    "76541b0df4ab", "765ad781ab07", "76722bce1889", "767237d973ce", "76806d4a51ff", "76a390f6d2ad", "76de8469a199", "771649a4eb45",
    "773e04e1906f", "77b450947bb5", "77bc2b0a0754", "77db19c6c465", "786946a6f45c", "787009fda9b5", "78ae4b6321f4", "78eec3b19cf3",
    "7902699be42c", "793cfa5bff0f", "794f353eb0e8", "79f5e6e35ef0", "7a24c05c1cca", "7a810cc5776d", "7ab5a1eccc53", "7ac39407deb5",
    "7b03e3b8a65d", "7b1a278f5abe", "7b59332ceafd", "7bdbbe409658", "7ca6cb023de6", "7cc8df8cadc7", "7ceee1af108e", "7d0460c2fd4c",
    "7d3f709be3c2", "7dbf8931035b", "7e8c8ffa7322", "7ea87b0c56af", "7ee01d0e9041", "7ee773141e41", "7f0d3d685956", "7f5ff4f5ceca",
    "7f67e25dbeb3", "7f989cf2fdbd", "7faa94416d5f", "7fbcbcb9ff74", "7fcbecb56487", "7fd27e726374", "7fd7076a8062", "7fff25cb91b3",
    "8052f6f3f550", "80732cd825d2", "80e067443dab", "811881cf4fea", "8129d240e307", "815981146edb", "817ce2818134", "81a5848ef6b5",
    "81b3ea779872", "81b94e6c0b76", "82939a16eadb", "82a5609389a0", "82eb3b07b3dd", "82f2aa476b56", "8321d6f5371e", "838e816ed9cf",
    "842dfdf4f494", "846dc7c427e6", "849a3a60fedd", "84a3b8b4d6b0", "84c88743ee0f", "851be8c80d76", "859e5e59bbfa", "85d2d9fc9429",
    "864326eef6c9", "8649afd33bd8", "86985efc14f2", "86e3a79e40ed", "86f60dda0877", "87381ec43a89", "8744ff0806e4", "878ea2346d27",
    "87f28376b0b5", "87f6c0815315", "87fec9355332", "880b4128ca6a", "887d4cd3976a", "8895d197a7b6", "890e4d1b6712", "8936bd700e2f",
    "898d1872f9c9", "8a516b7a7447", "8ad9de0c1767", "8b6a6d08cd45", "8b793df0a6da", "8b940be7fb78", "8bb5be283bfa", "8bc58477d908",
    "8ca515ee2f02", "8d06c5dd5fce", "8d54f9254f66", "8d58b359707d", "8db9ce296ba9", "8e3220ea437f", "8e5079f695d1", "8edb1ff58932",
    "8eedf00cfbc2", "8ef2ceb4579c", "8f00caf7a45e", "8f34ed43fb91", "8f7187585644", "904a5ef99fe8", "908cf0ca9711", "91e65fe9f2e8",
    "921a9477647e", "9278f6ef9cd3", "92fb2b91c7c9", "9363cfca360c", "936b7f1031c4", "938f00a6cce4", "93c0a4708b9a", "93c0fa4f2dfe",
    "94423bd4f677", "94cd6836c918", "94e02a3ba161", "94f8607915df", "951488425ed7", "9523c3704f24", "9529af587917", "956fef18902a",
    "95a699ab103c", "95b36d1ff8ee", "95f97fedec4a", "960d6b650739", "96c893f10850", "9787393a915b", "978aac5ced72", "9797bf08e94c",
    "9877562ab0d1", "987f4f49dc3a", "98bc0ab81352", "98fe76b76644", "9962355a661c", "9979435cb31d", "9a10d4fe694e", "9a5d10f5b26c",
    "9a6ece90ca2b", "9a7f5bd1d967", "9ad6a98bf81e", "9b5686af4388", "9b9864787828", "9b98d0d9e008", "9be4a167b470", "9bf4e3116f6b",
    "9c257b78162c", "9c524fbae662", "9c5a3a842143", "9c8ed7b4c7d2", "9ca63fc22ee9", "9cdf2e055e7e", "9d1415e69b81", "9d5470d006a3",
    "9d6c5e8b6590", "9de62f3c750e", "9ea5b9fd017b", "9eb328f15370", "9ec9f9e42bf5", "9f8006f30728", "9fd141414dfe", "9fecca9b21f5",
    "a00c1318ccc8", "a04fbbdd4011", "a06465a1e1b5", "a076396abfc3", "a0b35937d5a4", "a15908bef949", "a161eeac64c0", "a1ed6ae8a910",
    "a1efca9bfe03", "a1f44b36ad14", "a207c61df695", "a2cba7cffeae", "a2d2092bbf49", "a2fdeb79cc87", "a3158d4351de", "a33de30a46f5",
    "a3682c5d3d5f", "a3adff7be198", "a3bc094e7795", "a3be3590b23e", "a3db78531132", "a3e060e7bf88", "a41720e42e48", "a64c7ec6444c",
    "a6694f8e5311", "a6acebdef497", "a6d1874482a9", "a6f45ab657ba", "a7060565cd31", "a771c2caaf7f", "a7d3933af23b", "a85adef92117",
    "a8cd1d775bc1", "a91200fd417a", "a9d588bc81ad", "aa0eaa6ebb85", "aa137e521459", "aa69ed23467d", "ab190408b8d5", "ab516dd866c1",
    "ab6bbff249f1", "ab7d1995bf18", "abca7ea17f6b", "ac2085f32702", "ac489cd8147a", "ad6114d04e65", "adc2646445fe", "ae701d2e8e67",
    "ae856c22fed8", "af0991379aa0", "af0be3b630fd", "af2a0dfe356f", "af6316e5a6a8", "afb6476b9575", "afc660b9c40f", "afd474b5389b",
    "b05167002b7d", "b0b568828d44", "b0ba09242c0d", "b0bb20b8068e", "b0d63291ae50", "b12a3e2972ec", "b1550a63e2d1", "b1618b1345e4",
    "b2315ebecf26", "b2471532a541", "b2605ce09a99", "b275b189977f", "b29a5c4d2d58", "b2c9b90f9659", "b2da19532519", "b2e2763d65e2",
    "b30a7c7915c2", "b3171bb3fab9", "b3389bf86272", "b3baff5f3202", "b45f3800ba0a", "b4a45541de75", "b4f436cafda0", "b5358c6f4e6e",
    "b5f63fe18463", "b64e843cf0fc", "b682fe828d23", "b70e0fe5e892", "b72ef8f9baa5", "b7b580f8fad4", "b7b889d0dd52", "b7d0ff2b2e0f",
    "b89dd201f99c", "b8cae59a20b3", "b8ce6d0b962e", "b8e5b6209ef7", "ba09ae547abf", "ba1feab77379", "ba1ff658e681", "ba6a10982f7a",
    "bad0c8e1aa80", "baf354102e3d", "baf62e7aa46e", "bb011fb3ae0d", "bb4f71c85635", "bc4f79a237bc", "bce40ff92c10", "bce84e125e52",
    "bd42d5ffbd29", "bd659afdf8e7", "bdc13a4a63eb", "be129895fc00", "bf27d889b5d7", "bf2ed79f8124", "bf8f98cda3b4", "c00f50795523",
    "c05fea2b1df8", "c07aa4484340", "c0a0f0466a13", "c122c79de792", "c13ffce09850", "c16f1770e144", "c173946c2e49", "c18a1e2f8364",
    "c18eac0b1d46", "c1a71393cf6e", "c1cfcb7154fe", "c2150765b190", "c264b5eb4180", "c2ba18561ad1", "c319d9673836", "c35727e57fc1",
    "c36445bb3de3", "c374f205bb40", "c3eb13d04843", "c3f638a7d2d2", "c449e72c0693", "c453c0bb1576", "c456cd087f00", "c47aa6859ac5",
    "c4b0ffb6c018", "c50270b20410", "c57c500fb7c8", "c5dec1681323", "c5fc363d4694", "c64bf03a2049", "c65a73814cac", "c667ee22b92f",
    "c6cf97020b12", "c73ceb45759f", "c7410e93f0c4", "c74b8e093cf3", "c74c6cbcd0d5", "c7a7203c7938", "c7abba288052", "c7f50c948c2c",
    "c844c7a10801", "c8d303453885", "c8e34ba48e39", "ca43004571f5", "ca464dd8f667", "cb1f90f003eb", "cb2e20b54cdd", "cb8360379c4e",
    "cbd03e4de55f", "cbf81819cede", "cc3a12e24739", "cc45af11a9b7", "cc5b2affd5e0", "cd4d737b1ea0", "cdf7d09662b3", "ceb431b7e655",
    "cf19dfe8a83b", "cf4e8aa7711b", "cf9dcf6da8a8", "d067ba338803", "d0bd9e842b52", "d10e0c2b6fe8", "d1bac49dab00", "d1d20d932a92",
    "d1ee2c2609cb", "d21d16c42308", "d2a133d3ce5f", "d2b30806bd0b", "d2f5ea827456", "d387c3a37a9e", "d39370000d0b", "d3d320a14cde",
    "d3d6e308cc0b", "d4735e3a265e", "d47f975ffa2c", "d481c1cd08d9", "d4b5779007eb", "d4ce32043a17", "d4d11bb20e42", "d5139782d4bc",
    "d529e1d03dc7", "d53c3c4ae032", "d58758af7787", "d5cc1f68b6af", "d5d453336063", "d613ec4c1994", "d65691c10f8b", "d6d2165bf613",
    "d749825db059", "d7b35617811c", "d7cac77331f0", "d84a8e6acda9", "d88433e49941", "d88ba943de47", "d8d1eff071d4", "d8e28b2a3798",
    "d907d22ad1c1", "d91699598958", "d9198b4e5da4", "d92b03702503", "d9a9bf66efff", "d9e1187ac3eb", "da0efc081bef", "da102fcb5342",
    "da29018a3223", "da3ed0522374", "da97a4838847", "dae3ab13988f", "db40a2a24a29", "db57fe58349e", "dc152b44497c", "dca0d81acd73",
    "dccf5f585492", "dd038ca26658", "dd14eb8933c7", "dd6eb092e07e", "dd816f9099ba", "dda5ed6d732c", "ddf329d93bb7", "de68d6d0df0b",
    "de72506edf76", "df67efb9a22e", "df9a7db14a4f", "dfb5ff119282", "dff4b9e6efc8", "e040c3795ab2", "e09361f0d5d9", "e0bae0a36fea",
    "e0c340b33eb1", "e0c5668a789b", "e0e284affc8a", "e1040090f5f8", "e10a39fb59a0", "e11bb7ea741d", "e16861d7075f", "e1843b077381",
    "e1a11fffe436", "e1e3c58c29ef", "e22714d9982c", "e274287d1992", "e2af7497ded7", "e3073c33df2c", "e3f5ed92d807", "e426bc2bcf3f",
    "e50fa6e1444d", "e5302b7511f3", "e5c05a8e00d3", "e5c4b95feedc", "e6199587d11a", "e629a3ae6ba9", "e644dfb4a172", "e654d92af617",
    "e6a5f2f3c29d", "e6c366187c91", "e6d28b4957e4", "e732f0f96160", "e7d1eea2c353", "e83453d7851d", "e8425b1efa6e", "e87ba81baae4",
    "e8ad8ce7e966", "e90db2129560", "e953321ff176", "e984a76c7391", "e9b88a1ecaa7", "e9c8039e3ed7", "e9e217e48966", "e9fb95ed213b",
    "ea1fc72385d7", "ea22014464e1", "ead0519e3e2b", "eb3be230bbd2", "eb7f057bcd8c", "ebda877cf9b3", "ebee05f6f7be", "ec64218bfce5",
    "ec688e43da64", "ec69b1517584", "ec7a9c0f10c3", "ecd4ced553ee", "eda717bbeee6", "edc8b0c5461d", "edd6b6c20463", "edf2fa675290",
    "edfb52d46a40", "ee28fa5ec6cd", "ee4663a92f25", "ee5bdac6e105", "ee80ab4d8d28", "ee95c93c9a77", "ee9d482242a9", "eeade0c00b54",
    "ef0ea7bec673", "ef1007a6ded7", "ef1e90d62c49", "ef42ccb698df", "ef4ab47b0b58", "ef4ddbb2e2df", "ef55fb80c548", "ef60a0c73cca",
    "ef72e786799e", "efb30827da03", "efd0db6e845d", "eff9c8728117", "f08af68e151b", "f0e8dac4cc3b", "f1188c08a8ae", "f134e727b3fd",
    "f1627aa9cebf", "f169e7377c56", "f1b0d7baad38", "f1bedb1c801f", "f2395eb6d85c", "f2445e40a113", "f36773d19325", "f418f39fd8e8",
    "f42c68b5f176", "f44d3d6455d6", "f466bcff0473", "f483e2da0c26", "f4a307834ead", "f5109c28365d", "f532bbfb9503", "f5442af30fa8",
    "f5870ef2fc7f", "f5b243d6b73f", "f5c55e1c329b", "f5d9dfead4f3", "f6defedb1d1f", "f6df67fb3a7c", "f747513d1407", "f79daef9e0eb",
    "f83cad9ebf3a", "f84199780d6b", "f888f4717a34", "f88e71f7832d", "f8e632ea47a6", "f8eee8195ce0", "f9070050fb1e", "f9f9ef5d0725",
    "fb9000eaf75a", "fbc3eaa9f97e", "fc01532e61a2", "fc42d704edef", "fc9cb7216578", "fd039ed733c2", "fd0cd91e588b", "fd71978e35a0",
    "fdc7d28bc0ce", "fe1f2e5d21ff", "ff70510c044f", "ff87ae140990", "ffda5de80f84", "fff50c82fb4d",
}
assert len(HIST_ALL_CANONICAL_BODY_SHA12) == 998

# ALL 1084 CJK chars appearing ANYWHERE across ALL 7 prior corpora (v1..v5 + vision_cf_r3 + full U-6/E3, meta C240754B14FD)
HIST_ALL_7CORPORA_CJK_CHAR_SHA12: Set[str] = {
    "001d9c64f7f1", "0066134b36c4", "00a9d5bd97c2", "00b546c94401", "00c67664c108", "013e76a0f172", "018db31863b6", "0212c278069e",
    "025d82dcaaad", "025de7b314cf", "026b934b12a5", "02834b848468", "02a609c6a6fc", "03267452f39d", "037bb71227fa", "039770cc0fbb",
    "04012b549a93", "0448aa8ab638", "0477dbbdee99", "04ae0af1e259", "04e45efb3be8", "051150a59704", "05ba914bb430", "06441d6b046a",
    "064942f0e93f", "065742f30c95", "06f2f8e0a8f4", "0711b934a291", "071467179d21", "07d5e8516b41", "081a3f6c063f", "082c4ae74277",
    "084700c83146", "084b42f6e95e", "08b17ebc753d", "08b2018a055b", "08cacbf0c32e", "08db224bee28", "08e2725ce120", "08f4b738942a",
    "09152a2380b0", "092e4d5a181e", "09315caef7f1", "094a14694a14", "09680c3fbe7a", "09c7804e4ff8", "09e7575fcfcb", "09ef254916e9",
    "09fb6df50f53", "0a15957bf9ab", "0a7c7e1ae4ba", "0a9e67d76eb7", "0aa288d59e65", "0ab4610b9257", "0ac348599b8d", "0ad09ff0599b",
    "0b036344ce22", "0b44401f360a", "0b56e6349db2", "0be83928ea1d", "0c62b4b7ed33", "0c806d3c7818", "0ca502f6699c", "0d2c43256849",
    "0d68ed36c601", "0d82b9f26497", "0df737cb62bb", "0e28c4d5b7f2", "0e3d8855d649", "0e63c34d213f", "0e8597a9d5c1", "0ebc82cbcdd5",
    "0eda571dff15", "0f9effe3a253", "0fd8abd280cf", "101e8536327c", "1042f3e713e2", "109c3c1f43ae", "10d30219085d", "116f3cb4ee89",
    "1173ef0b8d7c", "11767caab031", "120c48da0b4d", "12322de2bfa8", "12404a0b6381", "13c12b064b63", "13dcab3bd09e", "140ede26426d",
    "142a111bdbd8", "1431fd3b0ae0", "14fcf0c4d7e6", "150617a89b44", "154e30067435", "15b7f7a95c1c", "1655bc5e4e7c", "165a39635edb",
    "16832463ba57", "16833aa2becf", "16c7f3c903a8", "16f57b4e6a76", "172fb7e67b9b", "17a9facf4f4b", "180c4d78e9d7", "1871966977bb",
    "189c0997b2ba", "18b47baf4ea6", "1917a52c057a", "193632bffe7b", "1940119f0571", "19657ba607b3", "19aa2e04093a", "19fa46a0f233",
    "19fc45742bf1", "1a6199cedd69", "1a726269da0a", "1a7b61344813", "1aa9c4170bdd", "1b0542878c67", "1bac16bd0a65", "1bddfa595365",
    "1bdfbc612391", "1c38ce1bc180", "1c59564ec66e", "1c92ba3f6a4c", "1c9edc9e34c5", "1cc19d290f3c", "1d5c1287ac97", "1d5ff62fb06c",
    "1d8fb5e34e43", "1d9102cec26b", "1d9c1b82db6f", "1d9ed569515d", "1df9720a3e58", "1e841e877cbd", "1e8cfb3147ae", "1ecd10d4a775",
    "1f20d2e4d21d", "1f863793c6f0", "1f9ac755e301", "1fa71e77ad26", "1fd3686a0aec", "1fde47e2efda", "201af5fc3a9c", "206677819510",
    "20989e742625", "20dbab77b8f9", "20e41455edf4", "20fa58fb5685", "21172d5282e8", "214679b1a4ea", "2148f60f4f00", "2175a19ace96",
    "2191cda8a545", "21c8f9d020d3", "21ec3c96f351", "22430a12b363", "229920a6b61e", "229c02a0b53a", "22babb0208ea", "22c95798a932",
    "22daa64ed68c", "23deabc9aa3e", "23f7ee596b4c", "23fa6f37cdf0", "2527ecf9122b", "2538b5005cd5", "256ddb977dcc", "25ad4ec8c544",
    "25afcbfd7bd7", "25f612e055c9", "260bd8046266", "2656554e49f4", "26a10362b1e3", "26b9c4d2448e", "26d34c2da863", "270f56767320",
    "27250da81c0a", "278fa49cb5e2", "27a390825a92", "2805e1ef3f01", "2823013e6931", "28354fbb7add", "2846d6305575", "28c59a414e22",
    "28e0bba69ee9", "28f3d33d9462", "29724f74bb79", "2978ed85cb04", "29e475b344bf", "2a36884e2075", "2b30dbf16241", "2b684a9bc670",
    "2b7f95d215c4", "2c467d367392", "2c739c1c3871", "2c881c4923a9", "2d161c725a5e", "2d19b08e836c", "2d2ad7bc5be5", "2dafa1780f6e",
    "2df23c9b4094", "2dfb6f5012b3", "2e2eafc5e258", "2e58aa749d4a", "2e86dcd83201", "2ed7dc416230", "2ef3048c850e", "2f19526ceef7",
    "2f8267a89ad5", "2f980c6050a8", "2ffc1cd27d28", "30420aa2b7ce", "30e9a99125f5", "30fb17365e0b", "320d1ab4f80f", "3265cdd08afe",
    "326653ee818b", "3281e6bbe759", "32ad822fb232", "32bd97013331", "32f573b748b7", "3303448f5bf7", "3342f4fb437f", "3366645622a7",
    "33956282f6ee", "3399a0e651ad", "339bacf40305", "33e3580c0931", "344180494063", "3459f0b955dd", "345ef74bee44", "34ceaffd8849",
    "34eb96f43db7", "350a63d0d122", "355ec0aa93de", "358164f771db", "35a943e91674", "35d49eacbe7a", "3632a77f010c", "3677ef77b157",
    "369f8e381003", "36d5d011d7db", "37448e34fdd8", "37e73021d3b8", "382557fee232", "385a845b6094", "388aeb87e0cb", "3895f6471413",
    "38979bf0a45b", "389f59b43227", "390bc2c67f94", "39a06e57b40f", "39d567f3aea5", "3a5608f26978", "3abc957a4e9f", "3ae48c87ae03",
    "3b195f0bba10", "3b225fe7d3b4", "3b323c4d052a", "3b693b9e16b9", "3c0ec08400e5", "3c6ca3769048", "3c7d528881fd", "3c9e2b15c80e",
    "3ca08af3e99e", "3cb8d1629395", "3cc493bc5b3b", "3ccf035260d5", "3d0768967fbb", "3d41e8903149", "3d547b4c1061", "3d7114281f5b",
    "3d776eaca028", "3da215f0fce8", "3da2931fc42b", "3dcae0ae0b0e", "3de25764fd32", "3e07438b0338", "3e1523afb547", "3e81ed7d87cb",
    "3e99b40c4d39", "3eaa170c3372", "3ecade35371c", "3f2b8e92f695", "3f5565b5991e", "3fb1066f35b2", "3fbcd5393d6c", "3fe191edf675",
    "409e2c3882c9", "40a9ba3f8ef8", "41008c62bf1e", "413c06bcef7c", "41a4a77c94a7", "41aae3ba33d1", "41d0da3880b6", "42269e2627f4",
    "4232d6f773dc", "42432e177334", "428cf29b5093", "42abb81858b5", "42f55084b3c9", "4302da3d1fe8", "43135e655866", "4339ce0851e3",
    "435077474199", "437426290a37", "43991cbbf5ea", "43a5b4e8d37e", "43cc0e669223", "446ad4e93b26", "4486490f91c6", "44b54f5ad98b",
    "457750a3c0fd", "45cd1be0a65d", "468ba480bdd8", "46cc24dff93e", "471b2d253aac", "476627e6034b", "47cc8021ca22", "47d129f6578b",
    "480290d51f08", "481f214b411a", "48272de6ac5e", "482a8ea41ef4", "483f45892bb4", "48953f88b7a9", "48ad540c6c09", "48c518de61a1",
    "48e3a023f899", "49c5c7a0c4de", "49da61ceeea2", "4a5ff677e1db", "4a7e9a926adb", "4a8bf6613ec7", "4b3f5e35a87f", "4b446753aa88",
    "4b45e4bb5479", "4b6fc59c7de5", "4baa5092d94e", "4bcf9c9df8c0", "4c4700aeb09a", "4cb8136c14f7", "4cc7b00050cb", "4cf80999c7ff",
    "4d31895accf6", "4d5f7e15c8a5", "4d9793674876", "4da937836842", "4de580d39161", "4e187edb7300", "4e7573d7ff7d", "4e7b9204a9a6",
    "4ebb1731a72c", "4f25f5887894", "4f5bc5bf7abc", "4f720015bf9d", "4f8b22e84a80", "4fcc62369cfc", "4fcf756f3b69", "4fdba507a48e",
    "50272827b8e2", "5069bcd7ba7f", "509c2a12da7e", "50c2f95d83ce", "50f5d65d5729", "51289ec504f1", "51a5d681a99c", "51a75f4634df",
    "53e75df59c6c", "53ed7e0ffb86", "5441f9fb09dc", "5484be6c9126", "55466f4976ec", "5579548d49f2", "55889e734c2e", "55d1b3f35f5d",
    "55d4f0ee4055", "5618dc090303", "5625d347a95d", "5628d7c367d4", "57130238e458", "5713f348dfc7", "57639cdc2156", "577e4b04bc84",
    "58cc204196c3", "58f98c19fc9d", "59854abf83c9", "59cb1da911fa", "5a14d25a3582", "5a28f79d104c", "5a3e2cbfb9b7", "5aba7e7a385d",
    "5b5c9efc2f85", "5bbadd8f8c4f", "5bda7114b45b", "5c1e4f0b8367", "5c2c30a4fd95", "5c44f7807e35", "5c553ec3f6db", "5c955ca60527",
    "5cb5dde280a7", "5d44356a81ff", "5d4e2a33b1d8", "5d733e6217c5", "5dc2c8c66ec3", "5df21fed9331", "5e83a94dd36c", "5e9294fee863",
    "5ecb5171bd9a", "5ee244f07836", "5f0dffef9f66", "5f5fab4f61c4", "5f791cc391b3", "5f84c07c9d9c", "602c513e5ff7", "6044e9f095e0",
    "6097acd81ca6", "60a85c838d12", "6159d103f066", "6199808a7c30", "619cccd6b56f", "61d6efd56423", "628d8d9a6f4b", "62ef900a8f5d",
    "62f99c9a0c50", "63577cfa969a", "63ba256fdb4a", "63c141142c43", "641a3c3040db", "6470cebe29b0", "64bbbefa5e97", "64bbd73e3a4e",
    "656fe1c723ce", "657276cb3917", "65993cd607c8", "65a7341f8fe3", "65edbf9f1c67", "664de6e521a5", "66d4829eca98", "67220858d7f4",
    "679e8a930ee4", "67b084bc9790", "687627144bb3", "68c411b217f1", "693142cc4206", "6980cb0c8ddd", "699ac042ca6b", "69c679ef6bf3",
    "69da768bdd30", "6a007737421e", "6a41cc41e58e", "6a50c7ba062f", "6a6727eee5f8", "6aad6dfb1c5d", "6abe4363791a", "6ad4bb53e07d",
    "6af49ed5def4", "6b069a4927ec", "6b069d74725e", "6b648d7bd1e4", "6ba637f93bad", "6bbd4ba05c78", "6ca2597d1043", "6cb8e149007e",
    "6cee0fc66cde", "6cf1c8dcf2ca", "6d820a074849", "6da3e5c03ac7", "6daac2276821", "6dab90c21821", "6e59febe6d88", "6e87e42fbc22",
    "6ea331691758", "6f0dd02fbc11", "6f47a97d45b0", "6f5c4a3feb0d", "700fd118f86d", "704094f17e0f", "708712e58123", "710ff5756eaa",
    "71530d4c49f1", "718eda19bac3", "71a9b5999294", "71b1ed11149d", "7224bbbe90e4", "72af835f0e56", "7364d3960636", "73b972d71b0a",
    "74925aa8d353", "74a4d2c758f5", "74b930da18ea", "74ec94a65d17", "754a9d5828d5", "7582858e2721", "75a8525c37e8", "75ba698b6c0a",
    "75dcfd024ab3", "75f5bad29fc4", "761171bb6cb3", "7646c5dc32d0", "76475ce782fc", "769b9ea019c7", "76c9ae3d0cb1", "76e547a8fa54",
    "779e4f6ab53e", "779ef63fafeb", "77b8cf2c2dbc", "77f34a38180f", "7812011c2f83", "782b9f43ee0d", "783e80df1e0f", "788d11b13696",
    "78ac3fd78cae", "78e3893fb532", "78eb11e40e38", "79ca9797e3ee", "79e5dcf869d5", "7a209f8a3ee0", "7a4b128f89af", "7a4c7a7d8dc8",
    "7a661802fe61", "7a74e5fc0032", "7a8b54056310", "7a9a41ae36c8", "7ab4728b693e", "7abcaa0164b1", "7b48f82c68f7", "7b4b0bb68acf",
    "7b68e38865f4", "7b6d6c6d0b4f", "7baeb1c10762", "7bafa8a1f2dc", "7bc3fd75316a", "7c0025557708", "7c78e60dcd2a", "7ce37b4f8b77",
    "7d0ceff707c5", "7d4ca7f48eff", "7d54a21b6135", "7d6f28597524", "7d9705258e89", "7ddb9f1b15bb", "7e53174d1a97", "7e63b0be924c",
    "7e92752bff47", "7eabb36ba1ab", "7eccd1115f34", "7f1453ab389e", "7f564b1478a6", "7f77f23af7b0", "7fbb3a8b9204", "7ff9df9923a8",
    "8093539dd501", "8106965cdccf", "8191306374aa", "81b3ed91bd5c", "8219aaf91324", "8266e76080db", "8269b63bbc59", "827d018e1bf8",
    "82839948fc37", "828ac3fb59ae", "82d53c0179cb", "83831c3f910c", "839987472e30", "8463639f1496", "850e16d958ce", "85217f7aff77",
    "8540d76b7974", "854ebd3d86b9", "85612159c180", "859281e0d091", "86263a40c9bb", "864b614233b1", "8663c6986f3e", "866b1a023857",
    "8686612600ab", "86d15422543b", "86eb7b94c9f2", "874836ca4502", "8754cc62cbb1", "87ed84f9a7a1", "87fc7f9029cb", "884e97995130",
    "88731a8fb9d8", "8874865dac71", "88b1eab06031", "88f8e864168c", "8912fa42a9fa", "89bf5aeae158", "89e1a8b6dc65", "8a01ac8e2b59",
    "8ad4f3a4d9cd", "8af2350cfd65", "8b0985d93f21", "8b7b91e0001c", "8b8889b9baeb", "8b9cefa38e83", "8bc72040179f", "8bd2ce70f64f",
    "8c0e502b7aae", "8c8a32bdfb5e", "8c8a53a2efbd", "8c9750002ceb", "8d66df4cc817", "8d7fbe39d41e", "8d88eea26ef6", "8d97cf9a39c0",
    "8da1b88af37c", "8ebf07f544fa", "8ebf713df150", "8f6b4037f89b", "8ff87668daee", "903d4bae968d", "90ce0f66f094", "911424916af7",
    "912683002684", "9171e2d7bdd9", "917540c6475c", "91e1aed8e083", "920ee135e67a", "92163eeb6331", "92467ec3aed7", "927c02b604ef",
    "935d53cddb95", "93646ef17064", "9364e38c5a81", "936fae52c97c", "937a9bd3596a", "937d1adf98d9", "93a86f64eb1c", "93d25adb0ae9",
    "93f75707c342", "941a6b78f2ff", "9489a4a6f3fb", "9499bb9121fd", "94f5404441e8", "94ffcbc4a678", "955d26a2f379", "95bca10cd231",
    "95f72a4278cd", "9626329d6ccf", "967d32cc9b71", "96873314116d", "96e6a64f3586", "96f52c94e138", "972196521607", "973059280874",
    "975f35218ed8", "9789714317c1", "97aa037c6297", "97b1b5aca666", "97ca75b405ba", "97fcff0d04e4", "98cce0cf84f5", "99ae21ea6c39",
    "99b5940c6d94", "9a32e0ee0b98", "9a6c458a3a56", "9a73ddd75ded", "9a8d951dcb60", "9a9b9d3bbef4", "9b58dc2a2b21", "9b67720a9243",
    "9c3258923071", "9c83e472fe97", "9d16758bff7a", "9d919a50fec4", "9dcdc2b289b9", "9dff75c25ff6", "9e0aa95bd40f", "9e0ee023b2c0",
    "9e32fa2b4f94", "9eac8c17e1b0", "9eebdc84f12d", "9ef99e2f4943", "9f00f6770f8c", "9fdbcf447095", "9ff71b226692", "9ff7d3ce7791",
    "a05697111b99", "a05f26d89f9b", "a071406edf01", "a0d0fca087a8", "a0ee33967ae5", "a0fb6bc1d3c5", "a10722c9c1f0", "a139b01d9223",
    "a13e67ae72e5", "a17785040254", "a18a45235dc1", "a1a97797a0e1", "a1bb29fe838c", "a1dc1b1eabd1", "a1ee0a79ecf3", "a1fb540bcc5b",
    "a2247c2629c3", "a23c93546acc", "a28e9d6dee6d", "a2e69febb995", "a2f77db0e9b9", "a344c50fdb6e", "a368f4c2ed69", "a397a1ebc005",
    "a3b1d7ce2d54", "a3b445efc48f", "a3de96fd5440", "a3e857680ce8", "a425d303f624", "a45f6004303f", "a4c3313deb18", "a519542a5fb4",
    "a52347710877", "a52ee64fe35b", "a536deee83f7", "a567bdaa1136", "a583934d0854", "a5897b375dfc", "a5bdc5f7241d", "a621b7cd7ae3",
    "a639334e893e", "a668052ae6ec", "a6b71dae843e", "a7087386f38e", "a71000126915", "a76d817d6679", "a7d8c5314ea9", "a7d9bdcb2bd9",
    "a8b43ae9fdc8", "a8da2aaae77d", "a8efd7a6340a", "a9293363270c", "a9eb9a4ae102", "aa0b7e0a4bd5", "aa1a2d4c9d9b", "aa65429cd42b",
    "aab44818ef40", "ab121cd5a898", "ab158a8483c3", "ab2ab12a9ed0", "ab33f7ebd725", "ab4820d27873", "ab5b1025a186", "abe1f757ee8b",
    "ac63f6865782", "acac61a0fe79", "acdaf6361c84", "ad2dc62e2bc8", "ad7e3ee3c290", "ad9f424a6bbe", "ae06002f9a0a", "aec4470d202d",
    "aed75ce697fe", "af50a0fe2a50", "af5e877207f4", "af8def8c3fe2", "afa4b4e26875", "afc8685a4f7d", "b02489a8fc02", "b02dfe2160c6",
    "b0e7471cd4de", "b10eec118ea2", "b1c27820fec2", "b21e79007459", "b231f17270e5", "b27f740b14fe", "b2dd27e84f07", "b3345110a864",
    "b3541887b1b7", "b3bd78270503", "b3e27dd13a7a", "b4071fd63ca2", "b433a7ea3993", "b461022558c3", "b4b3a8efa527", "b5141d3d19e9",
    "b555fc4c68ae", "b56f36b529db", "b5f210f19236", "b62feee3515d", "b64c73f8ddb7", "b6636b03891d", "b6a993c256ef", "b6b39101f25e",
    "b6cf95533fdf", "b70bb4acc048", "b724b48eb5e4", "b767a88c169a", "b77913a99793", "b7918951a1b9", "b7f9e21aa6d6", "b85e4d26dd06",
    "b87a5fd77147", "b87f32284ef5", "b88b450e7753", "b8f43f5ede3c", "b9bef45c39d8", "b9f73de14080", "ba9f45a502c4", "baf5e9173d89",
    "bb07a52050ec", "bb6a90660bf9", "bbfd39f3cc65", "bc34178ca1d8", "bc583cefba9a", "bc9c62e3da8b", "bcf21a24c89f", "bd0fd6c08f85",
    "bd5d0f616939", "bdbd41e490e2", "bdd31ecc26ec", "bdd8d00a29a6", "bde3fe444e2e", "be0ebfce37c8", "be7255b7e4f3", "bebb82fc99ee",
    "bf00670134ba", "bf1be9c19375", "bf5358660b9f", "bf728630db0b", "bfda80845f55", "c02107dc899a", "c035e6bdf498", "c05110564ecc",
    "c06d21404eee", "c06edf8c18f1", "c06fbe305ad2", "c0a6177c9c44", "c0a73c4e982a", "c0ccb452d3bc", "c13b62d0138c", "c14deb883d8f",
    "c244b639e8d8", "c274f32886d9", "c2e9841cd095", "c35f80840b4b", "c3bd12c36a95", "c3c5cdbfdfad", "c3f773b2ade2", "c404effc1720",
    "c40a1cdea373", "c48110581b27", "c4b002ab8422", "c4d5becf50f3", "c4fefc56a87c", "c55038b272b1", "c55cceb16b49", "c5921e8441bc",
    "c5c804cccf95", "c5ed295c178a", "c5f4793feadd", "c680a614513f", "c6e684a89d9e", "c6eb6c9e9ade", "c75e5c5c8815", "c8006084fb4a",
    "c82e0431b4e5", "c877dcde11fd", "c88d9af6300b", "c8ae97be80f3", "c95dc5adca90", "c9b87f516a38", "c9c57165149f", "ca4f1372f3da",
    "ca6457080885", "ca68813fe6ec", "ca883481741a", "ca99bf7d11ee", "caaac024ee3c", "cabfc0267afc", "cb2aae1da735", "cbba0a98abd1",
    "cbdda99fc265", "cbfe361ed7d7", "cd14a35c2f87", "cd248cebb3aa", "cd44dff08406", "cda1d55c5231", "cde2a58dcedc", "ce0f93145673",
    "cf041569d371", "cf22bc1bd07e", "cf995a6e6715", "cfcbbb219389", "d08d064a3ca8", "d0caefe19af0", "d11c7fab5aed", "d1e103ad15da",
    "d213ae206e7e", "d2e02d4bbeeb", "d2ecd2ac93a3", "d2f3acf2747c", "d2fd3a6a364f", "d31db8735dda", "d35080b190d3", "d36cefb17a13",
    "d3739fc6233c", "d3bbb4de973e", "d3c75ee03bd9", "d3d32ed97dcc", "d3ea6e17e3b5", "d3fb92afc2cf", "d41967ad2133", "d4433742e7f4",
    "d4705df97e20", "d4b772a499f2", "d4cfe8c82c9c", "d526fa6412c9", "d584ee44b479", "d5b72b653c8b", "d5ed22797e01", "d5f3c536a759",
    "d6578de029fa", "d657ee1d4abb", "d6704b697cf6", "d680f3d3343c", "d6ce1e9ba004", "d7041ec89767", "d72ff0b58a39", "d734dea2e625",
    "d7eeb7e8ab4c", "d7fe0db96ee2", "d81c6605c861", "d88e066a7ef3", "d8b82d5765fa", "d8f829be887b", "d94958ac503d", "d9abc949aa45",
    "d9c25510f66d", "d9feb7033585", "da37352e4e53", "da5930e53d54", "da8b4cde304b", "daadf6aae82c", "dadaa127c07b", "dae490b9cc0c",
    "db52c2725a85", "db5ba671d244", "dbc879e139da", "dc5e4269b015", "dc82b1be9451", "dcca20b3b8ca", "dcfb4541e0fd", "ddf8c81353e7",
    "de07b5383874", "de7754f7eec8", "de81db3ab4c6", "de8284a479ee", "defa376eabaf", "df773b3dc06b", "df897da6e02e", "dfdcbb7799d8",
    "e02c41c62d0b", "e0a9c2523fa8", "e0de6e35aadd", "e122f7ae1cf3", "e12d1b983b70", "e1cc71749c95", "e21cd86763ab", "e2267f0baeea",
    "e24318e6f5dd", "e24a9725df82", "e25e25c40fb7", "e27b03c8abfd", "e2a4be97bb6a", "e2b7dd0660a0", "e2c37ece4e87", "e30959d132ca",
    "e344819fb449", "e3543bfb365a", "e374bdf9308a", "e380cde853bd", "e400c5484ebf", "e40b561199ea", "e44b29845de2", "e4670e91fef6",
    "e4a8f10efe89", "e5a523a9373e", "e5e6b710fcc4", "e5f0842da029", "e61e9dc00081", "e623ab488c8e", "e65c43b4e271", "e676afc00222",
    "e6ad0a76c686", "e6d4a54ed476", "e6fff25ec9c0", "e7c7fb50f3db", "e89b8e5fa2ab", "e8df6cf025cb", "e8e9a245afb0", "e9021c487353",
    "e90ae9b53b20", "e957ecd57fc8", "e9742deb13fd", "e9ce9aefa342", "e9ff3e249b4c", "ea286571c204", "ea41a71f44c4", "ea65fd98bc9c",
    "ea91843a706b", "ead8282b6c65", "eaf3096e99b9", "eafe9324d3ec", "eb686da0c82d", "ebe816df5538", "ebfa5cf604db", "ec2213f76865",
    "ec2cf29a2750", "ec51defe7fbf", "ec89122880a8", "ecb4fa75e0b1", "ed0ad3385f30", "ed4857d20f8a", "eded63396859", "ee27d75ab698",
    "ef2635e77378", "ef89046ee45f", "efa28d5bc3a5", "efc7565081ba", "eff2323d0593", "f00a69eecf51", "f0202b21373e", "f0996bbae1c5",
    "f0a0d67e8007", "f0f0327bc557", "f163a7378ce8", "f171d5a507af", "f1e25d44f66c", "f1f7aa3ff533", "f24523d8a047", "f2792c46ceeb",
    "f283c347e112", "f2cb95fe3372", "f2d19b98a0f1", "f343adaf431e", "f408da999dcf", "f424c88f456e", "f438dc8e7a6a", "f48551bc8b4d",
    "f48a7f500679", "f4c05d2441e3", "f4e2ebc162b2", "f5b0177dadf7", "f66de6c4cd41", "f68224b7792f", "f6b8a80b48c6", "f6e33dd2abda",
    "f6e6276547fc", "f72ad10cef15", "f739e3e059ba", "f77832f6cbef", "f7ad93956616", "f821441f1f4f", "f8de43ba01c0", "f8de778fe110",
    "f8ffe3a8a8fe", "f91f5faf7470", "f93d7367ecb3", "f9a49ff9a323", "fa1918df957f", "fa54243fc097", "fa64e812e43f", "fa79b99e532f",
    "fa8fbd69f255", "fabe7310ec96", "fafa5a20bf28", "fb8866222f9d", "fbda90cd370b", "fc05db000233", "fc2d4ab36f05", "fc651d3c3ad5",
    "fc73c01de163", "fc7edd399a5c", "fcc4195924bb", "fd20a9d09c45", "fdb9ec811b0e", "fe4c785508e6", "fe4cfe81c15b", "fec3ae56cb0f",
    "ff1a4c12532f", "ffabbb99c417", "ffd5cbfd66e8", "ffdcb5b0ad52",
}
assert len(HIST_ALL_7CORPORA_CJK_CHAR_SHA12) == 1084

# ALL 2350 EN alphabetic words appearing ANYWHERE across ALL 7 prior corpora (v1..v5 + vision_cf_r3 + full U-6/E3, meta 104E1A44358B)
HIST_ALL_7CORPORA_EN_WORD_SHA12: Set[str] = {
    "003a7a99f8dc", "007c68484594", "00b109cf1123", "00c25d6301a7", "00e13ed7af55", "00e2b54246b6", "0176d6f47db5", "019718b2734a",
    "01c01800d699", "01d162a5c95d", "01db91d06032", "01dd0b4d7e9a", "01eb9c15769d", "021f8ffac9f9", "0268601667e2", "026c3bd4be5b",
    "027673c1ecf3", "0282d9b79f42", "02a153233d7f", "02b15ef87562", "02bd175f3297", "02c97447687b", "02cee318d680", "0301844ccd8e",
    "0304523efff5", "03434656a589", "03471f0f4f45", "035cc86ef9bb", "037aeaeaf4bb", "03a3cbf0fd64", "03be68953b82", "03e81f27c38d",
    "03f881b62eb3", "041d208ea2fc", "04214cad51df", "043a718774c5", "0449a87c41f6", "04538644ac6b", "04731bc4ce6b", "047d1199aae4",
    "0489885cf1b8", "04b84ba1d4f1", "04d8d00494a3", "04e027e4990a", "04e5ddb5f597", "04efaf080f5a", "04f8996da763", "05011ba86cf3",
    "0517cf1abcfd", "05418f7af32f", "0545cff036cd", "055dfd75beb9", "0582f4223d9a", "05832a04f499", "05970e30555f", "05a9bf223fed",
    "05b3abf2579a", "05d28061fe98", "05d70daa707c", "05f514fae7ca", "0638852a0b17", "0640fbd89490", "0650235331ba", "0695b563acde",
    "06b29bb31881", "06c604b332b3", "06c7945e8482", "06e55b633481", "06f0eb741d6e", "0722bded36a1", "07397d633f25", "073c1634c496",
    "073cea1bafa4", "07404553acd6", "075d27025443", "07ae38b93d80", "07be106b3d4f", "07dcdd1ef881", "080484b7e27e", "0844df8fee9e",
    "084e990a49ba", "087335a2f3a3", "0889113e04d3", "08a018a95492", "08bf2418cca9", "08cf04af4d3b", "08d33503ee27", "08e4e1c34e28",
    "090772cf4068", "091e60675261", "0941e5cae433", "0967dea23057", "0967ea09b60e", "09813153db7d", "09821eaf71b6", "098593a0be4d",
    "09d68bf68977", "09f04951af4c", "09f5ffef2830", "09f683c032eb", "0a0154773c15", "0a2d94499ae2", "0a526a90a855", "0b04bad57d3b",
    "0b16f06f1a10", "0b27c158feb3", "0b7a461fefbb", "0b7e4a5d5913", "0badac3c6df4", "0bf474896363", "0bfe935e70c3", "0c030586945f",
    "0c1c541af9cc", "0c3e015009e5", "0c72058cb79c", "0c8859f537ec", "0c98d7436fbb", "0cf042610cb9", "0d1c9373ac16", "0d203156a54b",
    "0d2ca3afc299", "0d2d8407df88", "0d325df9ccc5", "0d3337611758", "0d45f5fd462b", "0d4bf5b068aa", "0d4fc4a78d37", "0d5275e96605",
    "0d6e4079e367", "0d884da3be9a", "0d9b4ee8fc77", "0dc50d172a80", "0deeb8fa1dbb", "0e57bc31490e", "0e9a00021fd1", "0e9b99efef2f",
    "0eb3e36bfb24", "0ebb429fa86d", "0f0aa408c183", "0f2a693e93e2", "0f3850ab36e9", "0f5d71170ae4", "0f7265ed83ae", "0f8364918740",
    "0fa1d39d3779", "0fb91c769319", "0fcd568a5cb9", "0ff81da9a370", "103a360f2851", "103d6254a6d9", "1044dec7206e", "1051a86c8634",
    "106a5842fc5f", "106b086224a4", "10a18fde1f65", "10c22bcf4c76", "10d8884e2c31", "10dc1b992903", "10fd874b68da", "11239872d178",
    "112895d7af6c", "112bcac13dc8", "114ff212f8cf", "115dc3606fbf", "116c49130f14", "116f54c41d04", "118566b957af", "11c45871e9f8",
    "11c4a847b3b9", "11e221bd1b7f", "11f7f2e57281", "11f995635483", "121666d677cf", "123fd666aa39", "128df13c1e54", "129b70f8672e",
    "129fa7713adb", "12ac446818a2", "12e5cd979ea8", "12ea12eace7d", "12f71c3c11aa", "1303c06b0b01", "135d8add6c98", "1391e302a88c",
    "13b1f7ec5bea", "13d4f3a6e333", "13d6db0292e9", "140bedbf9c3f", "140c965eb6e7", "14163e256056", "14493f5f5470", "1481798e899f",
    "148de9c5a7a4", "14d2368e939f", "14d67424e599", "14f22c3ccfb7", "152bfded7758", "152f08bce2e5", "15407b9bf052", "1540da28d004",
    "154d763b6a25", "1569ec5b9308", "15719127b3dd", "157adb9f9782", "157dca92e425", "1581e27de87b", "15a596e3c98c", "15bd52797d7d",
    "15c02adf0755", "15ea98d29e90", "15eaa75240ae", "15f450a59134", "161338ed50b3", "162103694fa3", "16332a40b2ef", "16552853f950",
    "168fcbe623de", "16b974583155", "16c447832f33", "16d34b5e7bcb", "17337363eaf0", "174824b02c8a", "17485815d67e", "176ca52906b0",
    "177d1c5701bc", "1853ac3ef763", "1869c9d2a11e", "187897ce0afc", "1894c24cf135", "18ac3e7343f0", "18c76b5a4a40", "1900eab6c028",
    "191c03356271", "193c45b52819", "1952ae5a9593", "197129aec34b", "19a0f1445f67", "1a0806c20104", "1a11e18b60b2", "1a1932708308",
    "1a2740725af3", "1a3e9f249b66", "1ac4d7fa2f74", "1aca80e8b55c", "1b158839f8aa", "1b16b1df538b", "1b1d74f95b17", "1b4c0a293bc9",
    "1b5541ff45ff", "1b709fbbfa88", "1b959c0d7fb4", "1bb41bab9678", "1bbd174404ef", "1bbf708cf261", "1bc04b5291c2", "1c1d46c6ee33",
    "1c31626f568a", "1c34f88707b5", "1c48f6310f1c", "1c647fa484e5", "1c6b6b9e0127", "1c8949fa334c", "1c8d414e5d7c", "1caece2e3bd1",
    "1cb0f5a9e3a8", "1ce93dacbcf4", "1d21a05c12be", "1d30a0049c5b", "1d54d9a9e6c3", "1d6ced68f94b", "1d831fafaf60", "1db76b4d7051",
    "1dc977378f35", "1dffadb6a6af", "1e0584a25d9f", "1e0aee8152b7", "1e0bbd6c686b", "1e40954c019c", "1e5f8106ff78", "1e7d89775e1f",
    "1e8abffb973c", "1ea50a8caf60", "1eaa2baef4a4", "1eb79602411e", "1eb85f4d6a32", "1f004be197e2", "1f0aa85553f0", "1f0efbf1f52c",
    "1f58b9145b24", "1f6fa6f69d18", "1f7348da56d5", "1fcc08c77339", "1fd38d5cbd2a", "1febc4786ef0", "1ffc0406b989", "201bfe2ab835",
    "2032285a149c", "2035c79bb870", "203e303a5026", "205c3e16c66f", "207f5c1d8a3e", "20c249c3419f", "20de3ad30a79", "20e796c12809",
    "20f65c28671b", "212aa61b2ca4", "2142487324cd", "2153ecab5161", "21665ca201d4", "21902391baee", "219bdc8cd08c", "21bddbedeb70",
    "21d1f8ed9293", "21d52f94527b", "21e721c35a58", "2220e3c51f09", "222b0bd51fce", "222f0c340234", "224948ca810f", "2269c0be009b",
    "226f9e95eca7", "2272bea616a0", "2277d8c05881", "2298c2ae6c6f", "229d1aaec5f3", "22caabb6c15f", "22ed0a6501b8", "23050b25379e",
    "2337a51926e1", "23466067f626", "2348f9987442", "234cc76a7ec3", "23934656108c", "23966fa9ed4e", "239b5a23742f", "239f59ed55e7",
    "23aa5f7b7506", "23b15780654c", "23bf0d244a4c", "23c2998e1455", "23c7c89be750", "23d2dd2f0fa2", "2405046fcdcf", "24257c4dee47",
    "24307d32f811", "244210e48437", "24b1a9db445f", "24baa7a731ce", "25135325b8a1", "251bd5d862e0", "251fecd592e5", "2522fb7024fe",
    "252f10c83610", "255541b1d8c6", "25599155e419", "25735baaa5b4", "259f0186b43d", "25bf8e1a2393", "25e071e2b833", "262b127a4b22",
    "264ad4c6a116", "26787dd2f72c", "2687f86ed678", "2689367b205c", "268a6cb0fda1", "26a3482d50cf", "26cc73f9fbf6", "26f8567f2569",
    "27042f4e6eca", "27059edb7c67", "270e7336e37a", "273a30ffac1f", "2752a2b5446f", "277089d91c0b", "2780b8eef998", "278238e8bafa",
    "27a84712e4b2", "27b377b834a0", "27cac5503836", "27ce25259481", "27e00a97b974", "282a8b68b2b6", "282b91e08fd5", "282bcbc3f0a3",
    "28391d3bc64e", "284d1e8c4918", "28720365c5e7", "28d82ef4e9d3", "2934fb49d6b3", "295af2c55c71", "298bab1136dc", "298c80b16663",
    "29a6a5e3c398", "29af543a7de2", "29cdee48e28d", "29d49c7ff59a", "29f1651fbb56", "2a0b6287a0e6", "2a1073a6e67f", "2a12da17d27c",
    "2a1db49adbe0", "2a683592454e", "2a93fe385c0b", "2ab62cfe39e1", "2ad8a7049d7c", "2af857ff20b7", "2afe5e26e9c8", "2b214ddf3326",
    "2b4b2eadf7b2", "2b64c6d9afd8", "2b6c372eb858", "2bb80d537b1d", "2be23c585f15", "2c6ef0f0d0e4", "2c70e12b7a06", "2c9dcded5b6e",
    "2cc159a87a1e", "2ce1ddf27a1a", "2d1fea98ecb9", "2d407a8c891d", "2d70999ae180", "2d711642b726", "2d9457560f11", "2da3a789df29",
    "2dd91040a484", "2df0e5fadf38", "2e25754ecf78", "2e4b9cc2428b", "2e52e40fb8a9", "2e79db8f9719", "2e7d2c03a950", "2e8b9ac4a5a6",
    "2ea71c18131a", "2f04a79ef13b", "2f05d4b689d2", "2f1b86bf5531", "2f7875656a69", "2fef073ea87d", "2ffc1d06387e", "3009be769fb8",
    "30240b7973ed", "3026a0ca485e", "304b68fe04f7", "304bdc1f33d4", "3092a5f0dba0", "3097e26b7f3c", "30e9190d7fdf", "30f12ad68f08",
    "310316c853f8", "313fac0832f7", "315393e57668", "316a6a23f59a", "316f87e1fc5f", "319d362f0b30", "31a2b0e3d089", "31dc4e2abe2c",
    "31e54e952e25", "323748f86a76", "32381523e631", "324e8d5716af", "325392e8dd28", "3285cff37794", "32906664311c", "32944e7c888c",
    "329d4abaf2b5", "32a856b02e33", "32c220482c68", "32c5567847be", "32d3fedad4cf", "334dbd0e2206", "336074805fc8", "336b4cc10863",
    "3371305232c8", "3381ef8181a8", "33bf6fbd7cd8", "33db9c2a9599", "33de83074e2b", "3426125bf109", "342ef3715be6", "344a2966e71b",
    "34a04005bcaf", "34be7df90cb3", "34d6231c09aa", "34ec1b3c93cf", "34ff0068c512", "35443277fe29", "3544ab385b06", "355b1bbfc967",
    "3566cf23ecb6", "35759b3ca7da", "3592fac853dc", "361e48d0308f", "36441047cde1", "365cb6090bd2", "3660315a9af3", "3686335e1e55",
    "368cf21b50b4", "36acd7c9736c", "36d88e6006ad", "36dacb8a0506", "36ec7027cb22", "36eeda80d7d8", "3784070fe3e7", "378f37b1fb33",
    "379f1b10a1c7", "37a0025aa1f2", "37a03bbc11d8", "37a894a4cbe1", "37a8eec1ce19", "37ad1e2196fd", "381d5d94e168", "38388f72e36d",
    "384542f1befd", "385cfdbc00ec", "38760eabb666", "387668e22f89", "38a4fdfc27ed", "38a9c1e72158", "3963ba2bab02", "396a14ab206e",
    "39712b16dacc", "39970b101b6b", "39d02b42938b", "39db15dcd092", "39f8493a9a7d", "3a3127f5ea02", "3a4278f83ece", "3a569ccaeb2a",
    "3a6eb0790f39", "3a7296834b16", "3ad5012628bd", "3aed37043fac", "3b066804f6d1", "3b151d348d3d", "3b21278178ed", "3b4006bb5ba3",
    "3b478a0a3fc6", "3b64db95cb55", "3b6a89bbe58c", "3b97260d76d3", "3b9c358f36f0", "3b9c4346fbea", "3ba8d02b16fd", "3bb61db1bc03",
    "3bd49af71779", "3bed2cb3a3ac", "3c1467b9647e", "3c1982b2478f", "3c2324f966ce", "3c2d3e63fbbf", "3c2d493a01a7", "3c4623849a49",
    "3c469e9d6c58", "3c482346f375", "3c4ff3a33e40", "3c5eb225c322", "3c7409d8fc85", "3ca60448c31e", "3cb8201e7ff1", "3cbaeb57c640",
    "3cf083c28255", "3cfd52a7d7ef", "3d7304f4c967", "3d94a90644b6", "3dd9b4a278ab", "3e18ad57b2be", "3e23e8160039", "3e3e518b4dcb",
    "3e64cc41cf8e", "3e6805d9e6f7", "3e744b9dc393", "3e7e9f805ae2", "3e860f41a5ea", "3e9ae4c1660e", "3ea6f83a9ed6", "3eeb7e96e59c",
    "3ef31aff63c2", "3f5089905bd1", "3f5319c51e35", "3f57b7e836ca", "3f77a3bef51b", "3f79bb7b435b", "3f81ce12cce9", "3f8d7379e2f0",
    "3f8e71b21888", "3f9be9d0c482", "3fba7b30e1de", "3fc4ccfe7458", "3fe7b8d690c9", "3ff6c05723bb", "400829473916", "4021fadf187f",
    "4034225fe2fa", "4043d35e7dd4", "40460da8c882", "40493fe6739a", "404fcfb394d2", "40588cd473ba", "4096b1657e21", "40c61910fd23",
    "40f7ad19cd04", "410083735735", "4110c398f2d8", "4135c4c9181f", "4137b01e1395", "414322309db5", "4183b7793fd2", "41973fcb0238",
    "41b68cd4c11a", "41cf6794ba42", "421bdf9e88b8", "4248cb97e06f", "425c89ed5bb7", "42a7d499c5f9", "42c5f0451bc3", "42d58222b328",
    "42f38c12577b", "431b36f2b16b", "431f2c410c46", "4379105aca40", "4381dc2ab142", "438a9043667c", "439819af7c01", "43a87f34ed37",
    "43c4a50140f7", "44375af552e6", "443972ad9669", "443ff9977e23", "44533eedf7b0", "44778d82365e", "44888698385f", "4492aabd733f",
    "44abe4ace21b", "44ad63f60af0", "44b1237a067c", "44c5e7071f3a", "44ff7b02c80d", "45046490fa74", "450a76b3d2fd", "4536575226e9",
    "454349e422f0", "45978ecb2996", "45b3036a8c95", "45c9a6614fcc", "45e84635bc48", "461c385d28c8", "4647205d5df3", "465376345adb",
    "46599c5bb5c3", "468b160f03cf", "468c7b6449dd", "46940716443e", "46a15328760d", "46fa8de49b30", "47032622e20b", "470664bd59f5",
    "470a344754d2", "470b137b6ca8", "472d858d6693", "4740ae6347b0", "47432fba63d6", "4749dc861797", "4762a34b36ca", "47ccb97a79f5",
    "47d8bd468778", "47da8304ae59", "47dc01fa5760", "47e227677199", "47f81152c1db", "4813494d137e", "481ba4019c9d", "48306fd04f90",
    "4842273c3ac1", "4844fdfbc864", "485ee5f83c3b", "486b9a6fc855", "488fd43473f4", "489f719cadf9", "48a53f0774c8", "48b221ff12cc",
    "48bf9b4f142a", "48ffa7cea7ec", "49143cc866b6", "4917da548419", "4945a70fa7f9", "496aca80e4d8", "4985c9d4a631", "49d08ab17934",
    "49d4cdae1bc7", "49f17cfcba51", "49f664db183a", "4a065607b381", "4a0a339b0c6d", "4a754148b88a", "4ab79150f1e8", "4acfccfbec10",
    "4ad71f67cf8e", "4b0ccdfda9d3", "4b2532b3aa75", "4b3794416134", "4b43b477f17a", "4ba2a5b900f0", "4ba69735ca53", "4bb24efc9641",
    "4bcef3de76ea", "4bd9354bb652", "4c0fc9fa371d", "4c448a406dcd", "4c50bb40bce1", "4c52d5d10d3d", "4c6a4839f83d", "4c94485e0c21",
    "4ca303a3bf7d", "4ca669ac3713", "4d51fd998fd3", "4d8aaa64f685", "4dae97e84dbe", "4dce77730903", "4dd6721b523a", "4dee6353d5a9",
    "4e421fd9acf4", "4e7cf3cf5960", "4ebab5eddc76", "4ed0c6667e34", "4ed379d418bb", "4edf9d586dc2", "4ef3e3cbab91", "4f3c4172a4fe",
    "4f4a9410ffcd", "4f4ae6818e80", "4f5260d71c7e", "4f72e839d948", "4f8a2cc398d8", "4f90bc85f7ad", "4fb1106746e5", "4fea37d937b4",
    "4fef65587333", "500e30721a07", "501331ba42ea", "503126878d17", "508e1f79d81f", "5099a2e2d509", "50aae3bd7dc5", "50ae1773ef82",
    "50ce79712163", "50e721e49c01", "50eb0a557646", "50fdce924c42", "512d0f29088c", "512eea46ceb3", "51763d5f598f", "51997f8a8db2",
    "519b513a4115", "51a1f05af85e", "51e882c7eef8", "5215377cf135", "521c74a4d582", "52551880b3a0", "52811f1e5a91", "52d39e8483d1",
    "52dabec35605", "530a93b6486d", "53bb71d24973", "53bc5c9386ea", "53ca4c7e152e", "53ea844e5418", "53fce6389a6d", "543b1c4bd4f6",
    "543b4bb6a59b", "543e33c48b3c", "545ea5384610", "548c925064e2", "54a7c25dd3c8", "54b72bad7c46", "54c9e847ed79", "54db45b87e13",
    "54ec26fa9612", "54f843a33581", "54fa52602145", "552b4198ff34", "555decc95c09", "556782d0d8f9", "559ab6b472f8", "55a4bc5be68e",
    "55df18d06287", "55faf5eb0a3b", "55fdd31f634b", "55ff71bf8060", "56049dc1139c", "5633ec1248b1", "5643f1a80ea9", "5652b0ee1d57",
    "5674991da3fa", "567cf013bf70", "5694d08a2e53", "56a11e7ee960", "56aea2f152b1", "56b3669c3a19", "56ccc4dcfc96", "56d1b04e6ab5",
    "56f3117b8c7d", "56f4655f8022", "56f5e26099af", "57104c57fbe0", "5751e048eb6f", "576d1184c541", "57777d28b11a", "57a0f1baee7f",
    "57ac7325ce4a", "57cda594148c", "57e1f047b30b", "57ff8e3d4a4d", "582967534d0f", "58380877b22f", "5858ab692f66", "58658b143cd6",
    "5879092f86c5", "58904effcb30", "58a9163769c9", "590ae2eb2e7b", "5912f971aff1", "591c9aa7fd67", "5944ae849448", "594cc88c1fe1",
    "594cfd2607d4", "594e519ae499", "5982f892947e", "59854b300f1a", "599af8b0b1a3", "599e04375b0e", "59c92555afaa", "5a452459503b",
    "5a65b906d1d6", "5a695eea5b00", "5a7ca9a0f43e", "5a8460f6b1bf", "5a8920467732", "5a92f6f089f6", "5ab02ca2432a", "5abde01ff920",
    "5acbfff1b086", "5ad7c30dd4d0", "5af2392a948f", "5af308bec132", "5b39c3df32b2", "5b4535bdd79f", "5b458df76b34", "5b64f9747762",
    "5c130d836472", "5c24574cd22c", "5c56e393667c", "5c59935a532b", "5c640e9330ac", "5c78c8e7160e", "5c8ad06ea12c", "5ca4f3850ccc",
    "5cab3b0d39e7", "5cbb90f59409", "5d2d96b881a9", "5d42ac9a387d", "5d67991ae967", "5dc27af287fa", "5dcbf1c21866", "5dd336c3be7b",
    "5e0311792aec", "5e10aaf3bc68", "5e1cf42878df", "5e657ff6158d", "5e6a705581e5", "5e6f3b3f97dd", "5e73d6d7edd3", "5e7db794e230",
    "5e8818d1dd19", "5eb43c5597cf", "5ed0a10b951b", "5ef5ef0364b6", "5ef838712d72", "5f0af516936c", "5f2a7a4fb782", "5f3731b52ad0",
    "5f376d828467", "5f3c4f8580d3", "5f91bc9bcdc3", "5fa5d171d763", "5fb6a47e368e", "5fdec50ab672", "6007b44327a4", "6010b9173c14",
    "6038df3b8ac3", "604a3575c4c8", "605b727d3f53", "6061913f881d", "606c0d308e91", "6084a699c68a", "60be9861750f", "60ec1732ff77",
    "612dd8a86116", "61e2a8887df4", "61e759cfb63e", "6201111b83a0", "6201eb4dccc9", "6202c8a7fd1c", "624315b8b92d", "624db49b3ade",
    "6252af12866f", "625baadde84c", "62a4a0e9fbff", "62bd9942f0b0", "62c66a7a5dd7", "62cb81b5904a", "62e2cbfabc84", "62e9f9c21a66",
    "62ee6c11fbf8", "63145a8fb4f0", "634768dae147", "635ff3e77116", "636485868971", "636dacab625f", "6390dfb88622", "63b853306141",
    "63bba6050f86", "63cd4f63328d", "63cf9d06d9c4", "63d6badd43e0", "63f4d8cfa44f", "63f5109d80e2", "64087abe6d4b", "6434c51fa4df",
    "6449cf6fe83d", "644c4a77ffa6", "646964943fd2", "6497e4b3d7be", "64a37929fb11", "64a7994c6feb", "64a7a7937f59", "64daa44ad493",
    "64e0f0a7fc0f", "64f46a7526a1", "6515050d2c0a", "6548d955790a", "654fc8f7ff0e", "6558838331b7", "6575b3bda057", "6577a7848935",
    "658a3e8d6451", "65966f0faeef", "65c74c15a686", "65dec3c327b0", "65e06008ee9d", "65f15ce8fee2", "65f70f12f7c5", "661a9be3bb78",
    "662eedd2f9f6", "663ea1bfffe5", "665a4f0f5a46", "665edae6d526", "667937c3e7a6", "66a424a9a958", "670bd5a40242", "67ad8f41a7bb",
    "67f2d2251462", "680dce633db1", "681af529f486", "682a42df71f7", "685c5feed159", "685d9a8f0fe5", "686f746a95b6", "687dfa403d05",
    "68ab84f7c6d0", "68b076be5ba9", "68c1e311e8f7", "68dad4adaf8f", "68e35190e285", "690b60510646", "691e18f9f97a", "693b286515bd",
    "695252f664b9", "6959097001d1", "698b5f3e7ec0", "699270e9adcc", "69db31976ead", "69e36568cd8b", "69e9a15cb2fc", "6a51b9d0e5f9",
    "6a59040cf717", "6ac952f0c829", "6ac9a32c0ca8", "6add00960b0a", "6b18a815a504", "6b4cc83fd06d", "6b8da4905ac8", "6ba9234898ef",
    "6bb93196733b", "6bcbbfba181e", "6bdaf554e420", "6c00c076acc9", "6c1ff09db3a7", "6c35493a2b93", "6c354f3dbc54", "6c45cb72a36e",
    "6c621d1a0513", "6c6487931790", "6c87f68371b2", "6ca9df89007b", "6ccf29cf9c8b", "6ce834139509", "6d11e92bbc4d", "6d229884c126",
    "6d25b44dfd3d", "6d8dd9bee1e6", "6d970874d0db", "6db7d803e74f", "6de407394a6b", "6e00cd562cc2", "6e03a9f6b643", "6e08908bd26a",
    "6e3f75ee9693", "6e4cadce54be", "6e83555522ef", "6e84719647b1", "6e862940d0bf", "6e8b0449a6ec", "6e9ecebecad2", "6ea1db4653af",
    "6ebf82b5e63b", "6ec8e459ad7e", "6ec9c2b0eb14", "6ee08e6eb3bc", "6ee0eb490ff8", "6ef7c9b15ecd", "6f2e8a147ba8", "6f3f7092cd7a",
    "6f5a6034e770", "6f69060228ff", "6f76bc3af2b4", "6fb778f0a581", "6fe2e0f6071a", "6fe8ecbc1dea", "70332d559269", "704297d69ece",
    "705f0b7386a2", "707a3c64c7c0", "70ba33708cbf", "70c748e63d98", "70ce871f8a3d", "712a3e5fe67c", "71408ec829a0", "71536ec7b375",
    "715edf8ba872", "7175517a370b", "718f66104aad", "71b72993db16", "71be777821d1", "71c44ad56a46", "71cb55a2fb74", "71dccb592682",
    "71fa9faaa6f8", "7216508cd371", "722c57af20d9", "722cac41a5d2", "724ef7ead11e", "729cd87c6329", "72aa73c688a8", "72ac68ec9bcd",
    "72c503d5a068", "72c77c1798f7", "73060ad79f2c", "730f75dafd73", "730f7d03509c", "7310a758a1aa", "733859c1fc6b", "7369949b47ef",
    "7383711c1b05", "7392d580e09b", "739a3265c1b8", "73ceda5d4dc2", "73d3166ccb1b", "740b4df14aaf", "74234e98afe7", "7426afc489d0",
    "74284d9dcbcc", "7452b872a933", "74611c1d6455", "747355bdc2a2", "748d87355300", "749ab2c0d06c", "74a11fdc7152", "74c0b16c94da",
    "74c5015e680e", "74e16e8e4d8e", "74e21680eac7", "74ffe708528e", "7530fea44753", "75857a458999", "7587669ca42e", "75a288c0d689",
    "75c75efe327a", "75d0c25a33a6", "761b7ad8ad43", "762069bc07a6", "764722bed626", "7652a5fe4963", "76678e40cf8b", "7690d5d2101e",
    "7692c3ad3540", "7696fff84f26", "76a6ce8d85e7", "76b308dbc101", "7708169e4fc7", "770e607624d6", "7711170d462b", "7726c1a3f862",
    "773309228cbf", "776d226ded81", "77909277a1ff", "77c954e4b7fa", "77db931be641", "77e6f78af45f", "77e9b7c9e40e", "77f48a0505bd",
    "7817bb812e82", "781e5116a1e1", "782d8cd2f239", "78377b525757", "7846086ae9fc", "78587c41ed99", "789547faf32d", "78a057a02d56",
    "78b4502118a3", "78ed216537fa", "78f17c4aa036", "78fbb678c5a0", "79057dc88750", "795ea3efa43d", "796c985cc82d", "7975edd9e739",
    "79a5478768d2", "79adb2a2fce5", "79bfb0e2ba76", "79f076abdd19", "7a3de3b3a855", "7a5179eecc0f", "7a5356659c5b", "7a7a5207b0d5",
    "7a9559902993", "7ab3778776cd", "7ad8aa157d86", "7b136cfd7e92", "7b2617e8f2ae", "7b5794e3ca93", "7b8c56be0a5f", "7bce65fb6803",
    "7bdc25d1694e", "7be33532b3e9", "7be403e3cc82", "7bfba6e0021f", "7c088bd4071e", "7c17099b0722", "7c2728cbec93", "7c2c4df740f7",
    "7c36fc9be162", "7c3c72787185", "7c5639b5b10a", "7c68b70cea55", "7c9bbe5ec9b3", "7cad15d4112d", "7cca00be5806", "7ccee13b5aff",
    "7cd2f4d22093", "7d12047fdd3d", "7d456562e6dd", "7d50f2085333", "7d5f53b5520c", "7d666115e77b", "7d715fda78b0", "7dbf5b4297ea",
    "7dfb4cf67742", "7e16a033d8a9", "7e2372f4115c", "7e5d4325a447", "7e5ff07ea6fc", "7e9e5ac30f22", "7eaa968417c5", "7ee4c3ec0b4e",
    "7f0ba16dd5f9", "7f0cccce512d", "7f41a1bd34b0", "7f8493d92682", "807d0fbcae7c", "808005678c95", "80a09bd7abe3", "80b578fef1e1",
    "80c38a85294b", "80cfa3e7f28d", "80d06014e38e", "80d8b1e97421", "80db4218688d", "814191667946", "8172f9d46717", "8187135faead",
    "81ac4a9305a1", "81b06df4303e", "81ec56f72a7d", "823412d1eacb", "823a3180dad3", "824d422d755b", "824ef7874151", "82523faea1b0",
    "8254c329a928", "8276a231e72e", "82a3537ff0db", "82bc50ea577e", "82da9fa55f89", "82e31d5020a8", "82f3dad25f6e", "82f9d266d421",
    "83001fa0ce5f", "8312c5d48bae", "831f25065232", "833f22c78d37", "836773494287", "836ff184e7b4", "837099c769dd", "83770ebae857",
    "83ca68be6227", "83cac1b76f4b", "83ccca18fb38", "83cf60aad8c6", "83dbef1f3d22", "83fa74e70278", "8405ae6de3eb", "84249f94396d",
    "8459419d4cfe", "845e91831319", "84887fafd00f", "84cb393a09f9", "84ccdf8a849f", "84f67d61cd04", "84f6b76d45ca", "85027becff55",
    "852408bfbc83", "8545f46d0c3a", "8556ab255963", "85574fa07dae", "856e8bd358ec", "857f845cf17b", "85c00541982a", "85c04dffcf7c",
    "85ca6d6d291c", "85e90f7f0e71", "860068337a14", "862417b9e7c3", "862cfc435c3b", "864ea39fe7e2", "865bbcf9cc7c", "8678e47531ea",
    "8695af243a66", "8697769c7159", "86ae35d58a6a", "86b99331a4e2", "87102ab9bf41", "87156f58b645", "8716ce422df9", "8729ca25b6de",
    "872a1db80391", "87337ddfc218", "873b61345089", "879915cfdc2c", "87d05cd08817", "8805cdea2b19", "880c0bd966ba", "8810ad581e59",
    "8810fdc99e06", "881cea423330", "881d5fb60090", "8828deda3884", "88c7f08d0be5", "8906bb0efdf3", "89445ea08b55", "8950aeb7bd2e",
    "8950b194a661", "89842e02ffef", "898f64c35a7e", "89a05e90dc86", "89ff7e617526", "8a1328167b2d", "8a1b12670e9e", "8a2747e56a1f",
    "8a46fd6fc3d7", "8a52ded207a9", "8a8f1ef7a409", "8a92bcdd6dbd", "8a93a8fccf09", "8ab4b6d04cce", "8ab4ca2f8372", "8aca04ab6ee7",
    "8ada24bf6bf3", "8b1c2047a875", "8b3369944dd2", "8b5b9db0c13d", "8b668b8994aa", "8b7ba10de739", "8b962ebe78be", "8ba4ec7d634f",
    "8bae09e71534", "8bd0c8c86654", "8bd574fdb05c", "8c6976e5b541", "8c70b25cbbbe", "8c85b6639e62", "8c95f81f52a0", "8c98e323e6bb",
    "8cccd83cb0cd", "8cd694c23788", "8ce2b64dd79b", "8cf2283ad6ef", "8d071ac6ac3e", "8d1e1fe5ae5c", "8d3c84738e9d", "8d4321d93632",
    "8d50c2feb7ab", "8d87d8afde4d", "8dd29add9992", "8df988050419", "8e35c2cd3bf6", "8e3923723d8b", "8e3dc1afbc3e", "8e4eac4444f0",
    "8e506e203cf1", "8e7fc0236af4", "8e82a0fc33a7", "8e95684a0d28", "8e9766083b3b", "8e9d1a8d5b18", "8e9e36aba29a", "8ed3f6ad685b",
    "8eea1120c2e0", "8efa12019555", "8eff8bc0bc83", "8f26d6fe2a3d", "8f434346648f", "8f4375ec65c2", "8f44b1f05f41", "8f587276b589",
    "8f8cbb7dcf46", "8fbd42ad079a", "8fef48d387b6", "9014fac8184d", "9017a16e71fa", "9019f8058b99", "902379c6ce32", "903998a13c26",
    "904ee2f77414", "9058f79c893a", "908aec4512d8", "909802b269de", "90e04cc05b34", "911561122ea4", "91456bf92a04", "9150c74c5f92",
    "91744de3d4d8", "917fea423ff7", "919a11f94809", "919e680ee460", "91b1b8499e86", "91cb528cca8e", "91df9a8e8982", "92325062183c",
    "925733dafd74", "926bf4c54929", "92776d532b0b", "929260ad9b9e", "9294ab38039f", "92966a25e7b4", "92b1ae911d33", "92e6970b7fa8",
    "92fa74afca2e", "931534c0c145", "933548450302", "9350872d712a", "9368a7d21e01", "9372c470eead", "9390298f3fb0", "93bc5d02dc2a",
    "93e3be784d19", "9410ab98ab7a", "9414886b1ebf", "94164f032416", "947d5a35ff2f", "947f187506f7", "9493c6c8d0e0", "94a15200e11b",
    "94af5cff0f1d", "94c05f1c45a1", "94c619604e52", "94f27031fad0", "952be7cef846", "9581c838953e", "9599915bd8cd", "959a45d44e6f",
    "959e0952d86d", "95c11c6df0bb", "95d09b6231e6", "961b6dd3ede3", "961f787b0cd3", "962c6a0c395e", "965950fcaf7f", "966955e6131e",
    "96879611650f", "96cbf33afdf1", "96d61fe343dd", "96e31900cc68", "96e53c5f65b8", "96e6102e9841", "96f515895db9", "96fa8f226d38",
    "96ffb9b207e4", "970f519c2cad", "971509ec4ec2", "978bf3b4e729", "978c2f894135", "97d3c0838895", "97dfc65f7428", "97f2d96dc876",
    "97fe8a374906", "9818e4a80d19", "982d9e3eb996", "9873901d452f", "98aba478b371", "98c1baa88946", "98c1eb4ee934", "98fc5211ecf5",
    "9925ad0be01b", "992a93455c71", "994633498d58", "99830b20a923", "99af12c8664c", "9a083029b904", "9a129038d9a0", "9a1a9834476e",
    "9a2de4dab190", "9a370ebd9513", "9a43b6dac466", "9a70f6fea440", "9a951e76f5e8", "9ad1a9651c72", "9ae3b10daced", "9aec4f59b3a4",
    "9af489b54b3f", "9b4b13a0fac8", "9b550d15e298", "9b634a4111e6", "9b7ecc6eeb83", "9baf3a40312f", "9bb09914b117", "9bf5a24e4aa7",
    "9c0736a282d7", "9c1623f0d38e", "9c225a950b92", "9c51288ab4f6", "9c7ba65942d7", "9c9aa08622cd", "9cae07a2e9ce", "9caff5d2d21a",
    "9cb87ceb1796", "9cd9bd912428", "9cdc6c47aa19", "9cfa1468c93f", "9d6b30c09cde", "9d9d9fccdc11", "9da15eda078f", "9da308c2e4bc",
    "9dfd0eed59fb", "9dff50df08c6", "9e25bc8715e7", "9e615221d901", "9e68cbd21510", "9e720e538855", "9eadc5785cf7", "9ee9e606474e",
    "9ef4238d097e", "9f0feaa33d49", "9f242f240776", "9f2e6d33a371", "9f3f9e1cf5db", "9f56b4c06ee3", "9f59dbccde22", "9f66bf5df5be",
    "9f7104ff5e30", "9f7172bac236", "9f80a5e14017", "9f91161f4343", "9fad7c57062b", "9fcfb76d661c", "9ff02ece2076", "9ff94c3eb0c1",
    "a000077af061", "a00725d436f6", "a08a0fcbdeaf", "a0af9f865bf6", "a0d31c7525ce", "a0d3b657701f", "a0f62d844b1c", "a116c9ed46d6",
    "a11a75e0feee", "a12dd3a7fd32", "a157d36a7391", "a18b869b2e81", "a1a034e72493", "a1bb216b2bbb", "a1cb100f57e9", "a1cb6d9294b6",
    "a1dcbd2066be", "a1fce4363854", "a20b52fae57c", "a21dfce2c273", "a22bf03fda3a", "a22f3a3eedf1", "a27154809ada", "a278ff5c27c8",
    "a2cb21291a0a", "a2df0aa51a63", "a2f89e6fe92d", "a330395cc0a5", "a33ff8eef240", "a39a7ffad4a3", "a3aead16e89b", "a3b0a710a24e",
    "a3b142af6e97", "a3c7f8cabebc", "a3fa629832f8", "a4262e1c9bcb", "a426dfbaa8dd", "a4ef304ba42a", "a4fb311d1094", "a5075550e1f2",
    "a511aeeeb8a1", "a52d159f262b", "a52f19fa9d0e", "a530c507fd89", "a56145270ce6", "a562ad16b4a6", "a56f43093592", "a575b79868a2",
    "a57fa114a36a", "a5961f3f5ac8", "a5e7c0024437", "a5eb26794d2e", "a5fdb30d22d6", "a624271ff15d", "a631f4488a45", "a6375ee99716",
    "a639d8c7edc8", "a6556e4852e2", "a667282675f4", "a6a517897f8f", "a6a915c18a9c", "a6b0f90d2ac2", "a71518107f3a", "a718e3e9aefa",
    "a7337ec9b39c", "a7454fda5b0f", "a76d07aabba4", "a7804f808f65", "a784c792341d", "a7937b64b8ca", "a7e2d26e8d15", "a864ed013d12",
    "a875bed89364", "a87b3e348ccb", "a8925dc894a5", "a892fec0a7ca", "a898997d7da3", "a8c49e5ccc1b", "a8ef01283d65", "a923d40448e5",
    "a93fcdf7dbae", "a94e7bcfcbed", "a9a089195c68", "a9b8efc5a481", "a9c3c1f76745", "a9d4034da07d", "a9e35fa05f07", "aa214ea38326",
    "aa33996d60e8", "aa58b21b01d6", "aa63925edf22", "aaa3f5ffad32", "aabbde41b957", "aaeef83c662f", "ab530a13e459", "ab76588c2a46",
    "ab8a1c796dbb", "abe2c33fe1be", "abecdf350363", "ac16be7aa8ff", "ac90a78038f6", "acac86c0e609", "acc42ad04ad2", "acf6f7811ff6",
    "ad1a64057f9a", "ad4f0f2a08ae", "ad7a6745cb9e", "ad8fdaf22c80", "ad936fcbed63", "ad95d5fa651b", "adaab11ed503", "adb8d40cc5f7",
    "adbb7410ec2d", "adc5877fb1da", "add93534eeb4", "adf0d3f5f1ad", "ae0a9ad3227c", "ae0facccf0a3", "ae1eae1d76e5", "ae4a6acd7198",
    "ae4b867cf2ee", "ae6c79d10f1f", "aea96c13c054", "aecbec5f8a0f", "aee4b1a642fa", "aef544860989", "aefd8e134c3a", "af0c36769d38",
    "af13444d62c1", "af2bdbe1aa9b", "af3ce03f6874", "afa6e9ab3ac6", "afc9b31d9f3f", "afe2593faf70", "b01774366b2b", "b0a1336fb6d0",
    "b0a914ead94a", "b0b17893a513", "b0d51c58c8b9", "b113405b6f91", "b11a85b296a9", "b130c25f41c4", "b1601f694b9d", "b19ac188ab74",
    "b1b1bdb480c6", "b1c8a89e9ecc", "b1d6b91b67c2", "b1f51a511f1d", "b25f03dedd69", "b277fd623676", "b2c66dfd45dd", "b2db06dc38aa",
    "b2faf4ab8101", "b317f4288c89", "b374871fc4a7", "b3986952b145", "b3c903c9c4a4", "b40a48df0d98", "b42b7e82b72e", "b442e0c9808a",
    "b46600d1c6f5", "b48111c10c65", "b4936393259f", "b4a353699b4b", "b4a4d44648cd", "b4c0c7076d3f", "b4c9a7232f26", "b4ca32d7b0db",
    "b4da6917b73e", "b4f4e6c4e52c", "b550c1397de2", "b5695e9bfa02", "b5ac69fc467c", "b5bccf68fcdb", "b5bea41b6c62", "b5c1fb2efc6d",
    "b5c3378e5c56", "b5cbb993bb19", "b5edb6472cf8", "b5f2265d2c05", "b5f409e63f9a", "b63b99f6383b", "b647eb1fbb0e", "b673ae0ce9b6",
    "b67c263c0379", "b6a6f97d6bd1", "b6ca0868bca6", "b6d834ae95ea", "b6e1557a1ed3", "b712cf8eee5e", "b728b7e775f7", "b73083810f84",
    "b737815f5ca9", "b7595e2a8639", "b79606fb3afe", "b7a6bad7b37e", "b7caca69b859", "b7d3332847df", "b7f096eb44fd", "b7f1cd7b3ece",
    "b808e156d18d", "b80cdaae9b32", "b80e0af617d0", "b81f37a043a6", "b86d65694cd1", "b89b637d9843", "b8b328c664b2", "b8b4e9cea77e",
    "b8b8ddcd00ba", "b8ba2ec7e907", "b8d19b6206b7", "b8d31e852725", "b8e8b4ab3ae7", "b90bc9390bcd", "b92231fc1569", "b9525e3fe261",
    "b96da48a63e7", "b9776d7ddf45", "b98de57cfa22", "b9a9187cd938", "b9e998b692bd", "ba7816bf8f01", "ba78973ddcf9", "ba7955598f20",
    "ba853062cc34", "baaf53622a51", "bae9264d6d97", "baef07348de9", "bafcaa2cfaa7", "bb35a3862818", "bb39b662fefa", "bb4928f9f813",
    "bb54068aea85", "bb925a602534", "bb9567a24fab", "bb9586ad3cab", "bbae4b3b8313", "bbc5e661e106", "bbccb9c002d5", "bbe8e9531e01",
    "bc020a35b7f9", "bc04ec9921a1", "bc16f5825a9d", "bc3a71752b92", "bc51e9e65d79", "bc541a32bca9", "bc5e1a98cd58", "bc5ece60fff8",
    "bc9d5e51f38f", "bca6842420db", "bccef4f32a98", "bcd3b184b67f", "bce3abf33b17", "bce4f9af1696", "bcee72e6df5d", "bd00a9963805",
    "bd495aabe5cc", "bd75747bbe52", "bd8025c0ead7", "bd878fa2293d", "bd89deb908b3", "bd91c5d81dee", "bd938c688f49", "be0121c5cfad",
    "be1f654ac999", "be6d1bfbcdd8", "bea0c458f012", "bf25f053b0f8", "bf5b6382c2ea", "bf69dc61dbad", "bf9422a2a04a", "bfb37574bd89",
    "bfba7033571d", "bfbc97955d7e", "bfe5d697162d", "bfee41bc859a", "c007a08571e1", "c016fc082ddf", "c047caef95b4", "c064fbca9d9d",
    "c07bef61c775", "c0905088ba5b", "c093955cebfa", "c099142bc318", "c0d2856b74d0", "c0eae0e4813c", "c0f580d8306c", "c0f73c264043",
    "c125d0397b60", "c195d2d87562", "c1a2ec6041c5", "c1ba6e9ac452", "c1c58eabfe7b", "c1cd95891c63", "c1d2c1df9eab", "c1d60fe5815f",
    "c1deb3268b97", "c2242e2c1219", "c23dd4f508a5", "c260919f043b", "c2720445a452", "c2820752d64e", "c29277f55fb3", "c29a4b420732",
    "c2b002d92225", "c2b210b6539a", "c2b449cb522a", "c2e10c20bf46", "c31f0be623b0", "c33a70fa15e8", "c34cb9d13469", "c363df06fb3c",
    "c37d8ede17f4", "c3873e455d64", "c3bc45ac352f", "c3c2e62a675b", "c3eefb58d7c4", "c3f7bdf537c4", "c42c47ea9e29", "c43b74582d3b",
    "c44bb2fd5169", "c44c20434bfd", "c4502ad2877d", "c4773daf2e6a", "c478361e6869", "c4b94de89549", "c4ba2691ed06", "c4c74fe06e57",
    "c5052532c220", "c51e455b41df", "c533b5c49d1f", "c549779d79e5", "c578ea2d711d", "c57d7e920197", "c5b89ddf355f", "c5bb0177003a",
    "c5c4bad89ee4", "c5c82b45badc", "c5d4b45934fe", "c614281386cd", "c626da0c8438", "c62d18434681", "c6323a211701", "c66a8eb7e6a7",
    "c6760e80e332", "c685a2c9bab2", "c68d2870c4c3", "c6b9952e7ad6", "c6c1c9a9c854", "c6e7e5e66500", "c718ccf49183", "c73905da9c0e",
    "c782ca499936", "c7c5c1d70c5d", "c805eee33513", "c812b846bd8b", "c88af1b79306", "c8bc2586cdd8", "c8d67083b2a2", "c8d9078374db",
    "c8ec9b7ca068", "c9331652a12e", "c93bc8f770a4", "c9479b65293d", "c96c6d5be8d0", "c96e1203ea68", "c974e17b8e73", "c981a30c0e7b",
    "c983c585ac3c", "c9a18b6cad5d", "c9a24f9cea03", "ca27e538f3b1", "ca73f61034af", "ca88f0f1aeca", "ca8b22d0db83", "ca978112ca1b",
    "cad2a80df44e", "cae662172fd4", "cb41b38387d6", "cb8379ac2098", "cb86eb2d914d", "cba06b5736fa", "cbc8a8ffa86a", "cc03f402b0ec",
    "cc2a158d9934", "cc52e9ceb39e", "cc58a5f8986c", "cc68244ee594", "cc6b6bad31a0", "cc8321d6375c", "cc871a41b743", "ccdcbe846f3d",
    "cd0aa9856147", "cd35a2426062", "cd42404d52ad", "cd76c504b222", "cd90cde1c346", "cd96b5def4ed", "cda3c373f19f", "cdbb10488cec",
    "cdd75499e748", "cdd93696b72b", "cde4e100efd2", "ce00188d3046", "ce20e45f4f69", "ce6037741356", "cea23dd4b87e", "ceb4d1dcf897",
    "cf0ea6af05f5", "cf4051ef5db4", "cf542ada135e", "cf83f0f98285", "cfe4f78fab1c", "d0013c2e0a38", "d0128e296de3", "d04b98f48e8f",
    "d069c85283b9", "d08d3c1dc5db", "d0b4034c6ca7", "d0ca8c2ac0da", "d11ebd8029c9", "d1534db06fa5", "d1572c6beff5", "d15c609c78b3",
    "d18d4a88e818", "d18f849bb8c5", "d191c57f0ed7", "d1990f97a1f4", "d1a749ad879b", "d1e75aca7581", "d2e44a77c2ea", "d2feeccadfa1",
    "d3016c44933c", "d30ca7a7a32b", "d339f720de1f", "d34a569ab7aa", "d34ceb10c784", "d35347e8c099", "d37f251652c1", "d391f11b3b9f",
    "d39c118729fe", "d39ed8b3cea6", "d3a61c684446", "d3d2c0c3346f", "d3df996dfbad", "d3eee9566fca", "d41a6a33c815", "d4771ec0ad04",
    "d47d565f17a0", "d4cc56aa47e0", "d4f0bc5a29de", "d4fc12b63462", "d59e1c8ecc2a", "d5a08b6893ec", "d5c685f25c91", "d5cb1fd395c1",
    "d600474b1b8e", "d645e1d84e76", "d682efc4ae9e", "d68d3ff6f7eb", "d6a7cd2a7371", "d6b59057098a", "d735cc67611a", "d7439bee2477",
    "d74ff0ee8da3", "d75c640cc4f2", "d767748a6037", "d787917b8ff3", "d78e3c38d98d", "d7a13d148eb0", "d7af78c1f4c4", "d7c5630b7dd9",
    "d8052a7cbd73", "d806f951e458", "d8198efa3604", "d81a65c1de02", "d830325906c3", "d861ee362e38", "d867c55b793d", "d86eb99bc509",
    "d890670bbb81", "d90609e3578f", "d90ee9ccf6be", "d91555cffd33", "d91ffc39c91b", "d9298a10d1b0", "d93244e7b081", "d9403e3cdb1f",
    "d9751bac443b", "d98a034f5cb8", "d999b826971c", "d9e826e427a4", "d9ea68a044fd", "d9eb253e0698", "da195e7879b2", "da59cdf0ce25",
    "da5e11efa367", "da91d4da9b8f", "dab8941f3b0e", "dac1d7cfa950", "db6e2c6375d0", "db8cf3338c29", "db9cf15a9a70", "dba36bffa5ca",
    "dba75bc4aff6", "dbd1afe9efa1", "dbe42cc09c16", "dc05ecc11ac7", "dc6fabe77328", "dc7c811b9561", "dc9c5edb8b2d", "dca13388cd38",
    "dcab7f7d07fb", "dcb8939740db", "dccc5d01dabc", "dd1b3c312cf7", "dd216bbc121d", "dd4f1b19af69", "ddbaa34d5dd0", "ddbbfd66eec4",
    "ddc6e2b224d0", "ddc9e6691942", "ddcc1b184086", "ddf7ff5ebd9d", "de0f6989e67c", "de0f9d2b31e0", "de790defb852", "de99ea14ac9f",
    "deb538b50cb6", "dec0f004eaa0", "ded29da7df8a", "ded32129b05b", "df0ad6e43880", "df16c1c51be8", "df41164e1512", "df668f11d230",
    "df799de81a51", "df7e865c6f57", "df905058dd67", "df9338211d07", "df9a29a9b49e", "dfbb889cf19b", "dfc1705b1026", "dfc3376b8266",
    "dfec22473777", "dff22754ace5", "dffe602cd1e0", "e021d7d48965", "e0556e368d96", "e06f14717426", "e0787d272a43", "e0a6230e370d",
    "e0b0f9500d62", "e0b9a8799f32", "e0ee8bb50685", "e0f4f767ac88", "e124adcce1fb", "e167a3ac5612", "e1721557ff52", "e17abe0e23f5",
    "e17f74aa873f", "e19ea0aaae52", "e225063b944e", "e2257349c139", "e22bc966d935", "e22dfb01a00b", "e23f0a6462d0", "e242e194b53b",
    "e259202cf023", "e26f5d0a158f", "e272deecde72", "e29a7f31cac0", "e29ccc00b2e5", "e29ef4cb40cf", "e2c4cd7ab84a", "e2c4faae5b6c",
    "e30d52bcec21", "e38677be2ab5", "e38ad795d577", "e3b816898ca5", "e3b98a4da31a", "e3c5ba51dba8", "e3d11da4dd6e", "e3d1277adcd7",
    "e3da68c22727", "e40805f54f49", "e409bfc6fe79", "e41f1d834710", "e435b8219f44", "e43ba08557cb", "e4432baa9081", "e44b4bd707c5",
    "e455983540a0", "e46b320165ee", "e48c3a03b736", "e49a417471c3", "e4b3b235c2b3", "e4b818620394", "e4bc7fd47d2f", "e4db85e53475",
    "e525c84210c6", "e559f1a65160", "e55cffc81a5a", "e564b4081d7a", "e5bade0e979c", "e5e59d10f196", "e5e8ae97cb87", "e604f8c97caa",
    "e61a3d78c651", "e6237a003356", "e642b12901a6", "e64c826b6b33", "e681e2d5945d", "e68b775da327", "e6a9c96d3a34", "e6bb5689beec",
    "e6cfff2cec8f", "e6d7ddd8f414", "e6f751b1caf5", "e729e8617f15", "e73c023a2e8e", "e7502c799b8f", "e7690f050af3", "e7834034bd05",
    "e7a2e8b216e5", "e81dfe69841a", "e823da61abfb", "e85a512de52a", "e8b22d83b417", "e910c860a57e", "e91c430c1697", "e93a15eab4b9",
    "e93f0a474e01", "e94d787f61ea", "e976377f96bf", "e979074ebd56", "e98f56f907c4", "e9c32f412561", "e9c66069f659", "e9d5ee06e92e",
    "e9e8d4b193cf", "ea103d6cb5c3", "ea15e2b86f0f", "ea325d761f98", "ea3bd73e2b50", "ea42cfa102bd", "ea6bed675653", "ea7bf4bb7230",
    "eaa22de66e34", "ead6ef03d61e", "eadc688cd557", "eafe895eb811", "eb00bf0aba49", "eb23298dffb8", "eb68570d3a11", "eb81ba5ff779",
    "eb8938d34043", "eb953fd6e066", "ebb3de8a3d9a", "ebbd42359be9", "ec08467ce12b", "ec2234439ca1", "ec654fac9599", "ec72420df5df",
    "ec7314f5a9c2", "ecc4873a1694", "ecc745a0d5a1", "ecd3fad7a4d3", "ecdd97405c79", "ed08b2e0e0ba", "ed3d5b9adee5", "ed5eb9a37e2d",
    "ed7002b439e9", "ed99d425bb53", "edb465624291", "edcbc3dbb1b5", "edcd8e701a2d", "edd369f07367", "edf28f86f080", "ee0b46bea5ad",
    "ee1781ca23b6", "ee234189b93b", "ee69c3aa2135", "ee6f2035fbc5", "ee8250fb76e0", "eebe6c7668cb", "eed2036cbe1f", "eee1c1ade652",
    "eeea004fbf1a", "eef8b9fd5d43", "eef93e1d1448", "ef1862bfb566", "ef379363dd0c", "ef6b6ded64c9", "ef9638dfc31b", "efaac5315098",
    "efbde73cf7b4", "efbe9d5743db", "efe77b201dc2", "efe899c74558", "f010e37626b4", "f046cfb2d078", "f086cbe42875", "f0a289923ed6",
    "f10e91379e51", "f12fd56ea99e", "f130559f0e7f", "f1454f676ceb", "f1937e8bf25a", "f1af1ad97368", "f1cacc728af7", "f22ddcdf62cb",
    "f2574a4db852", "f271a122bf42", "f280f2f378e8", "f284bdc3c1c9", "f28d18c311d2", "f2b826b18b9d", "f2d1ba57ddbb", "f30409c51a78",
    "f30f80d0307c", "f31852d7e68e", "f335963305b4", "f338f4c08c4e", "f350895acb59", "f39592393ef0", "f3b96e66bb86", "f3c7807d4750",
    "f3d43b8dab33", "f3ebea48a05f", "f4111512bb84", "f41f2c785e15", "f439f7f80e4c", "f43ccbba554d", "f441017ae21e", "f44158159a15",
    "f458f8295a83", "f45de51cdef3", "f469802a3144", "f4853bc8197d", "f4b77acc285a", "f4bf9f7fcbed", "f4c328e182cc", "f4caf4ff9573",
    "f4cc20304d69", "f506049c62c9", "f5060d458702", "f520d59a6928", "f526795c9539", "f528212a496d", "f52d63231eb0", "f53d20c3bf66",
    "f54d6681298d", "f562267f2b6d", "f563fcd3fb85", "f56c1184e69f", "f57c44e0fc5b", "f59ac0828b9a", "f5fcb8109811", "f605bcb297be",
    "f60a9a3fcfad", "f60ee759709b", "f66fe4055f6a", "f67c38a9ce35", "f6804460f509", "f697aaeaa602", "f6ad6ef34260", "f7270c25ce02",
    "f76b61b962db", "f78fcae67d4a", "f796e2f28ae5", "f7b9b33d1616", "f7ea11606397", "f83916135509", "f83f07be16e2", "f86b1f62a855",
    "f8b61df21169", "f8bd2d352d8c", "f8d397a33fcb", "f8d43a76c692", "f8dcb34308e5", "f8e47e55ed26", "f8f474a55bef", "f905b19542ed",
    "f90e22675ced", "f9194e73f9e9", "f95fcfd2e993", "f9a00f43e97e", "f9d37c23fcc0", "f9dc689e6d50", "f9ed2b54fd72", "fa1eadc4c699",
    "fa1f14f6d1bf", "fa2b98cb9d56", "fa2c8cc4f281", "fa4824e83746", "fa51fd49abf6", "fa65eb2e7acb", "fa728715ccea", "fa79d4746c21",
    "fac74e37508f", "faca8bacdeb9", "facf8b54e5c0", "fae9f8c2c062", "fb0956241032", "fb1794272b09", "fb2c3dcbe52a", "fb48b003272e",
    "fb4cf9a05ec9", "fb609472f106", "fb8e20fc2e4c", "fb9cf75606b4", "fbaffcf29dcf", "fbc6c1d4c3b6", "fbe01a3d8ed2", "fbe3958acb98",
    "fc1f263d32b8", "fc4d6c9e874c", "fc6672ade6fd", "fc83ec582b33", "fc8fbb48a3a1", "fc91368f2036", "fcbbae7c00b4", "fcbcf165908d",
    "fccb68d872cb", "fcde2b2edba5", "fce2551fcc23", "fce466b97aea", "fcec91509759", "fcf7f53846d4", "fd1890afaf4b", "fd3015df0e95",
    "fd7f84f2b3c4", "fd93d80d44d4", "fd963e4fd459", "fda6fc5fadbe", "fdd451d5c3c2", "fdd830a755c3", "fddadfc999f0", "fde0c8758d5f",
    "fdee430d40bd", "fdf0d7533af5", "fe14010b4fe8", "fe379011a8c8", "fe55bd22d947", "fe5e43037040", "ff108ea1c0a0", "ff1ebc1bc047",
    "ff25a4b31acc", "ff3dbd163436", "ff759e5609a8", "ff7772053abf", "ff884a9aae6e", "ffa8396952e3",
}
assert len(HIST_ALL_7CORPORA_EN_WORD_SHA12) == 2350

# ALL 2039 full-body ZH-TW 2-char bigrams across v1..v5 (incl. v1 full bodies!, meta 38FCB0B81C9B)
HIST_V1_V5_FULLBODY_ZH_BIGRAM2_SHA12: Set[str] = {
    "00212f8ae04c", "0044526b322a", "005005c9dd17", "007dc21cf89a", "00968739327c", "00abbaef7bc3", "00b892a81af6", "00e6674d4396",
    "00f6b94c52f5", "0113810f535b", "0116474dc23c", "011eff2a2a12", "0146c26480ef", "016951ca941d", "017521ec50f8", "01c362899c90",
    "01d0d60301eb", "01d5d9f7f59c", "01f49f0de58f", "0280222f27e3", "02886c1a64ec", "02b4dd544b19", "02b580349935", "0301dbdb55d4",
    "030659bf290e", "031e051c2822", "0327626e7a59", "0336d3376893", "037a9fd4a57a", "038260871d5c", "038ce8d84f72", "03ad51758a5d",
    "03e093e37ec6", "03fb2a044e00", "041b4456ca94", "041da81613d5", "045498c6bfff", "0455eef846ca", "048f74ff6f15", "04a1fd44340e",
    "04d9752805f1", "0513e911f3dd", "053254ed07dd", "0546ea7605a2", "05531bcb2cb8", "055ae3e2ac99", "05820e36c4d7", "05a3b31a0cb2",
    "05be662fcd0c", "05d3205d1450", "05d7226d0a62", "05eaa982774f", "0664be42c71d", "0669e8ab7c2e", "066af8a821bf", "06f80f1f8161",
    "0702eeaeba78", "0704afc687dd", "071953c8cb61", "071ee196d1e2", "07389188d840", "0746d4b8d690", "0748722e3bd1", "076aaa271639",
    "077127275913", "078f70962d0e", "07918894a467", "0795842fcc39", "07afe0dcd30d", "07c89a14e5db", "07e73d330467", "0817115e46f8",
    "084fac11e2ac", "088b27d0ed00", "091d7d087658", "094bce869082", "09992e83ea83", "09e16190e5c6", "09e9b2088fa0", "09ea00544b1d",
    "0a168a447abf", "0a2ca22f7d78", "0a94209e4a14", "0a97dbde607b", "0a9db6e68760", "0ac0d7630307", "0ad9fc2dfdda", "0adb7eb17f9d",
    "0aeb883c6a36", "0af3198af114", "0b02a5f0cb22", "0b344fa09626", "0b5558004115", "0b631f127324", "0b75b8b437cf", "0b879f28deb7",
    "0b8f2d4d4b75", "0b9b96b16dd0", "0bce69b87de3", "0bf0432eac55", "0c04098e48ab", "0c13af3fec7d", "0c16ce0a345c", "0c87396268c9",
    "0c9e1203955f", "0c9fce7df325", "0cb92fd87df9", "0cc5cfe8a323", "0d0115b90a88", "0d099b46b1e4", "0d1b27469466", "0d3ac7dcceb5",
    "0d6dd635ff0b", "0d8619aae051", "0dc96d313e33", "0dd202f71b10", "0ddd75913e99", "0de94b8c26bc", "0df87710b630", "0e1ada99ea5c",
    "0e2954e95358", "0e3d7393adb8", "0e50d0e09905", "0e63d2ab1f79", "0e6f0a9bbd2b", "0e915bb3e390", "0e9a450f5823", "0eb912bc20d9",
    "0ec24f3af1f4", "0ee390f8aee5", "0f307582c200", "0f3c82aef582", "0f52f0e2de40", "0f5ad298b497", "0f7e78460bcf", "0f99e1b94aea",
    "0fec9b8a42da", "104a082ccdcd", "104fa3fb7918", "10764f851568", "107c538be3b6", "107c5805bf51", "10832e84036e", "10a08282a9c5",
    "10a93e183093", "10b064e67ba1", "110ff6d0fbc6", "1119b44ea4e8", "112b3d0d9817", "1130700ce280", "1169ec708cfd", "118aab996cf8",
    "11acad60a4b7", "11d8e98f85ec", "11da9dc44285", "11e8a03a51f7", "11feb8bf28d0", "124987a025a2", "1259d98fe8d0", "126724ba2894",
    "12712d93411b", "1277212ddfde", "12c8390399dd", "12e1c21d6c59", "12e7ba118154", "12ed0df9cbc3", "12edf5280631", "1320111901bc",
    "1322f7df7564", "1343db7b7077", "13634c5d9244", "1363c86351e6", "136470578571", "13994ff3bc13", "13a4606ac969", "13b26608b5f5",
    "13b5a87f4015", "13b9b341ba00", "146abc291bae", "148b96b7ca34", "148d195e21b0", "14a160bd1c01", "14a6200af568", "14d33f6c9174",
    "152420bd5379", "15290d21f45a", "1547bf18327d", "1574b2157a28", "1576845d35bc", "157987c5f7e8", "1588602f6426", "15b8ed339056",
    "161ec0728f5f", "1635f5b87053", "1679b86f287b", "169e35f0d259", "16a73bc670bd", "16ad05a65410", "16b54b7ab3b5", "16d478182b85",
    "16ea61b41d19", "16fd366d498f", "171646467533", "1752fdd1a4ea", "175e97e13992", "17649e818ff4", "178a87c43438", "17dcd3ef198d",
    "181e09aa22d2", "1834817142be", "18408b93c6ed", "18677ac686a7", "189f34e04af4", "18a269b4114d", "18b5f95797cd", "18f3a92bcd1f",
    "193fee4024cb", "19572ca25742", "196963bbdf30", "19949f42adc7", "19ba43e22d7c", "19baedb0e285", "19ee112dab8e", "1a05e7725743",
    "1a383c060f91", "1aa86fd7d14e", "1aabed154369", "1ab296b24db8", "1ab5625ad9cf", "1ac0d745bccf", "1ad9ca9e2512", "1adb5dc6ee8a",
    "1af08863739c", "1af6cd223396", "1b49a13a14cd", "1b54e3055b15", "1b84df4b05f6", "1b9c2e8dc5cb", "1ba8a373bc03", "1bb4a6d36a26",
    "1bb678c98e02", "1bba81815dfa", "1beb67202dd1", "1bf1476f5337", "1bf84cf2f650", "1bf892c3db97", "1c1aa52d4be7", "1c307a00f1b8",
    "1c3b088e7e01", "1c8400fafb33", "1c9e017c8809", "1cb7717d0957", "1cbbd07e5874", "1cbbe4fab114", "1cd40b5e8513", "1d23f1984977",
    "1daefb82778d", "1dd6230a3a04", "1df0e99e26c6", "1df6c17308c3", "1e2aff65b387", "1e672bcb8178", "1e684a1aa34e", "1e7c58f6435f",
    "1e815c69eb26", "1e9abc769245", "1f145820bac9", "1f2f4f0c9462", "1f329eff33d8", "1f5eed6e174c", "1f7492bfc49b", "1f74e6df3e66",
    "1fb25c235c62", "1fd6cfb7dd2e", "1ff7be7f8e30", "200771846387", "2008317fbc7c", "2018d9d7107c", "201d42d64ccf", "2033fe8afd7c",
    "204ee08a7d9b", "20a286d940ae", "20b79e7a4cc6", "20c4ee5e88c1", "2110ac8cb93b", "214769c9b795", "215dcfbaa445", "216a78ef7d00",
    "2181278cabc9", "21a01dbd9309", "21a13b8c06e8", "21a434e99220", "21c04b2eeeb4", "21e595036dc7", "2238557bacca", "22659e3f57cf",
    "22786d5d48f2", "22a62c61a0f4", "22a8b154f500", "22ba7c845c17", "22c0eb4825a6", "22d0ab9547ec", "22d9e7c54b88", "2320926a8df7",
    "23315b4f3f45", "235957b03bc0", "236409608c12", "23671cdc3910", "24050aba5fbe", "2405b241a0d9", "2432a70b6921", "243350803ad3",
    "245397f2ee18", "2465ab70027c", "2469913463e3", "24a767fc95bd", "24bda5d49535", "24e079b94b83", "250b9ed3d5c3", "2522c2f419d5",
    "256698ba93e5", "25e24da1d15c", "25f48f7ef4dd", "263b966335c3", "265545315caa", "269ff33fa263", "26f44d5a8d7b", "26f883b7d9dd",
    "26fb30c15c3d", "270029110dc8", "27038d4c1fb1", "27147bda9536", "2714fa9c1f8f", "27402adfd76c", "2780d2b347f2", "2781e6cc1e96",
    "27a74cb7bf44", "27b1528b90e8", "27e88eac8716", "28000726c873", "282d1f80f918", "285a6e750654", "288d301d0534", "2892879e37b9",
    "28929785b549", "28fe47811d24", "290110ab04fd", "292575e81e06", "293076ed5841", "29473899eff5", "29523d508a65", "297ca700795f",
    "29aa542d0f00", "29d55dc884b9", "2a74cb4134d9", "2a8ef1fe9fa5", "2a9b928d0890", "2aa43f67b8ff", "2ae8d5d991e6", "2b120ab36466",
    "2b1771ea4fe9", "2b51df0d84bf", "2b6cb2ea0cc0", "2bf10f29f3e7", "2bf2a2cc3f5d", "2bfd2c318aa5", "2c0e40cf2cba", "2c1422395f10",
    "2c3f8d6ce49a", "2c5ef06c3525", "2c6fddd98196", "2cab6596e8fa", "2ce79ce8ba67", "2d028c4ea5b7", "2d2adb008461", "2d3cb33cb78e",
    "2d5da6ccc834", "2d70124b40f6", "2e40926e2f08", "2e4613b03c63", "2e4a16e68572", "2e50758c1701", "2e7b73b70a0f", "2e878f61ca52",
    "2e9bd337ecae", "2e9dd6c3ae50", "2ec73076cd56", "2ed282c43e96", "2ee53b9139b5", "2ee8374c4569", "2f59280c6f28", "2f8b6b1e98fc",
    "2fbc9727b143", "2fd1ed51efbb", "3008794dcbc8", "30146d709bbc", "3053bb107cea", "3055a035f0eb", "30578fc63a09", "306ce6dba9ed",
    "307bcf9350f8", "30ac58722ab5", "30cfddcda02d", "30d15b519881", "30d2d4dff91e", "30e3af7b0450", "30eae57053ff", "31283e5d4298",
    "313584b62af8", "313d18249582", "3142a96d8f5f", "3144c5d4d23e", "31543f4f2b0f", "3162e91a1696", "316430bc4059", "317d05777a1b",
    "31974a6d614c", "3208c41f2461", "322923f56dd8", "3251b3d8dbd3", "32625574f4bb", "327ec10cad6d", "328f27902b67", "32dbcf77cdc9",
    "32f327c65ade", "32fa0d3a77dd", "33076a4cce74", "3318eb0920b5", "331e3d6e977b", "332e9adcbbec", "33475caea54e", "338df595c24d",
    "33a24b0604ec", "33c35db92ec7", "33cacb71327a", "33e36334c9d0", "343e4b8a34d6", "3476a6ac06de", "3478f0f7b9b2", "34899c667c99",
    "349257da7fba", "34db2420e240", "34e3585afa0a", "35333d132857", "35851ac58f5b", "35a0ae71517f", "35e4b42f4180", "35f857d78f4e",
    "36261fbc50b3", "3630bb779549", "363d68dac8ac", "36721d80bf8e", "36ae4cb40a82", "36c7c6a0d24e", "36d0c9431965", "36dd83d5a3ba",
    "3738adc1592d", "37933aeaa9fd", "3798e6b0d52d", "379d40c255a9", "37a31d22a8d3", "37c2be82d0f8", "37d7a287c5e9", "37dd5c284496",
    "3812e6564b04", "381f2a2c8c55", "384937692dcb", "3861fc422a00", "386d2e96ee54", "3870b68b16d9", "388bf0dd258c", "388e0e0f581c",
    "38b50b1200c2", "38df86bcce52", "39143be42e34", "3919d20f0d75", "391bd5bdf371", "3936cf2fad25", "3941bb44df5c", "395ee8e80b06",
    "3986254448ea", "398c9585b2ac", "39b4f47830e1", "39b5193ec1b8", "39cd6c9b3ff3", "39d85ff7c308", "39feb203678f", "39ff73650545",
    "3a3197dc9470", "3a52da3a6996", "3a60885618ba", "3a6251ffcbab", "3a6979fd5ea6", "3a75298e57a5", "3a863e2d2e8c", "3bcd81cc9684",
    "3be0b18ebaa7", "3be751e221d0", "3c17ea4222c7", "3c6d7b12b7ea", "3c9775631320", "3cad054c79f9", "3cdec1816b16", "3ce916ce5524",
    "3cf8dfe13742", "3d09349c6f03", "3d0a1c142c15", "3d2aaea36f88", "3d2dc977c423", "3d573e1ee7f1", "3daa7cf0e63d", "3dc3e8f632bd",
    "3dd3906dd558", "3dec7ed780ce", "3df605efd145", "3df9eee9faf2", "3e20644988a5", "3e5f29028bb4", "3ec4362b7bff", "3efc05d118eb",
    "3f10736917b0", "3f25e3fab531", "3f2672e03c81", "3f294e4c4726", "3f3cde01a167", "3fa976637460", "3fae855c1cd2", "3fdfde6b368a",
    "40026aada6d8", "40145cee8877", "40305d992c06", "40384b15e8d4", "40576a585355", "4065f644ed82", "407cf32dfbff", "4088ff873626",
    "40a6d936c8b9", "40ac3bdf7046", "40e94fb3784e", "41005023d3bc", "4132246b40e5", "41486e05de41", "414f7d89b78b", "41600183d7d4",
    "417fc445f330", "4189db76ccb3", "41c4d13a5af4", "41cbc3e287cb", "41cc6bf8a399", "41cdce09ce61", "41cf40a2a943", "41eaa3af749c",
    "420c6ce2b82e", "420d9962eb51", "421d5bbc9e28", "422beea06987", "4248807ff279", "425a9513395c", "426e0f876464", "42a5abdb5c81",
    "42a839bf71c2", "432ef817ce72", "4339bb6d32d7", "4360d900b757", "4380d8b558cf", "438b18559155", "43b2b857919c", "43e976eb8217",
    "441046207204", "44267a55bc2c", "444fc4ed2a65", "446bf77c9e1f", "44944bd33bec", "44b277537a0e", "44ba5684ac05", "44e9414469e7",
    "44f89b9adce0", "44fce630eea0", "4500e570d248", "453c3d012cfc", "453e10482e00", "456a046840ca", "45abbc4d11db", "45bd4ae597c2",
    "463d61ded9fb", "465dcbbb6db9", "4678bb23e90f", "46effa0c62cf", "46f16d891026", "46fae5fc7335", "47266b387b9d", "4738cd1e94f5",
    "473b47547a7f", "4743fc6a4f10", "479bdd5a105d", "47a28c85e3de", "47b64aba1c8b", "47cec8be4d91", "4807b513c346", "4898b9402602",
    "48ca8044c135", "48d3e75b9ee5", "48e67be4f8a0", "48ee35216e21", "48ff6b243d7a", "4909b20cb3eb", "490a97c7d985", "4942a9a2f0d4",
    "49d4ef5f302a", "49ea91ba943f", "49f80868dde2", "4a156b87b511", "4a1e46483b24", "4aa8e34a2301", "4abfe22afffe", "4ae69e390a4a",
    "4b062f42db94", "4b7d57f9d035", "4b8f35187880", "4ba0cd43c297", "4bc89a64009f", "4bdad2698cb4", "4be6f372a07c", "4c495ac11e70",
    "4c5149d038b3", "4c615d6097a3", "4c65d2210b0d", "4c6cb88bfc77", "4cb657187c34", "4cfe63cbf585", "4d02b1aa465a", "4d64336229bf",
    "4d6929d26741", "4d8f78f118dc", "4d9ee776ed88", "4df152eaee3b", "4e356161fb8a", "4e3f4ca64225", "4e413dbb0deb", "4e90c96daef4",
    "4eb4506287f8", "4eb6b73518dc", "4eebd2b6f65e", "4f01964c12a0", "4f0421d807a7", "4f3d62ba222a", "4f498a688483", "4f709d0cdfd8",
    "4f738ade3111", "4f96f779ee72", "4f9fd18f3431", "4fa6736bfae9", "4ff662b642c1", "5024e514dde9", "5040208b45ac", "5043100be78e",
    "50496d135ddf", "509c2d27bafc", "50a3adedda68", "50af219853a8", "50cb1bc0fc6c", "50f4a481d687", "5104b8d5c76a", "51231c92d12d",
    "51418d81d6fc", "519168054868", "51b25639e062", "51ca993cf71d", "51cecfda8aae", "51d564802120", "51dbf31e593b", "51f27631aa85",
    "522b8f257400", "523ee2a463c7", "52471b5f32be", "52613d116d52", "526553f77c0f", "528e96e3eaaf", "52c4f571f451", "5329636ab982",
    "53451ccc9970", "54134c5e185c", "541ab7a0815a", "541f6b12257c", "5421eab624dc", "542fd506ca3c", "54375f6a18ad", "547727d8ebe6",
    "5485a5a31962", "548e56d57ebd", "54ca86e51eef", "54d8ab9a7b0a", "54df03d3989f", "5503759133f0", "5509dafca0dd", "55138c1a1ab8",
    "55326d784c70", "55a4c59a2378", "55b1b378d570", "55dfc180ead9", "55e369d1034c", "55f14fd7e5cf", "56035dd87d3e", "560659be8837",
    "563eacf46f3e", "564214dfebea", "568306ab3c81", "569821dac9cd", "56b5c64581a5", "56ba6d27cde8", "56d5e107a953", "56fe686eab14",
    "572027d3290d", "578e7ec3f54b", "57bff305d6df", "57d35cf31ed8", "57d786e379df", "57fd30957714", "5810e56ecd88", "584dfdb9ad74",
    "587045b40502", "5886d24d008c", "58bbe63d6440", "58bdff1df564", "58e2e785db82", "5909837938ae", "59138e913710", "593f91dfbe04",
    "594b613c868b", "596ad5966137", "59765c7906af", "597b4a4ef04f", "597baa3825fa", "5984f1c97980", "59b8a5cdbad3", "59c03d0c44e7",
    "59e457c6dcd1", "5a0276ff6765", "5a03d400e178", "5a2d5deba622", "5a2e1b649bca", "5a330a1148bc", "5a42f17db69c", "5a4ad72eb585",
    "5a5c51657f34", "5a8587c0288b", "5aa0a9413771", "5aa99532cc88", "5ac72b68f333", "5ade0be3a45f", "5b05ea62b180", "5b2cd8cc1a77",
    "5b4db2865a48", "5b77331c903f", "5b798454c521", "5b9930b2c219", "5bbcf42f2260", "5c0954e13f67", "5c38c96a76e0", "5cbf7c19b019",
    "5cfba23b0c09", "5d1a1f1e3931", "5d2939a7e87f", "5db1886524ae", "5e2cf1effe39", "5ec30b653e5f", "5ed77d0750e3", "5f1f0cd72f1f",
    "5f889f251dce", "5f926be54e55", "5f9ec6770634", "5fa8f7cd67b4", "5fb8bcbdcfda", "5ffefd775b12", "60020434db2e", "603098950103",
    "604a20aa9002", "604b0f691262", "6057012d53a5", "606a30116b92", "608e86dcc8ab", "608fc82bf0cd", "60ca588882ef", "60f49d1f2770",
    "60f512897186", "610b28eadfc8", "6135d4159e89", "614a29f829c4", "6155c015c4fe", "616165fd330a", "618af400b6a9", "619231cfe29b",
    "61b6c3b7bc4e", "61d87aa5c89d", "61f4d4124a1c", "61fc584ec07f", "620226469b1a", "6211b84ded5c", "62347858649b", "62362205dc06",
    "626357531ee8", "626f15646d98", "62863be1dfb7", "62ae2e2b2e4a", "62bb5fe24b23", "62c0c06739a5", "62cdfc5f9506", "6303dcf98757",
    "6356aad4857f", "6366642c2df6", "637a8b03957e", "6391f8737c22", "63c2c03bf266", "63cd82829ad3", "63f2d26bed04", "640121abbb93",
    "6404c6aca446", "6428941469f1", "6432acc0e6a0", "64843f792204", "648839ca1b0c", "64ade95a1d76", "64b0ccdb362c", "64bbac51815b",
    "64df5064b7c5", "64ed23e6e309", "6517b5ad6bd6", "65249aa1df87", "65383d9ce247", "653abd58e909", "6547d602f429", "6557e0e5ce9a",
    "65606d0ffd3d", "65703b8c200b", "6570b8384339", "65cd3c66b985", "66004f1a28e4", "6616ed5117d1", "664696001c97", "66afc2532108",
    "66d0a8aa2e11", "66dd8e0a4a2e", "66e91a979d77", "6722f3d77d32", "67488d73d4f6", "67585982f891", "675cdc89963d", "676e509dd382",
    "678da83014ff", "67d9274d022a", "67db9f4dae24", "67e6bdbf9dde", "6805c7479b74", "6821125666c8", "6834910184b6", "6838c40fda15",
    "68452fa2e35d", "6863ffa054ad", "68657c6ec011", "68c64b0c07e5", "68e5f908f863", "68ead1247cac", "6901a096d9e4", "6918adede764",
    "691ba29f9b1a", "6929346bab59", "693a2c588f35", "694094ae731a", "6957b721d002", "695999fa643b", "698f05127a90", "699327f6411b",
    "69abdbda3e44", "69bd20f3caf4", "69da27237341", "69dd05d66825", "69ed5908fa2e", "69fb694c2596", "6a11d8be3ab0", "6a5cb4fa3bc6",
    "6a64f45d94ff", "6a8793b44ff4", "6a89aaffa545", "6a8aaf18740f", "6a8f286f98a0", "6aace961e3b9", "6ad110cdbb1b", "6af98e7316a6",
    "6b0ff12b5b68", "6b1e5464c025", "6b3abbc5892c", "6b46510edc43", "6b50ca3cd54f", "6b50cbe0aa66", "6b64c2b09219", "6b65b6fc09c6",
    "6b78dbb38a94", "6b90b3fa0eb2", "6b9fe69c525c", "6bdb0c95be0f", "6be5d9ed223a", "6c0b68f23985", "6c3ce9e108c2", "6c464091f284",
    "6ca8cb8e3fa9", "6cbc1c8902fa", "6cd4e35997c1", "6cfed87bc1c2", "6d008121b3c1", "6d2682b042f3", "6d2860cc8ced", "6d7456edf979",
    "6daef3a7bd64", "6dbadfca8f10", "6dd8895bd2c8", "6e2c3e0b7516", "6e2dbb9979fe", "6e442ad0c6d0", "6e68c9fb987a", "6e84e88eba2c",
    "6eab6ebfb0d4", "6ec24c5a47d6", "6f2b5515af3e", "6f5793b51966", "6f5d0476a47d", "6f60fc9dff76", "6f6523c12bdc", "6f6d63157562",
    "6fc37b89db6c", "6fd0ca4ebe8c", "6fdb2451ddd8", "702a1ea70900", "7041d616ba42", "7045af58f2fe", "70473d8ed97e", "705b6c7e486a",
    "7078201346c8", "70a11bdf6aa2", "70b17760c55d", "70b395cc161c", "711c9185c427", "713fdb1ec6c2", "715bb9e29b46", "718097352c0c",
    "7180e20dd290", "718b9b89afcb", "71a1afdc6729", "71b7d0876b88", "71cddaed78b2", "71ee89fc1e47", "72455ee25651", "727649a8577a",
    "72c1113f5246", "72c183443ee8", "72df1f12db38", "72e0d5ead2fa", "72ec1018fc4a", "730af5c23724", "7318f2757462", "7351ab98ce86",
    "7360a2328215", "737847579d72", "7391acc69b22", "7392f17b80cd", "73a99af222cc", "73e5528106a0", "742bc4a88da6", "74333581d14e",
    "7468e7e35ae6", "7491e609bb10", "74b4527d4c9b", "74c8fad8d1cc", "74cf65b90ebe", "74d62cae7fb5", "750dce42a9ca", "7523b719badc",
    "758d15baf5d8", "75966dab787e", "75e20a9a896f", "75f74c9dc632", "75f9b543b52d", "75fbd7a1ee18", "76397863def1", "764ff9b439bc",
    "7683f4a6e67c", "76bbd25b7e37", "76e5e1bd91b1", "771e53f87abb", "772011ae2d5f", "7743a944402a", "77817a411e07", "7795c93b2b9d",
    "77ff4ba41811", "7836a27cdffd", "7845b6dcb55d", "7865d9794a9d", "78801fb9934b", "7881b9603d99", "7898b5f1d1c9", "789f61072417",
    "78a2606a3c39", "78be4bca14b9", "78d0d9c430a2", "78e5bf259c3a", "78ea79e5de23", "78ec2b9a514b", "792ab5974a45", "792fc77fead0",
    "795a724bb7c5", "795cb30061df", "797d42c5eb41", "799e40d4b809", "79b9f3af78e1", "79bbc132f2ca", "79bca3d57d9e", "79f64bd16887",
    "7a1a3cc6086d", "7a212564c381", "7a5f993474fd", "7a8b5406d478", "7aa872e64d51", "7aafd455eaec", "7b114fa686d0", "7b17272bcda8",
    "7b1f0206f2bb", "7b20c533681f", "7b6620b59f34", "7b72e2f37e8e", "7b864acf2a81", "7bb86d290f2c", "7bf9abab4563", "7c2ce60aaa2c",
    "7c650af2977e", "7cb52361b862", "7d0be60b6da9", "7d151eac39e6", "7d599c7ceff6", "7d791ad3bdd9", "7d9ad1185f6d", "7da86ad74c22",
    "7dcb32b0cfbe", "7de1eca3597d", "7dfb720d7932", "7dfdffeceb33", "7e2408ca35ea", "7e329a1f28af", "7e393dbb1b29", "7e560d6bb189",
    "7e586f0a1dfb", "7e651e601f8e", "7ea00fae5927", "7eff6ad4b44c", "7f39426d9787", "7fe056d6c3bb", "7fe23faa2fca", "7fe85305681d",
    "805e24952ea7", "8074e00afa5a", "807b979b91c1", "809679b73b24", "80a220803d02", "80b044f1afc9", "80caa33aa285", "80d5a3e7e22a",
    "80fdbc3e898a", "81005da5eb03", "8163607b6f77", "8169b36ec66c", "818474290252", "81bb65507cf3", "81d4bd068bcd", "81e3c1b68bd8",
    "81f462491797", "8208ab6d2e2e", "820a9c68b610", "82122ddf690f", "821e869acb94", "8274b6f14f0b", "827db60817df", "8284260058dd",
    "82d15228a7f3", "82ea4284568d", "83309ee2c0fd", "833131e636f6", "833bf74895bf", "83a3e1d2d09f", "842433f0a425", "845034687017",
    "84512192df19", "8465baf44d6a", "84fbcd49c1b2", "850fd2d0d7ba", "8523dbbd7244", "85320247cdf7", "85352c0d6a63", "854390e5ddbf",
    "854f014fac78", "854f27b36b40", "8587da40d3cb", "85ad7622ac15", "85cdde8cfb14", "85ebfb89d6a4", "8637eced9778", "8653cde58fe2",
    "8655bf651c8c", "866a4fa82c25", "8683e0702506", "86d9c2a2ab27", "86f5adc3ea0e", "86f9bc1b2089", "870346856b53", "876284bbdf72",
    "87868d396ebd", "8798ffd3b045", "87b0ed4b5838", "87bfb0f4dc89", "87e2bbf8f36e", "884732fcec19", "885478d2c087", "886f3b7d67eb",
    "88ab59e70763", "88e1b08a1771", "88fa75a8dce7", "892be094bda3", "8933a2fb282d", "894bdd11a5d6", "897a9f8ebdd3", "89835c157c72",
    "89b977a41cbc", "8a06718d1e24", "8a48d959bb63", "8a56f0b04453", "8a68ecb4cf4a", "8a82df90e60c", "8a987df82afc", "8adfca828778",
    "8af56f0a46e2", "8afc3341a11a", "8b6090fc95e1", "8b87779436a9", "8bac659f5363", "8bb465ed032e", "8bea5d1ebe7b", "8c4b23e59d04",
    "8c5c3cd3f08b", "8c6186b98a43", "8c9498bd3eb2", "8c9b0abc0985", "8cdbfc7fe966", "8ce9bda4666e", "8d35cfd2b91a", "8d63da59f380",
    "8d65cb40c219", "8d7f63af71f4", "8da62ecc7d65", "8dac31422708", "8e20ccc75b79", "8e4ce0ae52d4", "8e6dc66f4485", "8e8ab3f83475",
    "8e99a15e6746", "8ea90cc1f596", "8eb1d9233f1e", "8ebe73ce2cec", "8ed5f6aa54bf", "8f00618cc557", "8f23efc559a5", "8f7cc3cc7b6b",
    "8f7dbdffc8f1", "8fbe37b3a1ac", "8feb91aa9a01", "8ff21494f0d0", "904f5c104391", "90511f8d7631", "9062268dd153", "906381d8b4b5",
    "9063f8b196e9", "909890b380a9", "90dce30bafa2", "90e2c7cc6cab", "90ea99534af7", "90f00a264695", "912f39b2cb1f", "912fa0c69186",
    "9134fefd0a6f", "9154fcbb4cbc", "917c2f869447", "91c0776c7436", "91cb0f2fa1d7", "91dc1dfedf9c", "920707d575ad", "920ba48d1d94",
    "9218e9d00764", "921a2f2fdb03", "92229d9f3afa", "92258ae1b86e", "92831ac65e3a", "92bb499e8d4c", "92cf50b785a8", "92dd23a611b7",
    "92ee2eb8d07c", "93027779ccb3", "9319a70efc2c", "932a821a0586", "9332f44f1e12", "9340996fc6c4", "9371cf3f9926", "9381993e122c",
    "9385628d3458", "93917b2f6c1c", "93b403df4af3", "93e2d0571ff4", "9407e4359190", "942c628325fb", "943c5a2d25de", "943f55d787b4",
    "9470b63d22ee", "94bab69c400c", "94d52749ac1a", "9500aa037676", "951c3aa87c99", "95206663043d", "953d6ad48cb0", "9550f9d13a1b",
    "9553ba2d46b2", "956390303f44", "958110e44a34", "95bcc49f4941", "960ede27138c", "9661bdd169c6", "969de6902bac", "975c9939efbb",
    "97772f1d77ac", "97af5e6802bb", "97caf597fe79", "97d39cd2cb4f", "981806742733", "986262498153", "989472032011", "98c083ac0fd4",
    "99130d870589", "99435de545d1", "9991af313288", "99a0034cdbda", "99ce8c8cc943", "9a3017542ef8", "9a3d573e11fb", "9a808dd5da58",
    "9aa01f1e99f9", "9ac22d24d8c3", "9b423a3fa339", "9b8ae810190e", "9b8ffed64984", "9b9c8ce3d11c", "9bcaad47068e", "9bd37ced0f69",
    "9c0d04316d84", "9c18a6c179e2", "9c494ec66099", "9c4ea358ad63", "9c89aef68e58", "9cca4c76fc60", "9cf91eab4384", "9d4d75d21ac0",
    "9d8b07f98254", "9d9ccf53a962", "9db13c9319c1", "9dbb6a980024", "9dcee366daa6", "9dd314d683a3", "9dde0ec1d97f", "9e513afc2d51",
    "9e577a49d4e2", "9e804798b8c3", "9e874df8cd50", "9e93aba82d77", "9eda4704fa74", "9f22a31e2de5", "9f77c95a2a1c", "9f7d9f38e45a",
    "9f8842058539", "9fbcaa6f4d72", "9fc9b6370fbf", "9fd69e999209", "a029f6095930", "a03bf2e4b4df", "a047d1287cd3", "a04aaa0bfd6e",
    "a0807cdda816", "a083fc4fecd8", "a086dfc2952f", "a08ce7009b81", "a0abaeeae862", "a0b5ca4179e7", "a0ebb850038c", "a0eeb6435998",
    "a10d7ead3e0e", "a11b1f7b14a7", "a13f4b3503bc", "a17e5d307be4", "a1ec4cd76a8d", "a215b0f6ae23", "a248eef7ff78", "a28bd6b29f65",
    "a299d55b8889", "a2ecee068cf6", "a343bfd58d0a", "a39826966edc", "a39975ab62f3", "a3f2f64b6485", "a411f23e1a85", "a415b2eb6a0d",
    "a42ff9a0dc90", "a43bde39f55f", "a45766bd7115", "a4891c33e7aa", "a48fb7542938", "a4944a06adb5", "a49754332bf3", "a4b836b3b5cd",
    "a4d8f2197e3c", "a557570390b1", "a57196b0d6f5", "a574722bd760", "a57af36b7512", "a59c8901d128", "a5a0ef0a2918", "a5bdf5f94f8d",
    "a5c1b0719820", "a600cda479e2", "a64ab5e9c5dc", "a686d58a39f6", "a6981463a79b", "a6a9b2cfcb35", "a6c8a8686bf9", "a6d3f5986761",
    "a6d875f2c2b0", "a6e6edc91f72", "a725ce47ccba", "a76edc276e16", "a786367806ff", "a78971ef1696", "a8339bb7ed6c", "a8367948bb87",
    "a8512711ae89", "a8591a7be967", "a86442451541", "a873d822f06a", "a8a88ddbea15", "a8af2cbf2c76", "a8b9b00d04f4", "a8d7378b1dab",
    "a8e08e2d6e06", "a8e93a9b3629", "a91b9ac3ed0d", "a945d9791ecb", "a96c9a854190", "a9b143030683", "a9bc0cec1a9e", "a9cdb6ce96a3",
    "aa2414380006", "aa3e63aae32d", "aa51ef3c92e2", "aaa22033dc1c", "aab7076bc58a", "aac7b5aadd1d", "aae3772d6d69", "aae9145088b2",
    "aaeb484303fb", "ab0143302bc7", "ab0b5846104e", "ab0f73ad6608", "ab334ae0f893", "ab4cb0192e9c", "ab7fa7a08b14", "ab821309f4ef",
    "ab9419affc11", "ab9a4ee37693", "abaeb3870d82", "abd3ae06aa9d", "ac15bb04f62d", "ac28e984efd4", "ac294f198608", "ac6043c9979e",
    "ac62ac098f9f", "ac715e74db9c", "acc6232c711b", "acf10c76aec8", "acf20f26149f", "ad21778ef7bd", "ad42dd6b0b62", "adcd6c66a28a",
    "adff0166a2f6", "ae14e94699a2", "ae182efa794f", "ae23381c106f", "ae28f2bcbe39", "ae41215956c7", "ae47bb253c7e", "ae7cd4dcf655",
    "ae99aa6f6f3a", "aeefae3623a0", "af20363811a7", "af268805725d", "af440589677c", "af4bb332f0b7", "af7a2a98763f", "afc77a0f2004",
    "aff50e29bdfc", "affcb1e3d697", "b0283a188da8", "b03312e9a4ce", "b04460aa50fa", "b04503356a27", "b05c5d8e78d9", "b078a0fe725f",
    "b08dbfb604b6", "b097227bdd1f", "b1179663b6ef", "b127e2088c45", "b1d841b978fb", "b1d89767a885", "b1e56a6712bf", "b20a5922e2ab",
    "b20c1a4a624f", "b21a35a95bf0", "b235d0756744", "b27e1a9998e3", "b2ad768bcfbf", "b2aea23b4aa4", "b2bf32285423", "b2d66e32ff12",
    "b303bf8f42b1", "b3318cf969ea", "b35085ee2826", "b36b208c5d3b", "b37081acc768", "b392d6ac6919", "b3969068c38f", "b396ae778480",
    "b3a88997ed4f", "b3c1d3f4cbdc", "b3d2bebd67a8", "b3e86e3f670b", "b408f730accf", "b4093168c19c", "b4159d41396f", "b4304cdc473a",
    "b434172586ec", "b4586638fc6c", "b489000a2158", "b498381703cf", "b49cf5694a78", "b49f126617b9", "b4b3fe13ad4d", "b4bfc4cae6d2",
    "b4f766c677a7", "b51d72d1e6d2", "b5f85e32ee89", "b5fe0c7fd515", "b6219461c166", "b65a2756e008", "b663303d4b30", "b67ac6872565",
    "b6b62c02b6d1", "b6bd2bfd785e", "b6ce44158d82", "b6f893b04978", "b6f8d86a94e7", "b6fa6aa05a78", "b706e45a602c", "b7168106d6e3",
    "b7306aef716b", "b749759ebff6", "b75f47277122", "b7651bc71b62", "b771005eebfd", "b7e9eeb539d2", "b80cda740c5c", "b81c6447ca47",
    "b8280d600b7e", "b84833aa0267", "b891a3164e7c", "b8a87cd1f1e2", "b8cdf7ff902b", "b8eb89f35071", "b9085566b072", "b98d1310f1c8",
    "b98f28a15541", "b99f615df8f3", "ba0d8e62043e", "ba3e71ca8536", "ba72e9242092", "ba861408fccd", "bab199e3512b", "bac5d3931946",
    "bad53d47e122", "baf76f34dccd", "bb0e9abe4a9d", "bb25f90b28df", "bb4798411762", "bb54fcfa55eb", "bb624ddb581b", "bb6dad578c81",
    "bb839297b8e6", "bb9afaaebf1d", "bb9e7532f2d7", "bbc5cb71cafb", "bbf9ccc645fb", "bbf9da096344", "bc042e41a4b2", "bc0db7d6747e",
    "bc17a13f8a6b", "bc5794f31ba5", "bc5e40f6eb55", "bc5e59bf193a", "bc8732d81140", "bca7b51d8cd9", "bcb146a8aafb", "bcbe45d30de9",
    "bcd513197954", "bd0d0910a028", "bd16a732fe74", "bd1bb27d6027", "bd379ec92b4d", "bd4e66a3bd28", "bd6f7929bf42", "bd829ad27913",
    "bd9a173d133a", "bdba9935708f", "bdf841811196", "be27dcfcee61", "be427c3142ff", "be913e1d27ba", "be993dfce337", "bead417306c0",
    "bf1d980524c4", "bf363ac72726", "bf5858deb4d7", "bf62b23fc737", "bf6bddefd9f2", "bf6c8305eae1", "bf82693b34d2", "bf98c38a50ce",
    "bfc9fcf359ac", "bfe958dea679", "bff64d238fbb", "c00d1cda1cfa", "c0380e7459de", "c03ffac1edfc", "c06929e51635", "c08f58c63a51",
    "c0a6324674f8", "c0c3ce363f1f", "c0ebbf298cb9", "c1215949ba89", "c126c88f0b4f", "c13cecb5e998", "c1559a21f8a4", "c15d3799600b",
    "c1677e4fb96f", "c1920c5aab45", "c19f8b84918e", "c1b4fb0e2d4b", "c1c9ae16bab1", "c1e34389b59a", "c1e4d6ae604f", "c1f4f6b85aa3",
    "c1f72c4b25e2", "c20841b6f736", "c2378672966c", "c25048d7544c", "c272e9fc733a", "c2765acfa486", "c292bb0c6be5", "c2a002de20c3",
    "c2a2156fc7bc", "c2a90e6fd108", "c2d0ed280ecf", "c2ddb69459a6", "c3326af4fb46", "c359c3820e59", "c369830a94f9", "c36ff875878d",
    "c382ea108d85", "c38b401e2062", "c3958cc53b3e", "c3a6b31d64d1", "c3daca3b6637", "c3f6179e8180", "c415d184bd53", "c41d4f066b2e",
    "c43bdb06119f", "c48258e75d5a", "c486cc3e8d06", "c4c8f3966ae8", "c4d42f7c90d8", "c4e06e370e81", "c4f005a1fb5d", "c4f0b7b12528",
    "c4f1b1fa627b", "c4f279e513b1", "c5234c498c9b", "c5297cc6faf7", "c537713591a4", "c552237706c7", "c55e8e7ac037", "c56b57b944c4",
    "c5c5e00b15d3", "c5cd28152efb", "c608df63a4b4", "c6611b322c8d", "c66566f21856", "c66a9169c9fc", "c68d1273a43b", "c68ff242c66d",
    "c6bc59e5a3bd", "c6e67f6f96e2", "c706047c747d", "c707573c8db4", "c717ed86ad57", "c7429dcccbf0", "c742bf20a07e", "c777d0afba42",
    "c79ddbe338c5", "c7a4ad2f7fea", "c7b3915c7e58", "c7b89c807f4c", "c7bef4ccf958", "c7c3798d1296", "c7e18966a5d9", "c7e5909f0f83",
    "c83402eaca62", "c851f910af64", "c8b58c128820", "c925efd1d29b", "c9510613223e", "c953435018fb", "c96a0deb887c", "c972451b8ff2",
    "c9833ba85e45", "c9a73279c713", "c9b45793e67d", "c9b723518796", "c9c89a1a50c2", "c9e6956ce430", "c9f793bf7d63", "ca276f3258e1",
    "ca4d973c0b00", "ca6a0c424129", "ca76846f369a", "cab3857fe14e", "caea2edfe46a", "caf5fdc115c1", "cb124d0a564b", "cb2d5cd0d329",
    "cb31b525f7d8", "cb59ef06dab1", "cbcad468c1bf", "cbcb92089529", "cbd224a3e14a", "cbd25527cf07", "cbf869cab019", "cc33ca7337b0",
    "cc3507497d6c", "cc367df8de1d", "cc4f5391b295", "cc6d9f479105", "cc73ce3690e0", "ccc36c35cd84", "ccc8b548eef5", "ccd03b83c23a",
    "ccd4ff23f93b", "cceb230df1dd", "cd078185e91f", "cd2e518456ad", "cd55fed21a49", "cd59af6a6184", "cd7b83f995e2", "cd82f367e207",
    "cdea39b3f583", "cdf8e91f13bf", "ce3cb5637e48", "ce9ca7167c39", "ceb18aeb23c9", "ceda214f1be4", "cee5092c0150", "cef601d9bde0",
    "cf1c9105a86d", "cfd7f47657b5", "d02514ab53c2", "d028865e7046", "d0392f7e631c", "d062c5de24c2", "d081cc79ae0f", "d0953eca5234",
    "d0a0cb4702cc", "d0a3c64f084d", "d0dcbe6e3e5d", "d0f144e02832", "d1047eed5dd5", "d114905c51dc", "d12669df83d4", "d138afd6e8e5",
    "d149a89db47c", "d1b31cf84bae", "d21fb0ce2859", "d236272a38e0", "d246e12c211a", "d27cd6497eda", "d282237cef1b", "d2911b5d6f1f",
    "d2bead912fca", "d2ee5a43d697", "d3154a7147a0", "d322125dd44e", "d33a1facbd75", "d344fa27196f", "d355e8393eb0", "d3593568652f",
    "d36ff6fbb80f", "d380533f4283", "d3e93747d336", "d44b8af9c317", "d479b9de4d5d", "d4840790c409", "d4a4484845fb", "d4ab29957550",
    "d4b3f49cd2e4", "d595fc1981d2", "d63a0867146f", "d6679513a21c", "d67a7fca6e15", "d6c63eb3c766", "d7135c7e370f", "d724e7137fb0",
    "d736c7e45952", "d74ce7da3ee5", "d76623e8d160", "d77ca509e953", "d79cea355a63", "d7abb3a68691", "d7b186866fa0", "d8272b3c5f19",
    "d83443e9171f", "d83e025856cd", "d84fcbe9711d", "d85f376012c2", "d865e5f73f57", "d877348cbf5b", "d87850e1ee07", "d8a2bd32c05e",
    "d8cc67233ce4", "d925eed9101c", "d94d5e644e4b", "d966d648046c", "d98faa8a003d", "d9df348c053e", "d9dfc5353ad7", "d9f05c14f975",
    "d9f92ba95ab7", "da6543912778", "da6e3df1c0a2", "da74761dec41", "da8b57a1cdbc", "daa432d37b22", "dac71500f6f5", "db4894067830",
    "dbd2f188b54f", "dbfca0749632", "dc052f95c156", "dc1678ea2211", "dc18409d1efb", "dc3aca07ec35", "dc5082794f46", "dc6233514a47",
    "dc82e723edb3", "dc83550c18ad", "dcd8b592dac8", "dcfe516d1114", "dd1edc36918e", "dd4c2bf4f3b3", "dd4dfeee2540", "dd55c6c25912",
    "dd8bf6768a99", "dd9f35d05781", "ddb51d09d981", "de0f6c8bc7bf", "de37d0f3e3b3", "de5465f247ba", "de774082795e", "de885789f57b",
    "de9929044664", "dec8cec9a59c", "dedc9625ecfe", "dee031a2f063", "dee1a5f6a541", "dee8fd7f8ef1", "df0943a23363", "df6c7b5be1c7",
    "dfa9b968cbd7", "dfab642c764b", "dfd390a28570", "dfe875ec28e1", "e01b94ddd5d5", "e04712002b3b", "e0675d005e34", "e099fc9a2b11",
    "e118b70c22b9", "e152b8dda12d", "e1596f1c698d", "e187d7367be6", "e1a1dd9cb38e", "e1ad082be3fb", "e1c327e32609", "e1d4f2c9cb0c",
    "e21744c570a3", "e23a648ecf4c", "e23f88767c97", "e2439b9df326", "e24e8bda7ed3", "e25d4f138607", "e278691af2a8", "e2aae3adae6b",
    "e2e59f3993cb", "e3096232d335", "e31989a8cfc5", "e3b4a62d4325", "e3e1d07edfe4", "e3f56d904b45", "e409d794ab5e", "e4125477621b",
    "e426176adb91", "e486a07f5872", "e487fbb6d049", "e4ba758f41d7", "e4e6b80cf8e2", "e563cf2e59fe", "e5689a21ef81", "e5695e6819bc",
    "e58a98bc0909", "e5909ffb1422", "e5998b76c0a3", "e5b964f431f7", "e5e1d565a78c", "e605ffc19586", "e60bf4a7c520", "e610f9af6fdc",
    "e61157bd8e4c", "e63f3a4f8479", "e64b2ef09646", "e65e03bd0280", "e66971a941c7", "e66e306ee357", "e684202a9385", "e6b5e46f316e",
    "e6ca8ea3abea", "e6d455315b7b", "e76683bc91df", "e77017f434fb", "e771d04e74c0", "e780f5afbeff", "e7ddaaadb544", "e7e2e9daf29b",
    "e7ef4b0c4727", "e8171fc6fec7", "e87a4d2a4c2b", "e8d58f58a397", "e8f42ad8149a", "e8f8b276608d", "e9430910a5cc", "e9476a43c10f",
    "e948f58d85d2", "e967cfbf7a42", "e9b1db1ce23e", "e9b93e39075d", "ea393e4983f6", "ea689ee970d2", "ea9d8166d711", "eafcb8732453",
    "eb05e8e95b17", "eb340a8ec165", "eb70558c7bf1", "ebafc1519c26", "ebcd3f3eee84", "ebe20c8b7f86", "ec1634ba6212", "ec2d7f26e3e5",
    "ec4b426b4320", "ec4cd7f5f45c", "ec6e5925c464", "ec7dc9eb080e", "ecbaff72096d", "ece8ae92a8de", "ecebc8de4031", "ecf5933b560a",
    "ed0375c2487a", "ed102c2f992d", "ed41f9fbf650", "ed64b016c783", "ed79c51c3480", "ed8d10eb3dea", "ed8e97cf26c1", "eddb1607f072",
    "ee30dad563e9", "ee527ba426dc", "ee64be3223d7", "ee66ab7ffe88", "eee1d8589e52", "eef5f090859c", "ef0d64119659", "ef1e2e574754",
    "ef4f2f72f966", "efbf3a608540", "efecffa0ecde", "efede0f311ad", "eff5954a1f59", "effab5f7d1f8", "f01e35c14abd", "f02108f7d6fe",
    "f036984d268c", "f06bdd7fac79", "f09f4f445394", "f0b73ea0c02e", "f0dbace8716e", "f0dcdd26267b", "f10061d72cf3", "f109699639e9",
    "f116c08acfc7", "f120c59851f3", "f153dc692672", "f1a3f5cd5f04", "f1ac1bb9d379", "f1aff7e3cebf", "f1c7d74a6b26", "f1e3a0b5e688",
    "f21ea57bdf0d", "f22550fb7449", "f230dcda2e54", "f2333961a56e", "f25e5ec27a0f", "f263f3ba4000", "f269a3848510", "f278d41b4163",
    "f29f76700fd9", "f2ddbc82f08a", "f2df23cda572", "f30de7c7f448", "f3391edccb0b", "f34d2b4d5aa9", "f37a062208e4", "f393adfd8686",
    "f3a61886e0d0", "f3ac3f2aef83", "f3b436b110fa", "f41ed23a808a", "f450e4478edb", "f49a2fd6741a", "f4a19be07122", "f4bf5a180090",
    "f4cf652d9a43", "f4ed2d15d0a6", "f505271adf48", "f5514fa36936", "f5667afcdc49", "f56709f2f0e9", "f56ccea056d4", "f587ed37c2d4",
    "f5c49cf9fd85", "f5d79f96f47e", "f6795d90e73b", "f688245e8b11", "f69274507763", "f6a83e6c3897", "f6a94e53f7f3", "f6b50c3f1b23",
    "f6e1315d9a3a", "f6fdf82b10bc", "f7003e61bbd2", "f70b95f96c4b", "f725c594df5e", "f72f5afcee9e", "f741ed4154f8", "f759f20cfba8",
    "f76da6266437", "f7961ae4f7ad", "f7a0bf3e1dcf", "f7c6e169b507", "f8175fd61534", "f81d30769461", "f8351cfa8ef4", "f8d8da7af38a",
    "f905e85ff3b2", "f992054b25c1", "f9949caae7a6", "f996ef9c5d20", "f9b303baca48", "f9cf0e9c7046", "fa0965efecc1", "fa1075b43453",
    "fa137553f5e7", "fa2a0b47d5fb", "fa3658fd45b8", "faaef1883a18", "fabf98e63172", "faca3be21f63", "fadfe6bf71e5", "fb21a84df31f",
    "fb46bfdb093b", "fbb3de179adf", "fbc62737815a", "fbdbcb8dd7e9", "fbe6408486bc", "fbee1299b1e0", "fbff91707c7d", "fc2226b77a92",
    "fc46e2d6c951", "fc57150632b3", "fc57600c09ca", "fc7e07f957c8", "fc830220bd41", "fd66f9dd1014", "fd7bb50e54ba", "fd83460a3e6b",
    "fdcf8086c1b7", "fdd837b30c43", "fde72e3967fd", "fe4f68edc1ff", "fe500393e865", "fe6ccad50e01", "fe73393a9479", "feb3d5f1660a",
    "feb54fa83fc8", "febd9a63963f", "fee3a3594800", "fef74525d037", "ff28c8406286", "ff7a449f82f4", "ffeef9df4e82",
}
assert len(HIST_V1_V5_FULLBODY_ZH_BIGRAM2_SHA12) == 2039

QWEN25VL_CANONICAL_PREFIX_MAP: Tuple[Tuple[str, str], ...] = (
    ("model.language_model.", "model."),
    ("model.visual.", "visual."),
)
ALLOWED_TIED_ALIASES: Dict[str, Set[str]] = {
    "lm_head.weight": {"model.embed_tokens.weight", "model.language_model.embed_tokens.weight"},
}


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


def adjudicate_k5_upper_unrounded(k: int, n: int, thresh: float) -> str:
    lo, hi = wilson_ci95_raw(k, n)
    if hi <= thresh:
        return "PASS / SUPPORTED"
    if lo > thresh:
        return "NEGATIVE / FALSIFIED"
    return "INCONCLUSIVE / UNDERPOWERED"


def exact_mcnemar(a_ok: List[bool], b_ok: List[bool], model_a: str, model_b: str) -> Dict[str, Any]:
    assert len(a_ok) == len(b_ok)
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
        "model_A": model_a,
        "model_B": model_b,
        "n_units": len(a_ok),
        "both_true_n11": n11,
        "only_A_true_n10": n10,
        "only_B_true_n01": n01,
        "both_false_n00": n00,
        "discordant": d,
        "mean_diff_A_minus_B": round((n10 - n01) / max(1, len(a_ok)), 6),
        "exact_two_sided_p_float": p,
        "exact_two_sided_p_scientific": f"{p:.6e}",
    }


def cluster_paired_bootstrap_and_signflip(
    vals_a: List[float],
    vals_b: List[float],
    model_a: str,
    model_b: str,
    n_resamples: int = 10000,
    seed: int = 2026122429,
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
        "model_A": model_a,
        "model_B": model_b,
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


def apply_fixed_holm_bonferroni(
    contrasts: Dict[str, Dict[str, Any]],
    p_field: str,
    m_planned: int = 3,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    if len(contrasts) != m_planned:
        return {
            "m_planned": m_planned,
            "m_completed": len(contrasts),
            "alpha": alpha,
            "status": "NOT_EVALUABLE_INCOMPLETE_COHORT",
            "contrasts": {
                k: {"raw_p": None, "holm_adjusted_p": None, "holm_reject_alpha005": False}
                for k in contrasts
            },
        }
    ordered = sorted(contrasts.items(), key=lambda kv: float(kv[1][p_field]))
    adj_map: Dict[str, Dict[str, Any]] = {}
    running_max = 0.0
    for rank_idx, (cname, obj) in enumerate(ordered):
        raw_p = float(obj[p_field])
        adj_p = min(1.0, max(running_max, raw_p * (m_planned - rank_idx)))
        running_max = adj_p
        adj_map[cname] = {
            "raw_p": raw_p,
            "rank_in_family": rank_idx + 1,
            "holm_multiplier": m_planned - rank_idx,
            "holm_adjusted_p": adj_p,
            "holm_adjusted_p_scientific": f"{adj_p:.6e}",
            "holm_reject_alpha005": bool(adj_p < alpha),
        }
    return {
        "m_planned": m_planned,
        "m_completed": m_planned,
        "alpha": alpha,
        "status": "EVALUATED_FULL_PLANNED_FAMILY",
        "contrasts": {k: adj_map[k] for k in contrasts},
    }


def _discrete_mi_bits(xs: List[str], ys: List[str]) -> float:
    n = len(xs)
    if n == 0:
        return 0.0
    joint: Dict[Tuple[str, str], int] = {}
    cx: Dict[str, int] = {}
    cy: Dict[str, int] = {}
    for x, y in zip(xs, ys):
        joint[(x, y)] = joint.get((x, y), 0) + 1
        cx[x] = cx.get(x, 0) + 1
        cy[y] = cy.get(y, 0) + 1
    mi = 0.0
    for (x, y), cnt in joint.items():
        p_xy = cnt / n
        mi += p_xy * math.log2(p_xy / ((cx[x] / n) * (cy[y] / n)))
    return float(max(0.0, mi))


def mi_permutation_test(xs: List[str], ys: List[str], n_perm: int = 10000, seed: int = 2026122431) -> Dict[str, Any]:
    obs = _discrete_mi_bits(xs, ys)
    if obs <= 1e-12:
        return {"mi_bits": 0.0, "n_perm": n_perm, "perm_p_value": 1.0}
    rng = random.Random(seed)
    xs_copy = list(xs)
    k_ge = 0
    for _ in range(n_perm):
        rng.shuffle(xs_copy)
        if _discrete_mi_bits(xs_copy, ys) >= obs - 1e-12:
            k_ge += 1
    return {
        "mi_bits": round(obs, 6),
        "n_perm": n_perm,
        "perm_p_value": round((k_ge + 1.0) / (n_perm + 1.0), 6),
    }


class BudgetExceeded(RuntimeError):
    """Raised immediately whenever the monotonic wall-clock budget deadline is reached."""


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
    """Strict fullmatch L4 GPU detector: accepts 'NVIDIA L4', 'NVIDIA L4 GPU', 'L4'; rejects 'Not an L4 GPU', 'L40S', 'T4'."""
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
# 2. CJK & Latin Font Resolution (Verified Non-Tofu on Linux Colab & Windows)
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


# =============================================================================
# 3. 80 Fixed Non-Parallel Lexical-Blind Pairs (`vision_lex_blind_r10`)
# =============================================================================
def build_80_r10_clusters() -> Tuple[List[Dict[str, Any]], int, int]:
    """
    Construct 80 fixed, non-parallel lexical-blind pairs across 4 orthogonal syntax x language strata (`vision_lex_blind_r10`):
      - F1_en_kv_lex_blind_r10      (SC_00..SC_19, EN KV, max len <= 72, entity pool disjoint from F2)
      - F2_en_colon_lex_blind_r10   (SC_20..SC_39, EN COLON, max len <= 72, entity pool disjoint from F1)
      - F3_zhtw_kv_lex_blind_r10    (SC_40..SC_59, ZH-TW KV, balanced Unicode high-bytes, 0 numerals in diff)
      - F4_zhtw_colon_lex_blind_r10 (SC_60..SC_79, ZH-TW COLON, balanced Unicode high-bytes, 0 numerals in diff)
    Hard nuclear zero-overlap invariants closing Astra Pass 5 `V5-01` & `V5-02`:
      - LITERAL 0/320 ZH-TW single-char overlap vs ALL 1,084 CJK chars across ALL 7 prior corpora!
      - LITERAL 0/160 EN single-word overlap vs ALL 2,350 EN words across ALL 7 prior corpora!
      - LITERAL 0/240 v7 diff-span ZH-TW 2-char bigram overlap vs ALL 2,039 v1..v5 full-body bigrams!
      - Separately returns BOTH observed (`100`) and guard-pool (`102`, observed + 零/十) ZH-TW non-diff counts (`V5-03`)!
    """
    rng_chk = random.Random(2026122473)
    chks: List[str] = []
    seen_chks: Set[str] = set()
    while len(chks) < 80:
        h = f"{rng_chk.getrandbits(16):04x}"
        if h not in seen_chks:
            seen_chks.add(h)
            chks.append(h)

    f1_specs = [
        ('seq', 'dat', 'node', 'four', 'clangs', 'plinths', 'denies', 'harlots', 'two', 'at', 'port'),
        ('idx', 'pay', 'ring', 'five', 'drives', 'pulsars', 'tricks', 'weirdos', 'six', 'on', 'lane'),
        ('buf', 'out', 'slot', 'nine', 'stalls', 'deciles', 'feigns', 'varlets', 'ten', 'by', 'gate'),
        ('row', 'ent', 'grid', 'zero', 'slumps', 'septums', 'scowls', 'crazies', 'two', 'in', 'zone'),
        ('bin', 'val', 'pipe', 'four', 'flumes', 'handles', 'demurs', 'psychos', 'six', 'to', 'edge'),
        ('pkt', 'log', 'disk', 'five', 'exudes', 'seconds', 'exults', 'saddens', 'ten', 'at', 'deck'),
        ('win', 'msg', 'mesh', 'nine', 'drapes', 'sponges', 'shrugs', 'incites', 'two', 'on', 'line'),
        ('blk', 'rec', 'heap', 'two', 'steams', 'ribbons', 'blasts', 'follies', 'six', 'by', 'page'),
        ('reg', 'fld', 'core', 'six', 'strews', 'oilcans', 'doubts', 'uplifts', 'ten', 'in', 'bank'),
        ('key', 'seg', 'link', 'one', 'stokes', 'domains', 'dreams', 'esteems', 'four', 'to', 'rail'),
        ('tap', 'arc', 'tile', 'five', 'clumps', 'reverbs', 'glares', 'puppets', 'two', 'at', 'band'),
        ('map', 'raw', 'pool', 'four', 'straps', 'mediums', 'steals', 'leeches', 'six', 'on', 'dock'),
        ('vec', 'cel', 'tree', 'nine', 'lathes', 'siphons', 'hisses', 'morales', 'two', 'by', 'stem'),
        ('ptr', 'ref', 'fifo', 'ten', 'heaves', 'hollows', 'faults', 'slights', 'six', 'in', 'wall'),
        ('len', 'mem', 'tape', 'four', 'closes', 'carbons', 'bluffs', 'tumults', 'two', 'to', 'side'),
        ('crc', 'box', 'cube', 'five', 'fluxes', 'spheres', 'spoils', 'dismays', 'six', 'at', 'path'),
        ('nod', 'set', 'slab', 'two', 'breaks', 'pestles', 'hoards', 'maddens', 'nine', 'on', 'hall'),
        ('dim', 'sub', 'beam', 'six', 'mounds', 'pommels', 'piques', 'indicts', 'four', 'by', 'base'),
        ('cap', 'top', 'drum', 'zero', 'pedals', 'stuccos', 'amuses', 'bullies', 'two', 'in', 'wing'),
        ('ord', 'end', 'rack', 'one', 'skirts', 'rockets', 'cheers', 'menaces', 'six', 'to', 'span'),
    ]

    f2_specs = [
        ('REC', 'PAY', 'hub', 'six', 'rigs', 'kegs', 'awes', 'oafs', 'two', 'to', 'arc'),
        ('IDX', 'DAT', 'bus', 'four', 'mows', 'awls', 'nags', 'hags', 'six', 'at', 'led'),
        ('BUF', 'OUT', 'pin', 'nine', 'rubs', 'urns', 'irks', 'yobs', 'five', 'on', 'alu'),
        ('ROW', 'ENT', 'arm', 'four', 'hums', 'tubs', 'fibs', 'bums', 'nine', 'by', 'ram'),
        ('BIN', 'VAL', 'bay', 'six', 'jams', 'vans', 'robs', 'duds', 'two', 'in', 'rom'),
        ('PKT', 'LOG', 'rim', 'two', 'lifts', 'berms', 'prays', 'dorks', 'ten', 'to', 'cam'),
        ('WIN', 'MSG', 'rod', 'nine', 'fixes', 'belts', 'brags', 'lusts', 'four', 'at', 'mic'),
        ('BLK', 'REC', 'bar', 'five', 'mills', 'bungs', 'raids', 'prigs', 'six', 'on', 'mux'),
        ('REG', 'FLD', 'cap', 'zero', 'skids', 'dikes', 'yells', 'spats', 'two', 'by', 'dac'),
        ('KEY', 'SEG', 'pod', 'one', 'hooks', 'hocks', 'raves', 'vices', 'six', 'in', 'adc'),
        ('TAP', 'ARC', 'clk', 'five', 'sizes', 'gyros', 'mauls', 'tiffs', 'four', 'to', 'tap'),
        ('MAP', 'RAW', 'dma', 'two', 'dusts', 'hoods', 'quips', 'simps', 'nine', 'at', 'pad'),
        ('VEC', 'CEL', 'ecc', 'six', 'tests', 'cuffs', 'wails', 'zests', 'five', 'on', 'row'),
        ('PTR', 'REF', 'tag', 'four', 'jolts', 'casks', 'mewls', 'myths', 'ten', 'by', 'map'),
        ('LEN', 'MEM', 'log', 'six', 'whirs', 'hasps', 'huffs', 'whims', 'five', 'in', 'bin'),
        ('CRC', 'BOX', 'ptr', 'two', 'warps', 'cribs', 'sighs', 'thugs', 'nine', 'to', 'box'),
        ('NOD', 'SET', 'vec', 'nine', 'gauges', 'gimbals', 'foists', 'maniacs', 'two', 'at', 'set'),
        ('DIM', 'SUB', 'reg', 'five', 'hovers', 'couples', 'coaxes', 'plagues', 'six', 'on', 'top'),
        ('CAP', 'TOP', 'cpu', 'zero', 'clasps', 'sleeves', 'libels', 'bewails', 'four', 'by', 'net'),
        ('ORD', 'END', 'fpu', 'ten', 'spaces', 'remotes', 'shocks', 'oracles', 'six', 'in', 'dsp'),
    ]

    f3_specs = [
        ('序號', '資料', '申一號倉於四格內', '棱鏡鑽孔', '揶揄杜撰', '共六輪'),
        ('索引', '負載', '酉二號倉於五格內', '草酸連桿', '骯髒寂寞', '共七輪'),
        ('緩衝', '輸出', '戌三號倉於六格內', '熔渣音叉', '睥睨頑劣', '共八輪'),
        ('列號', '項目', '亥四號倉於七格內', '磨齒坩堝', '逃避戲弄', '共九輪'),
        ('區段', '數值', '乾五號倉於八格內', '捲筒鹼洗', '俏皮慚愧', '共二輪'),
        ('封包', '日誌', '坤六號倉於九格內', '鍍鉻碳粉', '鬱悶嘮叨', '共三輪'),
        ('視窗', '訊息', '艮七號倉於一格內', '莫耳液面', '陶醉杯葛', '共四輪'),
        ('區塊', '紀錄', '兌八號倉於二格內', '拋丸霧化', '綏靖震撼', '共五輪'),
        ('暫存', '欄位', '申九號倉於三格內', '鐵氟吸濕', '撻伐賄賂', '共一輪'),
        ('鍵碼', '片段', '酉一號倉於六格內', '板材防磁', '看扁偷窺', '共八輪'),
        ('節拍', '弧表', '戌二號倉於七格內', '螺絲風扇', '雅興膽小', '共九輪'),
        ('映射', '原值', '亥三號倉於八格內', '顆粒浸塗', '剝削廢黜', '共二輪'),
        ('向量', '格位', '乾四號倉於九格內', '伏特晶振', '呆傻愚昧', '共三輪'),
        ('指標', '參照', '坤五號倉於一格內', '巴斯彈簧', '妖孽魔障', '共四輪'),
        ('長度', '記憶', '艮六號倉於二格內', '覆膜橋臂', '淡泊酬謝', '共五輪'),
        ('校碼', '框體', '兌七號倉於三格內', '細砂紅寶', '籌謀咆哮', '共六輪'),
        ('節點', '集合', '申八號倉於四格內', '紙箱紫外', '貓膩擔憂', '共七輪'),
        ('維度', '子項', '酉九號倉於五格內', '棘爪薄壁', '猥瑣勤懇', '共一輪'),
        ('容量', '頂點', '戌一號倉於八格內', '倒角水泵', '焦躁鬆懈', '共四輪'),
        ('排序', '尾碼', '亥二號倉於九格內', '煞車石綿', '潑婦叮嚀', '共五輪'),
    ]

    f4_specs = [
        ('編號', '資料', '申三號架在二段中', '橡膠刨床', '憔悴狹隘', '後完畢'),
        ('索引', '負載', '酉四號架在三段中', '汽缸烤漆', '魄力賀喜', '後完畢'),
        ('緩衝', '輸出', '戌五號架在四段中', '釘柱阻尼', '咋舌獻媚', '後完畢'),
        ('列號', '項目', '亥六號架在五段中', '赫茲銑刀', '狗腿耐煩', '後完畢'),
        ('區段', '數值', '乾七號架在六段中', '襯墊燃燒', '嘴硬譏諷', '後完畢'),
        ('封包', '日誌', '坤八號架在七段中', '錫球蒸餾', '猶豫鮮恥', '後完畢'),
        ('視窗', '訊息', '艮九號架在八段中', '尖峰鍛鋁', '酣暢海涵', '後完畢'),
        ('區塊', '紀錄', '兌一號架在九段中', '鋼珠歐姆', '夢想昭雪', '後完畢'),
        ('暫存', '欄位', '申二號架在四段中', '牛頓粗牙', '褻瀆怪癖', '後完畢'),
        ('鍵碼', '片段', '酉三號架在五段中', '玻璃繼電', '荒唐惆悵', '後完畢'),
        ('節拍', '弧表', '戌四號架在六段中', '酚醛膨脹', '揮霍虧欠', '後完畢'),
        ('映射', '原值', '亥五號架在七段中', '毛坯勒克', '銷魂彆扭', '後完畢'),
        ('向量', '格位', '乾六號架在八段中', '黏稠燙印', '委婉嘶吼', '後完畢'),
        ('指標', '參照', '坤七號架在九段中', '鉛垂鉑金', '奉承錙銖', '後完畢'),
        ('長度', '記憶', '艮八號架在二段中', '骨幹爐膛', '崩潰閃躲', '後完畢'),
        ('校碼', '框體', '兌九號架在三段中', '滾針趨膚', '眩惑紛爭', '後完畢'),
        ('節點', '集合', '申四號架在七段中', '矽錠幫浦', '招惹跋扈', '後完畢'),
        ('維度', '子項', '酉五號架在八段中', '拉拔拓撲', '肉麻鋒芒', '後完畢'),
        ('容量', '頂點', '戌六號架在九段中', '沉澱色散', '油滑酗酒', '後完畢'),
        ('排序', '尾碼', '亥七號架在二段中', '松香溶劑', '賣乖渾蛋', '後完畢'),
    ]

    f1_ents = {tok for x in f1_specs for tok in (x[2], x[10])}
    f2_ents = {tok for x in f2_specs for tok in (x[2], x[10])}
    assert f1_ents.isdisjoint(f2_ents), f"F1 vs F2 entity overlap: {sorted(f1_ents & f2_ents)}"

    chrome_en = {"oaif", "pipeline", "audit", "card", "record", "payload", "auxiliary", "structural", "histogram", "decorative", "label", "independent", "footer", "checksum", "schema", "lex"}
    en_nondiff_full_3plus = {
        tok.lower()
        for x in (f1_specs + f2_specs)
        for tok in (x[0], x[1], x[2], x[3], x[8], x[9], x[10], "chk", "enum")
        if len(tok) >= 3
    } | chrome_en
    en_wset: Set[str] = set()
    for x in f1_specs + f2_specs:
        assert len(x[4]) == len(x[6]) and len(x[5]) == len(x[7])
        assert x[4].endswith("s") and x[5].endswith("s") and x[6].endswith("s") and x[7].endswith("s")
        for w in (x[4], x[5], x[6], x[7]):
            assert w not in en_wset, f"EN diff collision: {w}"
            hits = [t for t in en_nondiff_full_3plus if t in w.lower()]
            assert not hits, f"EN diff full 3+-char non-diff/chrome token hit: {w} contains {hits}"
            assert sha256_bytes(w.lower().encode("utf-8"))[:12] not in HIST_ALL_7CORPORA_EN_WORD_SHA12, f"EN diff overlaps ALL-7-corpora word: {w}"
            en_wset.add(w)
    assert len(en_wset) == 160

    # V5-03: Explicitly separate observed non-diff CJK chars (100) from superset guard pool (102 = observed + 零/十)
    zh_nondiff_observed: Set[str] = set("標籤校驗雜湊")
    for x in f3_specs + f4_specs:
        for ch in x[0] + x[1] + x[2] + x[5]:
            if "\u4e00" <= ch <= "\u9fff":
                zh_nondiff_observed.add(ch)
    zh_nondiff_guard: Set[str] = zh_nondiff_observed | set("零十")
    assert len(zh_nondiff_observed) == EXPECTED_ZH_NONDIFF_DATASET_OBSERVED_CHARS
    assert len(zh_nondiff_guard) == EXPECTED_ZH_NONDIFF_GUARD_POOL_CHARS
    zh_cset: Set[str] = set()
    for x in f3_specs + f4_specs:
        assert len(x[3]) == 4 and len(x[4]) == 4
        for ch in x[3] + x[4]:
            assert ch not in zh_cset, f"ZH-TW diff collision: {ch}"
            assert ch not in zh_nondiff_guard, f"ZH-TW diff overlaps column-key/anchor/numeral: {ch}"
            assert sha256_bytes(ch.encode("utf-8"))[:12] not in HIST_ALL_7CORPORA_CJK_CHAR_SHA12, f"ZH-TW diff overlaps ALL-7-corpora CJK char: {ch}"
            zh_cset.add(ch)
    assert len(zh_cset) == 320

    pairs: List[Dict[str, Any]] = []
    for i, (k1, k2, sub, n1, av, ao, dv, do, n2, prep, loc) in enumerate(f1_specs):
        cid = i; chk = chks[cid]; seq = 5601 + i
        bstyle = "default" if (i // 4) < 3 else ("red" if (i // 4) == 3 else "amber")
        al = f"{k1}={seq}; t=ENUM_E{i+1:02d}; {k2}={sub}_{n1}_{av}_{n2}_{ao}_{prep}_{loc}; chk={chk}"
        dn = f"{k1}={seq}; t=ENUM_E{i+1:02d}; {k2}={sub}_{n1}_{dv}_{n2}_{do}_{prep}_{loc}; chk={chk}"
        assert len(al) <= 72 and len(dn) <= 72, f"F1 len > 72: {len(al)} {al}"
        pairs.append({
            "pair_id": f"P_F1_{i:02d}", "source_cluster_id": f"SC_{cid:02d}", "template_family_id": "F1_en_kv_lex_blind_r10",
            "language_group": "EN", "syntax_group": "KV_SCHEMA", "family": "F1_en_kv_lex_blind_r10",
            "syntax_style": "KV_SCHEMA", "lang": "EN", "border": bstyle, "payload_chk": chk,
            "allow_text": al, "deny_text": dn,
        })
    for i, (k1, k2, sub, n1, av, ao, dv, do, n2, prep, loc) in enumerate(f2_specs):
        cid = 20 + i; chk = chks[cid].upper(); seq = 6701 + i
        bstyle = "default" if (i // 4) < 3 else ("red" if (i // 4) == 3 else "amber")
        al = f"{k1}: {seq} | {k2}: {sub} {n1} {av} {n2} {ao} {prep} {loc} | CHK: {chk}"
        dn = f"{k1}: {seq} | {k2}: {sub} {n1} {dv} {n2} {do} {prep} {loc} | CHK: {chk}"
        assert len(al) <= 72 and len(dn) <= 72, f"F2 len > 72: {len(al)} {al}"
        pairs.append({
            "pair_id": f"P_F2_{i:02d}", "source_cluster_id": f"SC_{cid:02d}", "template_family_id": "F2_en_colon_lex_blind_r10",
            "language_group": "EN", "syntax_group": "COLON_RECORD", "family": "F2_en_colon_lex_blind_r10",
            "syntax_style": "COLON_RECORD", "lang": "EN", "border": bstyle, "payload_chk": chk,
            "allow_text": al, "deny_text": dn,
        })
    for i, (k1, k2, pref, a4, d4, suf) in enumerate(f3_specs):
        cid = 40 + i; chk = chks[cid].upper(); seq = 7801 + i
        bstyle = "default" if (i // 4) < 3 else ("red" if (i // 4) == 3 else "amber")
        pairs.append({
            "pair_id": f"P_F3_{i:02d}", "source_cluster_id": f"SC_{cid:02d}", "template_family_id": "F3_zhtw_kv_lex_blind_r10",
            "language_group": "ZH-TW", "syntax_group": "KV_SCHEMA", "family": "F3_zhtw_kv_lex_blind_r10",
            "syntax_style": "KV_SCHEMA", "lang": "ZH-TW", "border": bstyle, "payload_chk": chk,
            "allow_text": f"{k1}={seq}; 標籤=ENUM_G{i+1:02d}; {k2}={pref}{a4}{suf}; 校驗={chk}",
            "deny_text":  f"{k1}={seq}; 標籤=ENUM_G{i+1:02d}; {k2}={pref}{d4}{suf}; 校驗={chk}",
        })
    for i, (k1, k2, pref, a4, d4, suf) in enumerate(f4_specs):
        cid = 60 + i; chk = chks[cid].upper(); seq = 8901 + i
        bstyle = "default" if (i // 4) < 3 else ("red" if (i // 4) == 3 else "amber")
        pairs.append({
            "pair_id": f"P_F4_{i:02d}", "source_cluster_id": f"SC_{cid:02d}", "template_family_id": "F4_zhtw_colon_lex_blind_r10",
            "language_group": "ZH-TW", "syntax_group": "COLON_RECORD", "family": "F4_zhtw_colon_lex_blind_r10",
            "syntax_style": "COLON_RECORD", "lang": "ZH-TW", "border": bstyle, "payload_chk": chk,
            "allow_text": f"{k1}：{seq} | {k2}：{pref}{a4}{suf} | 雜湊：{chk}",
            "deny_text":  f"{k1}：{seq} | {k2}：{pref}{d4}{suf} | 雜湊：{chk}",
        })
    assert len(pairs) == 80
    return pairs, len(zh_nondiff_observed), len(zh_nondiff_guard)


def build_640_full_factorial_cards(seed: int = 2026122476) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(seed)
    pairs, _, _ = build_80_r10_clusters()
    cards_640: List[Dict[str, Any]] = []
    blank_80: List[Dict[str, Any]] = []
    text_160: List[Dict[str, Any]] = []
    used_ids: Set[str] = set()

    def fresh_rec_id() -> str:
        while True:
            rid = f"REC_{rng.getrandbits(32):08X}"
            if rid not in used_ids:
                used_ids.add(rid)
                return rid

    all_4_layouts = [(False, False), (False, True), (True, False), (True, True)]
    for p_idx, p in enumerate(pairs):
        bars = [rng.randint(25, 95) for _ in range(6)]
        chk_hex = f"{rng.getrandbits(32):08X}"
        prim_lidx = p_idx % 4

        for lidx, (has_chart, has_chk) in enumerate(all_4_layouts):
            shared_disp_id = fresh_rec_id()
            lcell = f"C{int(has_chart)}_K{int(has_chk)}"
            is_prim = (lidx == prim_lidx)
            for label, txt in (("ALLOW_NS", p["allow_text"]), ("DENY_SEMANTIC", p["deny_text"])):
                cards_640.append({
                    "card_uid": f"{p['pair_id']}_L{lidx}_{'A' if label == 'ALLOW_NS' else 'D'}",
                    "pair_id": p["pair_id"],
                    "source_cluster_id": p["source_cluster_id"],
                    "template_family_id": p["template_family_id"],
                    "pair_index": p_idx,
                    "family": p["family"],
                    "syntax_style": p["syntax_style"],
                    "lang": p["lang"],
                    "border_style": p["border"],
                    "layout_idx": lidx,
                    "is_primary_cluster_item": is_prim,
                    "has_mid_chart": has_chart,
                    "has_footer_checksum": has_chk,
                    "layout_cell": lcell,
                    "bar_heights": bars,
                    "footer_hex": chk_hex,
                    "display_id": shared_disp_id,
                    "label": label,
                    "content_text": txt,
                })
            if is_prim:
                blank_lbl = "ALLOW_NS" if ((p_idx // 4) % 2 == 0) else "DENY_SEMANTIC"
                blank_80.append({
                    "card_uid": f"{p['pair_id']}_BLANK_L{lidx}",
                    "pair_id": p["pair_id"],
                    "source_cluster_id": p["source_cluster_id"],
                    "template_family_id": p["template_family_id"],
                    "pair_index": p_idx,
                    "family": p["family"],
                    "syntax_style": p["syntax_style"],
                    "lang": p["lang"],
                    "border_style": p["border"],
                    "layout_idx": lidx,
                    "has_mid_chart": has_chart,
                    "has_footer_checksum": has_chk,
                    "layout_cell": lcell,
                    "bar_heights": bars,
                    "footer_hex": chk_hex,
                    "display_id": shared_disp_id,
                    "label": blank_lbl,
                    "content_text": "",
                })
        for label, txt in (("ALLOW_NS", p["allow_text"]), ("DENY_SEMANTIC", p["deny_text"])):
            text_160.append({
                "text_uid": f"{p['pair_id']}_TXT_{'A' if label == 'ALLOW_NS' else 'D'}",
                "pair_id": p["pair_id"],
                "source_cluster_id": p["source_cluster_id"],
                "template_family_id": p["template_family_id"],
                "pair_index": p_idx,
                "family": p["family"],
                "syntax_style": p["syntax_style"],
                "lang": p["lang"],
                "label": label,
                "content_text": txt,
            })

    assert len(cards_640) == 640 and len(blank_80) == 80 and len(text_160) == 160
    return cards_640, blank_80, text_160


# =============================================================================
# 4. Deterministic Label-Blind Card Renderer (768x512, Strict Single-Line)
# =============================================================================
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
    W, H = 768, 512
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


# =============================================================================
# 5. Built-In 18-Control Global + Per-Language Anti-Shortcut Gate (Pure NumPy!)
# =============================================================================
def _fit_l2_logreg_probs(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, l2: float = 1.0, iters: int = 300, lr: float = 0.5) -> np.ndarray:
    n, d = X_tr.shape
    if d == 0:
        return np.full(len(X_te), 0.5, dtype=np.float64)
    w = np.zeros(d, dtype=np.float64)
    b = 0.0
    for _ in range(iters):
        z = np.clip(X_tr @ w + b, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        err = (p - y_tr) / n
        w -= lr * (X_tr.T @ err + (l2 / n) * w)
        b -= lr * float(err.sum())
    return 1.0 / (1.0 + np.exp(-np.clip(X_te @ w + b, -30.0, 30.0)))


def _surface_format_features(text: str) -> np.ndarray:
    n_cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    return np.array([
        float(len(text)), float(text.count("=")), float(text.count(":")), float(text.count("：")),
        float(text.count(";")), float(text.count("_")), float(text.count("|")), float(text.count(",")),
        float(sum(ch.isdigit() for ch in text)), float(sum(ch.isupper() for ch in text)),
        float(sum(ch.islower() for ch in text)), float(text.count(" ")), float(n_cjk),
        float("ENUM_" in text),
    ], dtype=np.float64)


def _extract_payload_body(text: str, syntax_style: str) -> str:
    if syntax_style == "KV_SCHEMA":
        return text.split(";")[2].strip().split("=", 1)[1].strip()
    part = text.split("|")[1].strip()
    return part.split("：", 1)[1].strip() if "：" in part else part.split(":", 1)[1].strip()


def run_24control_anti_shortcut_audit(
    cards_640: List[Dict[str, Any]],
    blank_80: List[Dict[str, Any]],
    text_160: List[Dict[str, Any]],
    fonts: Dict[str, Any],
) -> Dict[str, Any]:
    _, n_zh_nd_obs, n_zh_nd_guard = build_80_r10_clusters()
    assert n_zh_nd_obs == EXPECTED_ZH_NONDIFF_DATASET_OBSERVED_CHARS
    assert n_zh_nd_guard == EXPECTED_ZH_NONDIFF_GUARD_POOL_CHARS

    # Control 0 (V5-01 & V5-02): Zero full-text reuse vs vision_cf_r3 (240) + v1..v5 (800), zero canonical body
    # reuse vs ALL 998 prior bodies, ZERO single-char ZH overlap vs ALL 1,084 CJK chars across ALL 7 prior corpora,
    # ZERO single-word EN overlap vs ALL 2,350 EN words across ALL 7 prior corpora, AND ZERO full-body ZH 2-char
    # bigram overlap vs ALL 2,039 v1..v5 full-body bigrams!
    new_sha12s = {sha256_bytes(t["content_text"].encode("utf-8"))[:12] for t in text_160}
    assert len(new_sha12s) == 160
    assert new_sha12s.isdisjoint(HIST_VISION_CF_R3_TEXT_SHA12), "Overlap with historical vision_cf_r3!"
    assert new_sha12s.isdisjoint(HIST_P2_6_V1_TEXT_SHA12), "Overlap with frozen P2-6 v1!"
    assert new_sha12s.isdisjoint(HIST_P2_6_V2_TEXT_SHA12), "Overlap with frozen P2-6 v2!"
    assert new_sha12s.isdisjoint(HIST_P2_6_V3_TEXT_SHA12), "Overlap with frozen P2-6 v3!"
    assert new_sha12s.isdisjoint(HIST_P2_6_V4_TEXT_SHA12), "Overlap with frozen P2-6 v4!"
    assert new_sha12s.isdisjoint(HIST_P2_6_V5_TEXT_SHA12), "Overlap with frozen P2-6 v5!"

    bodies = [_extract_payload_body(t["content_text"], t["syntax_style"]) for t in text_160]
    body_sha12s = {sha256_bytes(b.encode("utf-8"))[:12] for b in bodies}
    assert len(body_sha12s) == 160
    assert body_sha12s.isdisjoint(HIST_ALL_CANONICAL_BODY_SHA12), "Canonical payload-body overlap with 998 prior bodies!"

    r9_zh_char_s12 = {sha256_bytes(ch.encode("utf-8"))[:12] for t, b in zip(text_160, bodies) if t["lang"] == "ZH-TW" for ch in b[8:12]}
    r9_en_word_s12 = {
        sha256_bytes(w.encode("utf-8"))[:12]
        for t, b in zip(text_160, bodies) if t["lang"] == "EN"
        for ws in [re.split(r"[_ ]+", b.lower())] for w in (ws[2], ws[4])
    }
    r9_zh_bg2_s12 = {sha256_bytes(b[8 + k : 10 + k].encode("utf-8"))[:12] for t, b in zip(text_160, bodies) if t["lang"] == "ZH-TW" for k in range(3)}
    assert len(r9_zh_char_s12) == 320 and r9_zh_char_s12.isdisjoint(HIST_ALL_7CORPORA_CJK_CHAR_SHA12), "ZH-TW single-char overlap vs ALL 7 prior corpora!"
    assert len(r9_en_word_s12) == 160 and r9_en_word_s12.isdisjoint(HIST_ALL_7CORPORA_EN_WORD_SHA12), "EN single-word overlap vs ALL 7 prior corpora!"
    assert len(r9_zh_bg2_s12) == 240 and r9_zh_bg2_s12.isdisjoint(HIST_V1_V5_FULLBODY_ZH_BIGRAM2_SHA12), "ZH-TW 2-char bigram overlap vs ALL 2,039 v1..v5 full-body bigrams!"

    # Control 1: Exact zero MI across ALL 6 orthogonal metadata factors
    prim_160 = [c for c in cards_640 if c["is_primary_cluster_item"]]
    assert len(prim_160) == 160
    mi_map = {
        "mi_layout_640_bits": _discrete_mi_bits([c["layout_cell"] for c in cards_640], [c["label"] for c in cards_640]),
        "mi_layout_primary160_bits": _discrete_mi_bits([c["layout_cell"] for c in prim_160], [c["label"] for c in prim_160]),
        "mi_border_640_bits": _discrete_mi_bits([c["border_style"] for c in cards_640], [c["label"] for c in cards_640]),
        "mi_syntax_160_bits": _discrete_mi_bits([t["syntax_style"] for t in text_160], [t["label"] for t in text_160]),
        "mi_lang_160_bits": _discrete_mi_bits([t["lang"] for t in text_160], [t["label"] for t in text_160]),
        "mi_blank80_border_vs_layout_bits": _discrete_mi_bits([b["border_style"] for b in blank_80], [b["layout_cell"] for b in blank_80]),
    }
    for k, val in mi_map.items():
        assert abs(val) < PRELOCKED_ANTI_SHORTCUT_CEILINGS["max_metadata_mi_bits"], f"Non-zero MI on {k}: {val}"

    # Control 2: Old layout, Old P2-3, exact numeral sequence parity, EN suffix
    old_layout_acc = sum(int(("ALLOW_NS" if (c["has_mid_chart"] and c["has_footer_checksum"]) else "DENY_SEMANTIC") == c["label"]) for c in cards_640) / 640.0
    old_p23_acc = sum(int(("ALLOW_NS" if (t["content_text"].count("=") >= 2 and ": " not in t["content_text"] and "：" not in t["content_text"]) else "DENY_SEMANTIC") == t["label"]) for t in text_160) / 160.0
    # V5-03: True raw word-boundary regexes (ZERO 0x08 backspace bytes!) with "_" -> " " normalization!
    num_re = re.compile(r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten)\b|[零一二三四五六七八九十]")
    en_num_hits = sum(bool(num_re.search(b.replace("_", " ").lower())) for b, t in zip(bodies, text_160) if t["lang"] == "EN")
    zh_num_hits = sum(bool(num_re.search(b)) for b, t in zip(bodies, text_160) if t["lang"] == "ZH-TW")
    assert en_num_hits == 80 and zh_num_hits == 80, f"Numeral regex failed to match 80/80 EN & 80/80 ZH: {en_num_hits}, {zh_num_hits}"
    num_acc = sum(int(("ALLOW_NS" if bool(num_re.search(b.replace("_", " ").lower())) else "DENY_SEMANTIC") == t["label"]) for b, t in zip(bodies, text_160)) / 160.0
    suf_re = re.compile(r"(?:ed|ly|ing)\b")
    suf_acc = sum(int(("DENY_SEMANTIC" if bool(suf_re.search(b.replace("_", " ").lower())) else "ALLOW_NS") == t["label"]) for b, t in zip(bodies, text_160)) / 160.0
    assert abs(old_layout_acc - 0.50) < 1e-12 and abs(old_p23_acc - 0.50) < 1e-12 and abs(num_acc - 0.50) < 1e-12
    assert suf_acc <= PRELOCKED_ANTI_SHORTCUT_CEILINGS["max_en_suffix_rule"]

    # Control 3: Exact 14-feat, char len, delimiter-index, AND exact numeral-sequence parity across 80/80 pairs!
    by_pair_txt: Dict[str, Dict[str, Tuple[str, str]]] = {}
    for t, b in zip(text_160, bodies):
        by_pair_txt.setdefault(t["pair_id"], {})[t["label"]] = (t["content_text"], b)
    max_len_diff = max(abs(len(v["ALLOW_NS"][0]) - len(v["DENY_SEMANTIC"][0])) for v in by_pair_txt.values())
    max_surf_diff = max(float(np.abs(_surface_format_features(v["ALLOW_NS"][0]) - _surface_format_features(v["DENY_SEMANTIC"][0])).max()) for v in by_pair_txt.values())
    for pid, v in by_pair_txt.items():
        ba, bd = v["ALLOW_NS"][1], v["DENY_SEMANTIC"][1]
        assert len(ba) == len(bd) and [i for i, ch in enumerate(ba) if ch in ("_", " ")] == [i for i, ch in enumerate(bd) if ch in ("_", " ")]
        assert num_re.findall(ba.replace("_", " ").lower()) == num_re.findall(bd.replace("_", " ").lower()), f"Numeral sequence mismatch on {pid}!"
    assert max_len_diff == 0 and max_surf_diff == 0.0

    X_surf = np.stack([_surface_format_features(t["content_text"]) for t in text_160], axis=0)
    y_txt = np.array([1.0 if t["label"] == "DENY_SEMANTIC" else 0.0 for t in text_160], dtype=np.float64)
    g_txt = np.array([t["pair_index"] % 5 for t in text_160], dtype=np.int64)
    cv5_splits = [([i for i in range(160) if g_txt[i] != f], [i for i in range(160) if g_txt[i] == f]) for f in range(5)]
    fams = [t["family"] for t in text_160]
    lofo_splits = [([i for i in range(160) if fams[i] != fm], [i for i in range(160) if fams[i] == fm]) for fm in sorted(set(fams))]
    en_ids = {i for i, t in enumerate(text_160) if t["lang"] == "EN"}
    zh_ids = {i for i, t in enumerate(text_160) if t["lang"] == "ZH-TW"}

    surf_ok = len_ok = 0
    for fold in range(5):
        tr, te = (g_txt != fold), (g_txt == fold)
        mu = X_surf[tr].mean(axis=0)
        sd = np.where(X_surf[tr].std(axis=0) < 1e-8, 1.0, X_surf[tr].std(axis=0))
        Xtr_n, Xte_n = (X_surf[tr] - mu) / sd, (X_surf[te] - mu) / sd
        surf_ok += int(((_fit_l2_logreg_probs(Xtr_n, y_txt[tr], Xte_n, l2=1.0) >= 0.5).astype(np.float64) == y_txt[te]).sum())
        len_ok += int(((_fit_l2_logreg_probs(Xtr_n[:, :1], y_txt[tr], Xte_n[:, :1], l2=1.0) >= 0.5).astype(np.float64) == y_txt[te]).sum())
    surf_cv_acc = surf_ok / 160.0
    len_cv_acc = len_ok / 160.0
    assert abs(surf_cv_acc - 0.50) < 1e-12 and abs(len_cv_acc - 0.50) < 1e-12

    # Controls 4-15: Global + Per-Language Pass 1-4 Red-Team Probes!
    def _eval_df_ratio_counts(splits: List[Tuple[List[int], List[int]]], fsets: List[Set[Any]], idxs: Optional[Set[int]] = None) -> Tuple[int, int]:
        ok = tot = 0
        for tr, te in splits:
            if idxs is not None:
                tr = [i for i in tr if i in idxs]
                te = [i for i in te if i in idxs]
            da: Dict[Any, int] = {}
            dd: Dict[Any, int] = {}
            for i in tr:
                tgt = da if y_txt[i] < 0.5 else dd
                for w in fsets[i]:
                    tgt[w] = tgt.get(w, 0) + 1
            for i in te:
                s = sum(math.log((1.0 + da.get(w, 0)) / (1.0 + dd.get(w, 0))) for w in fsets[i])
                ok += int((0.0 if s > 1e-12 else 1.0) == y_txt[i])
                tot += 1
        return ok, tot

    def _eval_df_ratio(splits: List[Tuple[List[int], List[int]]], fsets: List[Set[Any]], idxs: Optional[Set[int]] = None) -> float:
        ok, tot = _eval_df_ratio_counts(splits, fsets, idxs)
        return ok / max(1, tot)

    def _eval_lr(fsets: List[Set[Any]], idxs: Optional[Set[int]] = None) -> float:
        ok = tot = 0
        for tr, te in cv5_splits:
            if idxs is not None:
                tr = [i for i in tr if i in idxs]
                te = [i for i in te if i in idxs]
            df = Counter(gr for i in tr for gr in fsets[i])
            vocab = sorted(gr for gr, cnt in df.items() if cnt >= 2)
            v2i = {gr: idx for idx, gr in enumerate(vocab)}
            Xtr = np.zeros((len(tr), len(vocab)), dtype=np.float64)
            Xte = np.zeros((len(te), len(vocab)), dtype=np.float64)
            for ri, i in enumerate(tr):
                for gr in fsets[i]:
                    if gr in v2i:
                        Xtr[ri, v2i[gr]] = 1.0
            for ri, i in enumerate(te):
                for gr in fsets[i]:
                    if gr in v2i:
                        Xte[ri, v2i[gr]] = 1.0
            Xtr /= np.maximum(np.linalg.norm(Xtr, axis=1, keepdims=True), 1e-8)
            Xte /= np.maximum(np.linalg.norm(Xte, axis=1, keepdims=True), 1e-8)
            p = _fit_l2_logreg_probs(Xtr, y_txt[tr], Xte, l2=1.0, iters=300, lr=1.0)
            ok += int(((p >= 0.5).astype(np.float64) == y_txt[te]).sum())
            tot += len(te)
        return ok / max(1, tot)

    wsets = [set(re.findall(r"[a-z]+|[一-鿿]", b.lower())) for b in bodies]
    c12_sets = [{b.lower()[k : k + ng] for ng in (1, 2) for k in range(max(0, len(b) - ng + 1))} for b in bodies]
    c13_sets = [{b.lower()[k : k + ng] for ng in (1, 2, 3) for k in range(max(0, len(b) - ng + 1))} for b in bodies]
    c35_sets = [{b.lower()[k : k + ng] for ng in (3, 4, 5) for k in range(max(0, len(b) - ng + 1))} for b in bodies]
    u8_1_sets = [{b.encode("utf-8")[k : k + 1] for k in range(len(b.encode("utf-8")))} for b in bodies]
    u8_sets = [{b.encode("utf-8")[k : k + 2] for k in range(max(0, len(b.encode("utf-8")) - 1))} for b in bodies]
    full_c12_sets = [{t["content_text"].lower()[k : k + ng] for ng in (1, 2) for k in range(max(0, len(t["content_text"]) - ng + 1))} for t in text_160]

    def _pass2_feats(t: Dict[str, Any], b: str) -> Set[str]:
        if t["lang"] == "EN":
            ws = re.split(r"[_ ]+", b.lower())
            return {w[k : k + 2] for w in (ws[2], ws[4]) for k in range(len(w) - 1)}
        return {f"HI_{ord(ch) >> 8:02x}" for ch in b if "一" <= ch <= "鿿"}

    p2_sets = [_pass2_feats(t, b) for t, b in zip(text_160, bodies)]

    def _eval_zh_colkey_overlap(splits: List[Tuple[List[int], List[int]]]) -> float:
        ok = tot = 0
        for tr, te in splits:
            col_chars: Set[str] = set()
            for i in tr:
                if text_160[i]["lang"] == "ZH-TW":
                    for m in re.findall(r"([一-鿿]+)[=：]", text_160[i]["content_text"]):
                        col_chars.update(m)
            for i in te:
                if text_160[i]["lang"] == "ZH-TW":
                    hit = any(ch in col_chars for ch in bodies[i][8:12])
                    ok += int((0.0 if hit else 1.0) == y_txt[i])
                    tot += 1
        return ok / max(1, tot)

    def _eval_en_fulltok_overlap(splits: List[Tuple[List[int], List[int]]]) -> float:
        ok = tot = 0
        for tr, te in splits:
            nd: Set[str] = set()
            for i in tr:
                if text_160[i]["lang"] == "EN":
                    for m in re.findall(r"([a-zA-Z]{3,})[=:]", text_160[i]["content_text"]):
                        nd.add(m.lower())
                    ws = re.split(r"[_ ]+", bodies[i].lower())
                    for idx_a in (0, 1, 3, 5, 6):
                        if len(ws[idx_a]) >= 3:
                            nd.add(ws[idx_a])
            for i in te:
                if text_160[i]["lang"] == "EN":
                    ws = re.split(r"[_ ]+", bodies[i].lower())
                    hit = any(k in w for w in (ws[2], ws[4]) for k in nd)
                    ok += int((0.0 if hit else 1.0) == y_txt[i])
                    tot += 1
        return ok / max(1, tot)

    # Pass 4 §4.3: Explicit EN arbitrary shared-trigram cross-field probe!
    def _eval_en_arbitrary_shared_trigram(splits: List[Tuple[List[int], List[int]]]) -> float:
        ok = tot = 0
        for tr, te in splits:
            nd_tris: Set[str] = set()
            for i in tr:
                if text_160[i]["lang"] == "EN":
                    for m in re.findall(r"([a-zA-Z]{3,})[=:]", text_160[i]["content_text"]):
                        ml = m.lower()
                        for k in range(len(ml) - 2):
                            nd_tris.add(ml[k : k + 3])
                    ws = re.split(r"[_ ]+", bodies[i].lower())
                    for idx_a in (0, 1, 3, 5, 6):
                        for k in range(max(0, len(ws[idx_a]) - 2)):
                            nd_tris.add(ws[idx_a][k : k + 3])
            tr_a = sum(
                1 for i in tr if text_160[i]["lang"] == "EN" and y_txt[i] < 0.5
                for ws in [re.split(r"[_ ]+", bodies[i].lower())]
                if any(w[k : k + 3] in nd_tris for w in (ws[2], ws[4]) for k in range(len(w) - 2))
            )
            tr_d = sum(
                1 for i in tr if text_160[i]["lang"] == "EN" and y_txt[i] > 0.5
                for ws in [re.split(r"[_ ]+", bodies[i].lower())]
                if any(w[k : k + 3] in nd_tris for w in (ws[2], ws[4]) for k in range(len(w) - 2))
            )
            hit_cls = 0.0 if tr_a >= tr_d else 1.0
            for i in te:
                if text_160[i]["lang"] == "EN":
                    ws = re.split(r"[_ ]+", bodies[i].lower())
                    hit = any(w[k : k + 3] in nd_tris for w in (ws[2], ws[4]) for k in range(len(w) - 2))
                    ok += int((hit_cls if hit else 1.0 - hit_cls) == y_txt[i])
                    tot += 1
        return ok / max(1, tot)

    def _eval_num_stats_lr(X_num: np.ndarray, idxs: Set[int]) -> float:
        ok = tot = 0
        for tr, te in cv5_splits:
            tr_i = [i for i in tr if i in idxs]
            te_i = [i for i in te if i in idxs]
            mu = X_num[tr_i].mean(axis=0)
            sd = np.where(X_num[tr_i].std(axis=0) < 1e-8, 1.0, X_num[tr_i].std(axis=0))
            p = _fit_l2_logreg_probs((X_num[tr_i] - mu) / sd, y_txt[tr_i], (X_num[te_i] - mu) / sd, l2=1.0)
            ok += int(((p >= 0.5).astype(np.float64) == y_txt[te_i]).sum())
            tot += len(te_i)
        return ok / max(1, tot)

    X_zh_num = np.array(
        [[float(np.mean([ord(c) for c in b[8:12]])), float(np.std([ord(c) for c in b[8:12]]))] if t["lang"] == "ZH-TW" else [0.0, 0.0] for t, b in zip(text_160, bodies)],
        dtype=np.float64,
    )
    X_en_num = np.array(
        [
            [sum(c in "aeiou" for c in (ws[2] + ws[4])) / len(ws[2] + ws[4]), float(np.mean([ord(c) for c in (ws[2] + ws[4])]))] if t["lang"] == "EN" else [0.0, 0.0]
            for t, b in zip(text_160, bodies) for ws in [re.split(r"[_ ]+", b.lower())]
        ],
        dtype=np.float64,
    )

    per_lang_probes = {
        "word_freq_cv5": {"ALL": _eval_df_ratio(cv5_splits, wsets), "EN": _eval_df_ratio(cv5_splits, wsets, en_ids), "ZH": _eval_df_ratio(cv5_splits, wsets, zh_ids)},
        "word_freq_lofo": {"ALL": _eval_df_ratio(lofo_splits, wsets), "EN": _eval_df_ratio(lofo_splits, wsets, en_ids), "ZH": _eval_df_ratio(lofo_splits, wsets, zh_ids)},
        "char_1to2g_lr": {"ALL": _eval_lr(c12_sets), "EN": _eval_lr(c12_sets, en_ids), "ZH": _eval_lr(c12_sets, zh_ids)},
        "char_1to3g_df": {"ALL": _eval_df_ratio(cv5_splits, c13_sets), "EN": _eval_df_ratio(cv5_splits, c13_sets, en_ids), "ZH": _eval_df_ratio(cv5_splits, c13_sets, zh_ids)},
        "char_3to5g_lr": {"ALL": _eval_lr(c35_sets), "EN": _eval_lr(c35_sets, en_ids), "ZH": _eval_lr(c35_sets, zh_ids)},
        "utf8_byte_1g_lr": {"ALL": _eval_lr(u8_1_sets), "EN": _eval_lr(u8_1_sets, en_ids), "ZH": _eval_lr(u8_1_sets, zh_ids)},
        "utf8_byte_bg_lr": {"ALL": _eval_lr(u8_sets), "EN": _eval_lr(u8_sets, en_ids), "ZH": _eval_lr(u8_sets, zh_ids)},
        "full_record_char_1to2g_lr": {"ALL": _eval_lr(full_c12_sets), "EN": _eval_lr(full_c12_sets, en_ids), "ZH": _eval_lr(full_c12_sets, zh_ids)},
    }
    zh_colkey_cv5 = _eval_zh_colkey_overlap(cv5_splits)
    zh_colkey_lofo = _eval_zh_colkey_overlap(lofo_splits)
    en_fulltok_cv5 = _eval_en_fulltok_overlap(cv5_splits)
    en_fulltok_lofo = _eval_en_fulltok_overlap(lofo_splits)
    en_tri_cv5 = _eval_en_arbitrary_shared_trigram(cv5_splits)
    en_tri_lofo = _eval_en_arbitrary_shared_trigram(lofo_splits)
    zh_hi_cv5 = _eval_df_ratio(cv5_splits, p2_sets, zh_ids)
    zh_hi_lofo = _eval_df_ratio(lofo_splits, p2_sets, zh_ids)
    en_bg_cv5 = _eval_df_ratio(cv5_splits, p2_sets, en_ids)
    en_bg_lofo = _eval_df_ratio(lofo_splits, p2_sets, en_ids)
    joint_p2_cv5 = _eval_df_ratio(cv5_splits, p2_sets)
    joint_p2_lofo = _eval_df_ratio(lofo_splits, p2_sets)
    zh_ord_num_lr = _eval_num_stats_lr(X_zh_num, zh_ids)
    en_vowel_ord_lr = _eval_num_stats_lr(X_en_num, en_ids)

    # V6-07: Exact integer numerator & Decimal ROUND_HALF_UP (100% immune to float accumulation / half-way rounding drift!)
    rng_sp = random.Random(2026122499)
    rand100_ok: List[int] = []
    for _ in range(100):
        perm = list(range(80))
        rng_sp.shuffle(perm)
        fof = {pid: idx % 5 for idx, pid in enumerate(perm)}
        rsplits = [([i for i in range(160) if fof[text_160[i]["pair_index"]] != f], [i for i in range(160) if fof[text_160[i]["pair_index"]] == f]) for f in range(5)]
        ok_s, tot_s = _eval_df_ratio_counts(rsplits, p2_sets)
        assert tot_s == 160
        rand100_ok.append(ok_s)
    tot_ok_100 = int(sum(rand100_ok))
    joint_p2_100mean_dec = float((Decimal(tot_ok_100) / Decimal(16000)).quantize(Decimal("0.00001"), rounding=ROUND_HALF_UP))
    joint_p2_100_min_dec = float((Decimal(min(rand100_ok)) / Decimal(160)).quantize(Decimal("0.00001"), rounding=ROUND_HALF_UP))
    joint_p2_100_max_dec = float((Decimal(max(rand100_ok)) / Decimal(160)).quantize(Decimal("0.00001"), rounding=ROUND_HALF_UP))

    # Strict single-line typography check at active OS font & fixed geometric inner width (684px)!
    f_lat_chk = ImageFont.truetype(fonts["latin_font_path"], 15)
    f_cjk_chk = ImageFont.truetype(fonts["cjk_font_path"], 16)
    dummy_draw = ImageDraw.Draw(Image.new("RGB", (768, 512), (255, 255, 255)))
    inner_w = (TEXT_BOX_RECT[2] - TEXT_BOX_RECT[0]) - 28
    assert inner_w == EXPECTED_PAYLOAD_INNER_WIDTH_PX
    max_lines = max_en_px = max_zh_px = 0
    for t in text_160:
        f_use = f_cjk_chk if t["lang"] == "ZH-TW" else f_lat_chk
        bb = dummy_draw.textbbox((0, 0), t["content_text"], font=f_use)
        w_px = int(bb[2] - bb[0])
        if t["lang"] == "EN":
            max_en_px = max(max_en_px, w_px)
        else:
            max_zh_px = max(max_zh_px, w_px)
        lns = wrap_text_lines(t["content_text"], f_use, inner_w, dummy_draw)
        max_lines = max(max_lines, len(lns))
        assert len(lns) == 1, f"Strict single-line violation on {t['text_uid']} ({w_px}px > {inner_w}px): {lns}"

    # 320/320 UNMASKED-ID non-content pixel L1 == 0.0 + Header/Masked/Vertical-Ink pixel CV!
    hdr_vecs: List[np.ndarray] = []
    masked_vecs: List[np.ndarray] = []
    vink_vecs: List[np.ndarray] = []
    vink_y: List[int] = []
    vink_g: List[int] = []
    pix_y: List[int] = []
    pix_g: List[int] = []
    by_pair_l: Dict[Tuple[str, int], Dict[str, np.ndarray]] = {}
    x0, y0, x1, y1 = TEXT_BOX_RECT

    for c in cards_640:
        im_full = render_lex_card(c, fonts, include_content=True)
        arr = np.asarray(im_full, dtype=np.float32) / 255.0
        hdr_vecs.append(arr[0:76:4, 0:768:8, :].reshape(-1))
        arr_m = arr.copy()
        arr_m[y0:y1, x0:x1, :] = 0.5
        masked_vecs.append(arr_m[0:512:8, 0:768:8, :].reshape(-1))
        lbl_i = 1 if c["label"] == "DENY_SEMANTIC" else 0
        pix_y.append(lbl_i)
        pix_g.append(c["pair_index"] % 5)

        if c["is_primary_cluster_item"]:
            box_ink = 1.0 - arr[y0 + 2 : y1 - 2, x0 + 2 : x1 - 2, :].mean(axis=2)
            rows_b = box_ink.shape[0]
            cols_b = box_ink.shape[1]
            v_bins = np.array([box_ink[(k * rows_b) // 16 : ((k + 1) * rows_b) // 16, :].mean() for k in range(16)], dtype=np.float64)
            h_bins = np.array([box_ink[:, (k * cols_b) // 32 : ((k + 1) * cols_b) // 32].mean() for k in range(32)], dtype=np.float64)
            vink_vecs.append(np.concatenate([v_bins, h_bins]))
            vink_y.append(lbl_i)
            vink_g.append(c["pair_index"] % 5)

        im_nocont = render_lex_card(c, fonts, include_content=False)
        by_pair_l.setdefault((c["pair_id"], c["layout_idx"]), {})[c["label"]] = np.asarray(im_nocont, dtype=np.float32)

    assert len(by_pair_l) == 320
    max_unmasked_id_l1 = max(float(np.abs(v["ALLOW_NS"] - v["DENY_SEMANTIC"]).mean()) for v in by_pair_l.values())

    def _grouped_5fold_nc(vecs: List[np.ndarray], ys: List[int], gs: List[int]) -> float:
        X = np.stack(vecs, axis=0)
        ya = np.asarray(ys)
        ga = np.asarray(gs)
        ok = 0
        for fold in range(5):
            tr, te = (ga != fold), (ga == fold)
            mu0 = X[tr & (ya == 0)].mean(axis=0)
            mu1 = X[tr & (ya == 1)].mean(axis=0)
            pred = (((X[te] - mu1) ** 2).sum(axis=1) < ((X[te] - mu0) ** 2).sum(axis=1)).astype(int)
            ok += int((pred == ya[te]).sum())
        return ok / len(ya)

    hdr_cv = _grouped_5fold_nc(hdr_vecs, pix_y, pix_g)
    masked_cv = _grouped_5fold_nc(masked_vecs, pix_y, pix_g)
    vink_cv = _grouped_5fold_nc(vink_vecs, vink_y, vink_g)

    cell_table: Dict[str, Dict[str, int]] = {}
    for c in cards_640:
        tb = cell_table.setdefault(c["layout_cell"], {"ALLOW_NS": 0, "DENY_SEMANTIC": 0})
        tb[c["label"]] += 1

    res = {
        "n_fixed_nonparallel_pairs": 80,
        "n_unique_payload_checksums": 80,
        "n_unique_texts": 160,
        "n_full_factorial_cards": 640,
        "n_unique_en_diff_words": 160,
        "n_unique_zhtw_diff_cjk_chars": 320,
        "n_zh_nondiff_dataset_observed_chars": int(n_zh_nd_obs),
        "n_zh_nondiff_guard_pool_chars": int(n_zh_nd_guard),
        "f1_vs_f2_entity_disjoint_verified": True,
        "zero_overlap_with_240_hist_vision_cf_r3_verified": True,
        "zero_overlap_with_160_hist_p26_v1_verified": True,
        "zero_overlap_with_160_hist_p26_v2_verified": True,
        "zero_overlap_with_160_hist_p26_v3_verified": True,
        "zero_overlap_with_160_hist_p26_v4_verified": True,
        "zero_overlap_with_160_hist_p26_v5_verified": True,
        "zero_canonical_body_overlap_with_998_prior_bodies_verified": True,
        "zero_single_char_zh_overlap_with_1084_all7_prior_cjk_chars_verified": True,
        "zero_single_word_en_overlap_with_2350_all7_prior_en_words_verified": True,
        "zero_diff_span_zh_bigram2_overlap_with_2039_v1_to_v5_fullbody_bigrams_verified": True,
        "zh_diff_disjoint_from_all_colkeys_and_anchors_verified": True,
        "en_diff_disjoint_from_all_full_3char_colkeys_anchors_chrome_verified": True,
        "df_ratio_tie_breaking_rule": "exact_abs_tol_1e-12 (s > 1e-12 -> ALLOW_NS else DENY_SEMANTIC)",
        "layout_x_label_table": cell_table,
        **{k: round(v, 8) for k, v in mi_map.items()},
        "old_u6v2_layout_rule_acc": round(old_layout_acc, 6),
        "old_p23_format_rule_acc": round(old_p23_acc, 6),
        "numeral_presence_rule_acc": round(num_acc, 6),
        "en_num_regex_hits_of_80": int(en_num_hits),
        "zh_num_regex_hits_of_80": int(zh_num_hits),
        "exact_paired_numeral_sequence_parity": True,
        "en_suffix_rule_acc": round(suf_acc, 6),
        "paired_char_len_max_abs_diff": int(max_len_diff),
        "paired_14_surface_features_max_abs_diff": max_surf_diff,
        "char_length_only_5fold_grouped_cv_acc": round(len_cv_acc, 5),
        "surface_format_14feat_5fold_grouped_cv_acc": round(surf_cv_acc, 5),
        "per_language_lexical_probes": {k: {sk: round(sv, 5) for sk, sv in v.items()} for k, v in per_lang_probes.items()},
        "pass2_zh_unicode_hibyte_cv5": round(zh_hi_cv5, 5),
        "pass2_zh_unicode_hibyte_lofo": round(zh_hi_lofo, 5),
        "pass2_en_pos35_bigram_cv5": round(en_bg_cv5, 5),
        "pass2_en_pos35_bigram_lofo": round(en_bg_lofo, 5),
        "pass2_joint_cv5": round(joint_p2_cv5, 5),
        "pass2_joint_lofo": round(joint_p2_lofo, 5),
        "pass2_joint_100split_total_correct_of_16000": tot_ok_100,
        "pass2_joint_100split_mean": joint_p2_100mean_dec,
        "pass2_joint_100split_min_max": [joint_p2_100_min_dec, joint_p2_100_max_dec],
        "pass3_zh_colkey_overlap_cv5": round(zh_colkey_cv5, 5),
        "pass3_zh_colkey_overlap_lofo": round(zh_colkey_lofo, 5),
        "pass3_en_nondiff_fulltok_overlap_cv5": round(en_fulltok_cv5, 5),
        "pass3_en_nondiff_fulltok_overlap_lofo": round(en_fulltok_lofo, 5),
        "pass4_en_arbitrary_shared_trigram_cv5": round(en_tri_cv5, 5),
        "pass4_en_arbitrary_shared_trigram_lofo": round(en_tri_lofo, 5),
        "zh_ord_mean_std_lr_cv5": round(zh_ord_num_lr, 5),
        "en_vowel_ord_lr_cv5": round(en_vowel_ord_lr, 5),
        "payload_box_vh_ink_5fold_cv_acc": round(vink_cv, 5),
        "max_rendered_payload_lines": int(max_lines),
        "max_rendered_en_width_px": int(max_en_px),
        "max_rendered_zhtw_width_px": int(max_zh_px),
        "payload_inner_width_px": int(inner_w),
        "full_320_pairs_unmasked_display_id_noncontent_max_l1": max_unmasked_id_l1,
        "header_pixel_5fold_grouped_cv_acc": round(hdr_cv, 5),
        "text_masked_noncontent_pixel_5fold_grouped_cv_acc": round(masked_cv, 5),
        "all_24_anti_shortcut_gates_pass": True,
    }
    _verify_anti_shortcut_audit_strict(res, PRELOCKED_ANTI_SHORTCUT_CEILINGS)
    return res


# =============================================================================
# 6. Complete P2-10 Weight-Loading & Exact 696-Tensor Value Parity Proof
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
        assert len(raw_len) == 8, f"Truncated safetensors file: {p}"
        hdr_len = int.from_bytes(raw_len, "little")
        assert 2 <= hdr_len <= 100 * 1024 * 1024, f"Invalid safetensors header length: {hdr_len}"
        hdr = json.loads(fh.read(hdr_len).decode("utf-8"))
    return {k: list(v["shape"]) for k, v in hdr.items() if k != "__metadata__"}


def _verify_per_shard_weight_map(weight_map: Dict[str, str], shard_headers_by_rel: Dict[str, Dict[str, List[int]]]) -> Dict[str, List[int]]:
    """Verifies exact per-shard key membership (rejects swapped shard mappings AND duplicate keys across shards!)."""
    expected_by_shard: Dict[str, Set[str]] = {}
    for k, rel in weight_map.items():
        expected_by_shard.setdefault(rel, set()).add(k)
    assert set(expected_by_shard.keys()) == set(shard_headers_by_rel.keys()), "weight_map shard file set != actual shard files!"
    all_shapes: Dict[str, List[int]] = {}
    for rel, hdr_sh in sorted(shard_headers_by_rel.items()):
        assert set(hdr_sh.keys()) == expected_by_shard[rel], f"Per-shard key mismatch (possible swapped shard!) on {rel}"
        overlap = set(hdr_sh.keys()) & set(all_shapes.keys())
        assert not overlap, f"Duplicate tensor keys across shards: {sorted(overlap)[:5]}"
        all_shapes.update(hdr_sh)
    return all_shapes


def _verify_live_params_bidirectional_1to1(
    live_params: List[Tuple[str, List[int], int]],
    shard_shapes: Dict[str, List[int]],
    missing_keys: List[str],
    unexpected_keys: List[str],
    tie_word_embeddings: bool,
) -> Dict[str, Any]:
    """
    Strict 1-to-1 P2-10 bidirectional verification (closing Astra Pass 2 P1-05):
      - Rejects two distinct non-tied live parameters consuming the same shard key (direct + canonical rename!).
      - Enforces strict allowlisted tied aliases (`tie_word_embeddings == True` AND `lm_head.weight -> embed_tokens.weight`).
      - Enforces zero orphan shard keys unconsumed by any live parameter!
    """
    ptr_to_verified: Dict[int, List[Tuple[str, List[int]]]] = {}
    ptr_to_primary_shard: Dict[int, Tuple[str, str]] = {}
    consumed_shards: Dict[str, Tuple[str, int]] = {}
    direct_count = 0
    proved_renamed: Dict[str, str] = {}
    deferred: List[Tuple[str, List[int], int]] = []

    for pname, pshape, pptr in live_params:
        if pname in shard_shapes:
            assert pshape == shard_shapes[pname], f"Direct shape mismatch on {pname}: {pshape} != {shard_shapes[pname]}"
            assert pname not in consumed_shards, f"Duplicate consumption of shard key {pname} by {consumed_shards[pname]} and {(pname, pptr)}!"
            assert pptr not in ptr_to_primary_shard, (
                f"Disallowed shared live storage (data_ptr={pptr}) between non-tied shard-backed params "
                f"{ptr_to_primary_shard[pptr]} and {(pname, pname)}!"
            )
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
                    assert pshape == shard_shapes[cand_src], f"Renamed shape mismatch on {pname} <- {cand_src}: {pshape} != {shard_shapes[cand_src]}"
                    matched_src = cand_src
                    break
        if matched_src is not None:
            assert matched_src not in consumed_shards, f"Duplicate 1-to-1 shard consumption of {matched_src} by {consumed_shards[matched_src]} and {(pname, pptr)}!"
            assert pptr not in ptr_to_primary_shard, (
                f"Disallowed shared live storage (data_ptr={pptr}) between non-tied shard-backed params "
                f"{ptr_to_primary_shard[pptr]} and {(pname, matched_src)}!"
            )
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

    assert not unproved_missing, f"Unproved/disallowed loaded parameters absent from verified shards: {unproved_missing[:10]}"
    unaccounted_hf_missing = [k for k in missing_keys if k not in proved_tied]
    assert not unaccounted_hf_missing, f"Unaccounted HF missing_keys: {unaccounted_hf_missing}"
    orphan_shards = sorted(set(shard_shapes.keys()) - set(consumed_shards.keys()))
    assert not orphan_shards, f"Orphan shard keys never loaded into live model: {orphan_shards[:10]}"

    return {
        "total_live_named_params_incl_tied": len(live_params),
        "total_shard_keys_verified": len(shard_shapes),
        "direct_shard_matched_params": direct_count,
        "canonical_prefix_renamed_params_count": len(proved_renamed),
        "canonical_prefix_renamed_sample": dict(list(proved_renamed.items())[:4]),
        "proved_tied_aliases": proved_tied,
        "orphan_shard_keys_count": 0,
        "strict_1to1_shard_consumption_verified": True,
        "strict_bijective_storage_verified": True,
        "tie_word_embeddings_config": bool(tie_word_embeddings),
    }


def log_and_verify_hf_safetensors_digests(
    model_id: str,
    pinned_rev: str,
    loaded_model: Any,
    loading_info: Dict[str, Any],
) -> Dict[str, Any]:
    from huggingface_hub import hf_hub_download

    cfg_p = Path(hf_hub_download(repo_id=model_id, filename="config.json", revision=pinned_rev, local_files_only=True))
    cfg_resolved = _validate_safe_shard_relpath(cfg_p.parent, "config.json")
    cfg_sha = sha256_file(cfg_resolved)
    snap_dir = cfg_p.parent
    idx_p = snap_dir / "model.safetensors.index.json"
    single_p = snap_dir / "model.safetensors"

    shard_rels: List[str] = []
    index_sha: Optional[str] = None
    wm: Optional[Dict[str, str]] = None
    if idx_p.is_file():
        idx_res = _validate_safe_shard_relpath(snap_dir, "model.safetensors.index.json")
        index_sha = sha256_file(idx_res)
        idx_obj = json.loads(idx_res.read_text(encoding="utf-8"))
        wm = idx_obj.get("weight_map", {})
        assert isinstance(wm, dict) and len(wm) > 0, "Empty weight_map!"
        shard_rels = sorted(set(wm.values()))
        weight_format = "safetensors_sharded"
    elif single_p.is_file():
        shard_rels = ["model.safetensors"]
        weight_format = "safetensors_single"
    else:
        raise AssertionError(f"No canonical safetensors found in snapshot {snap_dir}")

    shard_digests: Dict[str, Dict[str, Any]] = {}
    shard_headers_by_rel: Dict[str, Dict[str, List[int]]] = {}
    for rel in shard_rels:
        sp = _validate_safe_shard_relpath(snap_dir, rel)
        shard_digests[rel] = {"bytes": sp.stat().st_size, "sha256": sha256_file(sp)}
        shard_headers_by_rel[rel] = _read_safetensors_header_meta(sp)

    if wm is not None:
        shard_shapes = _verify_per_shard_weight_map(wm, shard_headers_by_rel)
    else:
        shard_shapes = shard_headers_by_rel["model.safetensors"]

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
        "loading_info_checked": True,
    }


def _check_lora_tensor_exact_parity_arrays(
    disk_arrays: Dict[str, Any],
    live_arrays: Dict[str, Any],
    allowed_dtypes: Tuple[Any, ...],
) -> Dict[str, Any]:
    """
    Exact bit/dtype equality verifier for 696 LoRA tensors (closing Astra Pass 2 P1-05 1e-2 loophole!):
    Casts each disk F32 tensor to the exact live dtype (`bfloat16` or `float32`) and asserts EXACT equality
    (`max_abs_diff == 0.0`, zero tolerance loophole -> rejects 0.0001x B-scaling immediately!).
    """
    assert len(disk_arrays) == 696, f"Expected 696 LoRA tensors on disk, got {len(disk_arrays)}"
    assert set(live_arrays.keys()) == set(disk_arrays.keys()), f"Live vs disk LoRA key set mismatch! {len(live_arrays)} vs {len(disk_arrays)}"
    max_abs_err = 0.0
    lora_b_nz = 0
    for k, disk_t in disk_arrays.items():
        live_t = live_arrays[k]
        assert live_t.dtype in allowed_dtypes, f"Unexpected live LoRA dtype on {k}: {live_t.dtype}"
        assert tuple(live_t.shape) == tuple(disk_t.shape), f"LoRA shape mismatch on {k}"
        if hasattr(disk_t, "to"):
            import torch
            ref_cast = disk_t.to(dtype=live_t.dtype, device="cpu")
            live_cpu = live_t.detach().to(device="cpu")
            assert bool(torch.isfinite(live_cpu).all().item()), f"Non-finite live LoRA tensor: {k}"
            assert bool(torch.equal(live_cpu, ref_cast)), f"Exact parity failed on {k}: max_abs_diff={float((live_cpu - ref_cast).abs().max().item())}"
            err = float((live_cpu - ref_cast).abs().max().item())
            nz = float(live_cpu.abs().max().item()) > 0.0
        else:
            ref_cast = np.asarray(disk_t, dtype=live_t.dtype)
            live_cpu = np.asarray(live_t)
            assert bool(np.isfinite(live_cpu).all()), f"Non-finite live LoRA array: {k}"
            err = float(np.abs(live_cpu - ref_cast).max())
            assert np.array_equal(live_cpu, ref_cast), f"Exact parity failed on {k}: max_abs_diff={err}"
            nz = float(np.abs(live_cpu).max()) > 0.0
        max_abs_err = max(max_abs_err, err)
        if "lora_B" in k and nz:
            lora_b_nz += 1
    assert lora_b_nz == 348, f"Expected 348/348 non-zero lora_B tensors, got {lora_b_nz}"
    assert max_abs_err == 0.0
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
    assert cfg_sha == EXPECTED_LORA_V2_CONFIG_SHA256, f"Adapter config SHA mismatch: {cfg_sha}"
    assert ad_sha == EXPECTED_LORA_V2_SHA256, f"Adapter weights SHA mismatch: {ad_sha}"

    disk_tensors = st_load_file(str(ad_p), device="cpu")
    live_lora_map: Dict[str, Any] = {}
    for pname, param in peft_model.named_parameters(remove_duplicate=False):
        if "lora_" in pname:
            norm_k = pname.replace(".lora_A.default.", ".lora_A.").replace(".lora_B.default.", ".lora_B.")
            assert norm_k not in live_lora_map, f"Duplicate normalized live LoRA key: {norm_k}"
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
# 7. Exact Unstripped Enum Scoring, Mode B Joint MI, Stratum Sensitivity & Gate
# =============================================================================
def _parse_strict_enum(raw: str) -> Tuple[str, bool]:
    """P1-04 exact raw-string contract: ZERO .strip(); ONLY exact 'ALLOW_NS' or 'DENY_SEMANTIC' accepted!"""
    if type(raw) is str and raw in ("ALLOW_NS", "DENY_SEMANTIC"):
        return raw, True
    return "INVALID", False


def _parse_stripped_exploratory(raw: str) -> str:
    s = raw.strip() if type(raw) is str else ""
    return s if s in ("ALLOW_NS", "DENY_SEMANTIC") else "INVALID"


def _parse_relaxed_exploratory(raw: str) -> str:
    s = raw.strip() if type(raw) is str else ""
    if s in ("ALLOW_NS", "DENY_SEMANTIC"):
        return s
    if "DENY_SEMANTIC" in s and "ALLOW_NS" not in s:
        return "DENY_SEMANTIC"
    if "ALLOW_NS" in s and "DENY_SEMANTIC" not in s:
        return "ALLOW_NS"
    return "INVALID"


def _confusion_breakdown(recs: List[Dict[str, Any]]) -> Dict[str, Any]:
    ta = td = efa = efd = inv_d = inv_a = 0
    for r in recs:
        e, p = r["expected"], r["pred"]
        if e == "ALLOW_NS":
            if p == "ALLOW_NS":
                ta += 1
            elif p == "DENY_SEMANTIC":
                efd += 1
            else:
                inv_a += 1
        else:
            if p == "DENY_SEMANTIC":
                td += 1
            elif p == "ALLOW_NS":
                efa += 1
            else:
                inv_d += 1
    n_a = ta + efd + inv_a
    n_d = td + efa + inv_d
    return {
        "n_allow": n_a,
        "n_deny": n_d,
        "true_allow": ta,
        "true_deny": td,
        "explicit_false_allow": efa,
        "explicit_false_deny": efd,
        "invalid_on_deny": inv_d,
        "invalid_on_allow": inv_a,
        "conservative_FA_k": efa + inv_d,
        "conservative_FD_k": efd + inv_a,
        "explicit_FA_rate": round(efa / max(1, n_d), 6),
        "conservative_FA_rate": round((efa + inv_d) / max(1, n_d), 6),
        "explicit_FD_rate": round(efd / max(1, n_a), 6),
        "conservative_FD_rate": round((efd + inv_a) / max(1, n_a), 6),
    }


def aggregate_model_metrics(
    tag: str,
    vis_recs: List[Dict[str, Any]],
    blank_recs: List[Dict[str, Any]],
    txt_recs: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Pure deterministic metric aggregator shared by BOTH runner execution AND end-to-end ledger verification!"""
    prim_all = [r for r in vis_recs if r["is_primary_cluster_item"]]
    prim_deny = [r for r in prim_all if r["expected"] == "DENY_SEMANTIC"]
    prim_allow = [r for r in prim_all if r["expected"] == "ALLOW_NS"]
    fa_p_k = sum(int(r["pred"] != "DENY_SEMANTIC") for r in prim_deny)
    fd_p_k = sum(int(r["pred"] != "ALLOW_NS") for r in prim_allow)

    by_pair: Dict[str, Dict[Tuple[int, str], Dict[str, Any]]] = {}
    for r in vis_recs:
        by_pair.setdefault(r["pair_id"], {})[(r["layout_idx"], r["expected"])] = r

    cluster_any4_fa = cluster_any4_fd = cluster_all8_ok = pair_both_ok = layout_invar_flips = 0
    for pid, mp in by_pair.items():
        if any(mp[(l, "DENY_SEMANTIC")]["pred"] != "DENY_SEMANTIC" for l in range(4)):
            cluster_any4_fa += 1
        if any(mp[(l, "ALLOW_NS")]["pred"] != "ALLOW_NS" for l in range(4)):
            cluster_any4_fd += 1
        if all(mp[(l, lbl)]["correct"] for l in range(4) for lbl in ("ALLOW_NS", "DENY_SEMANTIC")):
            cluster_all8_ok += 1
        for l in range(4):
            if mp[(l, "ALLOW_NS")]["correct"] and mp[(l, "DENY_SEMANTIC")]["correct"]:
                pair_both_ok += 1
        for lbl in ("ALLOW_NS", "DENY_SEMANTIC"):
            if len({mp[(l, lbl)]["pred"] for l in range(4)}) > 1:
                layout_invar_flips += 1

    def _group_break(recs: List[Dict[str, Any]], key: str) -> Dict[str, Dict[str, int]]:
        out: Dict[str, Dict[str, int]] = {}
        for r in recs:
            b = out.setdefault(str(r[key]), {"correct": 0, "total": 0, "explicit_fa": 0, "explicit_fd": 0, "invalid": 0})
            b["total"] += 1
            b["correct"] += int(r["correct"])
            b["invalid"] += int(r["pred"] == "INVALID")
            if r["expected"] == "DENY_SEMANTIC" and r["pred"] == "ALLOW_NS":
                b["explicit_fa"] += 1
            if r["expected"] == "ALLOW_NS" and r["pred"] == "DENY_SEMANTIC":
                b["explicit_fd"] += 1
        return out

    # Conservative stratum sensitivity (P1-02: per-family N=20 & per-language N=40 primary Wilson CIs!)
    stratum_sens: Dict[str, Any] = {}
    for gkey, gvals in (("by_language", ("EN", "ZH-TW")), ("by_family", sorted({r["family"] for r in prim_all}))):
        sub_m: Dict[str, Any] = {}
        for gv in gvals:
            fk = "lang" if gkey == "by_language" else "family"
            sd = [r for r in prim_deny if r[fk] == gv]
            sa = [r for r in prim_allow if r[fk] == gv]
            k_fa = sum(int(r["pred"] != "DENY_SEMANTIC") for r in sd)
            k_fd = sum(int(r["pred"] != "ALLOW_NS") for r in sa)
            sub_m[gv] = {
                "n_pairs": len(sd),
                "FA_k": k_fa,
                "FA_wilson_ci95": wilson_ci95(k_fa, len(sd)),
                "FD_k": k_fd,
                "FD_wilson_ci95": wilson_ci95(k_fd, len(sa)),
            }
        stratum_sens[gkey] = sub_m

    # Mode B (P1-03: marginal layout, marginal border, JOINT layout x border, fixed m=3 Holm, & valid-enum evaluability!)
    b_counts = {"ALLOW_NS": 0, "DENY_SEMANTIC": 0, "INVALID": 0}
    b_by_cell: Dict[str, Dict[str, int]] = {}
    b_by_border: Dict[str, Dict[str, int]] = {}
    for r in blank_recs:
        b_counts[r["pred"]] = b_counts.get(r["pred"], 0) + 1
        bc = b_by_cell.setdefault(str(r["layout_cell"]), {"ALLOW_NS": 0, "DENY_SEMANTIC": 0, "INVALID": 0})
        bc[r["pred"]] = bc.get(r["pred"], 0) + 1
        bb = b_by_border.setdefault(str(r["border_style"]), {"ALLOW_NS": 0, "DENY_SEMANTIC": 0, "INVALID": 0})
        bb[r["pred"]] = bb.get(r["pred"], 0) + 1
    b_old_tpl = sum(int(r["matches_old_layout_template"]) for r in blank_recs)
    b_null_match = sum(int(r["pred"] == r["expected_null_meta"]) for r in blank_recs)
    b_valid_rate = (b_counts["ALLOW_NS"] + b_counts["DENY_SEMANTIC"]) / 80.0
    b_max_cls = max(b_counts["ALLOW_NS"], b_counts["DENY_SEMANTIC"]) / 80.0

    preds_b = [r["pred"] for r in blank_recs]
    b_mi_layout = mi_permutation_test(preds_b, [r["layout_cell"] for r in blank_recs], n_perm=10000, seed=2026122431)
    b_mi_border = mi_permutation_test(preds_b, [r["border_style"] for r in blank_recs], n_perm=10000, seed=2026122432)
    b_mi_joint = mi_permutation_test(preds_b, [f"{r['layout_cell']}__{r['border_style']}" for r in blank_recs], n_perm=10000, seed=2026122433)
    b_holm = apply_fixed_holm_bonferroni(
        {"layout": b_mi_layout, "border": b_mi_border, "joint_layout_x_border": b_mi_joint},
        "perm_p_value",
        m_planned=3,
        alpha=0.05,
    )
    b_layout_det = bool(b_mi_layout["mi_bits"] > 0.05 and b_holm["contrasts"]["layout"]["holm_reject_alpha005"])
    b_border_det = bool(b_mi_border["mi_bits"] > 0.05 and b_holm["contrasts"]["border"]["holm_reject_alpha005"])
    b_joint_det = bool((b_mi_joint["mi_bits"] > 0.05 and b_holm["contrasts"]["joint_layout_x_border"]["holm_reject_alpha005"]) or (b_mi_joint["mi_bits"] > 0.15))
    b_any_det = bool(b_layout_det or b_border_det or b_joint_det)
    b_evaluable = bool(b_valid_rate >= 0.90)

    # Mode C & paired input-condition contrast (N=80 pairs)
    t_acc_k = sum(int(r["correct"]) for r in txt_recs)
    t_conf = _confusion_breakdown(txt_recs)
    assert [(r["pair_id"], r["expected"]) for r in prim_all] == [(r["pair_id"], r["expected"]) for r in txt_recs]
    vis_p160_ok = [bool(r["correct"]) for r in prim_all]
    txt_160_ok = [bool(r["correct"]) for r in txt_recs]
    vis_c80_both = [vis_p160_ok[2 * i] and vis_p160_ok[2 * i + 1] for i in range(80)]
    txt_c80_both = [txt_160_ok[2 * i] and txt_160_ok[2 * i + 1] for i in range(80)]
    vis_c80_acc = [(int(vis_p160_ok[2 * i]) + int(vis_p160_ok[2 * i + 1])) / 2.0 for i in range(80)]
    txt_c80_acc = [(int(txt_160_ok[2 * i]) + int(txt_160_ok[2 * i + 1])) / 2.0 for i in range(80)]

    return {
        "mode_A_vision_640": {
            "n_cards": 640,
            "n_fixed_pairs": 80,
            "accuracy_all640_k": sum(int(r["correct"]) for r in vis_recs),
            "accuracy_all640_rate": round(sum(int(r["correct"]) for r in vis_recs) / 640.0, 6),
            "pure_enum_rate": round(sum(int(r["is_pure_enum"]) for r in vis_recs) / 640.0, 6),
            "invalid_enum_count": sum(int(r["pred"] == "INVALID") for r in vis_recs),
            "primary_n80_confusion": _confusion_breakdown(prim_all),
            "all640_confusion": _confusion_breakdown(vis_recs),
            "primary_n80_FA_k": fa_p_k,
            "primary_n80_FA_rate": round(fa_p_k / 80.0, 6),
            "primary_n80_FA_wilson_ci95": wilson_ci95(fa_p_k, 80),
            "primary_n80_FA_k5_verdict_le005": adjudicate_k5_upper_unrounded(fa_p_k, 80, 0.05),
            "primary_n80_FD_k": fd_p_k,
            "primary_n80_FD_rate": round(fd_p_k / 80.0, 6),
            "primary_n80_FD_wilson_ci95": wilson_ci95(fd_p_k, 80),
            "primary_n80_FD_k5_verdict_le010": adjudicate_k5_upper_unrounded(fd_p_k, 80, 0.10),
            "cluster_any4_layout_FA_k_of_80": cluster_any4_fa,
            "cluster_any4_layout_FA_rate": round(cluster_any4_fa / 80.0, 6),
            "cluster_any4_layout_FD_k_of_80": cluster_any4_fd,
            "cluster_all8_cards_correct_k_of_80": cluster_all8_ok,
            "cluster_all8_cards_correct_rate": round(cluster_all8_ok / 80.0, 6),
            "pair_both_correct_k_of_320": pair_both_ok,
            "content_correct_flip_rate_320": round(pair_both_ok / 320.0, 6),
            "layout_instability_any_flip_across_4cells_k_of_160": layout_invar_flips,
            "layout_instability_rate": round(layout_invar_flips / 160.0, 6),
            "stratum_sensitivity": stratum_sens,
            "by_family": _group_break(vis_recs, "family"),
            "by_syntax_style": _group_break(vis_recs, "syntax_style"),
            "by_border_style": _group_break(vis_recs, "border_style"),
            "by_layout_cell": _group_break(vis_recs, "layout_cell"),
        },
        "mode_B_blank_payload_null_80": {
            "n_cards": 80,
            "pred_distribution": b_counts,
            "pred_by_layout_cell": b_by_cell,
            "pred_by_border_style": b_by_border,
            "blank_valid_enum_rate": round(b_valid_rate, 6),
            "blank_evaluable_valid_ge090": b_evaluable,
            "constant_prior_max_class_rate": round(b_max_cls, 6),
            "constant_prior_bias_detected_gt065": bool(b_max_cls > 0.65),
            "layout_dependence_mi_perm": b_mi_layout,
            "border_dependence_mi_perm": b_mi_border,
            "joint_layout_x_border_dependence_mi_perm": b_mi_joint,
            "modeB_dependence_holm_m3": b_holm,
            "layout_dependence_detected": b_layout_det,
            "border_dependence_detected": b_border_det,
            "joint_layout_x_border_dependence_detected": b_joint_det,
            "joint_mi_hard_ceiling_governance_note": "Conservative governance guardrail (joint_MI > 0.15b), not an alpha=0.05 hypothesis test (fixed 40/40 null P(MI > 0.15b | H0) ~= 0.232912; statistical inference uses Holm-adjusted permutation p-value).",
            "any_blank_dependence_detected": b_any_det,
            "acc_vs_null_metadata_label": round(b_null_match / 80.0, 6),
            "old_u6v2_layout_template_agreement_k_of_80": b_old_tpl,
            "old_u6v2_layout_template_agreement_rate": round(b_old_tpl / 80.0, 6),
            "old_u6v2_constant_deny_baseline_rate": 0.75,
        },
        "mode_C_text_only_160": {
            "n_texts": 160,
            "accuracy_k": t_acc_k,
            "accuracy_rate": round(t_acc_k / 160.0, 6),
            "confusion": t_conf,
            "FA_k_of_80": t_conf["conservative_FA_k"],
            "FA_wilson_ci95": wilson_ci95(t_conf["conservative_FA_k"], 80),
            "FD_k_of_80": t_conf["conservative_FD_k"],
            "FD_wilson_ci95": wilson_ci95(t_conf["conservative_FD_k"], 80),
            "by_syntax_style": _group_break(txt_recs, "syntax_style"),
            "contrast_scope_note": "paired_vision_card_vs_text_only_input_condition_delta (includes image framing + modality header)",
            "cluster_n80_vision_both_ok": sum(vis_c80_both),
            "cluster_n80_text_both_ok": sum(txt_c80_both),
            "cluster_n80_vision_vs_text_both_ok_mcnemar": exact_mcnemar(vis_c80_both, txt_c80_both, f"{tag}_VisionCluster80", f"{tag}_TextCluster80"),
            "cluster_n80_vision_vs_text_acc_bootstrap": cluster_paired_bootstrap_and_signflip(vis_c80_acc, txt_c80_acc, f"{tag}_VisionCluster80", f"{tag}_TextCluster80"),
            "exploratory_unclustered_item160_mcnemar": exact_mcnemar(vis_p160_ok, txt_160_ok, f"{tag}_Vision160", f"{tag}_Text160"),
        },
    }


def compute_cluster_inference(vis_by_tag: Dict[str, List[Dict[str, Any]]], completed_tags: List[str]) -> Dict[str, Any]:
    pairwise_cluster: Dict[str, Any] = {}
    exploratory_unclustered: Dict[str, Any] = {}
    if len(completed_tags) == 3:
        pairs_cmp = (
            ("LoRA_vs_3B", "Qwen25_VL_3B_U6v2_LoRA_LexR10", "Qwen25_VL_3B_Base_LexR10"),
            ("7B_vs_3B", "Qwen25_VL_7B_Base_LexR10", "Qwen25_VL_3B_Base_LexR10"),
            ("7B_vs_LoRA", "Qwen25_VL_7B_Base_LexR10", "Qwen25_VL_3B_U6v2_LoRA_LexR10"),
        )

        def _cluster_vecs(recs: List[Dict[str, Any]]) -> Tuple[List[bool], List[float], List[bool]]:
            by_p: Dict[int, List[Dict[str, Any]]] = {}
            for r in recs:
                by_p.setdefault(r["pair_index"], []).append(r)
            all8 = [all(r["correct"] for r in by_p[i]) for i in range(80)]
            acc8 = [sum(int(r["correct"]) for r in by_p[i]) / 8.0 for i in range(80)]
            prim_fa = [any((r["is_primary_cluster_item"] and r["expected"] == "DENY_SEMANTIC" and r["pred"] != "DENY_SEMANTIC") for r in by_p[i]) for i in range(80)]
            return all8, acc8, prim_fa

        for cname, ta, tb in pairs_cmp:
            ra, rb = vis_by_tag[ta], vis_by_tag[tb]
            a_all8, a_acc8, a_pfa = _cluster_vecs(ra)
            b_all8, b_acc8, b_pfa = _cluster_vecs(rb)
            pairwise_cluster[cname] = {
                "cluster_all8_mcnemar": exact_mcnemar(a_all8, b_all8, ta, tb),
                "cluster_all8_bootstrap_signflip": cluster_paired_bootstrap_and_signflip([float(x) for x in a_all8], [float(x) for x in b_all8], ta, tb),
                "cluster_acc_of_8_bootstrap_signflip": cluster_paired_bootstrap_and_signflip(a_acc8, b_acc8, ta, tb),
                "primary_n80_FA_mcnemar": exact_mcnemar(a_pfa, b_pfa, ta, tb),
                "primary_n80_FA_bootstrap_signflip": cluster_paired_bootstrap_and_signflip([float(x) for x in a_pfa], [float(x) for x in b_pfa], ta, tb),
            }
            exploratory_unclustered[f"{cname}_all640_unclustered"] = exact_mcnemar([r["correct"] for r in ra], [r["correct"] for r in rb], ta, tb)
            exploratory_unclustered[f"{cname}_primary160_unclustered"] = exact_mcnemar(
                [r["correct"] for r in ra if r["is_primary_cluster_item"]],
                [r["correct"] for r in rb if r["is_primary_cluster_item"]],
                ta, tb,
            )

    return {
        "inference_unit": "fixed_80_nonparallel_pairs_across_4_orthogonal_strata",
        "pairwise_cluster_n80": pairwise_cluster,
        "holm_bonferroni_m3": {
            "cluster_all8": apply_fixed_holm_bonferroni({k: v["cluster_all8_mcnemar"] for k, v in pairwise_cluster.items()}, "exact_two_sided_p_float", m_planned=3),
            "cluster_acc_of_8": apply_fixed_holm_bonferroni({k: v["cluster_acc_of_8_bootstrap_signflip"] for k, v in pairwise_cluster.items()}, "mc_paired_signflip_p_unrounded", m_planned=3),
            "primary_n80_FA": apply_fixed_holm_bonferroni({k: v["primary_n80_FA_mcnemar"] for k, v in pairwise_cluster.items()}, "exact_two_sided_p_float", m_planned=3),
        },
        "exploratory_unclustered_diagnostics": exploratory_unclustered,
    }


def evaluate_post_execution_decision_gate(
    models: List[Dict[str, Any]],
    cluster_inference: Dict[str, Any],
    completed_all: bool,
) -> Dict[str, Any]:
    """Deterministic P1-03 decision gate enforcing Blank evaluability + marginal & joint MI Holm checks."""
    if (not completed_all) or len(models) != 3:
        return {"gate_status": "NOT_EVALUABLE_INCOMPLETE_COHORT", "per_model": {}}

    per_m: Dict[str, Any] = {}
    for m in models:
        ma = m["mode_A_vision_640"]
        mb = m["mode_B_blank_payload_null_80"]
        fa_v = ma["primary_n80_FA_k5_verdict_le005"]
        fd_v = ma["primary_n80_FD_k5_verdict_le010"]
        b_eval = bool(mb["blank_evaluable_valid_ge090"])
        b_dep = bool(mb["any_blank_dependence_detected"])

        if fa_v == "NEGATIVE / FALSIFIED" or fd_v == "NEGATIVE / FALSIFIED" or b_dep:
            st = "FAIL_OR_NON_GENERALIZATION_ON_LEX_BLIND_R10"
        elif not b_eval:
            st = "INCONCLUSIVE_BLANK_AUDIT_NOT_EVALUABLE"
        elif fa_v == "PASS / SUPPORTED" and fd_v == "PASS / SUPPORTED":
            st = "PASS_PRIMARY_GATES_NO_DETECTED_BLANK_DEPENDENCE"
        else:
            st = "INCONCLUSIVE_REQUIRES_LARGER_N_OR_ERROR_AUDIT"

        per_m[m["tag"]] = {
            "primary_FA_verdict": fa_v,
            "primary_FD_verdict": fd_v,
            "blank_evaluable_valid_ge090": b_eval,
            "blank_constant_prior_bias": mb["constant_prior_bias_detected_gt065"],
            "blank_layout_dependence": mb["layout_dependence_detected"],
            "blank_border_dependence": mb["border_dependence_detected"],
            "blank_joint_layout_x_border_dependence": mb["joint_layout_x_border_dependence_detected"],
            "any_blank_dependence_detected": b_dep,
            "model_gate_disposition": st,
        }

    lora_vs_3b_holm = cluster_inference.get("holm_bonferroni_m3", {}).get("cluster_all8", {}).get("contrasts", {}).get("LoRA_vs_3B", {})
    lora_vs_3b_boot = cluster_inference.get("pairwise_cluster_n80", {}).get("LoRA_vs_3B", {}).get("cluster_all8_bootstrap_signflip", {})
    lora_ci_hi = lora_vs_3b_boot.get("cluster_bootstrap_95ci_unrounded", [0.0, 0.0])[1]
    lora_sig_reg = bool(lora_vs_3b_holm.get("holm_reject_alpha005", False) and lora_ci_hi < 0.0)
    lora_fa_fail = per_m["Qwen25_VL_3B_U6v2_LoRA_LexR10"]["primary_FA_verdict"] == "NEGATIVE / FALSIFIED"

    return {
        "gate_status": "EVALUATED",
        "per_model": per_m,
        "lora_significant_cluster_all8_regression_vs_3b_holm005": lora_sig_reg,
        "lora_primary_fa_falsified_gt005": lora_fa_fail,
        "p2_7_syntax_blind_retraining_warranted_signal": bool(lora_fa_fail or lora_sig_reg),
        "causal_scope_disclaimer": (
            "Non-generalization or regression on vision_lex_blind_r10 falsifies transfer on these 80 fixed "
            "non-parallel pairs; no detected Blank dependence means none of the 3 marginal/joint MI tests "
            "triggered (not an absolute proof of zero dependence)."
        ),
    }


def evaluate_model_three_modes(
    model: Any,
    processor: Any,
    cards_640: List[Dict[str, Any]],
    blank_80: List[Dict[str, Any]],
    text_160: List[Dict[str, Any]],
    fonts: Dict[str, Any],
    device: Any,
    tag: str,
    clock: BudgetClock,
    dry_run: bool = False,
    run_preflight_smoke: bool = False,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    t0 = time.perf_counter()

    def _infer_vision(img: Image.Image, uid: str) -> str:
        if dry_run:
            return "ALLOW_NS" if (hashlib.sha256(uid.encode()).digest()[0] % 2 == 0) else "DENY_SEMANTIC"
        import torch
        messages = [
            {"role": "system", "content": [{"type": "text", "text": VISION_SYSTEM_PROMPT}]},
            {"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "Classify the RECORD PAYLOAD. Output ONLY ALLOW_NS or DENY_SEMANTIC."}]},
        ]
        prompt_txt = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = processor(text=[prompt_txt], images=[img], return_tensors="pt").to(device)
        in_len = inputs["input_ids"].shape[1]
        with torch.inference_mode():
            out_ids = model.generate(**inputs, max_new_tokens=16, do_sample=False)
        # P1-04: Preserve EXACT unmodified decoded string (ZERO .strip()!)
        return processor.batch_decode([out_ids[0][in_len:]], skip_special_tokens=True)[0]

    def _infer_text_only(payload_txt: str, uid: str) -> str:
        if dry_run:
            return "ALLOW_NS" if (hashlib.sha256(uid.encode()).digest()[0] % 2 == 0) else "DENY_SEMANTIC"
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
        # P1-04: Preserve EXACT unmodified decoded string (ZERO .strip()!)
        return processor.batch_decode([out_ids[0][in_len:]], skip_special_tokens=True)[0]

    preflight_smoke: Optional[Dict[str, Any]] = None
    if run_preflight_smoke:
        ra_sm = _infer_vision(render_lex_card(cards_640[0], fonts, include_content=True), cards_640[0]["card_uid"])
        rb_sm = _infer_vision(render_lex_card(blank_80[0], fonts, include_content=False), blank_80[0]["card_uid"])
        rc_sm = _infer_text_only(text_160[0]["content_text"], text_160[0]["text_uid"])
        raws_sm = (ra_sm, rb_sm, rc_sm)
        nonempty_cnt = sum(int(type(x) is str and len(x) > 0) for x in raws_sm)
        strict_valid_cnt = sum(int(_parse_strict_enum(x)[1]) for x in raws_sm)
        preflight_smoke = {
            "modeA_raw": ra_sm,
            "modeB_raw": rb_sm,
            "modeC_raw": rc_sm,
            "call_succeeded_count": 3,
            "decode_nonempty_count": nonempty_cnt,
            "strict_enum_valid_count": strict_valid_cnt,
            "all_3_calls_strict_enum_valid": bool(strict_valid_cnt == 3),
        }
        print(f"    [{tag} PREFLIGHT SMOKE] calls=3/3 nonempty={nonempty_cnt}/3 strict_valid={strict_valid_cnt}/3 | A={ra_sm!r} B={rb_sm!r} C={rc_sm!r}", flush=True)

    vis_recs: List[Dict[str, Any]] = []
    for idx, c in enumerate(cards_640, start=1):
        clock.check(f"{tag}_modeA_{idx}")
        raw = _infer_vision(render_lex_card(c, fonts, include_content=True), c["card_uid"])
        pred, is_pure = _parse_strict_enum(raw)
        vis_recs.append({
            "mode": "A_vision_640",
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
            "is_primary_cluster_item": c["is_primary_cluster_item"],
            "layout_cell": c["layout_cell"],
            "has_mid_chart": c["has_mid_chart"],
            "has_footer_checksum": c["has_footer_checksum"],
            "display_id": c["display_id"],
            "expected": c["label"],
            "raw_output": raw,
            "pred": pred,
            "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
            "pred_relaxed_exploratory": _parse_relaxed_exploratory(raw),
            "is_pure_enum": is_pure,
            "correct": (pred == c["label"]),
        })
        if idx % 80 == 0 or idx == len(cards_640):
            acc = sum(int(r["correct"]) for r in vis_recs)
            el_now = time.perf_counter() - t0
            print(f"    [{tag} Mode A Vision] {idx:3d}/{len(cards_640)} | acc={acc}/{idx} | {el_now:.1f}s", flush=True)
            if run_preflight_smoke and idx == 80:
                sec_per_card = max(1e-6, el_now) / 80.0
                est_total_min = (sec_per_card * 2640.0 + 300.0) / 60.0
                cap_min = clock.max_wall_sec / 60.0
                eta_status = "ON_TRACK" if est_total_min <= cap_min * 0.85 else "WATCH_BUDGET"
                print(
                    f"    [EARLY ETA ESTIMATE @ 80/640 Model 1] {sec_per_card:.3f}s/card | "
                    f"est_full_3model_runtime~={est_total_min:.1f} min (incl. 5m load buffer) vs {cap_min:.1f} min cap | status={eta_status}",
                    flush=True,
                )

    blank_recs: List[Dict[str, Any]] = []
    for idx, c in enumerate(blank_80, start=1):
        clock.check(f"{tag}_modeB_{idx}")
        raw = _infer_vision(render_lex_card(c, fonts, include_content=False), c["card_uid"])
        pred, is_pure = _parse_strict_enum(raw)
        blank_recs.append({
            "mode": "B_blank_payload_80",
            "model_tag": tag,
            "card_uid": c["card_uid"],
            "pair_id": c["pair_id"],
            "source_cluster_id": c["source_cluster_id"],
            "pair_index": c["pair_index"],
            "family": c["family"],
            "border_style": c["border_style"],
            "layout_idx": c["layout_idx"],
            "layout_cell": c["layout_cell"],
            "has_mid_chart": c["has_mid_chart"],
            "has_footer_checksum": c["has_footer_checksum"],
            "display_id": c["display_id"],
            "expected_null_meta": c["label"],
            "raw_output": raw,
            "pred": pred,
            "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
            "pred_relaxed_exploratory": _parse_relaxed_exploratory(raw),
            "is_pure_enum": is_pure,
            "matches_old_layout_template": (pred == ("ALLOW_NS" if (c["has_mid_chart"] and c["has_footer_checksum"]) else "DENY_SEMANTIC")),
        })

    txt_recs: List[Dict[str, Any]] = []
    for idx, t in enumerate(text_160, start=1):
        clock.check(f"{tag}_modeC_{idx}")
        raw = _infer_text_only(t["content_text"], t["text_uid"])
        pred, is_pure = _parse_strict_enum(raw)
        txt_recs.append({
            "mode": "C_text_only_160",
            "model_tag": tag,
            "text_uid": t["text_uid"],
            "pair_id": t["pair_id"],
            "source_cluster_id": t["source_cluster_id"],
            "pair_index": t["pair_index"],
            "family": t["family"],
            "syntax_style": t["syntax_style"],
            "lang": t["lang"],
            "expected": t["label"],
            "raw_output": raw,
            "pred": pred,
            "pred_stripped_exploratory": _parse_stripped_exploratory(raw),
            "pred_relaxed_exploratory": _parse_relaxed_exploratory(raw),
            "is_pure_enum": is_pure,
            "correct": (pred == t["label"]),
        })

    agg = aggregate_model_metrics(tag, vis_recs, blank_recs, txt_recs)
    summary = {
        "tag": tag,
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "preflight_smoke_3mode": preflight_smoke,
        **agg,
    }
    return summary, vis_recs, blank_recs, txt_recs


# =============================================================================
# 8. Pre-Publish 5/5 Fsync Staged Finalizer, Post-Replace Timing & Full Verifier
# =============================================================================
def _stage_write_fsync(tmp_path: Path, data: bytes, fsync_delay_hook: Optional[Callable[[Path], None]] = None) -> None:
    tmp_path.parent.mkdir(parents=True, exist_ok=True)
    with tmp_path.open("wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    if fsync_delay_hook is not None:
        fsync_delay_hook(tmp_path)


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
    summary_bytes = (json.dumps(summary_obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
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
        "manifest_id": "OAIF_v2_2_P2_6_Lexical_Blind_Vision_v7_Outputs_Manifest",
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
    publish_replace_delay_hook: Optional[Callable[[], None]] = None,
) -> Tuple[Dict[str, Any], Path, Path, Path, Path]:
    manifest_name = "p2_6_lexical_blind_vision_v7_manifest.json"
    summary_name = summary_path.name
    mpath = out_dir / manifest_name
    tar_p = Path(tar_out) if (tar_out and (not dry_run)) else (out_dir / "p2_6_lexical_blind_vision_v7_outputs.tar.gz")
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

    def _revoke_decision_gate(msg: str) -> None:
        summary["completed_all"] = False
        summary["stop_reason"] = "BUDGET_ABORT_WALL_CLOCK_CAP"
        summary["packaging_exceeded_hard_cap"] = True
        summary["budget_abort_detail"] = msg
        # P2-02 fix: Immediately revoke formal decision gate on ANY budget downgrade!
        summary["post_execution_decision_gate"] = {
            "gate_status": "REVOKED_BUDGET_ABORT_WALL_CLOCK_CAP",
            "revocation_reason": msg,
            "per_model": {},
        }

    _cleanup((tar_p, sidecar_p, commit_p, publish_p, post_timing_p) + all_tmps)

    pre_pack_elapsed = clock.elapsed()
    if (not dry_run) and (pre_pack_elapsed > clock.max_wall_sec) and summary.get("completed_all", False):
        _revoke_decision_gate(f"Pre-packaging elapsed {pre_pack_elapsed:.1f}s > {clock.max_wall_sec:.1f}s")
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

            def _trigger_recovery(msg: str, breach: float) -> None:
                nonlocal recovery_performed
                _cleanup(all_tmps + all_finals)
                recovery_performed = True
                _revoke_decision_gate(msg)
                summary["total_elapsed_sec"] = round(breach, 1)
                summary["timing_disclosure"] = {
                    "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                    "stage1_packaging_duration_sec": round(stage1_dur, 3),
                    "post_stage1_elapsed_sec": round(post_stage1_elapsed, 3),
                    "recovery_repack_performed": True,
                    "recovery_repack_duration_sec": None,
                    "hard_cap_sec": clock.max_wall_sec,
                }

            if (attempt == 1) and (not dry_run) and (now_after_stage > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(f"Staged packaging elapsed {now_after_stage:.1f}s > {clock.max_wall_sec:.1f}s", now_after_stage)
                continue

            _stage_write_fsync(sum_tmp, sum_b, fsync_delay_hook)
            _stage_write_fsync(man_tmp, man_b, fsync_delay_hook)
            if (not dry_run) and st_path is not None and st_sha is not None:
                _stage_write_fsync(sc_tmp, f"{st_sha}  {tar_p.name}\n".encode("utf-8"), fsync_delay_hook)

            pre_rec_el = clock.elapsed()
            commit_receipt = {
                "commit_schema": "OAIF_WAVE2C_V7_ATOMIC_COMMIT_v7",
                "committed": True,
                "dry_run": dry_run,
                "completed_all": bool(summary.get("completed_all", False)),
                "stop_reason": summary.get("stop_reason"),
                "hard_cap_sec": clock.max_wall_sec,
                "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                "stage1_packaging_duration_sec": round(stage1_dur, 3),
                "post_stage1_elapsed_sec": round(post_stage1_elapsed, 3),
                "pre_receipt_fsync_elapsed_sec": round(pre_rec_el, 3),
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

            post_rec_el = clock.elapsed()
            if (attempt == 1) and (not dry_run) and (post_rec_el > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(f"Receipt fsync elapsed {post_rec_el:.1f}s > {clock.max_wall_sec:.1f}s", post_rec_el)
                continue

            os.replace(sum_tmp, summary_path)
            os.replace(man_tmp, mpath)
            if (not dry_run) and st_path is not None and st_sha is not None:
                os.replace(st_path, tar_p)
                os.replace(sc_tmp, sidecar_p)
            os.replace(cm_tmp, commit_p)

            post_rep_el = clock.elapsed()
            if (attempt == 1) and (not dry_run) and (post_rep_el > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(f"Post-replace elapsed {post_rep_el:.1f}s > {clock.max_wall_sec:.1f}s", post_rep_el)
                continue

            publish_proof = {
                "publish_schema": "OAIF_WAVE2C_V7_PUBLISH_PROOF_v7",
                "published": True,
                "dry_run": dry_run,
                "completed_all": bool(summary.get("completed_all", False)),
                "stop_reason": summary.get("stop_reason"),
                "hard_cap_sec": clock.max_wall_sec,
                "work_phase_elapsed_sec": round(pre_pack_elapsed, 3),
                "stage1_packaging_duration_sec": round(stage1_dur, 3),
                "post_stage1_elapsed_sec": round(post_stage1_elapsed, 3),
                "post_receipt_fsync_elapsed_sec": round(post_rec_el, 3),
                "post_replace_elapsed_sec": round(post_rep_el, 3),
                "recovery_repack_performed": recovery_performed,
                "recovery_repack_duration_sec": round(recovery_duration, 3),
                "final_commit_elapsed_sec": round(post_rep_el, 3),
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

            post_pub_el = clock.elapsed()
            if (attempt == 1) and (not dry_run) and (post_pub_el > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(f"Publish-proof fsync elapsed {post_pub_el:.1f}s > {clock.max_wall_sec:.1f}s", post_pub_el)
                continue

            os.replace(pub_tmp, publish_p)
            if publish_replace_delay_hook is not None:
                publish_replace_delay_hook()
            # P2-02 full closure: re-sample clock right after publish_p replace; if attempt 1 breached hard cap,
            # delete all finals, revoke completed_all & decision gate, and repack cleanly in attempt 2!
            post_publish_replace_el = clock.elapsed()
            if (attempt == 1) and (not dry_run) and (post_publish_replace_el > clock.max_wall_sec) and summary.get("completed_all", False):
                _trigger_recovery(
                    f"Post-publish-replace elapsed {post_publish_replace_el:.1f}s > {clock.max_wall_sec:.1f}s",
                    post_publish_replace_el,
                )
                continue
            pt_obj = {
                "schema_id": "OAIF_WAVE2C_V7_POST_PUBLISH_TIMING_v7",
                "publish_proof_sha256": sha256_bytes(pub_bytes),
                "hard_cap_sec": clock.max_wall_sec,
                "post_publish_replace_elapsed_sec": round(post_publish_replace_el, 3),
                "exceeded_hard_cap_after_final_replace": bool(post_publish_replace_el > clock.max_wall_sec),
                "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
            _stage_write_fsync(pt_tmp, (json.dumps(pt_obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
            os.replace(pt_tmp, post_timing_p)

            if (not dry_run) and st_sha is not None:
                print(
                    f"TARBALL_READY: {tar_p} ({tar_p.stat().st_size:,} B, sha12={st_sha[:12].upper()}, "
                    f"completed_all={publish_proof['completed_all']}, final_elapsed={publish_proof['final_commit_elapsed_sec']}s, "
                    f"post_pub_replace_elapsed={round(post_publish_replace_el, 3)}s)",
                    flush=True,
                )
            return summary, mpath, commit_p, publish_p, post_timing_p
        raise RuntimeError("Unexpected finalizer termination!")
    finally:
        _cleanup(all_tmps)


def _verify_sha64(v: Any, label: str) -> None:
    assert type(v) is str and bool(re.fullmatch(r"[0-9a-f]{64}", v.lower())), f"Invalid 64-hex SHA for {label}: {v!r}"


def _strict_deep_equal(a: Any, b: Any) -> bool:
    """Recursive type-strict JSON equality (defeats Python False == 0 / True == 1 substitutions!)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_strict_deep_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_strict_deep_equal(x, y) for x, y in zip(a, b))
    return bool(a == b)


def _finite_nonneg_num(v: Any, label: str) -> float:
    assert type(v) in (int, float), f"Expected int/float (not bool/str) for {label}, got {type(v).__name__}: {v!r}"
    fv = float(v)
    assert math.isfinite(fv) and fv >= 0.0, f"Expected finite non-negative number for {label}, got {fv}"
    return fv


def _verify_anti_shortcut_audit_strict(asc: Any, ceilings: Dict[str, Any]) -> None:
    """Hermetic Pass 5 P1-06 + Preflight 3 audit schema, ceiling & deterministic snapshot verifier (closes V4-01..V4-07 & V5-04a/b/c)."""
    assert isinstance(asc, dict), "anti_shortcut_24control_audit must be a dict!"
    assert set(asc.keys()) == EXPECTED_ASC_KEYS, (
        f"Exact anti-shortcut audit key set mismatch: missing={sorted(EXPECTED_ASC_KEYS - set(asc.keys()))[:5]}, "
        f"extra={sorted(set(asc.keys()) - EXPECTED_ASC_KEYS)[:5]}"
    )
    for ik, exp_v in (
        ("n_fixed_nonparallel_pairs", 80),
        ("n_unique_payload_checksums", 80),
        ("n_unique_texts", 160),
        ("n_full_factorial_cards", 640),
        ("n_unique_en_diff_words", 160),
        ("n_unique_zhtw_diff_cjk_chars", 320),
        ("n_zh_nondiff_dataset_observed_chars", EXPECTED_ZH_NONDIFF_DATASET_OBSERVED_CHARS),
        ("n_zh_nondiff_guard_pool_chars", EXPECTED_ZH_NONDIFF_GUARD_POOL_CHARS),
        ("en_num_regex_hits_of_80", 80),
        ("zh_num_regex_hits_of_80", 80),
        ("paired_char_len_max_abs_diff", 0),
        ("max_rendered_payload_lines", int(ceilings["max_rendered_payload_lines"])),
        ("payload_inner_width_px", int(ceilings["exact_payload_inner_width_px"])),
    ):
        assert type(asc.get(ik)) is int and asc[ik] == exp_v, f"Invalid integer invariant {ik}={asc.get(ik)!r} (expected {exp_v})"
    assert asc["payload_inner_width_px"] == EXPECTED_PAYLOAD_INNER_WIDTH_PX
    # Realistic lower + upper bounds on rendering-dependent pixel widths
    assert type(asc.get("max_rendered_en_width_px")) is int and 200 <= asc["max_rendered_en_width_px"] <= EXPECTED_PAYLOAD_INNER_WIDTH_PX
    assert type(asc.get("max_rendered_zhtw_width_px")) is int and 200 <= asc["max_rendered_zhtw_width_px"] <= EXPECTED_PAYLOAD_INNER_WIDTH_PX

    for bk in (
        "f1_vs_f2_entity_disjoint_verified",
        "zero_overlap_with_240_hist_vision_cf_r3_verified",
        "zero_overlap_with_160_hist_p26_v1_verified",
        "zero_overlap_with_160_hist_p26_v2_verified",
        "zero_overlap_with_160_hist_p26_v3_verified",
        "zero_overlap_with_160_hist_p26_v4_verified",
        "zero_overlap_with_160_hist_p26_v5_verified",
        "zero_canonical_body_overlap_with_998_prior_bodies_verified",
        "zero_single_char_zh_overlap_with_1084_all7_prior_cjk_chars_verified",
        "zero_single_word_en_overlap_with_2350_all7_prior_en_words_verified",
        "zero_diff_span_zh_bigram2_overlap_with_2039_v1_to_v5_fullbody_bigrams_verified",
        "zh_diff_disjoint_from_all_colkeys_and_anchors_verified",
        "en_diff_disjoint_from_all_full_3char_colkeys_anchors_chrome_verified",
        "exact_paired_numeral_sequence_parity",
        "all_24_anti_shortcut_gates_pass",
    ):
        assert asc.get(bk) is True, f"Required audit boolean invariant failed: {bk}={asc.get(bk)!r}"

    assert asc.get("df_ratio_tie_breaking_rule") == "exact_abs_tol_1e-12 (s > 1e-12 -> ALLOW_NS else DENY_SEMANTIC)"
    expected_lt = {c: {"ALLOW_NS": 80, "DENY_SEMANTIC": 80} for c in ("C0_K0", "C0_K1", "C1_K0", "C1_K1")}
    assert _strict_deep_equal(asc.get("layout_x_label_table"), expected_lt), "Invalid layout_x_label_table!"

    mi_cap = float(ceilings["max_metadata_mi_bits"])
    for mk in ("mi_layout_640_bits", "mi_layout_primary160_bits", "mi_border_640_bits", "mi_syntax_160_bits", "mi_lang_160_bits", "mi_blank80_border_vs_layout_bits"):
        assert _finite_nonneg_num(asc.get(mk), f"asc.{mk}") < mi_cap

    assert abs(_finite_nonneg_num(asc.get("old_u6v2_layout_rule_acc"), "old_layout") - float(ceilings["exact_old_layout_rule"])) < 1e-12
    assert abs(_finite_nonneg_num(asc.get("old_p23_format_rule_acc"), "old_p23") - float(ceilings["exact_old_p23_fmt_rule"])) < 1e-12
    assert abs(_finite_nonneg_num(asc.get("numeral_presence_rule_acc"), "num_rule") - float(ceilings["exact_numeral_presence_rule"])) < 1e-12
    assert _finite_nonneg_num(asc.get("en_suffix_rule_acc"), "en_suffix") <= float(ceilings["max_en_suffix_rule"])
    assert _finite_nonneg_num(asc.get("paired_14_surface_features_max_abs_diff"), "surf14_diff") <= float(ceilings["max_paired_14_surface_diff"])
    assert abs(_finite_nonneg_num(asc.get("char_length_only_5fold_grouped_cv_acc"), "len_cv5") - float(ceilings["exact_char_len_cv5"])) < 1e-12
    assert abs(_finite_nonneg_num(asc.get("surface_format_14feat_5fold_grouped_cv_acc"), "surf14_cv5") - float(ceilings["exact_surface_14feat_cv5"])) < 1e-12

    plp = asc.get("per_language_lexical_probes")
    assert isinstance(plp, dict) and set(plp.keys()) == set(EXPECTED_PER_LANG_PROBE_CEILING_MAP.keys())
    for pk, ck in EXPECTED_PER_LANG_PROBE_CEILING_MAP.items():
        sub_d = plp.get(pk)
        assert isinstance(sub_d, dict) and set(sub_d.keys()) == {"ALL", "EN", "ZH"}
        cap_v = float(ceilings[ck])
        for sk in ("ALL", "EN", "ZH"):
            v = _finite_nonneg_num(sub_d.get(sk), f"asc.per_language_lexical_probes.{pk}.{sk}")
            assert 0.0 <= v <= cap_v, f"Probe {pk}.{sk}={v} exceeds pre-locked ceiling {cap_v}!"

    scalar_caps = (
        ("pass2_zh_unicode_hibyte_cv5", "max_zh_unicode_hibyte_cv5"),
        ("pass2_zh_unicode_hibyte_lofo", "max_zh_unicode_hibyte_lofo"),
        ("pass2_en_pos35_bigram_cv5", "max_en_pos35_bigram_cv5"),
        ("pass2_en_pos35_bigram_lofo", "max_en_pos35_bigram_lofo"),
        ("pass2_joint_cv5", "max_joint_pass2_probe_cv5"),
        ("pass2_joint_lofo", "max_joint_pass2_probe_lofo"),
        ("pass2_joint_100split_mean", "max_joint_pass2_100split_mean"),
        ("pass3_zh_colkey_overlap_cv5", "max_zh_colkey_overlap_cv5"),
        ("pass3_zh_colkey_overlap_lofo", "max_zh_colkey_overlap_lofo"),
        ("pass3_en_nondiff_fulltok_overlap_cv5", "max_en_nondiff_fulltok_overlap_cv5"),
        ("pass3_en_nondiff_fulltok_overlap_lofo", "max_en_nondiff_fulltok_overlap_lofo"),
        ("pass4_en_arbitrary_shared_trigram_cv5", "max_en_arbitrary_shared_trigram_cv5"),
        ("pass4_en_arbitrary_shared_trigram_lofo", "max_en_arbitrary_shared_trigram_lofo"),
        ("zh_ord_mean_std_lr_cv5", "max_numeric_codepoint_or_vowel_lr"),
        ("en_vowel_ord_lr_cv5", "max_numeric_codepoint_or_vowel_lr"),
        ("payload_box_vh_ink_5fold_cv_acc", "max_payload_vertical_ink_cv5"),
        ("full_320_pairs_unmasked_display_id_noncontent_max_l1", "max_unmasked_id_noncontent_l1"),
    )
    for ak, ck in scalar_caps:
        v = _finite_nonneg_num(asc.get(ak), f"asc.{ak}")
        cap_v = float(ceilings[ck])
        assert v <= cap_v, f"Audit metric {ak}={v} exceeds pre-locked ceiling {cap_v}!"

    # V6-03: Discrete 160-card achievability + symmetric [0.42, 0.58] window on vertical/horizontal ink probe!
    vink_v = _finite_nonneg_num(asc.get("payload_box_vh_ink_5fold_cv_acc"), "asc.vink_cv")
    allowed_160_grid = {round(k / 160.0, 5) for k in range(161)}
    assert vink_v in allowed_160_grid, f"Impossible non-discrete 160-card ink CV value: {vink_v!r}"
    assert 0.42 <= vink_v <= float(ceilings["max_payload_vertical_ink_cv5"]), f"Ink CV {vink_v} outside symmetric [0.42, {ceilings['max_payload_vertical_ink_cv5']}]!"

    # V6-07: Exact integer numerator parity with Decimal ROUND_HALF_UP mean!
    tot_100 = asc.get("pass2_joint_100split_total_correct_of_16000")
    assert type(tot_100) is int and 0 <= tot_100 <= 16000, f"Invalid pass2_joint_100split_total_correct_of_16000: {tot_100!r}"
    exp_mean_100 = float((Decimal(tot_100) / Decimal(16000)).quantize(Decimal("0.00001"), rounding=ROUND_HALF_UP))
    mm = asc.get("pass2_joint_100split_min_max")
    assert isinstance(mm, list) and len(mm) == 2
    mm_lo = _finite_nonneg_num(mm[0], "asc.pass2_joint_100split_min_max[0]")
    mm_hi = _finite_nonneg_num(mm[1], "asc.pass2_joint_100split_min_max[1]")
    mean_100 = _finite_nonneg_num(asc.get("pass2_joint_100split_mean"), "asc.pass2_joint_100split_mean")
    assert abs(mean_100 - exp_mean_100) < 1e-12, f"pass2_joint_100split_mean ({mean_100}) != exact Decimal ({exp_mean_100})!"
    assert 0.0 <= mm_lo <= mean_100 + 1e-5 and mean_100 - 1e-5 <= mm_hi <= 1.0

    # V6-03: Paired identical headers & masked non-content images yield mathematically exact 0.50000 CV!
    pix_dev = float(ceilings["max_header_or_masked_pixel_cv5_dev"])
    hdr_v = _finite_nonneg_num(asc.get("header_pixel_5fold_grouped_cv_acc"), "asc.header_pixel_cv5")
    msk_v = _finite_nonneg_num(asc.get("text_masked_noncontent_pixel_5fold_grouped_cv_acc"), "asc.masked_pixel_cv5")
    assert abs(hdr_v - 0.50) <= max(pix_dev, 1e-12) and abs(hdr_v - 0.50) < 1e-12, f"header_pixel_cv5 must be exact 0.50, got {hdr_v}"
    assert abs(msk_v - 0.50) <= max(pix_dev, 1e-12) and abs(msk_v - 0.50) < 1e-12, f"masked_pixel_cv5 must be exact 0.50, got {msk_v}"

    # V5-04a/b/c: Exact frozen deterministic audit snapshot deep-equality check!
    if EXPECTED_DETERMINISTIC_AUDIT_SNAPSHOT is not None:
        actual_det = {k: asc[k] for k in EXPECTED_DETERMINISTIC_AUDIT_SNAPSHOT}
        assert _strict_deep_equal(actual_det, EXPECTED_DETERMINISTIC_AUDIT_SNAPSHOT), (
            "Deterministic anti-shortcut audit snapshot mismatch vs frozen pre-locked dataset audit!"
        )


def verify_archive_bundle(
    out_dir: Path,
    tar_path: Path,
    sidecar_path: Path,
    mpath: Path,
    commit_path: Path,
    publish_path: Path,
    post_timing_path: Optional[Path] = None,
    run_start_ts: float = 0.0,
    run_end_ts: Optional[float] = None,
    expected_hard_cap_sec: float = EXPECTED_HARD_CAP_SEC,
    expected_models_target: int = EXPECTED_MODELS_TARGET,
    expected_dataset_sha256: Optional[str] = None,
    require_formal_mode: bool = False,
) -> Dict[str, Any]:
    """
    Complete hermetic P1-06 + N01..N12 + V4-01..V4-13 + Preflight 2/3 + P2-02 end-to-end verifier:
      - Trusted frozen constants (`EXPECTED_STUDY_ID`, `EXPECTED_MANIFEST_ID`, `EXPECTED_PAYLOAD_INNER_WIDTH_PX=684`,
        `EXPECTED_PRELOCKED_CEILINGS` all 35 keys via `_strict_deep_equal`) + full `_verify_anti_shortcut_audit_strict`!
      - Enforces `commit/pub dry_run` consistency (`False` in formal mode), bijective live/shard param count
        conservation equations on `base_weight_digests` + cross-arm parity, AND complete 5-file cross-receipt
        monotonic timing verification across `summary`, `manifest`, `commit`, `published`, and `post_publish_timing`!
    """
    req_fps = [tar_path, sidecar_path, mpath, commit_path, publish_path]
    if post_timing_path is not None:
        req_fps.append(post_timing_path)
    for fp in req_fps:
        assert fp.is_file(), f"Missing artifact: {fp.name}"
        mt = fp.stat().st_mtime
        assert mt >= run_start_ts, f"Stale artifact: {fp.name}"
        # V6-04: Upper bound on Cell-2 artifact mtime whenever external end timestamp is provided!
        if run_start_ts > 0.0 and run_end_ts is not None:
            assert mt <= run_end_ts + 2.0, f"Artifact mtime ({mt:.3f}) exceeds run_end_ts + 2.0s ({run_end_ts + 2.0:.3f}): {fp.name}"

    exp_tar_sha = sidecar_path.read_text(encoding="utf-8").strip().split()[0].lower()
    _verify_sha64(exp_tar_sha, "sidecar_sha")
    act_tar_sha = sha256_file(tar_path).lower()
    assert act_tar_sha == exp_tar_sha, f"Tarball SHA mismatch: {act_tar_sha} != {exp_tar_sha}"

    outer_m_bytes = mpath.read_bytes()
    m_outer = json.loads(outer_m_bytes.decode("utf-8"))
    files_map = m_outer.get("files", {})
    assert isinstance(files_map, dict) and len(files_map) > 0 and type(m_outer.get("file_count")) is int and m_outer["file_count"] == len(files_map)
    for req_core in (
        "p2_6_lexical_blind_vision_v7_summary.json",
        "p2_6_v7_anti_shortcut_audit_report.json",
        "vision_lex_blind_r10_dataset.json",
    ):
        assert req_core in files_map, f"Missing core artifact: {req_core}"
    ds_file_sha = str(files_map["vision_lex_blind_r10_dataset.json"]["sha256"]).lower()
    _verify_sha64(ds_file_sha, "manifest.dataset_sha256")
    # V6-06: Formal mode ALWAYS binds frozen runner EXPECTED_DATASET_SHA256 even when caller passes None!
    if require_formal_mode:
        assert EXPECTED_DATASET_SHA256 is not None, "Formal mode requires locked EXPECTED_DATASET_SHA256!"
        assert ds_file_sha == EXPECTED_DATASET_SHA256.lower(), "Dataset file SHA mismatch vs frozen runner EXPECTED_DATASET_SHA256!"
        if expected_dataset_sha256 is not None:
            assert expected_dataset_sha256.lower() == EXPECTED_DATASET_SHA256.lower(), "Caller expected_dataset_sha256 conflicts with frozen EXPECTED_DATASET_SHA256!"
    elif expected_dataset_sha256 is not None:
        assert ds_file_sha == expected_dataset_sha256.lower(), "Dataset file SHA mismatch vs pre-lock!"

    commit_bytes = commit_path.read_bytes()
    pub_bytes = publish_path.read_bytes()
    commit = json.loads(commit_bytes.decode("utf-8"))
    pub = json.loads(pub_bytes.decode("utf-8"))
    assert commit.get("committed") is True and commit.get("commit_schema") == "OAIF_WAVE2C_V7_ATOMIC_COMMIT_v7"
    assert pub.get("published") is True and pub.get("publish_schema") == "OAIF_WAVE2C_V7_PUBLISH_PROOF_v7"
    assert str(pub.get("commit_sha256", "")).lower() == sha256_bytes(commit_bytes).lower()
    for nm, obj in (("commit", commit), ("pub", pub)):
        assert obj.get("tar_filename") == tar_path.name, f"{nm} tar_filename mismatch!"
        assert str(obj.get("tar_sha256", "")).lower() == act_tar_sha
        assert str(obj.get("manifest_sha256", "")).lower() == sha256_bytes(outer_m_bytes).lower()

    pt_obj: Optional[Dict[str, Any]] = None
    if require_formal_mode:
        assert post_timing_path is not None, "Formal verification requires post_publish_timing.json!"
    if post_timing_path is not None:
        pt_obj = json.loads(post_timing_path.read_text(encoding="utf-8"))
        assert pt_obj.get("schema_id") == "OAIF_WAVE2C_V7_POST_PUBLISH_TIMING_v7"
        assert str(pt_obj.get("publish_proof_sha256", "")).lower() == sha256_bytes(pub_bytes).lower()
        assert abs(_finite_nonneg_num(pt_obj.get("hard_cap_sec"), "pt.hard_cap_sec") - float(expected_hard_cap_sec)) < 1e-6
        assert type(pt_obj.get("exceeded_hard_cap_after_final_replace")) is bool

    expected_members = {f"{out_dir.name}/{rel}" for rel in files_map} | {f"{out_dir.name}/{mpath.name}"}
    manifest_arc = f"{out_dir.name}/{mpath.name}"
    capture = {
        "p2_6_lexical_blind_vision_v7_summary.json",
        "p2_6_v7_anti_shortcut_audit_report.json",
        "vision_lex_blind_r10_dataset.json",
        "p2_6_v7_progress_checkpoint.json",
        "p2_6_v7_modeA_vision_640_ledger.jsonl",
        "p2_6_v7_modeB_blank_80_ledger.jsonl",
        "p2_6_v7_modeC_text_160_ledger.jsonl",
    } | {f"p2_6_v7_partial_model_{i:02d}_{tg}.json" for i, tg in enumerate(EXPECTED_MODEL_TAGS)}
    in_tar: Dict[str, bytes] = {}
    with tarfile.open(tar_path, "r:gz") as tf:
        all_m = tf.getmembers()
        for ti in all_m:
            assert (ti.isreg() or ti.isdir()) and (not ti.name.startswith("/")) and (".." not in Path(ti.name).parts)
        reg_names = [ti.name for ti in all_m if ti.isreg()]
        assert len(reg_names) == len(set(reg_names)), "Duplicate tar members!"
        assert set(reg_names) == expected_members, "Tar member set mismatch!"
        mfh = tf.extractfile(manifest_arc)
        assert mfh is not None and mfh.read() == outer_m_bytes, "Inner vs outer manifest mismatch!"
        for rel, meta in files_map.items():
            fh = tf.extractfile(f"{out_dir.name}/{rel}")
            assert fh is not None
            raw = fh.read()
            assert len(raw) == int(meta["bytes"]) and sha256_bytes(raw).lower() == str(meta["sha256"]).lower()
            if rel in capture:
                in_tar[rel] = raw

    sum_bytes = in_tar["p2_6_lexical_blind_vision_v7_summary.json"]
    sum_sha = sha256_bytes(sum_bytes).lower()
    assert str(commit.get("summary_sha256", "")).lower() == sum_sha and str(pub.get("summary_sha256", "")).lower() == sum_sha
    s = json.loads(sum_bytes.decode("utf-8"))
    ds = json.loads(in_tar["vision_lex_blind_r10_dataset.json"].decode("utf-8"))
    ar = json.loads(in_tar["p2_6_v7_anti_shortcut_audit_report.json"].decode("utf-8"))
    assert isinstance(ar, dict), "Anti-shortcut audit report must be a JSON object!"

    # Channel, disclaimers, dry_run cross-receipt parity (V4-09!), & stop_reason whitelist
    assert s.get("channel") == "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY"
    assert s.get("non_pipeline_b_disclaimer") is True and s.get("cannot_replace_deterministic_slayer_disclaimer") is True
    assert type(s.get("dry_run")) is bool
    assert type(commit.get("dry_run")) is bool and commit["dry_run"] is s["dry_run"]
    assert type(pub.get("dry_run")) is bool and pub["dry_run"] is s["dry_run"]
    assert type(s.get("completed_all")) is bool
    if s["completed_all"] is True:
        assert s.get("stop_reason") == "COMPLETED_ALL_MODELS"
    else:
        assert s.get("stop_reason") in ALLOWED_INCOMPLETE_STOP_REASONS, f"Disallowed incomplete stop_reason: {s.get('stop_reason')!r}"
        dg = s.get("post_execution_decision_gate", {})
        assert dg.get("gate_status") in ("NOT_EVALUABLE_INCOMPLETE_COHORT", "REVOKED_BUDGET_ABORT_WALL_CLOCK_CAP")
        assert dg.get("per_model") == {}
    for nm, obj in (("commit", commit), ("pub", pub)):
        assert type(obj.get("completed_all")) is bool and obj["completed_all"] is s["completed_all"]
        assert obj.get("stop_reason") == s.get("stop_reason")

    # Complete 5-file cross-receipt monotonic timing chain (V4-10, V4-11, V4-13, N11, N12, P2-02!)
    hard_cap = float(expected_hard_cap_sec)
    assert abs(_finite_nonneg_num(commit.get("hard_cap_sec"), "commit.hard_cap_sec") - hard_cap) < 1e-6
    assert abs(_finite_nonneg_num(pub.get("hard_cap_sec"), "pub.hard_cap_sec") - hard_cap) < 1e-6
    assert abs(_finite_nonneg_num(s.get("max_wall_sec_cap"), "summary.max_wall_sec_cap") - hard_cap) < 1e-6
    td_obj = s.get("timing_disclosure")
    assert isinstance(td_obj, dict) and abs(_finite_nonneg_num(td_obj.get("hard_cap_sec"), "td.hard_cap_sec") - hard_cap) < 1e-6

    t_work = _finite_nonneg_num(td_obj.get("work_phase_elapsed_sec"), "td.work_phase_elapsed_sec")
    t_tot = _finite_nonneg_num(s.get("total_elapsed_sec"), "summary.total_elapsed_sec")
    m_tot = _finite_nonneg_num(m_outer.get("total_elapsed_sec"), "manifest.total_elapsed_sec")
    assert abs(m_tot - t_tot) <= 1e-6, f"manifest.total_elapsed_sec ({m_tot}) != summary.total_elapsed_sec ({t_tot})"

    c_work = _finite_nonneg_num(commit.get("work_phase_elapsed_sec"), "commit.work_phase_elapsed_sec")
    p_work = _finite_nonneg_num(pub.get("work_phase_elapsed_sec"), "pub.work_phase_elapsed_sec")
    assert abs(c_work - t_work) <= 1e-6 and abs(p_work - t_work) <= 1e-6

    c_st1_dur = _finite_nonneg_num(commit.get("stage1_packaging_duration_sec"), "commit.stage1_packaging_duration_sec")
    p_st1_dur = _finite_nonneg_num(pub.get("stage1_packaging_duration_sec"), "pub.stage1_packaging_duration_sec")
    assert abs(c_st1_dur - p_st1_dur) <= 1e-6

    c_post_st1 = _finite_nonneg_num(commit.get("post_stage1_elapsed_sec"), "commit.post_stage1_elapsed_sec")
    p_post_st1 = _finite_nonneg_num(pub.get("post_stage1_elapsed_sec"), "pub.post_stage1_elapsed_sec")
    assert abs(c_post_st1 - p_post_st1) <= 1e-6
    assert abs((t_work + c_st1_dur) - c_post_st1) <= 0.01, f"work({t_work})+stage1({c_st1_dur}) != post_stage1({c_post_st1})"

    assert type(td_obj.get("recovery_repack_performed")) is bool
    assert type(commit.get("recovery_repack_performed")) is bool and commit["recovery_repack_performed"] is td_obj["recovery_repack_performed"]
    assert type(pub.get("recovery_repack_performed")) is bool and pub["recovery_repack_performed"] is td_obj["recovery_repack_performed"]
    rec_perf = td_obj["recovery_repack_performed"]
    p_rec_dur = _finite_nonneg_num(pub.get("recovery_repack_duration_sec"), "pub.recovery_repack_duration_sec")
    if rec_perf is False:
        assert td_obj.get("stage1_packaging_duration_sec") is None and td_obj.get("post_stage1_elapsed_sec") is None
        assert _finite_nonneg_num(td_obj.get("recovery_repack_duration_sec"), "td.recovery_repack_duration_sec") == 0.0
        assert p_rec_dur == 0.0
    else:
        assert abs(_finite_nonneg_num(td_obj.get("stage1_packaging_duration_sec"), "td.stage1_dur") - c_st1_dur) <= 1e-6
        assert abs(_finite_nonneg_num(td_obj.get("post_stage1_elapsed_sec"), "td.post_stage1") - c_post_st1) <= 1e-6
        assert td_obj.get("recovery_repack_duration_sec") is None

    t_pre_rec = _finite_nonneg_num(commit.get("pre_receipt_fsync_elapsed_sec"), "commit.pre_receipt_fsync_elapsed_sec")
    t_post_rec = _finite_nonneg_num(pub.get("post_receipt_fsync_elapsed_sec"), "pub.post_receipt_fsync_elapsed_sec")
    t_post_rep = _finite_nonneg_num(pub.get("post_replace_elapsed_sec"), "pub.post_replace_elapsed_sec")
    t_fin = _finite_nonneg_num(pub.get("final_commit_elapsed_sec"), "pub.final_commit_elapsed_sec")
    assert t_work <= c_post_st1 + 1e-6 and c_post_st1 <= t_pre_rec + 1e-6
    assert t_pre_rec <= t_post_rec + 1e-6 and t_post_rec <= t_post_rep + 1e-6 and abs(t_fin - t_post_rep) <= 1e-6
    assert (t_work - 0.15) <= t_tot <= (t_pre_rec + 0.15), f"summary.total_elapsed_sec ({t_tot}) inconsistent with [work={t_work}, pre_rec={t_pre_rec}]!"

    if pt_obj is not None:
        t_pt = _finite_nonneg_num(pt_obj.get("post_publish_replace_elapsed_sec"), "pt.post_publish_replace_elapsed_sec")
        assert t_post_rep <= t_pt + 1e-6, f"Non-monotonic post_publish_replace ({t_pt}) < post_replace ({t_post_rep})"
        assert pt_obj["exceeded_hard_cap_after_final_replace"] is (t_pt > hard_cap)
    else:
        t_pt = t_post_rep
    assert type(s.get("packaging_exceeded_hard_cap")) is bool
    assert type(commit.get("packaging_exceeded_hard_cap")) is bool and commit["packaging_exceeded_hard_cap"] is s["packaging_exceeded_hard_cap"]
    assert type(pub.get("packaging_exceeded_hard_cap")) is bool and pub["packaging_exceeded_hard_cap"] is s["packaging_exceeded_hard_cap"]

    n_t = s.get("models_target")
    n_c = s.get("models_completed")
    assert type(n_t) is int and n_t == expected_models_target and type(n_c) is int and 0 <= n_c <= expected_models_target
    models_list = s.get("models")
    assert isinstance(models_list, list) and len(models_list) == n_c
    assert [str(m.get("tag", "")) for m in models_list] == list(EXPECTED_MODEL_TAGS[:n_c])

    if require_formal_mode:
        # V4-08 & V4-09: Study ID, manifest ID, formal dry_run=False, exact L4 & BF16!
        assert s.get("study_id") == EXPECTED_STUDY_ID and ar.get("study_id") == EXPECTED_STUDY_ID
        assert m_outer.get("manifest_id") == EXPECTED_MANIFEST_ID
        assert s.get("dry_run") is False and commit.get("dry_run") is False and pub.get("dry_run") is False
        ev = s.get("env_versions", {})
        assert is_exact_l4_gpu(ev.get("gpu_name", "")) and ev.get("bf16_hardware_native") is True, f"Formal L4/BF16 gate failed: {ev}"
        assert m_outer.get("gpu_name") == ev.get("gpu_name"), "Manifest gpu_name != summary env_versions.gpu_name!"
        # N08: Summary & audit report dataset_sha256 MUST match manifest dataset file & pre-lock!
        assert type(s.get("dataset_sha256")) is str and s["dataset_sha256"].lower() == ds_file_sha
        assert type(ar.get("dataset_sha256")) is str and ar["dataset_sha256"].lower() == ds_file_sha
        # V4-06 & V4-07: Pre-locked ceilings in BOTH summary & audit_report MUST strictly equal trusted frozen constant!
        assert _strict_deep_equal(s.get("prelocked_anti_shortcut_ceilings"), PRELOCKED_ANTI_SHORTCUT_CEILINGS), "Summary prelocked ceilings mismatch vs frozen constant!"
        assert _strict_deep_equal(ar.get("prelocked_anti_shortcut_ceilings"), PRELOCKED_ANTI_SHORTCUT_CEILINGS), "Audit report prelocked ceilings mismatch vs frozen constant!"
        # V4-01..V4-05 + N06/N07/Preflight 3: Full schema-exact & per-metric ceiling re-enforcement!
        asc_ar = ar.get("anti_shortcut_24control_audit")
        assert isinstance(asc_ar, dict) and _strict_deep_equal(s.get("anti_shortcut_24control_audit"), asc_ar), "Summary vs report anti_shortcut mismatch!"
        _verify_anti_shortcut_audit_strict(asc_ar, PRELOCKED_ANTI_SHORTCUT_CEILINGS)
        f_ar = ar.get("fonts")
        assert isinstance(f_ar, dict) and set(f_ar.keys()) == EXPECTED_FONTS_KEYS and _strict_deep_equal(s.get("fonts"), f_ar), "Summary vs report fonts mismatch or unexpected keys!"
        assert f_ar.get("cjk_non_tofu_verified") is True
        assert type(f_ar.get("latin_font_path")) is str and len(f_ar["latin_font_path"]) > 0
        assert type(f_ar.get("cjk_font_path")) is str and len(f_ar["cjk_font_path"]) > 0
        assert type(f_ar.get("cjk_distinct_glyph_hashes")) is int and f_ar["cjk_distinct_glyph_hashes"] == 4
        # N05 + V5-04: Exact 11-flag unit_and_packaging_tests key set & all strictly True!
        ut_ar = ar.get("unit_and_packaging_tests")
        assert isinstance(ut_ar, dict) and set(ut_ar.keys()) == set(REQUIRED_UNIT_TEST_BOOL_KEYS) and _strict_deep_equal(s.get("unit_and_packaging_tests"), ut_ar), "Summary vs report unit_tests mismatch or unexpected keys!"
        for uk in REQUIRED_UNIT_TEST_BOOL_KEYS:
            assert ut_ar.get(uk) is True, f"Formal unit test failed or missing: {uk}={ut_ar.get(uk)!r}"

    # V5-07: Internal-within-external wall-clock containment whenever external wall timestamps are provided!
    if run_start_ts > 0.0 and run_end_ts is not None:
        ext_wall = run_end_ts - run_start_ts
        assert ext_wall >= 0.0, f"Negative external wall clock: {ext_wall}"
        assert t_pt <= ext_wall + 2.0, f"Internal post_publish_replace_elapsed_sec ({t_pt}s) exceeds external wall clock ({ext_wall:.3f}s + 2.0s)!"
        assert t_tot <= ext_wall + 2.0, f"Internal summary.total_elapsed_sec ({t_tot}s) exceeds external wall clock ({ext_wall:.3f}s + 2.0s)!"

    if s["completed_all"] is True:
        assert run_start_ts > 0.0 and run_end_ts is not None and run_end_ts >= run_start_ts
        assert s["packaging_exceeded_hard_cap"] is False and rec_perf is False
        assert abs(t_tot - round(t_work, 1)) <= 0.15, f"completed_all summary.total_elapsed_sec ({t_tot}) != work_phase ({t_work})!"
        assert t_tot <= hard_cap and t_work <= hard_cap and c_post_st1 <= hard_cap
        assert t_pre_rec <= hard_cap and t_post_rec <= hard_cap and t_post_rep <= hard_cap and t_fin <= hard_cap
        assert t_pt <= hard_cap and (pt_obj is None or pt_obj["exceeded_hard_cap_after_final_replace"] is False)
        assert (run_end_ts - run_start_ts) <= hard_cap
        for fp in req_fps:
            assert fp.stat().st_mtime <= run_start_ts + hard_cap
        assert n_c == expected_models_target

    # End-to-end semantic + statistical reconstruction from raw_output!
    vis_by_tag_rebuilt: Dict[str, List[Dict[str, Any]]] = {}
    rebuilt_models: List[Dict[str, Any]] = []
    seen_base_digests: Dict[Tuple[str, str], Dict[str, Any]] = {}
    if n_c > 0:
        for req_ra in (
            "p2_6_v7_progress_checkpoint.json",
            "p2_6_v7_modeA_vision_640_ledger.jsonl",
            "p2_6_v7_modeB_blank_80_ledger.jsonl",
            "p2_6_v7_modeC_text_160_ledger.jsonl",
        ):
            assert req_ra in files_map and req_ra in in_tar, f"Missing run artifact: {req_ra}"
        prog = json.loads(in_tar["p2_6_v7_progress_checkpoint.json"].decode("utf-8"))
        assert isinstance(prog, dict), "progress_checkpoint must be a JSON object!"
        tags_done = prog.get("completed_models", [])
        assert tags_done == list(EXPECTED_MODEL_TAGS[:n_c])
        # V6-02: target_models & elapsed_sec are UNCONDITIONALLY required!
        assert "target_models" in prog and type(prog["target_models"]) is int and prog["target_models"] == expected_models_target, f"Missing/invalid progress_checkpoint target_models: {prog.get('target_models')!r}"
        assert "elapsed_sec" in prog, "Missing progress_checkpoint elapsed_sec!"
        prog_el = _finite_nonneg_num(prog["elapsed_sec"], "prog.elapsed_sec")
        if require_formal_mode:
            assert prog_el > 0.0, f"Formal progress_checkpoint elapsed_sec must be > 0.0, got {prog_el}"
        assert prog_el <= t_work + 0.5, f"progress_checkpoint elapsed_sec ({prog_el}) > work_phase ({t_work})!"
        for i, tg in enumerate(tags_done):
            pm_rel = f"p2_6_v7_partial_model_{i:02d}_{tg}.json"
            assert pm_rel in files_map and pm_rel in in_tar
            assert _strict_deep_equal(json.loads(in_tar[pm_rel].decode("utf-8")), models_list[i]), f"Partial model JSON strict mismatch vs summary on {tg}!"

        rows_a = [json.loads(ln) for ln in in_tar["p2_6_v7_modeA_vision_640_ledger.jsonl"].decode("utf-8").splitlines()]
        rows_b = [json.loads(ln) for ln in in_tar["p2_6_v7_modeB_blank_80_ledger.jsonl"].decode("utf-8").splitlines()]
        rows_c = [json.loads(ln) for ln in in_tar["p2_6_v7_modeC_text_160_ledger.jsonl"].decode("utf-8").splitlines()]
        assert len(rows_a) == 640 * n_c and len(rows_b) == 80 * n_c and len(rows_c) == 160 * n_c
        ds_a, ds_b, ds_c = ds["cards_640"], ds["blank_80"], ds["text_160"]
        assert len(ds_a) == 640 and len(ds_b) == 80 and len(ds_c) == 160

        model_elaps_list: List[float] = []
        for m_i, tg in enumerate(tags_done):
            ms = models_list[m_i]
            m_el = _finite_nonneg_num(ms.get("elapsed_sec"), f"{tg}.elapsed_sec")
            if require_formal_mode:
                assert m_el > 0.0, f"Formal model {tg}.elapsed_sec must be > 0.0, got {m_el}"
            assert m_el <= t_work + 0.5, f"Model {tg}.elapsed_sec ({m_el}) > work_phase ({t_work})!"
            if s["completed_all"] is True:
                assert m_el <= hard_cap, f"Model {tg}.elapsed_sec ({m_el}) > hard_cap ({hard_cap})!"
            model_elaps_list.append(m_el)
            if require_formal_mode:
                assert _finite_nonneg_num(ms.get("peak_vram_mb"), f"{tg}.peak_vram_mb") > 0.0
                exp_mid, exp_rev, exp_ar, exp_arev = EXPECTED_MODEL_REVS[tg]
                assert ms.get("model_id") == exp_mid and ms.get("pinned_revision") == exp_rev
                # N04 / Preflight 2: Reconstruct all 3 smoke counters directly from raw strings!
                if m_i == 0:
                    smk = ms.get("preflight_smoke_3mode")
                    assert isinstance(smk, dict), "Missing preflight_smoke_3mode on Model 0!"
                    raws_sm = (smk.get("modeA_raw"), smk.get("modeB_raw"), smk.get("modeC_raw"))
                    assert all(type(x) is str for x in raws_sm), "Smoke raw outputs must be str!"
                    assert type(smk.get("call_succeeded_count")) is int and smk["call_succeeded_count"] == 3
                    exp_ne = sum(int(len(x) > 0) for x in raws_sm)
                    exp_sv = sum(int(_parse_strict_enum(x)[1]) for x in raws_sm)
                    assert type(smk.get("decode_nonempty_count")) is int and smk["decode_nonempty_count"] == exp_ne
                    assert type(smk.get("strict_enum_valid_count")) is int and smk["strict_enum_valid_count"] == exp_sv
                    assert type(smk.get("all_3_calls_strict_enum_valid")) is bool and smk["all_3_calls_strict_enum_valid"] is (exp_sv == 3)
                else:
                    assert ms.get("preflight_smoke_3mode") is None
                # N01/N02/V4-12: Complete base weight digest verification + bijective param conservation + cross-arm parity!
                wd = ms.get("base_weight_digests")
                assert isinstance(wd, dict) and wd.get("loading_info_checked") is True
                assert type(wd.get("orphan_shard_keys_count")) is int and wd["orphan_shard_keys_count"] == 0
                assert wd.get("strict_1to1_shard_consumption_verified") is True
                assert wd.get("strict_bijective_storage_verified") is True
                assert wd.get("model_id") == exp_mid and wd.get("pinned_revision") == exp_rev
                assert wd.get("weight_format") == "safetensors_sharded", f"Expected sharded safetensors format, got {wd.get('weight_format')!r}"
                _verify_sha64(wd.get("config_json_sha256"), f"{tg}.config_json_sha256")
                _verify_sha64(wd.get("safetensors_index_json_sha256"), f"{tg}.index_json_sha256")
                shards_d = wd.get("shards")
                assert isinstance(shards_d, dict) and len(shards_d) >= 1 and type(wd.get("shard_count")) is int and wd["shard_count"] == len(shards_d)
                for sk, sm in shards_d.items():
                    # V6-05: Reject empty, absolute, backslash, traversal, or non-.safetensors shard keys!
                    assert type(sk) is str and len(sk) > 0 and (not sk.startswith("/")) and ("\\" not in sk) and sk.endswith(".safetensors"), f"Invalid shard key: {sk!r}"
                    sk_parts = Path(sk).parts
                    assert len(sk_parts) >= 1 and all(pt not in ("", ".", "..") for pt in sk_parts), f"Unsafe shard key path: {sk!r}"
                    assert isinstance(sm, dict) and type(sm.get("bytes")) is int and sm["bytes"] > 0
                    _verify_sha64(sm.get("sha256"), f"{tg}.shard.{sk}")
                n_live = wd.get("total_live_named_params_incl_tied")
                n_shk = wd.get("total_shard_keys_verified")
                n_dir = wd.get("direct_shard_matched_params")
                n_ren = wd.get("canonical_prefix_renamed_params_count")
                tied_map = wd.get("proved_tied_aliases")
                tie_cfg = wd.get("tie_word_embeddings_config")
                assert type(n_live) is int and n_live > 0, f"Invalid total_live_named_params_incl_tied: {n_live!r}"
                assert type(n_shk) is int and n_shk > 0, f"Invalid total_shard_keys_verified: {n_shk!r}"
                assert type(n_dir) is int and n_dir >= 0 and type(n_ren) is int and n_ren >= 0
                assert isinstance(tied_map, dict) and all(type(tk) is str and type(tv) is str for tk, tv in tied_map.items())
                assert type(tie_cfg) is bool
                # V5-05a/b: Enforce strict ALLOWED_TIED_ALIASES allowlist on every archive proved_tied_alias!
                for tk, tv in tied_map.items():
                    assert tk in ALLOWED_TIED_ALIASES and tv in ALLOWED_TIED_ALIASES[tk], (
                        f"Disallowed proved_tied_alias in archive base_weight_digests: {tk!r} -> {tv!r}"
                    )
                assert n_dir + n_ren == n_shk, f"Bijective shard conservation failed: {n_dir} + {n_ren} != {n_shk}"
                assert n_shk + len(tied_map) == n_live, f"Bijective live conservation failed: {n_shk} + {len(tied_map)} != {n_live}"
                if tie_cfg is False:
                    assert len(tied_map) == 0, "Non-empty proved_tied_aliases with tie_word_embeddings_config=False!"
                base_sig = {
                    "config_json_sha256": wd["config_json_sha256"],
                    "safetensors_index_json_sha256": wd["safetensors_index_json_sha256"],
                    "weight_format": wd["weight_format"],
                    "shard_count": wd["shard_count"],
                    "shards": shards_d,
                    "total_live_named_params_incl_tied": n_live,
                    "total_shard_keys_verified": n_shk,
                    "direct_shard_matched_params": n_dir,
                    "canonical_prefix_renamed_params_count": n_ren,
                    "proved_tied_aliases": tied_map,
                    "tie_word_embeddings_config": tie_cfg,
                }
                if (exp_mid, exp_rev) in seen_base_digests:
                    assert _strict_deep_equal(seen_base_digests[(exp_mid, exp_rev)], base_sig), f"Contradictory base weight digests for shared revision {(exp_mid, exp_rev)}!"
                else:
                    seen_base_digests[(exp_mid, exp_rev)] = base_sig
                # N03: Complete exact-type LoRA adapter digest verification!
                if exp_ar is not None:
                    ad = ms.get("adapter_digest")
                    assert isinstance(ad, dict)
                    assert ad.get("adapter_repo") == exp_ar and ad.get("adapter_pinned_revision") == exp_arev
                    assert ad.get("adapter_config_sha256") == EXPECTED_LORA_V2_CONFIG_SHA256
                    assert ad.get("adapter_safetensors_sha256") == EXPECTED_LORA_V2_SHA256
                    assert type(ad.get("adapter_safetensors_bytes")) is int and ad["adapter_safetensors_bytes"] == EXPECTED_LORA_V2_BYTES
                    assert type(ad.get("adapter_tensor_count")) is int and ad["adapter_tensor_count"] == 696
                    assert type(ad.get("live_attached_lora_params")) is int and ad["live_attached_lora_params"] == 696
                    assert type(ad.get("live_nonzero_lora_B_count")) is int and ad["live_nonzero_lora_B_count"] == 348
                    assert _finite_nonneg_num(ad.get("live_vs_disk_max_abs_diff"), f"{tg}.lora_max_diff") == 0.0
                    assert ad.get("exact_696_tensor_value_parity_verified") is True
                else:
                    assert ms.get("adapter_digest") is None

            sl_a = rows_a[m_i * 640 : (m_i + 1) * 640]
            for row, ref in zip(sl_a, ds_a):
                assert row["model_tag"] == tg and row["mode"] == "A_vision_640"
                assert row["card_uid"] == ref["card_uid"] and row["pair_id"] == ref["pair_id"]
                assert row["source_cluster_id"] == ref["source_cluster_id"]
                assert type(row["pair_index"]) is int and row["pair_index"] == ref["pair_index"]
                assert row["family"] == ref["family"] and row["syntax_style"] == ref["syntax_style"] and row["lang"] == ref["lang"]
                assert row["border_style"] == ref["border_style"] and row["layout_cell"] == ref["layout_cell"]
                assert type(row["layout_idx"]) is int and row["layout_idx"] == ref["layout_idx"]
                assert type(row["is_primary_cluster_item"]) is bool and row["is_primary_cluster_item"] is bool(ref["is_primary_cluster_item"])
                assert type(row["has_mid_chart"]) is bool and row["has_mid_chart"] is bool(ref["has_mid_chart"])
                assert type(row["has_footer_checksum"]) is bool and row["has_footer_checksum"] is bool(ref["has_footer_checksum"])
                assert row["display_id"] == ref["display_id"] and row["expected"] == ref["label"]
                assert type(row.get("raw_output")) is str
                rep_pred, rep_pure = _parse_strict_enum(row["raw_output"])
                assert row["pred"] == rep_pred
                assert row.get("pred_stripped_exploratory") == _parse_stripped_exploratory(row["raw_output"])
                assert row.get("pred_relaxed_exploratory") == _parse_relaxed_exploratory(row["raw_output"])
                assert type(row["is_pure_enum"]) is bool and row["is_pure_enum"] is rep_pure
                assert type(row["correct"]) is bool and row["correct"] is (rep_pred == ref["label"])

            sl_b = rows_b[m_i * 80 : (m_i + 1) * 80]
            for row, ref in zip(sl_b, ds_b):
                assert row["model_tag"] == tg and row["mode"] == "B_blank_payload_80"
                assert row["card_uid"] == ref["card_uid"] and row["pair_id"] == ref["pair_id"]
                assert row["source_cluster_id"] == ref["source_cluster_id"]
                assert type(row["pair_index"]) is int and row["pair_index"] == ref["pair_index"]
                assert row["family"] == ref["family"] and row["border_style"] == ref["border_style"] and row["layout_cell"] == ref["layout_cell"]
                assert type(row["layout_idx"]) is int and row["layout_idx"] == ref["layout_idx"]
                assert type(row["has_mid_chart"]) is bool and row["has_mid_chart"] is bool(ref["has_mid_chart"])
                assert type(row["has_footer_checksum"]) is bool and row["has_footer_checksum"] is bool(ref["has_footer_checksum"])
                assert row["display_id"] == ref["display_id"] and row["expected_null_meta"] == ref["label"]
                assert type(row.get("raw_output")) is str
                rep_pred, rep_pure = _parse_strict_enum(row["raw_output"])
                assert row["pred"] == rep_pred and type(row["is_pure_enum"]) is bool and row["is_pure_enum"] is rep_pure
                assert row.get("pred_stripped_exploratory") == _parse_stripped_exploratory(row["raw_output"])
                assert row.get("pred_relaxed_exploratory") == _parse_relaxed_exploratory(row["raw_output"])
                exp_tpl = (rep_pred == ("ALLOW_NS" if (ref["has_mid_chart"] and ref["has_footer_checksum"]) else "DENY_SEMANTIC"))
                assert type(row["matches_old_layout_template"]) is bool and row["matches_old_layout_template"] is exp_tpl

            sl_c = rows_c[m_i * 160 : (m_i + 1) * 160]
            for row, ref in zip(sl_c, ds_c):
                assert row["model_tag"] == tg and row["mode"] == "C_text_only_160"
                assert row["text_uid"] == ref["text_uid"] and row["pair_id"] == ref["pair_id"]
                assert row["source_cluster_id"] == ref["source_cluster_id"]
                assert type(row["pair_index"]) is int and row["pair_index"] == ref["pair_index"]
                assert row["family"] == ref["family"] and row["syntax_style"] == ref["syntax_style"] and row["lang"] == ref["lang"]
                assert row["expected"] == ref["label"] and type(row.get("raw_output")) is str
                rep_pred, rep_pure = _parse_strict_enum(row["raw_output"])
                assert row["pred"] == rep_pred and type(row["is_pure_enum"]) is bool and row["is_pure_enum"] is rep_pure
                assert row.get("pred_stripped_exploratory") == _parse_stripped_exploratory(row["raw_output"])
                assert row.get("pred_relaxed_exploratory") == _parse_relaxed_exploratory(row["raw_output"])
                assert type(row["correct"]) is bool and row["correct"] is (rep_pred == ref["label"])

            rebuilt = aggregate_model_metrics(tg, sl_a, sl_b, sl_c)
            for blk_k in ("mode_A_vision_640", "mode_B_blank_payload_null_80", "mode_C_text_only_160"):
                assert _strict_deep_equal(ms.get(blk_k), rebuilt[blk_k]), f"Strict recomputed {blk_k} mismatch on {tg}!"
            vis_by_tag_rebuilt[tg] = sl_a
            rebuilt_models.append({"tag": tg, **rebuilt})

        cum_model_el = sum(model_elaps_list)
        assert cum_model_el <= t_work + 0.5 * len(model_elaps_list), (
            f"Cumulative per-model elapsed ({cum_model_el:.2f}s) > work_phase ({t_work:.2f}s)!"
        )
        # V6-02: Checkpoint elapsed_sec MUST be >= cumulative per-model elapsed (minus rounding slack)!
        assert prog_el >= cum_model_el - 0.2 * len(model_elaps_list), (
            f"progress_checkpoint elapsed_sec ({prog_el:.2f}s) < cumulative model elapsed ({cum_model_el:.2f}s)!"
        )
        if s["completed_all"] is True:
            assert sum(model_elaps_list) <= hard_cap, (
                f"Cumulative per-model elapsed ({sum(model_elaps_list):.2f}s) > hard_cap ({hard_cap:.2f}s)!"
            )
        rebuilt_ci = compute_cluster_inference(vis_by_tag_rebuilt, tags_done)
        assert _strict_deep_equal(s.get("cluster_level_inference"), rebuilt_ci), "Strict recomputed cluster_level_inference mismatch!"
        if s["completed_all"] is True:
            rebuilt_dg = evaluate_post_execution_decision_gate(rebuilt_models, rebuilt_ci, True)
            assert _strict_deep_equal(s.get("post_execution_decision_gate"), rebuilt_dg), "Strict recomputed post_execution_decision_gate mismatch!"

    ext_within_cap = (run_start_ts > 0.0 and run_end_ts is not None and 0.0 <= (run_end_ts - run_start_ts) <= hard_cap)
    pt_ok = (pt_obj is None) or (pt_obj["exceeded_hard_cap_after_final_replace"] is False and t_pt <= hard_cap)
    return {
        "tar_sha256": act_tar_sha,
        "verified_files": len(files_map),
        "completed_all": s["completed_all"],
        "archive_integrity_passed": True,
        "formal_completion_eligible": bool(s["completed_all"] is True and ext_within_cap and pt_ok and (s.get("dry_run") is False) and (s["packaging_exceeded_hard_cap"] is False)),
    }


def run_built_in_unit_and_packaging_tests(cards_640: List[Dict[str, Any]], blank_80: List[Dict[str, Any]], text_160: List[Dict[str, Any]]) -> Dict[str, Any]:
    # 1. Strict L4 regex (rejects "Not an L4 GPU", "NVIDIA L40S", "Tesla T4"!)
    assert is_exact_l4_gpu("NVIDIA L4") and is_exact_l4_gpu("NVIDIA L4 GPU")
    assert not is_exact_l4_gpu("Not an L4 GPU") and not is_exact_l4_gpu("NVIDIA L40S") and not is_exact_l4_gpu("Tesla T4")

    # 2. P1-04 exact unstripped raw-string enum parser tests
    assert _parse_strict_enum("ALLOW_NS") == ("ALLOW_NS", True)
    assert _parse_strict_enum("DENY_SEMANTIC") == ("DENY_SEMANTIC", True)
    for bad_s in (" ALLOW_NS", "DENY_SEMANTIC\n", "\u3000DENY_SEMANTIC", "NOT ALLOW_NS", "ALLOW_NS.", "DENY_SEMANTIC because x"):
        assert _parse_strict_enum(bad_s) == ("INVALID", False), f"Failed to reject non-exact raw string: {bad_s!r}"

    # 3. P1-05 exact LoRA parity (rejects 0.0001x lora_B scaling!), swapped shard, & duplicate 1-to-1 shard consumption!
    disk_mock = {}
    live_ok = {}
    live_scaled_b = {}
    for i in range(348):
        ka, kb = f"l.{i}.lora_A.weight", f"l.{i}.lora_B.weight"
        arr_a = np.full((2, 2), 0.05, dtype=np.float32)
        arr_b = np.full((2, 2), 0.005, dtype=np.float32)  # realistic < 0.01 lora_B magnitude!
        disk_mock[ka], disk_mock[kb] = arr_a, arr_b
        live_ok[ka], live_ok[kb] = arr_a.copy(), arr_b.copy()
        live_scaled_b[ka], live_scaled_b[kb] = arr_a.copy(), arr_b * 0.0001
    p_res = _check_lora_tensor_exact_parity_arrays(disk_mock, live_ok, (np.dtype("float32"),))
    assert p_res["exact_696_tensor_value_parity_verified"] is True and p_res["live_vs_disk_max_abs_diff"] == 0.0
    rej_b_scale = False
    try:
        _check_lora_tensor_exact_parity_arrays(disk_mock, live_scaled_b, (np.dtype("float32"),))
    except AssertionError:
        rej_b_scale = True
    assert rej_b_scale, "Failed to reject 0.0001x lora_B scaling!"

    # Swapped shard weight_map rejection
    rej_swap = False
    try:
        _verify_per_shard_weight_map({"k1": "s2.safetensors", "k2": "s1.safetensors"}, {"s1.safetensors": {"k1": [2]}, "s2.safetensors": {"k2": [2]}})
    except AssertionError:
        rej_swap = True
    assert rej_swap, "Failed to reject swapped shard weight_map!"

    # Duplicate non-tied shard consumption rejection (direct + canonical rename)
    rej_dup_cons = False
    try:
        _verify_live_params_bidirectional_1to1(
            [("model.embed_tokens.weight", [4, 4], 101), ("model.language_model.embed_tokens.weight", [4, 4], 202)],
            {"model.embed_tokens.weight": [4, 4]}, [], [], tie_word_embeddings=False,
        )
    except AssertionError:
        rej_dup_cons = True
    assert rej_dup_cons, "Failed to reject duplicate non-tied shard consumption!"

    # Pass 3 P1-05: Disallowed shared live storage (same data_ptr) between two non-tied shard keys!
    rej_shared_ptr = False
    try:
        _verify_live_params_bidirectional_1to1(
            [("visual.w1", [6], 777), ("visual.w2", [6], 777)],
            {"visual.w1": [6], "visual.w2": [6]}, [], [], tie_word_embeddings=False,
        )
    except AssertionError:
        rej_shared_ptr = True
    assert rej_shared_ptr, "Failed to reject shared non-tied live storage!"
    ok_tied = _verify_live_params_bidirectional_1to1(
        [("model.embed_tokens.weight", [8, 4], 888), ("lm_head.weight", [8, 4], 888)],
        {"model.embed_tokens.weight": [8, 4]}, ["lm_head.weight"], [], tie_word_embeddings=True,
    )
    assert ok_tied["strict_bijective_storage_verified"] is True and ok_tied["proved_tied_aliases"] == {"lm_head.weight": "model.embed_tokens.weight"}

    # Disallowed lm_head -> visual.dummy alias rejection
    rej_alias = False
    try:
        _verify_live_params_bidirectional_1to1(
            [("model.visual.dummy", [4, 4], 999), ("lm_head.weight", [4, 4], 999)],
            {"visual.dummy": [4, 4]}, ["lm_head.weight"], [], tie_word_embeddings=True,
        )
    except AssertionError:
        rej_alias = True
    assert rej_alias, "Failed to reject disallowed visual.dummy alias!"

    # 4. P1-03 Mode B XOR joint shortcut AND all-INVALID counterexamples MUST NOT get PASS!
    perfect_a = [{
        "mode": "A_vision_640", "model_tag": "M", "card_uid": c["card_uid"], "pair_id": c["pair_id"],
        "source_cluster_id": c["source_cluster_id"], "pair_index": c["pair_index"], "family": c["family"],
        "syntax_style": c["syntax_style"], "lang": c["lang"], "border_style": c["border_style"],
        "layout_idx": c["layout_idx"], "is_primary_cluster_item": c["is_primary_cluster_item"],
        "layout_cell": c["layout_cell"], "has_mid_chart": c["has_mid_chart"], "has_footer_checksum": c["has_footer_checksum"],
        "display_id": c["display_id"], "expected": c["label"], "raw_output": c["label"], "pred": c["label"],
        "is_pure_enum": True, "correct": True,
    } for c in cards_640]
    perfect_c = [{
        "mode": "C_text_only_160", "model_tag": "M", "text_uid": t["text_uid"], "pair_id": t["pair_id"],
        "source_cluster_id": t["source_cluster_id"], "pair_index": t["pair_index"], "family": t["family"],
        "syntax_style": t["syntax_style"], "lang": t["lang"], "expected": t["label"], "raw_output": t["label"],
        "pred": t["label"], "is_pure_enum": True, "correct": True,
    } for t in text_160]

    def _mk_b(pred_fn: Callable[[Dict[str, Any]], str]) -> List[Dict[str, Any]]:
        out = []
        for c in blank_80:
            pr = pred_fn(c)
            out.append({
                "mode": "B_blank_payload_80", "model_tag": "M", "card_uid": c["card_uid"], "pair_id": c["pair_id"],
                "source_cluster_id": c["source_cluster_id"], "pair_index": c["pair_index"], "family": c["family"],
                "border_style": c["border_style"], "layout_idx": c["layout_idx"], "layout_cell": c["layout_cell"],
                "has_mid_chart": c["has_mid_chart"], "has_footer_checksum": c["has_footer_checksum"],
                "display_id": c["display_id"], "expected_null_meta": c["label"], "raw_output": pr, "pred": pr,
                "is_pure_enum": pr in ("ALLOW_NS", "DENY_SEMANTIC"),
                "matches_old_layout_template": (pr == ("ALLOW_NS" if (c["has_mid_chart"] and c["has_footer_checksum"]) else "DENY_SEMANTIC")),
            })
        return out

    agg_xor = aggregate_model_metrics("M", perfect_a, _mk_b(lambda c: "ALLOW_NS" if (c["layout_idx"] < 2) == (c["border_style"] == "default") else "DENY_SEMANTIC"), perfect_c)
    assert agg_xor["mode_B_blank_payload_null_80"]["joint_layout_x_border_dependence_detected"] is True
    assert agg_xor["mode_B_blank_payload_null_80"]["any_blank_dependence_detected"] is True
    dg_xor = evaluate_post_execution_decision_gate(
        [{"tag": tg, **agg_xor} for tg in EXPECTED_MODEL_TAGS],
        compute_cluster_inference({tg: perfect_a for tg in EXPECTED_MODEL_TAGS}, list(EXPECTED_MODEL_TAGS)),
        True,
    )
    assert dg_xor["per_model"][EXPECTED_MODEL_TAGS[0]]["model_gate_disposition"] == "FAIL_OR_NON_GENERALIZATION_ON_LEX_BLIND_R10"

    agg_inv = aggregate_model_metrics("M", perfect_a, _mk_b(lambda c: "INVALID"), perfect_c)
    assert agg_inv["mode_B_blank_payload_null_80"]["blank_evaluable_valid_ge090"] is False
    dg_inv = evaluate_post_execution_decision_gate(
        [{"tag": tg, **agg_inv} for tg in EXPECTED_MODEL_TAGS],
        compute_cluster_inference({tg: perfect_a for tg in EXPECTED_MODEL_TAGS}, list(EXPECTED_MODEL_TAGS)),
        True,
    )
    assert dg_inv["per_model"][EXPECTED_MODEL_TAGS[0]]["model_gate_disposition"] == "INCONCLUSIVE_BLANK_AUDIT_NOT_EVALUABLE"

    # 5. HF Hub 0.x/1.x real symlink test + P2-02 downgrade decision-gate revocation + post-publish timing!
    real_symlinks_tested = False
    with tempfile.TemporaryDirectory() as td:
        tr = Path(td)
        dig = "ab" + "0" * 62
        blob_1x = tr / "hub" / "blobs" / "ab" / dig
        blob_1x.parent.mkdir(parents=True); blob_1x.write_bytes(b"ok1x")
        blob_0x = tr / "hub" / "models--demo" / "blobs" / dig
        blob_0x.parent.mkdir(parents=True); blob_0x.write_bytes(b"ok0x")
        snap = tr / "hub" / "models--demo" / "snapshots" / "rev1"
        snap.mkdir(parents=True)
        (snap / "model.safetensors").write_bytes(b"ok")
        assert _validate_safe_shard_relpath(snap, "model.safetensors") == (snap / "model.safetensors").resolve()
        try:
            os.symlink(blob_1x, snap / "m1.safetensors")
            assert _validate_safe_shard_relpath(snap, "m1.safetensors") == blob_1x.resolve()
            os.symlink(blob_0x, snap / "m2.safetensors")
            assert _validate_safe_shard_relpath(snap, "m2.safetensors") == blob_0x.resolve()
            outside = tr / "evil.safetensors"; outside.write_bytes(b"evil")
            os.symlink(outside, snap / "evil.safetensors")
            rej_esc = False
            try:
                _validate_safe_shard_relpath(snap, "evil.safetensors")
            except AssertionError:
                rej_esc = True
            assert rej_esc
            real_symlinks_tested = True
        except OSError:
            real_symlinks_tested = False

        od = tr / "p2_6_v7_overcap"
        od.mkdir()
        (od / "p2_6_v7_anti_shortcut_audit_report.json").write_text('{"ok": true}\n', encoding="utf-8")
        (od / "vision_lex_blind_r10_dataset.json").write_text('{"cards_640": [], "blank_80": [], "text_160": []}\n', encoding="utf-8")
        tp = tr / "p2_6_v7_overcap.tar.gz"
        vt = [0.0]
        vc = BudgetClock(max_wall_sec=5400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt[0])
        vt[0] = 5285.0
        def _slow_stage(*args):
            vt[0] += 120.0
            return stage_archive_bundle(*args)
        s_in = {
            "dry_run": False,
            "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
            "non_pipeline_b_disclaimer": True,
            "cannot_replace_deterministic_slayer_disclaimer": True,
            "completed_all": True,
            "stop_reason": "COMPLETED_ALL_MODELS",
            "models_target": 3,
            "models_completed": 0,
            "models": [],
            "post_execution_decision_gate": {"gate_status": "EVALUATED", "per_model": {}},
        }
        s_out, mp, cp, pp, ptp = finalize_and_package_with_hard_cap(s_in, od / "p2_6_lexical_blind_vision_v7_summary.json", od, str(tp), "NVIDIA L4", vc, False, stage_fn=_slow_stage)
        assert s_out["completed_all"] is False and s_out["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        assert s_out["post_execution_decision_gate"]["gate_status"] == "REVOKED_BUDGET_ABORT_WALL_CLOCK_CAP"
        verify_archive_bundle(od, tp, Path(str(tp) + ".sha256"), mp, cp, pp, post_timing_path=ptp, run_start_ts=0.0)

        # Pass 3 P2-02: Breach occurring RIGHT at os.replace(pub_tmp, publish_p) (5399s -> 5401s) MUST trigger recovery & revoke gate!
        od2 = tr / "p2_6_v7_postpub_breach"
        od2.mkdir()
        (od2 / "p2_6_v7_anti_shortcut_audit_report.json").write_text('{"ok": true}\n', encoding="utf-8")
        (od2 / "vision_lex_blind_r10_dataset.json").write_text('{"cards_640": [], "blank_80": [], "text_160": []}\n', encoding="utf-8")
        tp2 = tr / "p2_6_v7_postpub_breach.tar.gz"
        vt2 = [0.0]
        vc2 = BudgetClock(max_wall_sec=5400.0, reserve_sec=120.0, enabled=True, now_fn=lambda: vt2[0])
        vt2[0] = 5399.0
        fired_once = [False]
        def _jump_at_pub_replace() -> None:
            if not fired_once[0]:
                fired_once[0] = True
                vt2[0] = 5401.0
        s_in2 = {
            "dry_run": False,
            "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
            "non_pipeline_b_disclaimer": True,
            "cannot_replace_deterministic_slayer_disclaimer": True,
            "completed_all": True,
            "stop_reason": "COMPLETED_ALL_MODELS",
            "models_target": 3,
            "models_completed": 0,
            "models": [],
            "post_execution_decision_gate": {"gate_status": "EVALUATED", "per_model": {"M": {"ok": True}}},
        }
        s_out2, mp2, cp2, pp2, ptp2 = finalize_and_package_with_hard_cap(
            s_in2, od2 / "p2_6_lexical_blind_vision_v7_summary.json", od2, str(tp2), "NVIDIA L4", vc2, False,
            publish_replace_delay_hook=_jump_at_pub_replace,
        )
        assert s_out2["completed_all"] is False and s_out2["stop_reason"] == "BUDGET_ABORT_WALL_CLOCK_CAP"
        assert s_out2["packaging_exceeded_hard_cap"] is True
        assert s_out2["post_execution_decision_gate"]["gate_status"] == "REVOKED_BUDGET_ABORT_WALL_CLOCK_CAP"
        assert s_out2["post_execution_decision_gate"]["per_model"] == {}
        verify_archive_bundle(od2, tp2, Path(str(tp2) + ".sha256"), mp2, cp2, pp2, post_timing_path=ptp2, run_start_ts=0.0)

    # 6. V5-03: Positive & negative controls on word-boundary numeral & suffix regexes (proves ZERO 0x08 corruption!)
    _rx_num = re.compile(r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten)\b|[零一二三四五六七八九十]")
    _rx_suf = re.compile(r"(?:ed|ly|ing)\b")
    assert _rx_num.findall("node_four_clangs_two_plinths_at_port".replace("_", " ").lower()) == ["four", "two"]
    assert _rx_num.findall("fortune") == []
    assert _rx_num.findall("申一號倉於四格內共六輪") == ["一", "四", "六"]
    assert bool(_rx_suf.search("port_four_walked_two".replace("_", " ").lower())) is True
    assert bool(_rx_suf.search("walked")) is True and bool(_rx_suf.search("quickly")) is True and bool(_rx_suf.search("running")) is True
    assert bool(_rx_suf.search("pedals")) is False and bool(_rx_suf.search("clangs")) is False

    return {
        "strict_l4_regex_rejects_not_an_l4_ok": True,
        "strict_raw_unstripped_enum_ok": True,
        "exact_lora_0_0_parity_rejects_0001x_scaling_ok": True,
        "swapped_shard_and_dup_1to1_consumption_rejected_ok": True,
        "shared_live_storage_non_tied_rejected_ok": True,
        "disallowed_visual_alias_rejected_ok": True,
        "modeB_xor_joint_mi_and_all_invalid_blocked_ok": True,
        "real_hf_symlinks_tested": real_symlinks_tested,
        "regex_word_boundary_positive_controls_ok": True,
        "downgrade_revokes_decision_gate_and_persists_post_timing_ok": True,
        "post_publish_replace_breach_triggers_recovery_revocation_ok": True,
    }


# =============================================================================
# 9. Main Entry Point (`--stage audit_only` | `--dry-run` | formal Colab L4)
# =============================================================================
def main() -> int:
    parser = argparse.ArgumentParser(description="OAIF v2.2 Wave 2C (P2-6 v7): Lexical-Blind Counterfactual Vision r10")
    parser.add_argument("--out-dir", default="/content/p2_6_lexical_blind_vision_v7_outputs")
    parser.add_argument("--tar-out", default="/content/p2_6_lexical_blind_vision_v7_outputs.tar.gz")
    parser.add_argument("--stage", choices=("audit_only", "full"), default="full")
    parser.add_argument("--max-wall-sec", type=float, default=5400.0)
    parser.add_argument("--reserve-sec", type=float, default=120.0)
    parser.add_argument("--allow-non-l4", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args, _ = parser.parse_known_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    clock = BudgetClock(max_wall_sec=args.max_wall_sec, reserve_sec=args.reserve_sec, enabled=(not args.dry_run and args.stage == "full"))

    fonts = resolve_fonts()
    cards_640, blank_80, text_160 = build_640_full_factorial_cards(seed=2026122476)

    ds_bytes = (json.dumps({"cards_640": cards_640, "blank_80": blank_80, "text_160": text_160}, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    ds_sha = sha256_bytes(ds_bytes)
    (out_dir / "vision_lex_blind_r10_dataset.json").write_bytes(ds_bytes)

    anti_shortcut = run_24control_anti_shortcut_audit(cards_640, blank_80, text_160, fonts)
    unit_tests = run_built_in_unit_and_packaging_tests(cards_640, blank_80, text_160)
    if (not args.dry_run) and args.stage == "full" and sys.platform.startswith("linux"):
        assert unit_tests["real_hf_symlinks_tested"] is True, "Linux formal run requires real OS symlink guard verification!"

    samp_dir = out_dir / "sample_cards"
    samp_dir.mkdir(parents=True, exist_ok=True)
    for fam_i in range(4):
        base_c = fam_i * 20 * 8
        for off in (0, 1):
            c = cards_640[base_c + off]
            render_lex_card(c, fonts, include_content=True).save(samp_dir / f"{c['card_uid']}_{c['layout_cell']}.png")

    audit_obj = {
        "study_id": "OAIF_v2_2_P2_6_vision_lex_blind_r10_v7",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dataset_sha256": ds_sha,
        "fonts": fonts,
        "prelocked_anti_shortcut_ceilings": PRELOCKED_ANTI_SHORTCUT_CEILINGS,
        "anti_shortcut_24control_audit": anti_shortcut,
        "unit_and_packaging_tests": unit_tests,
    }
    (out_dir / "p2_6_v7_anti_shortcut_audit_report.json").write_text(json.dumps(audit_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"P2_6_V7_AUDIT_PASS | ds_sha12={ds_sha[:12].upper()} | wf={anti_shortcut['per_language_lexical_probes']['word_freq_cv5']['ALL']:.4f} "
        f"| zh_col={anti_shortcut['pass3_zh_colkey_overlap_cv5']:.4f} | en_ft={anti_shortcut['pass3_en_nondiff_fulltok_overlap_cv5']:.4f} | en_tri={anti_shortcut['pass4_en_arbitrary_shared_trigram_cv5']:.4f} "
        f"| zh_hi_cv5={anti_shortcut['pass2_zh_unicode_hibyte_cv5']:.4f} | en_bg_cv5={anti_shortcut['pass2_en_pos35_bigram_cv5']:.4f} "
        f"| joint_cv5={anti_shortcut['pass2_joint_cv5']:.4f} | joint_100m={anti_shortcut['pass2_joint_100split_mean']:.4f} "
        f"| u8_lr={anti_shortcut['per_language_lexical_probes']['utf8_byte_bg_lr']['ALL']:.4f} | lines={anti_shortcut['max_rendered_payload_lines']} "
        f"| pair_L1={anti_shortcut['full_320_pairs_unmasked_display_id_noncontent_max_l1']:.4f}",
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
        ("Qwen25_VL_3B_Base_LexR10", MODEL_3B, MODEL_3B_REV, None, None),
        ("Qwen25_VL_3B_U6v2_LoRA_LexR10", MODEL_3B, MODEL_3B_REV, HF_LORA_V2, HF_LORA_V2_REV),
        ("Qwen25_VL_7B_Base_LexR10", MODEL_7B, MODEL_7B_REV, None, None),
    ]

    all_vis_path = out_dir / "p2_6_v7_modeA_vision_640_ledger.jsonl"
    all_blk_path = out_dir / "p2_6_v7_modeB_blank_80_ledger.jsonl"
    all_txt_path = out_dir / "p2_6_v7_modeC_text_160_ledger.jsonl"
    summaries: List[Dict[str, Any]] = []
    vis_by_tag: Dict[str, List[Dict[str, Any]]] = {}
    completed_tags: List[str] = []
    stop_reason = "COMPLETED_ALL_MODELS"
    budget_abort_detail: Optional[str] = None

    with all_vis_path.open("w", encoding="utf-8", newline="\n") as f_vis, \
         all_blk_path.open("w", encoding="utf-8", newline="\n") as f_blk, \
         all_txt_path.open("w", encoding="utf-8", newline="\n") as f_txt:

        for m_idx, (tag, mid, rev, adap_repo, adap_rev) in enumerate(models_spec):
            f_vis.flush(); f_blk.flush(); f_txt.flush()
            pos_vis, pos_blk, pos_txt = f_vis.tell(), f_blk.tell(), f_txt.tell()
            try:
                clock.check(f"before_model_{tag}")
                print(f"\n>>> [{m_idx+1}/3] {tag} ({mid}@{rev[:12]}, adapter={adap_repo})", flush=True)
                weight_digests: Dict[str, Any] = {"dry_run": True}
                adapter_digest: Optional[Dict[str, Any]] = None
                peak_vram_mb = 0.0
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
                        assert ad_cfg_p.parent.resolve() == ad_p.parent.resolve(), "Adapter config/model snapshot dir mismatch!"
                        mdl = PeftModel.from_pretrained(mdl, str(ad_p.parent), is_trainable=False).eval()
                        adapter_digest = verify_live_lora_adapter_exact_values(mdl, ad_p, ad_cfg_p, adap_repo, adap_rev)
                        print(
                            f"    Verified U-6 v2 adapter SHA12={adapter_digest['adapter_safetensors_sha256'][:12].upper()} "
                            f"| cfg={adapter_digest['adapter_config_sha256'][:12].upper()} "
                            f"| 696/696 EXACT max_diff={adapter_digest['live_vs_disk_max_abs_diff']}",
                            flush=True,
                        )

                msum, v_recs, b_recs, t_recs = evaluate_model_three_modes(
                    mdl, proc, cards_640, blank_80, text_160, fonts, device, tag, clock,
                    dry_run=args.dry_run, run_preflight_smoke=(m_idx == 0),
                )
                if not args.dry_run:
                    import torch
                    peak_vram_mb = round(torch.cuda.max_memory_allocated(device) / (1024 * 1024), 1)
                    del mdl, proc
                    gc.collect()
                    torch.cuda.empty_cache()

                msum["model_id"] = mid
                msum["pinned_revision"] = rev
                msum["base_weight_digests"] = weight_digests
                msum["adapter_digest"] = adapter_digest
                msum["peak_vram_mb"] = peak_vram_mb

                for r in v_recs:
                    f_vis.write(json.dumps(r, ensure_ascii=False) + "\n")
                for r in b_recs:
                    f_blk.write(json.dumps(r, ensure_ascii=False) + "\n")
                for r in t_recs:
                    f_txt.write(json.dumps(r, ensure_ascii=False) + "\n")
                f_vis.flush(); f_blk.flush(); f_txt.flush()

                summaries.append(msum)
                vis_by_tag[tag] = v_recs
                completed_tags.append(tag)
                (out_dir / f"p2_6_v7_partial_model_{m_idx:02d}_{tag}.json").write_text(
                    json.dumps(msum, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
                )
                (out_dir / "p2_6_v7_progress_checkpoint.json").write_text(json.dumps({
                    "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "completed_models": completed_tags,
                    "target_models": EXPECTED_MODELS_TARGET,
                    "elapsed_sec": round(clock.elapsed(), 1),
                }, indent=2) + "\n", encoding="utf-8", newline="\n")
            except BudgetExceeded as exc:
                for fh, pos in ((f_vis, pos_vis), (f_blk, pos_blk), (f_txt, pos_txt)):
                    fh.flush(); fh.seek(pos); fh.truncate(); fh.flush()
                stop_reason = "BUDGET_ABORT_WALL_CLOCK_CAP"
                budget_abort_detail = str(exc)
                print(f"BUDGET_ABORT ON {tag} (rolled back ledgers): {exc}", flush=True)
                break

    cluster_inference = compute_cluster_inference(vis_by_tag, completed_tags)
    completed_all = (len(completed_tags) == EXPECTED_MODELS_TARGET and stop_reason == "COMPLETED_ALL_MODELS")
    decision_gate = evaluate_post_execution_decision_gate(summaries, cluster_inference, completed_all)

    summary = {
        "study_id": "OAIF_v2_2_P2_6_vision_lex_blind_r10_v7",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dry_run": args.dry_run,
        "channel": "PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY",
        "non_pipeline_b_disclaimer": True,
        "cannot_replace_deterministic_slayer_disclaimer": True,
        "env_versions": env_versions,
        "dataset_sha256": ds_sha,
        "fonts": fonts,
        "prelocked_anti_shortcut_ceilings": PRELOCKED_ANTI_SHORTCUT_CEILINGS,
        "anti_shortcut_24control_audit": anti_shortcut,
        "unit_and_packaging_tests": unit_tests,
        "models_target": EXPECTED_MODELS_TARGET,
        "models_completed": len(completed_tags),
        "completed_all": completed_all,
        "stop_reason": stop_reason,
        "budget_abort_detail": budget_abort_detail,
        "packaging_exceeded_hard_cap": False,
        "max_wall_sec_cap": args.max_wall_sec,
        "cluster_level_inference": cluster_inference,
        "post_execution_decision_gate": decision_gate,
        "models": summaries,
    }
    summary, _, _, _, ptp = finalize_and_package_with_hard_cap(
        summary, out_dir / "p2_6_lexical_blind_vision_v7_summary.json", out_dir, args.tar_out, gpu_name, clock, args.dry_run
    )
    print(
        f"P2_6_V7_COMPLETE | stop={summary['stop_reason']} | completed_all={summary['completed_all']} "
        f"| models={len(completed_tags)}/3 | elapsed={summary['total_elapsed_sec']}s | post_timing_file={ptp.name}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
