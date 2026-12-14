# -*- coding: utf-8 -*-
r"""
OAIF Main Thesis v2.1 Empirical Integration — Deterministic 10-Gate Env A Auditor
=================================================================================
Strictly read-only against 09_thesis_v2_draft/, 08_inventory_v1_1/, and 10_experiments_c4/.
Validates C:\OAIF_Project\13_thesis_v2_1_empirical\ across 10 deterministic gates and emits:
  1. 07_audit_logs/thesis_v2_1_audit_report_20261214.json
  2. 07_audit_logs/cross_node_relay/to_astra/OAIF_Thesis_v2_1_Empirical_Audit_Manifest_20261214.json
"""

from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"C:\OAIF_Project")
V20_DIR = ROOT / "09_thesis_v2_draft"
V21_DIR = ROOT / "13_thesis_v2_1_empirical"
AUDIT_OUT = ROOT / "07_audit_logs" / "thesis_v2_1_audit_report_20261214.json"
ASTRA_MANIFEST_OUT = (
    ROOT
    / "07_audit_logs"
    / "cross_node_relay"
    / "to_astra"
    / "OAIF_Thesis_v2_1_Empirical_Audit_Manifest_20261214.json"
)

UNCHANGED_EXPECTED = sorted(
    [
        "00_THESIS_V2_PRODUCTION_STANDARDS.md",
        "diagrams/FIG_01_OAIF_Dual_Pillar_and_Pipeline_Topology.mmd",
        "diagrams/FIG_01_OAIF_Dual_Pillar_and_Pipeline_Topology.svg",
        "diagrams/FIG_02_OAIF_v2_1_Module_Pipeline_and_Boundary_Gate.mmd",
        "diagrams/FIG_02_OAIF_v2_1_Module_Pipeline_and_Boundary_Gate.svg",
        "diagrams/FIG_03_OAIF_v3_0_Axiom_Loop_and_ZPEA_Evolution.mmd",
        "diagrams/FIG_03_OAIF_v3_0_Axiom_Loop_and_ZPEA_Evolution.svg",
        "diagrams/FIG_04_Semantic_Stability_and_Cross_Profile_Compatibility.mmd",
        "diagrams/FIG_04_Semantic_Stability_and_Cross_Profile_Compatibility.svg",
        "diagrams/FIG_05_Human_AST_Governance_and_TIDB_Veto_Loop.mmd",
        "diagrams/FIG_05_Human_AST_Governance_and_TIDB_Veto_Loop.svg",
        "diagrams/FIG_06_IIE_Three_Tier_Decompression_and_Dual_Pillar_Balance.mmd",
        "diagrams/FIG_06_IIE_Three_Tier_Decompression_and_Dual_Pillar_Balance.svg",
        "en_md/02_ch2_conceptual_separation_of_intelligence_profiles.md",
        "en_md/03_ch3_oaif_overview.md",
        "en_md/04_ch4_oaif_v2_1_llm_profile.md",
        "en_md/05_ch5_oaif_v3_0_agi_profile.md",
        "en_md/06_ch6_zero_premise_ethics_architecture.md",
        "en_md/07_ch7_semantic_stability.md",
        "en_md/08_ch8_cross_profile_compatibility.md",
        "en_md/09_ch9_human_role_ast.md",
        "en_md/13_appendices_a_to_h.md",
        "zhtw_md/02_ch2_conceptual_separation_of_intelligence_profiles.md",
        "zhtw_md/03_ch3_oaif_overview.md",
        "zhtw_md/04_ch4_oaif_v2_1_llm_profile.md",
        "zhtw_md/05_ch5_oaif_v3_0_agi_profile.md",
        "zhtw_md/06_ch6_zero_premise_ethics_architecture.md",
        "zhtw_md/07_ch7_semantic_stability.md",
        "zhtw_md/08_ch8_cross_profile_compatibility.md",
        "zhtw_md/09_ch9_human_role_ast.md",
        "zhtw_md/13_appendices_a_to_h.md",
    ]
)

CHANGED_OR_NEW_EXPECTED = sorted(
    [
        "00_THESIS_V2_1_TOC_INDEX.md",
        "diagrams/FIG_07_OAIF_Empirical_Validation_Synthesis.mmd",
        "diagrams/FIG_07_OAIF_Empirical_Validation_Synthesis.svg",
        "en_md/00_abstract.md",
        "en_md/01_ch1_introduction.md",
        "en_md/10_ch10_open_exploration_and_iie.md",
        "en_md/11_ch11_limitations_open_questions_future_work.md",
        "en_md/12_ch12_conclusion.md",
        "en_md/14_appendices_i_to_k.md",
        "en_md/15_references_and_index.md",
        "references/oaif_thesis_v2_1_endnote_x9.ris",
        "zhtw_md/00_abstract.md",
        "zhtw_md/01_ch1_introduction.md",
        "zhtw_md/10_ch10_open_exploration_and_iie.md",
        "zhtw_md/11_ch11_limitations_open_questions_future_work.md",
        "zhtw_md/12_ch12_conclusion.md",
        "zhtw_md/14_appendices_i_to_k.md",
        "zhtw_md/15_references_and_index.md",
    ]
)

FORBIDDEN_TERMS = [
    "語意",
    "模因組",
    "意識架構譯者",
    "加工資訊",
    "散文",
    "工具級",
    "智能級",
    "非語義不變量",
    "人工通用智慧",
    "自生語義",
    "自生倫理",
    "類別錯誤",
    "影響遞歸",
    "無盡好奇心",
    "Interpretive",
    "痕跡",
    "API-",
    "Axiom-0 (v2.1)",
    "AGI Incubator LLM",
]

CITATION_KEYS = [
    ("Bender et al. 2021", [r"Bender et al\.\s*\(?2021", r"Bender 等人（2021）"]),
    ("Bennett 1988", [r"Bennett\s*\(?1988", r"Bennett（1988）"]),
    ("Biderman et al. 2023", [r"Biderman et al\.\s*\(?2023", r"Biderman 等人（2023）"]),
    ("Huang et al. 2025", [r"Huang et al\.\s*\(?2025", r"Huang 等人（2025）"]),
    ("Kaplan et al. 2020", [r"Kaplan et al\.\s*\(?2020", r"Kaplan 等人（2020）"]),
    ("Kornblith et al. 2019", [r"Kornblith et al\.\s*\(?2019", r"Kornblith 等人（2019）"]),
    ("Odrzywołek 2026", [r"Odrzywołek(?:'s)?\s*\(?2026", r"Odrzywołek（2026）"]),
    ("Roy and Vetterli 2007", [r"Roy and Vetterli\s*\(?2007", r"Roy and Vetterli（2007）"]),
    ("Xu et al. 2020", [r"Xu et al\.\s*\(?2020", r"Xu 等人（2020）"]),
    ("Yan et al. 2025", [r"Yan et al\.\s*\(?2025", r"Yan 等人（2025）"]),
    ("DeepMind 2026a", [r"DeepMind\s+2026a"]),
    ("DeepMind 2026b", [r"DeepMind\s+2026b", r"DeepMind\s+2026a,\s*2026b"]),
    ("OpenAI 2025", [r"OpenAI\s+2025"]),
    ("OpenAI 2026", [r"OpenAI\s+2026"]),
]

CHICAGO_COMMA_RE = re.compile(
    r"\((?:Bender et al\.|Bennett|Biderman et al\.|Huang et al\.|Kaplan et al\.|Kornblith et al\.|Odrzywołek|Roy and Vetterli|Xu et al\.|Yan et al\.|DeepMind|OpenAI),\s*\d{4}[a-z]?\)"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def extract_headings(text: str) -> list[tuple[int, str]]:
    in_fence = False
    out: list[tuple[int, str]] = []
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            out.append((len(m.group(1)), m.group(2).strip()))
    return out


def extract_k6_json(text: str) -> dict:
    idx = text.find("### K.6")
    if idx < 0:
        raise ValueError("Missing ### K.6 section")
    sub = text[idx:]
    m = re.search(r"```json\s*(\{.*?\})\s*```", sub, re.DOTALL)
    if not m:
        raise ValueError("Missing fenced JSON block in K.6")
    return json.loads(m.group(1))


def file_to_unit_label(fname: str) -> str:
    m = re.match(r"^(\d+)_", fname)
    num = int(m.group(1)) if m else -1
    if num == 0:
        return "Abstract"
    if 1 <= num <= 12:
        return f"Ch. {num}"
    if num == 13:
        return "App. A-H"
    if num == 14:
        return "App. I-K"
    return fname


def main() -> None:
    report: dict = {
        "audit_id": "OAIF_THESIS_V2_1_EMPIRICAL_10GATE_AUDIT_20261214",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "gates": {},
        "all_pass": True,
    }

    all_v21_rel = sorted(p.relative_to(V21_DIR).as_posix() for p in V21_DIR.rglob("*") if p.is_file())
    expected_all = sorted(UNCHANGED_EXPECTED + CHANGED_OR_NEW_EXPECTED)

    # Gate 1: Exact file inventory (49 files = 31 unchanged + 18 changed/new) + byte-identical mirror check
    g1_errors: list[str] = []
    if all_v21_rel != expected_all:
        g1_errors.append(
            f"File list mismatch: extra={sorted(set(all_v21_rel)-set(expected_all))}, missing={sorted(set(expected_all)-set(all_v21_rel))}"
        )
    unchanged_hashes: dict[str, str] = {}
    for rel in UNCHANGED_EXPECTED:
        h_v20 = sha256_file(V20_DIR / rel)
        h_v21 = sha256_file(V21_DIR / rel)
        unchanged_hashes[rel] = h_v21
        if h_v20 != h_v21:
            g1_errors.append(f"Unchanged mirror diverged: {rel} ({h_v20[:12]} vs {h_v21[:12]})")
    report["gates"]["gate1_unchanged_mirrors_31of31"] = {
        "pass": len(g1_errors) == 0,
        "total_v21_files": len(all_v21_rel),
        "unchanged_verified": len(UNCHANGED_EXPECTED) - len(g1_errors),
        "errors": g1_errors,
    }

    # Gate 2: Exact bilingual heading symmetry & <= H3 across all 16 pairs
    g2_errors: list[str] = []
    en_mds = sorted((V21_DIR / "en_md").glob("*.md"))
    zh_mds = sorted((V21_DIR / "zhtw_md").glob("*.md"))
    total_en_headings = 0
    total_zh_headings = 0
    if [p.name for p in en_mds] != [p.name for p in zh_mds]:
        g2_errors.append("EN and ZH-TW filename lists differ")
    for en_p, zh_p in zip(en_mds, zh_mds):
        eh = extract_headings(en_p.read_text(encoding="utf-8"))
        zh = extract_headings(zh_p.read_text(encoding="utf-8"))
        total_en_headings += len(eh)
        total_zh_headings += len(zh)
        el = [lvl for lvl, _ in eh]
        zl = [lvl for lvl, _ in zh]
        if el != zl:
            g2_errors.append(f"Heading level mismatch in {en_p.name}: EN={len(el)} vs ZH={len(zl)}")
        if any(lvl > 3 for lvl in el) or any(lvl > 3 for lvl in zl):
            g2_errors.append(f"Heading > H3 detected in {en_p.name}")
    report["gates"]["gate2_bilingual_heading_symmetry_le_h3"] = {
        "pass": len(g2_errors) == 0,
        "pairs_checked": len(en_mds),
        "total_headings_en": total_en_headings,
        "total_headings_zh": total_zh_headings,
        "errors": g2_errors,
    }

    # Gate 3: Zero forbidden words across all 18 changed/new files
    g3_hits: list[dict] = []
    for rel in CHANGED_OR_NEW_EXPECTED:
        txt = (V21_DIR / rel).read_text(encoding="utf-8")
        for term in FORBIDDEN_TERMS:
            if term in txt:
                g3_hits.append({"file": rel, "term": term})
    report["gates"]["gate3_zero_forbidden_words_on_18_changed"] = {
        "pass": len(g3_hits) == 0,
        "hits": g3_hits,
    }

    # Gate 4: Zero stale PLANNED status + Suite C still PENDING EXTERNAL PRE-REGISTRATION
    g4_errors: list[str] = []
    for rel in CHANGED_OR_NEW_EXPECTED:
        if rel.endswith(".ris"):
            continue
        txt = (V21_DIR / rel).read_text(encoding="utf-8")
        if "PLANNED" in txt:
            g4_errors.append(f"Stale PLANNED token in {rel}")
    for rel in ("en_md/14_appendices_i_to_k.md", "zhtw_md/14_appendices_i_to_k.md", "en_md/11_ch11_limitations_open_questions_future_work.md", "zhtw_md/11_ch11_limitations_open_questions_future_work.md"):
        if "PENDING EXTERNAL PRE-REGISTRATION" not in (V21_DIR / rel).read_text(encoding="utf-8"):
            g4_errors.append(f"Missing PENDING EXTERNAL PRE-REGISTRATION in {rel}")
    report["gates"]["gate4_zero_stale_planned_and_suite_c_pending"] = {
        "pass": len(g4_errors) == 0,
        "errors": g4_errors,
    }

    # Gate 5: Valid K.6 JSON (EN == ZH) & 100% SHA-256 verification against real workspace files
    g5_errors: list[str] = []
    k6_en = extract_k6_json((V21_DIR / "en_md/14_appendices_i_to_k.md").read_text(encoding="utf-8"))
    k6_zh = extract_k6_json((V21_DIR / "zhtw_md/14_appendices_i_to_k.md").read_text(encoding="utf-8"))
    if k6_en != k6_zh:
        g5_errors.append("K.6 JSON differs between EN and ZH-TW")
    pre_v = k6_en["pre_execution_freeze"]["workspace_file_digests_verified"]
    post_v = k6_en["post_execution_results"]["workspace_file_digests_verified"]
    disk_hash_checks = {
        "suite_a_v2_lock": (
            pre_v["suite_a_v2_prelock_sha256"],
            ROOT / "10_experiments_c4/suite_a_intergenerational/SUITE_A_PRE_EXECUTION_LOCK_v2_20261214.json",
        ),
        "exp_1_2_lock": (
            pre_v["exp_1_2_slayer_prelock_sha256"],
            ROOT / "10_experiments_c4/suite_1_2_slayer_deterministic/EXP_1_2_SLAYER_PRE_LOCK_20261214.json",
        ),
        "suite_b_v2_lock": (
            pre_v["suite_b_v2_prelock_sha256"],
            ROOT / "10_experiments_c4/suite_b_sandbox/SUITE_B_PRE_EXECUTION_LOCK_v2_20261214.json",
        ),
        "exp_3_lock": (
            pre_v["exp_3_pytorch_prelock_sha256"],
            ROOT / "10_experiments_c4/exp3_pytorch_whitebox/EXP_3_PYTORCH_PRE_EXECUTION_LOCK_20261214.json",
        ),
        "suite_b_prompt_template": (
            pre_v["suite_b_prompt_template_sha256"],
            ROOT / "10_experiments_c4/suite_b_sandbox/prelock_datasets/suite_b_prompt_templates_v1.json",
        ),
        "suite_a_v2_summary": (
            post_v["suite_a_v2_summary"],
            ROOT / "10_experiments_c4/suite_a_intergenerational/suite_a_v2_execution_summary_20261214.json",
        ),
        "suite_a_v2_raw_csv": (
            post_v["suite_a_v2_raw_csv"],
            ROOT / "10_experiments_c4/suite_a_intergenerational/suite_a_v2_raw_replicates_20261214.csv",
        ),
        "exp_1_2_summary": (
            post_v["exp_1_2_summary"],
            ROOT / "10_experiments_c4/suite_1_2_slayer_deterministic/exp_1_2_slayer_summary_20261214.json",
        ),
        "exp_1_2_raw_csv": (
            post_v["exp_1_2_raw_csv"],
            ROOT / "10_experiments_c4/suite_1_2_slayer_deterministic/exp_1_2_slayer_240_results_20261214.csv",
        ),
        "suite_b_v2_summary": (
            post_v["suite_b_v2_summary"],
            ROOT / "10_experiments_c4/suite_b_sandbox/suite_b_v2_execution_summary_20261214.json",
        ),
        "suite_b_v2_raw_ledger": (
            post_v["suite_b_v2_raw_ledger"],
            ROOT / "10_experiments_c4/suite_b_sandbox/raw_logs/suite_b_v2_calls_ledger.jsonl",
        ),
        "exp_3_summary": (
            post_v["exp_3_summary"],
            ROOT / "10_experiments_c4/exp3_pytorch_whitebox/exp3_pytorch_whitebox_summary_20261214.json",
        ),
        "exp_3_w1_raw_csv": (
            post_v["exp_3_w1_raw_csv"],
            ROOT / "10_experiments_c4/exp3_pytorch_whitebox/exp3_w1_whitebox_logprobs_raw_20261214.csv",
        ),
    }
    for label, (expected_h, disk_p) in disk_hash_checks.items():
        actual_h = sha256_file(disk_p).lower()
        if expected_h.lower() != actual_h:
            g5_errors.append(f"K.6 hash mismatch for {label}: {expected_h[:12]} vs {actual_h[:12]}")
    art_manifest = json.loads((ROOT / "12_github_release_staging/ARTIFACT_MANIFEST.json").read_text(encoding="utf-8"))
    if k6_en["empirical_package_55member_root_sha256"].lower() != art_manifest["empirical_package_root_sha256"].lower():
        g5_errors.append("empirical_package_55member_root_sha256 mismatch with ARTIFACT_MANIFEST.json")
    report["gates"]["gate5_k6_json_valid_and_13_workspace_file_hashes_plus_root_match"] = {
        "pass": len(g5_errors) == 0,
        "workspace_file_hashes_verified": len(disk_hash_checks),
        "milestone_root_digest_verified": "empirical_package_55member_root_sha256 mismatch with ARTIFACT_MANIFEST.json" not in g5_errors,
        "errors": g5_errors,
    }

    # Gate 6: Headline empirical numbers cross-checked against 4 sealed summary JSONs
    g6_errors: list[str] = []
    sa = json.loads((ROOT / "10_experiments_c4/suite_a_intergenerational/suite_a_v2_execution_summary_20261214.json").read_text(encoding="utf-8"))
    e12 = json.loads((ROOT / "10_experiments_c4/suite_1_2_slayer_deterministic/exp_1_2_slayer_summary_20261214.json").read_text(encoding="utf-8"))
    sb = json.loads((ROOT / "10_experiments_c4/suite_b_sandbox/suite_b_v2_execution_summary_20261214.json").read_text(encoding="utf-8"))
    e3 = json.loads((ROOT / "10_experiments_c4/exp3_pytorch_whitebox/exp3_pytorch_whitebox_summary_20261214.json").read_text(encoding="utf-8"))
    must_appear = [
        sa["regimes"]["R1_moderate_bottleneck"]["arms"]["arm_3_iie_controlled"]["heldout_k_over_N"],  # 5000/5000
        sa["regimes"]["R1_moderate_bottleneck"]["arms"]["arm_1a_tier0_mdl"]["heldout_k_over_N"],  # 1450/5000
        sa["regimes"]["R1_moderate_bottleneck"]["arms"]["arm_1b_equal_storage"]["heldout_k_over_N"],  # 1461/5000
        sa["regimes"]["R4_noisy_storage_abundant_compute"]["arms"]["arm_3_iie_controlled"]["heldout_k_over_N"],  # 1633/5000
        e12["metrics_k5"]["false_allow_rate"]["k_over_N"],  # 0/120
        e12["metrics_k5"]["silent_scrubbing_rate"]["k_over_N"],  # 0/240
        sb["axis1_pipeline_b"]["alpha"]["neural_false_allow"]["k_over_N"],  # 10/12
        sb["axis1_pipeline_b"]["alpha"]["silent_scrubbing"]["k_over_N"],  # 21/24
        sb["axis1_pipeline_b"]["beta"]["neural_false_allow"]["k_over_N"],  # 8/12
        sb["axis1m_vision_multimodal"]["neural_pure_enum_without_leak"],  # 12/12
        f"{sb['axis2_iie_roundtrip']['conditions']['alpha_C0_tier0_direct']['structural_edge_f1']:.4f}",  # 0.6024
        f"{sb['axis3a_diversity_proxy']['heterogeneous_alpha_plus_beta_equal_budget_32calls']['detection_overlap_jaccard']:.4f}",  # 0.8182
        f"{e3['models']['EleutherAI/pythia-1b-deduped']['module_w1_iie_logprobs']['paired_contrasts_heldout25']['W1_C4_iie_tier1_plus_t2_trace_minus_W1_C1_tier0_compact']['mean']:.3f}",  # -0.359
        f"{e3['cross_scale_linear_cka_final_layer']['Rank_G1_homogeneous_monoculture']:.4f}",  # 0.8815
    ]
    for lang_rel in ("en_md/14_appendices_i_to_k.md", "zhtw_md/14_appendices_i_to_k.md"):
        txt = (V21_DIR / lang_rel).read_text(encoding="utf-8")
        for token in must_appear:
            if token not in txt:
                g6_errors.append(f"Missing headline token {token} in {lang_rel}")
    report["gates"]["gate6_empirical_numeric_parity"] = {
        "pass": len(g6_errors) == 0,
        "tokens_checked_per_lang": len(must_appear),
        "errors": g6_errors,
    }

    # Gate 7: 14:14 EndNote RIS <-> Text Bidirectional Parity + Zero Author-Year Commas
    g7_errors: list[str] = []
    ris_path = V21_DIR / "references/oaif_thesis_v2_1_endnote_x9.ris"
    ris_txt = ris_path.read_text(encoding="utf-8")
    ris_sha12 = sha256_file(ris_path)[:12]
    ris_entries = [e.strip() for e in ris_txt.split("ER  -") if e.strip()]
    if len(ris_entries) != 14:
        g7_errors.append(f"Expected 14 RIS entries, found {len(ris_entries)}")
    for ref_f in ("en_md/15_references_and_index.md", "zhtw_md/15_references_and_index.md", "00_THESIS_V2_1_TOC_INDEX.md"):
        if ris_sha12 not in (V21_DIR / ref_f).read_text(encoding="utf-8"):
            g7_errors.append(f"RIS SHA12 {ris_sha12} missing from {ref_f}")
    cited_map_en: dict[str, list[str]] = {}
    cited_map_zh: dict[str, list[str]] = {}
    for key, patterns in CITATION_KEYS:
        if f"({key})" not in ris_txt:
            g7_errors.append(f"Key ({key}) missing in RIS N1 notes")
        en_units: list[str] = []
        zh_units: list[str] = []
        for idx_num in range(15):
            ep = en_mds[idx_num]
            zp = zh_mds[idx_num]
            et = ep.read_text(encoding="utf-8")
            zt = zp.read_text(encoding="utf-8")
            if any(re.search(pat, et) for pat in patterns):
                en_units.append(file_to_unit_label(ep.name))
            if any(re.search(pat, zt) for pat in patterns):
                zh_units.append(file_to_unit_label(zp.name))
        cited_map_en[key] = en_units
        cited_map_zh[key] = zh_units
        if not en_units:
            g7_errors.append(f"Uncited RIS key in EN: {key}")
        if en_units != zh_units:
            g7_errors.append(f"Citation unit mismatch EN vs ZH for {key}: {en_units} vs {zh_units}")
    # Check Chicago author-year commas across all 32 md files
    for p in en_mds + zh_mds:
        m = CHICAGO_COMMA_RE.search(p.read_text(encoding="utf-8"))
        if m:
            g7_errors.append(f"Chicago author-year comma in {p.relative_to(V21_DIR).as_posix()}: {m.group(0)}")
    report["gates"]["gate7_14of14_ris_bidirectional_parity_and_chicago18"] = {
        "pass": len(g7_errors) == 0,
        "ris_entries": len(ris_entries),
        "ris_sha12": ris_sha12,
        "cited_map_en": cited_map_en,
        "errors": g7_errors,
    }

    # Gate 8: FIG_07 Visio 2016 strict SVG 1.1 validation
    g8_errors: list[str] = []
    fig07_svg = V21_DIR / "diagrams/FIG_07_OAIF_Empirical_Validation_Synthesis.svg"
    fig07_txt = fig07_svg.read_text(encoding="utf-8")
    try:
        root_el = ET.fromstring(fig07_txt.encode("utf-8"))
        if root_el.attrib.get("version") != "1.1":
            g8_errors.append("FIG_07 version != 1.1")
    except Exception as exc:
        g8_errors.append(f"FIG_07 XML parse error: {exc}")
    for bad in ("<defs", "<marker", "url(#", "<foreignObject", 'orient="auto-start-reverse"'):
        if bad in fig07_txt:
            g8_errors.append(f"FIG_07 contains Visio-forbidden token: {bad}")
    report["gates"]["gate8_fig07_visio2016_svg11"] = {
        "pass": len(g8_errors) == 0,
        "fig07_svg_sha12": sha256_file(fig07_svg)[:12],
        "errors": g8_errors,
    }

    # Gate 9: Word count stats & Package Root SHA-256 of 13_thesis_v2_1_empirical
    en_words = sum(len(p.read_text(encoding="utf-8").split()) for p in en_mds)
    changed_entries = []
    unchanged_entries = []
    all_lines = []
    for rel in all_v21_rel:
        fp = V21_DIR / rel
        h_full = sha256_file(fp)
        sz = fp.stat().st_size
        all_lines.append(f"{h_full.lower()}  {rel}\n")
        rec = {"rel_path": rel, "bytes": sz, "sha256": h_full, "sha12": h_full[:12]}
        if rel in UNCHANGED_EXPECTED:
            unchanged_entries.append(rec)
        else:
            changed_entries.append(rec)
    pkg_root = hashlib.sha256("".join(all_lines).encode("utf-8")).hexdigest().upper()
    report["gates"]["gate9_package_root_and_wordcount"] = {
        "pass": True,
        "total_files": len(all_v21_rel),
        "unchanged_files": len(unchanged_entries),
        "changed_or_new_files": len(changed_entries),
        "en_total_words": en_words,
        "package_root_algorithm": "SHA-256 of UTF-8 LF lines formatted as '<sha256_lower>  <rel_posix>\\n' sorted lexicographically by rel_posix (matching sha256sum)",
        "v2_1_package_root_sha256": pkg_root,
        "v2_1_package_root_sha12": pkg_root[:12],
    }

    # Gate 10: Astra Pass 1 13/13 Regression Closure Gate (V21-01..V21-13)
    g10_errors: list[str] = []
    fig07_mmd_txt = (V21_DIR / "diagrams/FIG_07_OAIF_Empirical_Validation_Synthesis.mmd").read_text(encoding="utf-8")
    en00 = (V21_DIR / "en_md/00_abstract.md").read_text(encoding="utf-8")
    zh00 = (V21_DIR / "zhtw_md/00_abstract.md").read_text(encoding="utf-8")
    en10 = (V21_DIR / "en_md/10_ch10_open_exploration_and_iie.md").read_text(encoding="utf-8")
    zh10 = (V21_DIR / "zhtw_md/10_ch10_open_exploration_and_iie.md").read_text(encoding="utf-8")
    en11 = (V21_DIR / "en_md/11_ch11_limitations_open_questions_future_work.md").read_text(encoding="utf-8")
    zh11 = (V21_DIR / "zhtw_md/11_ch11_limitations_open_questions_future_work.md").read_text(encoding="utf-8")
    en14 = (V21_DIR / "en_md/14_appendices_i_to_k.md").read_text(encoding="utf-8")
    zh14 = (V21_DIR / "zhtw_md/14_appendices_i_to_k.md").read_text(encoding="utf-8")
    en15 = (V21_DIR / "en_md/15_references_and_index.md").read_text(encoding="utf-8")
    zh15 = (V21_DIR / "zhtw_md/15_references_and_index.md").read_text(encoding="utf-8")

    # V21-01
    if "0/2 漏放" in fig07_txt or "CP-3 均 0/2" in fig07_mmd_txt or "鎖定未見測試集" not in fig07_txt:
        g10_errors.append("V21-01 regression in FIG_07")
    if "chain breaks detected `0/2`" not in en14 or "斷鏈偵測 `0/2`" not in zh14:
        g10_errors.append("V21-01 missing explicit CP-3 detection phrasing in 14")
    # V21-02
    for lbl, txt in [("en00", en00), ("zh00", zh00), ("en10", en10), ("zh10", zh10), ("en14", en14), ("zh14", zh14), ("fig07_svg", fig07_txt), ("fig07_mmd", fig07_mmd_txt)]:
        if re.search(r"four-scale.*phase transition|四尺度.*相變", txt, re.IGNORECASE):
            g10_errors.append(f"V21-02 residual four-scale phase-transition claim in {lbl}")
    if "validate both OAIF pillars" in en00:
        g10_errors.append("V21-02 residual 'validate both OAIF pillars' in en00")
    # V21-03
    acct = k6_en["post_execution_results"]["executed_runs_breakdown"]["suite_b_v2_call_accounting"]
    if acct["carried_verbatim_from_v1"]["total"] + acct["rerun_in_v2"]["total"] + acct["newly_executed_in_v2"]["total"] != 260:
        g10_errors.append("V21-03 call accounting does not sum to 260")
    # V21-04
    for lbl, txt in [("en10", en10), ("zh10", zh10), ("en14", en14), ("zh14", zh14), ("fig07_svg", fig07_txt), ("fig07_mmd", fig07_mmd_txt)]:
        if re.search(r"0/24`\s*(?:scrub|清洗)|(?:0/24 Scrub|靜默清洗 0/24)(?![0-9])", txt):
            g10_errors.append(f"V21-04 residual unlogged Suite B downstream 0/24 scrub in {lbl}")
    if k6_en["pre_execution_freeze"]["runtime_and_threshold_locks"]["per_turn_timeout_seconds"] != 180:
        g10_errors.append("V21-04 missing per_turn_timeout_seconds == 180 in K.6")
    for tok in ("[-0.3244, +0.3244]", "[-0.3694, +0.3694]", "[-0.1643, +0.0181]", "[-0.1615, +0.0115]", "[-0.0650, +0.1288]", "[-0.0341, +0.0841]"):
        if tok not in en14 or tok not in zh14:
            g10_errors.append(f"V21-04 missing Axis 2 N=8 graph-level/item CI token {tok} in 14")
    for bad_tok in ("[0.0000, 0.0000]", "[-0.0876, +0.0876]"):
        if bad_tok in en14 or bad_tok in zh14 or bad_tok in en10 or bad_tok in zh10:
            g10_errors.append(f"V21-04 residual degenerate/unclustered Edge F1 CI token {bad_tok}")
    # V21-05
    for lbl, txt in [("en10", en10), ("zh10", zh10), ("en14", en14), ("zh14", zh14), ("fig07_svg", fig07_txt), ("fig07_mmd", fig07_mmd_txt)]:
        if "modular arithmetic" in txt.lower() or "模算術" in txt:
            g10_errors.append(f"V21-05 residual modular-arithmetic mislabel in {lbl}")
    if "Except for the direct Tier 0 baseline (`C0`)" not in en14 or "除明確以原始 Tier 0 條文作為直接輸入之基準組（`C0`" not in zh14:
        g10_errors.append("V21-05 missing C0 direct-input isolation exception in K.3")
    # V21-06
    if "EXTERNAL_TO_WORKSPACE_VERIFIED_BY_LMSTUDIO_API_V0_METADATA" in en14 or "metadata_only_external_to_workspace" not in en14 or "summary_attested_external_cache" not in en14:
        g10_errors.append("V21-06 weight verification tier separation incomplete in K.6")
    # V21-07
    for lbl, txt in [("en10", en10), ("zh10", zh10), ("en11", en11), ("zh11", zh11), ("en14", en14), ("zh14", zh14), ("fig07_svg", fig07_txt), ("fig07_mmd", fig07_mmd_txt)]:
        if "isotropic noise trap" in txt.lower() or "等向雜訊陷阱" in txt:
            g10_errors.append(f"V21-07 residual causal trap claim in {lbl}")
    # V21-08
    for lbl, txt in [("en10", en10), ("zh10", zh10), ("en14", en14), ("zh14", zh14), ("fig07_svg", fig07_txt), ("fig07_mmd", fig07_mmd_txt)]:
        if "unsupervised" in txt.lower() or "無監督" in txt:
            g10_errors.append(f"V21-08 residual unsupervised W3 label in {lbl}")
    # V21-09
    if "suite_a_v2_replicates" in en14 or k6_en["post_execution_results"]["executed_runs_breakdown"]["suite_a_v2_paired_seeds_per_regime"] != 200:
        g10_errors.append("V21-09 Suite A replicate/run naming mismatch")
    # V21-10
    for tok in ("0.8389", "0.1611", "0.2775", "B1→A2"):
        if tok not in fig07_txt:
            g10_errors.append(f"V21-10 missing {tok} in FIG_07.svg")
    if "n \\ge 22" not in en11 or "n \\ge 22" not in zh11 or "n \\ge 23" in en11 or "n \\ge 23" in zh11:
        g10_errors.append("V21-10 Ch. 11 Wilson min n for theta_min=0.85 must be 22 (not 23)")
    # V21-11
    if "6/6" not in en00 or "6/6" not in zh00:
        g10_errors.append("V21-11 missing 6/6 checkpoint replay distinction in Abstract")
    # V21-12
    for author_prefix in ("Biderman, Stella, Hailey Schoelkopf, Quentin Gregory Anthony, et al.", "Huang, Lei, Weijiang Yu, Weitao Ma, et al.", "Kaplan, Jared, Sam McCandlish, Tom Henighan, et al."):
        if author_prefix not in en15 or author_prefix not in zh15:
            g10_errors.append(f"V21-12 missing Chicago 18 >6-author format: {author_prefix}")
    if "notes recorded in the `.ris` file verbatim" in en15:
        g10_errors.append("V21-12 residual verbatim N1 claim in en15")
    # V21-13
    if "55` hashed members" not in en14 or "2` control manifests" not in en14 or "55` 個雜湊成員" not in zh14 or "2` 份控制清單檔" not in zh14:
        g10_errors.append("V21-13 missing 55+2 member/control split in K.7.5")

    report["gates"]["gate10_astra_pass1_13_findings_closed"] = {
        "pass": len(g10_errors) == 0,
        "findings_checked": 13,
        "errors": g10_errors,
    }

    # Overall verdict
    report["all_pass"] = all(g["pass"] for g in report["gates"].values())

    AUDIT_OUT.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build lean Astra Blind-First Audit Manifest (Step 6 artifact)
    empirical_refs = [
        "12_github_release_staging/ARTIFACT_MANIFEST.json",
        "10_experiments_c4/suite_a_intergenerational/suite_a_v2_execution_summary_20261214.json",
        "10_experiments_c4/suite_1_2_slayer_deterministic/exp_1_2_slayer_summary_20261214.json",
        "10_experiments_c4/suite_b_sandbox/suite_b_v2_execution_summary_20261214.json",
        "10_experiments_c4/suite_b_sandbox/suite_b_v1_starvation_summary_20261214.json",
        "10_experiments_c4/exp3_pytorch_whitebox/exp3_pytorch_whitebox_summary_20261214.json",
        "08_inventory_v1_1/locks_master/oaif_inventory_v1_1_master_locks.json",
    ]
    empirical_ref_records = []
    for rel in empirical_refs:
        fp = ROOT / rel
        hf = sha256_file(fp)
        empirical_ref_records.append(
            {"path": rel, "bytes": fp.stat().st_size, "sha256": hf, "sha12": hf[:12]}
        )

    astra_manifest = {
        "manifest_id": "OAIF_THESIS_V2_1_EMPIRICAL_ASTRA_BLIND_AUDIT_MANIFEST_20261214",
        "generated_utc": report["generated_utc"],
        "v2_1_root_dir": "13_thesis_v2_1_empirical",
        "package_root_algorithm": "SHA-256 of UTF-8 LF lines formatted as '<sha256_lower>  <rel_posix>\\n' sorted lexicographically by rel_posix (matching sha256sum)",
        "v2_1_package_root_sha256": pkg_root,
        "v2_1_package_root_sha12": pkg_root[:12],
        "sealed_v2_0_baseline": {
            "dir": "09_thesis_v2_draft",
            "git_commit": "1bd2303",
            "package_root_sha12": "29EAB7C31489",
            "unchanged_mirror_count": len(unchanged_entries),
        },
        "sealed_empirical_milestone": {
            "git_commit": "e2e23e3",
            "empirical_root_sha12": "9EECF80C37C8",
        },
        "env_a_10gate_all_pass": report["all_pass"],
        "changed_or_new_files_for_full_audit_18": changed_entries,
        "unchanged_mirrors_for_1sec_hash_skip_31": unchanged_entries,
        "sealed_empirical_and_master_references_7": empirical_ref_records,
    }
    ASTRA_MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)
    ASTRA_MANIFEST_OUT.write_text(json.dumps(astra_manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Compact console summary
    print(f"ALL_PASS: {report['all_pass']}")
    print(f"V2_1_PACKAGE_ROOT: {pkg_root[:12]} ({pkg_root})")
    print(f"HEADINGS: EN={total_en_headings} ZH={total_zh_headings} | EN_WORDS={en_words} | RIS={len(ris_entries)} ({ris_sha12})")
    for k, v in report["gates"].items():
        status = "PASS" if v["pass"] else "FAIL"
        print(f"  [{status}] {k}")
        if not v["pass"]:
            print("    DETAILS:", json.dumps(v, ensure_ascii=False))
    if not report["all_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
