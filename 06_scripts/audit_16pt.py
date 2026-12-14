# -*- coding: utf-8 -*-
"""
OAIF 確定性 16 點術語鎖稽核腳本 (Deterministic 16-Point Auditor / API-SSCI-CHECK)
================================================================================
依據規範：
  - GEMINI.md (§3.4 Core Terminology Anchor Triad & Non-Semantic Invariants)
  - .agents/rules/oaif_terminology_lock_protocol_v2_0.md (§3, §5 16-Point Audit & Section VI.3 Gate)
  - .agents/rules/oaif_experimental_resumption_protocol_v2_0.md (§2–§4 Tier-1 Deterministic Gate)

功能特性（完全唯讀，絕不修改目標活頁簿）：
  - 預設自動稽核 05_locks_master\\ 內最新版的 Master 術語鎖 .xlsx，亦可用 --target 稽核任一單節批次檔。
  - 嚴格執行 Protocol §5 明訂的完整 16 項確定性檢查，並產出：
      1. 人類閱讀版 Markdown 稽核報告（07_audit_logs\\audit_16pt_report_YYYYMMDD_HHMMSS.md）
      2. 符合 SSCI_REPORT 精神之結構化 JSON 報告（07_audit_logs\\audit_16pt_report_YYYYMMDD_HHMMSS.json）
  - 同步評估 Section VI.3 Gate（檢查 Sections I–V 是否全數收斂且 16 項全數零 FAIL）。

執行方式（PowerShell）：
  cd C:\\OAIF_Project
  .\\.venv\\Scripts\\Activate.ps1
  python .\\06_scripts\\audit_16pt.py
  # 或指定稽核特定檔案：
  python .\\06_scripts\\audit_16pt.py --target ".\\04_locks_raw\\某分節檔.xlsx"
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import openpyxl

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from inventory_audit_readonly import (
    DEFAULT_EN_DOCX_REL,
    DEFAULT_MASTER_DIR_REL,
    DEFAULT_OUT_DIR_REL,
    DEFAULT_RAW_DIR_REL,
    EXPECTED_COLUMNS,
    FORBIDDEN_ZHTW_WORDS,
    VALID_LOCK_STATUSES,
    clean_cell_text,
    compute_sha256_short,
    ensure_inside_workspace,
    extract_docx_outline,
    find_latest_master_workbook,
    inspect_xlsx_workbook,
    normalize_whitespace,
)


# ==============================================================================
# 1. 核心術語錨點與檢查規則常數（對應 GEMINI.md §3.4 & Protocol §5）
# ==============================================================================

# 核心術語三元組錨點（EN 小寫 -> 預期正確繁中譯名）
CORE_ANCHOR_TRIAD: dict[str, str] = {
    "canonical theory domains": "正典化理論域",
    "aligned sapient translator": "意識架構校準者",
    "open axiomatic integration framework inventory normalization table": "開放公理整合框架：正規化概念庫存清單",
    "open axiomatic integration framework": "開放公理整合框架",
    "zero-premise ethics architecture": "零預設前提倫理架構",
    "zero-premise ethics state": "零預設前提倫理狀態",
}

# 必須附加 Col 9 漂移防護註記的邊界／黃區詞類關鍵字（Check #12）
BOUNDARY_TERM_CLASS_KEYWORDS = (
    "boundary-control",
    "drift-risk",
    "yellow-zone",
    "oaif-native",
    "profile-specific",
    "canonical axiom",
    "operational module",
    "governance object",
)

# 黃區模組縮寫清單（GEMINI.md §3.2 / VI.1.4）
YELLOW_ZONE_ABBREVS = {"SFCE", "SCA", "CSSI", "CSSI-IF", "CSSI-OF", "SBMAP", "SBT", "IG-SBTM", "S-Layer"}

# 非標準佔位符（Check #15）
NON_STANDARD_PLACEHOLDERS = {"-", "—", "–", "none", "null", "tbd", "todo", "n.a.", "na", "pending", "?"}

# AST 核准之「第三層：純屬英文詞性／構式變體之良性共用中文白名單」（21 組，2026-11-30 覆核）
# 僅放行完全符合核准集合的英文詞組；未來若有未列於白名單的新英文詞誤撞同中譯，仍會自動觸發 WARN！
AST_APPROVED_BENIGN_POS_GROUPS: dict[str, set[str]] = {
    "來源沿革連結": {"provenance linkage", "provenance links"},
    "保存結構": {"preserve structure", "structure-preserving"},
    "倫理空洞": {"ethical emptiness", "ethically empty"},
    "公理參照": {"axiom-reference", "axiom-references", "axiomatic references"},
    "功能等價性": {"equivalence of function", "functional equivalence"},
    "加註邊界標籤": {"boundary tagging", "boundary-tagged"},
    "原始互動軌跡": {"raw interaction traces", "raw interactional traces"},
    "受限制的操作生態": {"restricted ecology of operations", "restricted operational ecology"},
    "壓縮結構": {"compress structures", "compressed structures"},
    "壓縮表徵": {
        "compress representation",
        "compressed representation",
        "compressed representations",
        "compression representations",
    },
    "操作化": {"operationalization", "operationalize"},
    "暗中夾帶意義": {"smuggle in meanings", "smuggled in a meaning"},
    "概念分類體系": {"concept taxonomy", "conceptual taxonomies"},
    "概念命名": {"concept naming", "conceptual naming"},
    "狹窄的中間位置": {"narrow middle ground", "narrow middle position"},
    "觀測連續性": {"continuity of observation", "observation continuity", "observational continuity"},
    "詮釋層": {"interpretation layer", "interpretive layers"},
    "語義反向流動": {"backward semantic flow", "semantic backflow"},
    "責任錯置": {"misplaced responsibility", "responsibility misallocation"},
    "過度解讀": {"overread", "overreading"},
    "銜接性治理物件": {"bridge governance object", "bridging governance object"},
}

# AST 核准之「方案 A：EN v1.0 修辭同義詞變體白名單」（5 組，2026-11-30 覆核；F13/F10 強化：嚴格綁定版本 v1.0、方向 ZH->EN 與精確 Lock ID 集合）
# 對應 07_audit_logs\en_v1_1_canonicalization_errata.md (ERR-EN-003 .. ERR-EN-007)。
# 在 --release-version v1.1 模式下強制停用（必須為 0 組豁免）。
AST_APPROVED_EN_V1_0_PROSE_SYNONYM_ERRATA: dict[str, dict[str, Any]] = {
    "本體論類別": {
        "terms": {"ontological classes", "ontological categories"},
        "lock_ids": {"III-A-03-c-046", "III-A-03-d-062"},
        "direction": "ZH->EN",
        "version": "v1.0",
        "errata_id": "ERR-EN-003",
    },
    "概念類別": {
        "terms": {"concept categories", "conceptual classes"},
        "lock_ids": {"III-A-01-b-090", "III-A-03-a-050"},
        "direction": "ZH->EN",
        "version": "v1.0",
        "errata_id": "ERR-EN-004",
    },
    "語義類別": {
        "terms": {"semantic classes", "semantic categories"},
        "lock_ids": {"III-A-03-b-106", "III-A-03-g-101"},
        "direction": "ZH->EN",
        "version": "v1.0",
        "errata_id": "ERR-EN-005",
    },
    "獨立公理": {
        "terms": {"independent axiom", "standalone axiom"},
        "lock_ids": {"II-OV-050", "II-06-013"},
        "direction": "ZH->EN",
        "version": "v1.0",
        "errata_id": "ERR-EN-006",
    },
    "輸出一致性": {
        "terms": {"output agreement", "output consistency"},
        "lock_ids": {"I-04-011", "II-04-141"},
        "direction": "ZH->EN",
        "version": "v1.0",
        "errata_id": "ERR-EN-007",
    },
}

# 判斷是否為單一英文詞態變體（用於 Check #5 反向對稱檢查區分「單複數變體」vs「實質不同詞根碰撞」）
def rough_stem(en_text: str) -> str:
    """簡化詞幹比對：移除連字號、括號、冠詞與常見複數尾碼，僅用於分辨良性詞態變體。"""
    s = normalize_whitespace(en_text).lower()
    s = re.sub(r"[-/()]", " ", s)
    tokens = []
    for tok in s.split():
        if tok in {"a", "an", "the", "of", "in", "for"}:
            continue
        if len(tok) > 4 and tok.endswith("ies"):
            tok = tok[:-3] + "y"
        elif len(tok) > 4 and tok.endswith(("ches", "shes", "xes", "zes", "sses")):
            tok = tok[:-2]
        elif len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss"):
            tok = tok[:-1]
        tokens.append(tok)
    return " ".join(sorted(tokens))


# ==============================================================================
# 2. 16 點確定性稽核引擎 (API-SSCI-CHECK)
# ==============================================================================

def make_check_result(
    check_no: int,
    name: str,
    status: str,
    issue_count: int,
    summary: str,
    samples: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """統一封裝單一檢查項目回傳結構。"""
    return {
        "check_no": check_no,
        "name": name,
        "status": status,  # PASS | WARN | FAIL
        "issue_count": issue_count,
        "summary": summary,
        "samples": (samples or [])[:25],
    }


def load_v1_1_outline_carrier(carrier_path: Path) -> dict[str, Any]:
    """從 v1.1 migration_manifest_*.json 載入結構大綱基準（FR13-13 / F10）。"""
    mdata = json.loads(carrier_path.read_text(encoding="utf-8"))
    units: list[dict[str, Any]] = []
    for u in mdata.get("unit_filename_map", []):
        unit_no = int(u["unit_no"])
        if unit_no == 0:
            continue
        sec_key = str(u["section_key"]).strip()
        if sec_key.startswith("VI"):
            major = "Section VI"
        elif sec_key.startswith("V"):
            major = "Section V"
        elif sec_key.startswith("IV"):
            major = "Section IV"
        elif sec_key.startswith("III"):
            major = "Section III"
        elif sec_key.startswith("II"):
            major = "Section II"
        else:
            major = "Section I"
        units.append({"unit_no": unit_no, "section_key": sec_key, "major_section": major})
    return {
        "carrier_type": "v1.1_migration_manifest_json",
        "carrier_path": str(carrier_path),
        "carrier_sha256_short": compute_sha256_short(carrier_path),
        "units": units,
    }


def run_16pt_audit(
    target_xlsx: Path,
    docx_info: dict[str, Any],
    raw_dir: Path,
    is_master_mode: bool,
    release_version: str = "v1.0",
) -> dict[str, Any]:
    """對目標 .xlsx 執行完整 16 項確定性檢查。"""
    wb = openpyxl.load_workbook(target_xlsx, read_only=True, data_only=True)
    sheet_names = list(wb.sheetnames)

    has_locks_sheet = "Terminology Locks" in sheet_names
    primary_sheet_name = "Terminology Locks" if has_locks_sheet else sheet_names[0]
    ws1 = wb[primary_sheet_name]
    raw_rows_1 = [
        (idx, row)
        for idx, row in enumerate(ws1.iter_rows(values_only=True), start=1)
        if any(clean_cell_text(c) != "" for c in row)
    ]

    header_vals: list[str] = []
    if raw_rows_1:
        header_vals = [clean_cell_text(c) for c in raw_rows_1[0][1]]
        while header_vals and header_vals[-1] == "":
            header_vals.pop()

    # 解析 Sheet 1 資料列
    records: list[dict[str, Any]] = []
    for excel_row, row in raw_rows_1[1:]:
        padded = list(row[:9]) + [""] * max(0, 9 - len(row))
        vals = [clean_cell_text(c) for c in padded]
        records.append(
            {
                "excel_row": excel_row,
                "lock_id": vals[0],
                "source_section": vals[1],
                "en_full": vals[2],
                "en_abbrev": vals[3],
                "zhtw_full": vals[4],
                "term_class": vals[5],
                "lock_status": vals[6],
                "note_rationale": vals[7],
                "drift_note": vals[8],
                "raw_col_count": len([c for c in row if clean_cell_text(c) != ""]),
                "vals": vals,
            }
        )

    # 解析 Sheet 2: Usage Notes（若存在）
    has_usage_sheet = "Usage Notes" in sheet_names
    usage_header: list[str] = []
    usage_rows: list[tuple[int, list[str]]] = []
    if has_usage_sheet:
        ws2 = wb["Usage Notes"]
        u_non_empty = [
            (idx, row)
            for idx, row in enumerate(ws2.iter_rows(values_only=True), start=1)
            if any(clean_cell_text(c) != "" for c in row)
        ]
        if u_non_empty:
            usage_header = [clean_cell_text(c) for c in u_non_empty[0][1]]
            while usage_header and usage_header[-1] == "":
                usage_header.pop()
            for idx, r in u_non_empty[1:]:
                vals = [clean_cell_text(c) for c in r]
                while vals and vals[-1] == "":
                    vals.pop()
                usage_rows.append((idx, vals))

    # 若存在 Cross-Section Index（Master 雙層架構），一併讀取涵蓋章節供 VI.3 Gate 評估
    covered_sections_from_index: set[str] = set()
    if "Cross-Section Index" in sheet_names:
        ws4 = wb["Cross-Section Index"]
        for idx, row in enumerate(ws4.iter_rows(values_only=True), start=1):
            if idx == 1:
                continue
            refs_text = clean_cell_text(row[8]) if len(row) > 8 else ""
            for m in re.finditer(r"\(([^()]+)\)", refs_text):
                covered_sections_from_index.add(m.group(1).strip())

    wb.close()

    checks: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # (1) Schema completeness
    # ------------------------------------------------------------------
    missing_cols = [c for c in EXPECTED_COLUMNS if c not in header_vals]
    extra_cols = [c for c in header_vals if c not in EXPECTED_COLUMNS]
    c1_issues = []
    if not has_locks_sheet:
        c1_issues.append({"issue": f"缺少標準工作表名稱 'Terminology Locks'（實際：{primary_sheet_name}）"})
    if missing_cols:
        c1_issues.append({"issue": f"缺少必要欄位：{missing_cols}"})
    if extra_cols:
        c1_issues.append({"issue": f"包含未定義多餘欄位：{extra_cols}"})
    if len(records) == 0:
        c1_issues.append({"issue": "工作表內無任何術語資料列"})
    checks.append(
        make_check_result(
            1,
            "Schema completeness",
            "PASS" if not c1_issues else "FAIL",
            len(c1_issues),
            "9 欄結構完整且具標準工作表 'Terminology Locks'。" if not c1_issues else "工作表名稱或 9 欄結構不完整。",
            c1_issues,
        )
    )

    # ------------------------------------------------------------------
    # (2) Exact 9-column order
    # ------------------------------------------------------------------
    order_ok = tuple(header_vals) == EXPECTED_COLUMNS
    checks.append(
        make_check_result(
            2,
            "Exact 9-column order",
            "PASS" if order_ok else "FAIL",
            0 if order_ok else 1,
            "欄位順序嚴格符合 v1.2+ 9 欄規範與 Cols 3–5 核心三元組不變量。" if order_ok else f"實際標題順序不符：{header_vals}",
            [] if order_ok else [{"expected": list(EXPECTED_COLUMNS), "actual": header_vals}],
        )
    )

    # ------------------------------------------------------------------
    # (3) Missing Lock IDs
    # ------------------------------------------------------------------
    c3 = [{"row": r["excel_row"], "en_full": r["en_full"]} for r in records if not r["lock_id"]]
    checks.append(
        make_check_result(
            3,
            "Missing Lock IDs",
            "PASS" if not c3 else "FAIL",
            len(c3),
            "零缺漏 Lock ID。" if not c3 else f"發現 {len(c3)} 列缺漏 Lock ID。",
            c3,
        )
    )

    # ------------------------------------------------------------------
    # (4) Duplicate Lock IDs
    # ------------------------------------------------------------------
    lid_counter = Counter(r["lock_id"] for r in records if r["lock_id"])
    c4 = [{"lock_id": lid, "count": cnt} for lid, cnt in sorted(lid_counter.items()) if cnt > 1]
    checks.append(
        make_check_result(
            4,
            "Duplicate Lock IDs",
            "PASS" if not c4 else "FAIL",
            len(c4),
            "全部 Lock ID 唯一無重複。" if not c4 else f"發現 {len(c4)} 組重複 Lock ID。",
            c4,
        )
    )

    # ------------------------------------------------------------------
    # (5) EN ↔ ZH-TW symmetry
    # ------------------------------------------------------------------
    en_to_zh: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    zh_to_en: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        en_k = normalize_whitespace(r["en_full"]).lower()
        zh_v = normalize_whitespace(r["zhtw_full"])
        if en_k and zh_v and zh_v != "PENDING_USER_APPROVAL":
            en_to_zh[en_k][zh_v].append(r["lock_id"])
            zh_to_en[zh_v][en_k].append(r["lock_id"])

    fwd_conflicts = [
        {"direction": "EN->ZH", "en_key": en_k, "zhtw_variants": dict(zm)}
        for en_k, zm in sorted(en_to_zh.items())
        if len(zm) > 1
    ]
    rev_distinct_stem = []
    rev_inflection_only = 0
    rev_ast_benign_pos = 0
    rev_en_v1_errata = 0
    for zh_v, em in sorted(zh_to_en.items()):
        if len(em) > 1:
            en_keys_set = set(em.keys())
            em_lock_ids = {lid for lids in em.values() for lid in lids}
            stems = {rough_stem(ek) for ek in en_keys_set}
            err_entry = AST_APPROVED_EN_V1_0_PROSE_SYNONYM_ERRATA.get(zh_v)
            if len(stems) <= 1:
                rev_inflection_only += 1
            elif zh_v in AST_APPROVED_BENIGN_POS_GROUPS and en_keys_set.issubset(AST_APPROVED_BENIGN_POS_GROUPS[zh_v]):
                rev_ast_benign_pos += 1
            elif (
                release_version == "v1.0"
                and err_entry is not None
                and err_entry["version"] == release_version
                and err_entry["direction"] == "ZH->EN"
                and en_keys_set == err_entry["terms"]
                and em_lock_ids == err_entry["lock_ids"]
            ):
                rev_en_v1_errata += 1
            else:
                rev_distinct_stem.append(
                    {
                        "direction": "ZH->EN (distinct stems)",
                        "zhtw": zh_v,
                        "en_terms": sorted(en_keys_set),
                        "lock_ids": sorted(em_lock_ids),
                    }
                )

    if fwd_conflicts:
        c5_status = "FAIL"
    elif rev_distinct_stem:
        c5_status = "WARN" if release_version == "v1.0" else "FAIL"
    else:
        c5_status = "PASS"
    errata_clause = (
        f" ＋ {rev_en_v1_errata} 組 EN v1.0 修辭豁免 [ERR-EN-003..007，已嚴格綁定版本/方向/ID]"
        if release_version == "v1.0"
        else "；v1.1 嚴格零修辭豁免模式 [ERR-EN-003..007 豁免數 = 0]"
    )
    checks.append(
        make_check_result(
            5,
            "EN ↔ ZH-TW symmetry",
            c5_status,
            len(fwd_conflicts) + len(rev_distinct_stem),
            (
                f"正向 EN→ZH 衝突: {len(fwd_conflicts)} 組；"
                f"反向 ZH→EN 未決重疊: {len(rev_distinct_stem)} 組"
                f"（另有 {rev_inflection_only} 組良性單複數 ＋ {rev_ast_benign_pos} 組 AST 詞性白名單"
                f"{errata_clause}）。"
            ),
            fwd_conflicts + rev_distinct_stem,
        )
    )

    # ------------------------------------------------------------------
    # (6) Abbreviation collisions
    # ------------------------------------------------------------------
    abbrev_map: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    c6_issues: list[dict[str, Any]] = []
    for r in records:
        ab = r["en_abbrev"]
        en_k = normalize_whitespace(r["en_full"]).lower()
        # 檢查章節標題列不可綁定非 N/A 縮寫
        if re.match(r"^[IVX]+(?:\.[A-Z])?(?:\.\d+)+(?:\.[a-z])?\s+", r["en_full"]) and ab != "N/A":
            c6_issues.append(
                {
                    "type": "CHAPTER_TITLE_ABBREV",
                    "lock_id": r["lock_id"],
                    "en_full": r["en_full"],
                    "en_abbrev": ab,
                }
            )
        # 檢查 Col 3 不可只寫純縮寫（與 Col 4 完全相同）
        if ab != "N/A" and en_k == ab.lower():
            c6_issues.append(
                {
                    "type": "STANDALONE_ABBREV_IN_COL3",
                    "lock_id": r["lock_id"],
                    "en_full": r["en_full"],
                    "en_abbrev": ab,
                }
            )
        if ab and ab.upper() != "N/A":
            abbrev_map[ab.lower()][en_k].append(r["lock_id"])

    for ab_l, em in sorted(abbrev_map.items()):
        if len(em) > 1:
            c6_issues.append(
                {
                    "type": "ABBREV_1_TO_MANY_COLLISION",
                    "abbrev_lower": ab_l,
                    "en_bindings": {ek: ids[:3] for ek, ids in em.items()},
                }
            )

    checks.append(
        make_check_result(
            6,
            "Abbreviation collisions",
            "PASS" if not c6_issues else "FAIL",
            len(c6_issues),
            "所有非 N/A 縮寫均嚴格遵守 1-to-1 不可變更綁定且章節標題列 Col 4 全為 N/A。" if not c6_issues else f"發現 {len(c6_issues)} 項縮寫碰撞或違規綁定。",
            c6_issues,
        )
    )

    # ------------------------------------------------------------------
    # (7) Synonym drift & forbidden words
    # ------------------------------------------------------------------
    c7_issues: list[dict[str, Any]] = []
    for r in records:
        zh = r["zhtw_full"]
        en_k = normalize_whitespace(r["en_full"]).lower()
        for bad in FORBIDDEN_ZHTW_WORDS:
            if bad in zh:
                c7_issues.append(
                    {
                        "type": "FORBIDDEN_WORD_IN_COL5",
                        "lock_id": r["lock_id"],
                        "word": bad,
                        "en_full": r["en_full"],
                        "zhtw_full": zh,
                    }
                )
        if en_k in CORE_ANCHOR_TRIAD and zh != CORE_ANCHOR_TRIAD[en_k]:
            c7_issues.append(
                {
                    "type": "CORE_ANCHOR_MISMATCH",
                    "lock_id": r["lock_id"],
                    "en_full": r["en_full"],
                    "expected_zhtw": CORE_ANCHOR_TRIAD[en_k],
                    "actual_zhtw": zh,
                }
            )
    checks.append(
        make_check_result(
            7,
            "Synonym drift & forbidden words",
            "PASS" if not c7_issues else "FAIL",
            len(c7_issues),
            "Col 5 零命中禁用詞（語意/模因組/意識架構譯者/加工資訊）且核心術語錨點 100% 一致。" if not c7_issues else f"發現 {len(c7_issues)} 筆禁用詞或核心錨點偏離。",
            c7_issues,
        )
    )

    # ------------------------------------------------------------------
    # (8) Cross-section inconsistency
    # ------------------------------------------------------------------
    c8_issues: list[dict[str, Any]] = []
    # 在單表內檢查是否存在重複 EN full script（若為去重 Master，任何未去重重複列都應警示）
    en_occ_counter = Counter(normalize_whitespace(r["en_full"]).lower() for r in records if r["en_full"])
    dup_en_in_target = [
        {"type": "DUPLICATE_EN_ROW", "en_key": ek, "count": cnt}
        for ek, cnt in sorted(en_occ_counter.items())
        if cnt > 1
    ]
    raw_files_verified = 0
    if is_master_mode:
        c8_issues.extend(dup_en_in_target)
        # 驗證 04_locks_raw\\ 是否尚有未併入主表的新分節檔
        raw_files = sorted(
            p for p in raw_dir.glob("*.xlsx")
            if p.is_file() and not p.name.startswith("~$")
        )
        raw_files_verified = len(raw_files)
        # 以 Cross-Section Index、Sheet 5 Remediation Log 或 Sheet 1 Lock IDs 驗證覆蓋度
        master_known_ids = {r["lock_id"] for r in records if r["lock_id"]}
        if "Cross-Section Index" in sheet_names:
            wb_tmp = openpyxl.load_workbook(target_xlsx, read_only=True, data_only=True)
            for idx_r, row in enumerate(wb_tmp["Cross-Section Index"].iter_rows(values_only=True), start=1):
                if idx_r == 1:
                    continue
                ref_str = clean_cell_text(row[8]) if len(row) > 8 else ""
                for m in re.finditer(r"((?:[IVX]+|V11)-[A-Za-z0-9-]+)\s*\(", ref_str):
                    master_known_ids.add(m.group(1))
            if "Remediation & Entropy Log" in sheet_names:
                for idx_r, row in enumerate(wb_tmp["Remediation & Entropy Log"].iter_rows(values_only=True), start=1):
                    if idx_r == 1:
                        continue
                    lid = clean_cell_text(row[1]) if len(row) > 1 else ""
                    if lid and lid != "WORKBOOK_LEVEL":
                        master_known_ids.add(lid)
            wb_tmp.close()

        for rf in raw_files:
            rw = inspect_xlsx_workbook(rf, is_master=False)
            missing_from_master = [rec["lock_id"] for rec in rw["records"] if rec["lock_id"] and rec["lock_id"] not in master_known_ids]
            if missing_from_master:
                c8_issues.append(
                    {
                        "type": "UNMERGED_RAW_FILE_ROWS",
                        "raw_file": rf.name,
                        "missing_count": len(missing_from_master),
                        "sample_ids": missing_from_master[:5],
                    }
                )
    else:
        c8_issues.extend(dup_en_in_target)

    checks.append(
        make_check_result(
            8,
            "Cross-section inconsistency",
            "PASS" if not c8_issues else "FAIL",
            len(c8_issues),
            (
                f"跨章節完全一致，無重複冗餘列且 04_locks_raw\\ 全部 {raw_files_verified} 個原始檔均已完整追溯納入。"
                if is_master_mode and not c8_issues
                else ("單表無重複冗餘列。" if not c8_issues else f"發現 {len(c8_issues)} 項跨章節不一致或未整合項目。")
            ),
            c8_issues,
        )
    )

    # ------------------------------------------------------------------
    # (9) Native over-translation
    # ------------------------------------------------------------------
    c9_issues: list[dict[str, Any]] = []
    for r in records:
        en = r["en_full"]
        zh = r["zhtw_full"]
        # 檢查版本編號 v2.1 / v3.0 / v2.x 若出現在 EN，繁中譯名不應遺失或改寫版本標記
        for ver in ("v2.1", "v3.0", "v2.x"):
            if ver in en and ver not in zh and zh != "PENDING_USER_APPROVAL":
                c9_issues.append(
                    {
                        "type": "VERSION_TAG_DROPPED",
                        "lock_id": r["lock_id"],
                        "expected_token": ver,
                        "en_full": en,
                        "zhtw_full": zh,
                    }
                )
        # 檢查 OAIF 縮寫在 EN 出現時不應在 Col 5 變成其他縮寫
        if "OAIF" in en and "OAIF" not in zh and "開放公理整合框架" not in zh and zh != "PENDING_USER_APPROVAL":
            c9_issues.append(
                {
                    "type": "OAIF_TAG_DROPPED",
                    "lock_id": r["lock_id"],
                    "en_full": en,
                    "zhtw_full": zh,
                }
            )
    checks.append(
        make_check_result(
            9,
            "Native over-translation",
            "PASS" if not c9_issues else "WARN",
            len(c9_issues),
            "未偵測到 OAIF 原生版本標記／識別符遭過度意譯或遺失。" if not c9_issues else f"發現 {len(c9_issues)} 筆疑似過度翻譯或版本標記遺漏。",
            c9_issues,
        )
    )

    # ------------------------------------------------------------------
    # (10) Established under-translation
    # ------------------------------------------------------------------
    c10_issues: list[dict[str, Any]] = []
    for r in records:
        if "established terminology" in r["term_class"].lower():
            if r["zhtw_full"] == "PENDING_USER_APPROVAL" or not re.search(r"[\u4e00-\u9fff]", r["zhtw_full"]):
                c10_issues.append(
                    {
                        "lock_id": r["lock_id"],
                        "en_full": r["en_full"],
                        "zhtw_full": r["zhtw_full"],
                        "term_class": r["term_class"],
                    }
                )
    checks.append(
        make_check_result(
            10,
            "Established under-translation",
            "PASS" if not c10_issues else "FAIL",
            len(c10_issues),
            "所有 Established terminology 均已提供正式繁中譯名，無翻譯不足。" if not c10_issues else f"發現 {len(c10_issues)} 筆既定術語留白或未譯為中文。",
            c10_issues,
        )
    )

    # ------------------------------------------------------------------
    # (11) Provisional terms falsely marked Confirmed
    # ------------------------------------------------------------------
    c11_issues: list[dict[str, Any]] = []
    for r in records:
        if r["lock_status"] == "Confirmed":
            tc_l = r["term_class"].lower()
            nt_l = r["note_rationale"].lower()
            zh = r["zhtw_full"]
            reasons = []
            if "provisional" in tc_l:
                reasons.append("Term class 含 Provisional")
            if "暫譯" in zh or "暫定" in zh or zh == "PENDING_USER_APPROVAL":
                reasons.append("Col 5 含暫譯／待審標記")
            if any(k in nt_l for k in ("awaiting user", "not newly confirmed")) or "待使用者" in r["note_rationale"]:
                reasons.append("Col 8 註記仍稱待使用者確認")
            if reasons:
                c11_issues.append(
                    {
                        "lock_id": r["lock_id"],
                        "en_full": r["en_full"],
                        "zhtw_full": zh,
                        "reasons": reasons,
                    }
                )
    checks.append(
        make_check_result(
            11,
            "Provisional terms falsely marked Confirmed",
            "PASS" if not c11_issues else "FAIL",
            len(c11_issues),
            "無任何暫定／待審詞條被誤標為 Confirmed。" if not c11_issues else f"發現 {len(c11_issues)} 筆疑為 Provisional 卻誤標 Confirmed。",
            c11_issues,
        )
    )

    # ------------------------------------------------------------------
    # (12) Omitted Col 9 notes on boundary/yellow-zone terms
    # ------------------------------------------------------------------
    c12_issues: list[dict[str, Any]] = []
    for r in records:
        if r["drift_note"].upper() in {"N/A", ""}:
            tc_l = r["term_class"].lower()
            is_boundary = any(kw in tc_l for kw in BOUNDARY_TERM_CLASS_KEYWORDS) or (
                r["en_abbrev"] in YELLOW_ZONE_ABBREVS
            )
            if is_boundary:
                c12_issues.append(
                    {
                        "lock_id": r["lock_id"],
                        "source_section": r["source_section"],
                        "en_full": r["en_full"],
                        "term_class": r["term_class"],
                        "lock_status": r["lock_status"],
                    }
                )
    checks.append(
        make_check_result(
            12,
            "Omitted Col 9 notes on boundary/yellow-zone terms",
            "PASS" if not c12_issues else "WARN",
            len(c12_issues),
            "所有邊界／黃區／高漂移風險詞條皆已具名 Col 9 防漂移註記。" if not c12_issues else f"偵測到 {len(c12_issues)} 筆早期邊界／輪廓型態詞條之 Col 9 仍為 N/A，建議於後續 AST 審核補齊。",
            c12_issues,
        )
    )

    # ------------------------------------------------------------------
    # (13) Usage Notes rows mixed into Terminology Locks
    # ------------------------------------------------------------------
    c13_issues: list[dict[str, Any]] = []
    for r in records:
        if r["lock_id"].lower() in {"topic", "scope", "schema v1.2", "usage notes"} or (
            r["source_section"] == "" and r["en_full"] == ""
        ):
            c13_issues.append({"row": r["excel_row"], "lock_id": r["lock_id"], "vals": r["vals"][:4]})
    checks.append(
        make_check_result(
            13,
            "Usage Notes rows mixed into Terminology Locks",
            "PASS" if not c13_issues else "FAIL",
            len(c13_issues),
            "Sheet 1 'Terminology Locks' 未混入任何 Usage Notes 全域規則列。" if not c13_issues else f"發現 {len(c13_issues)} 筆疑似 Usage Notes 混入 Sheet 1。",
            c13_issues,
        )
    )

    # ------------------------------------------------------------------
    # (14) Term notes misplaced in Usage Notes
    # ------------------------------------------------------------------
    c14_issues: list[dict[str, Any]] = []
    if has_usage_sheet:
        if tuple(usage_header) != ("Topic", "Note"):
            c14_issues.append({"type": "BAD_USAGE_HEADER", "actual_header": usage_header})
        for u_row_idx, u_vals in usage_rows:
            if len(u_vals) > 2:
                c14_issues.append({"type": "EXTRA_COLS_IN_USAGE_NOTES", "row": u_row_idx, "cols": len(u_vals)})
            if u_vals and re.match(r"^[IVX]+-(?:OV|[A-Z]-\d+|\d+)-\d{3}$", u_vals[0]):
                c14_issues.append({"type": "TERM_LOCK_ID_IN_USAGE_NOTES", "row": u_row_idx, "topic": u_vals[0]})
    checks.append(
        make_check_result(
            14,
            "Term notes misplaced in Usage Notes",
            "PASS" if not c14_issues else "FAIL",
            len(c14_issues),
            (
                f"Sheet 2 'Usage Notes' 嚴格遵守 2 欄 (Topic | Note) 規範（共 {len(usage_rows)} 條全域規則），無個別詞條混入。"
                if has_usage_sheet and not c14_issues
                else ("目標檔不含 Usage Notes 工作表（單節檔允許省略）。" if not has_usage_sheet else f"Usage Notes 發現 {len(c14_issues)} 項違規。")
            ),
            c14_issues,
        )
    )

    # ------------------------------------------------------------------
    # (15) Non-standard placeholders or blank cells
    # ------------------------------------------------------------------
    c15_issues: list[dict[str, Any]] = []
    for r in records:
        if r["lock_status"] not in VALID_LOCK_STATUSES:
            c15_issues.append(
                {"type": "INVALID_STATUS_ENUM", "lock_id": r["lock_id"], "value": r["lock_status"]}
            )
        for ci, val in enumerate(r["vals"]):
            col_name = EXPECTED_COLUMNS[ci]
            if val == "":
                c15_issues.append({"type": "BLANK_CELL", "lock_id": r["lock_id"], "column": col_name})
            elif val.lower() in NON_STANDARD_PLACEHOLDERS:
                c15_issues.append(
                    {"type": "NON_STANDARD_PLACEHOLDER", "lock_id": r["lock_id"], "column": col_name, "value": val}
                )
        if "（暫譯）" in r["zhtw_full"] or "(暫譯)" in r["zhtw_full"]:
            c15_issues.append(
                {"type": "INLINE_TENTATIVE_MARKER_IN_COL5", "lock_id": r["lock_id"], "value": r["zhtw_full"]}
            )
    checks.append(
        make_check_result(
            15,
            "Non-standard placeholders or blank cells",
            "PASS" if not c15_issues else "FAIL",
            len(c15_issues),
            "所有儲存格均無空白、無非標準佔位符（如 '-' / 'TBD'）、狀態列舉 100% 合法且 Col 5 無內嵌（暫譯）贅字。" if not c15_issues else f"發現 {len(c15_issues)} 筆空白、非法狀態或非標準佔位符。",
            c15_issues,
        )
    )

    # ------------------------------------------------------------------
    # (16) Legacy v1.1 merged note artifacts
    # ------------------------------------------------------------------
    c16_issues: list[dict[str, Any]] = []
    if len(header_vals) == 8:
        c16_issues.append({"type": "LEGACY_8_COL_SCHEMA", "header": header_vals})
    for r in records:
        nt_l = r["note_rationale"].lower()
        if r["drift_note"].upper() == "N/A" and any(
            k in nt_l for k in ("forbidden paraphrase:", "drift note:", "禁止改寫：", "漂移注意：")
        ):
            c16_issues.append({"type": "MERGED_NOTE_IN_COL8", "lock_id": r["lock_id"], "note": r["note_rationale"][:100]})
    checks.append(
        make_check_result(
            16,
            "Legacy v1.1 merged note artifacts",
            "PASS" if not c16_issues else "FAIL",
            len(c16_issues),
            "無任何 v1.1 舊版 8 欄結構或合併註記殘留。" if not c16_issues else f"發現 {len(c16_issues)} 項舊版 v1.1 合併註記殘留。",
            c16_issues,
        )
    )

    # ------------------------------------------------------------------
    # Section VI.3 Gate 評估（Protocol §5）
    # ------------------------------------------------------------------
    fail_count = sum(1 for c in checks if c["status"] == "FAIL")
    warn_count = sum(1 for c in checks if c["status"] == "WARN")
    pass_count = sum(1 for c in checks if c["status"] == "PASS")

    units_i_to_v = [u["section_key"] for u in docx_info["units"] if u["major_section"] != "Section VI"]
    missing_i_to_v = [s for s in units_i_to_v if s not in covered_sections_from_index]

    if not is_master_mode:
        vi3_gate_status = "N/A (Single-File Audit)"
        vi3_gate_reason = "本次為單檔稽核；Section VI.3 Gate 僅對整合 Master 主表評估。"
    elif fail_count > 0:
        vi3_gate_status = "BLOCKED (16-PT FAIL)"
        vi3_gate_reason = f"尚有 {fail_count} 項 16 點檢查未通過 (FAIL)。"
    elif missing_i_to_v:
        vi3_gate_status = "DEFERRED (SECTIONS I–V INCOMPLETE)"
        vi3_gate_reason = (
            f"16 點稽核硬性檢查已全數零 FAIL（PASS={pass_count}, WARN={warn_count}），"
            f"但 Sections I–V 尚缺 {len(missing_i_to_v)} 節（自 {missing_i_to_v[0]} 起），依規範 §5 維持延後編撰 Section VI.3。"
        )
    else:
        vi3_gate_status = "READY (ALL GATES CLEARED)"
        vi3_gate_reason = "Sections I–V 全數收斂且 16 點稽核全數通過，已滿足編撰 Section VI.3 前置門檻！"

    return {
        "target_file": target_xlsx.name,
        "target_path": str(target_xlsx),
        "target_sha256_short": compute_sha256_short(target_xlsx),
        "release_version": release_version,
        "is_master_mode": is_master_mode,
        "raw_files_verified": raw_files_verified,
        "outline_carrier": {
            "carrier_type": docx_info.get("carrier_type", "v1.0_en_docx"),
            "carrier_path": docx_info.get("carrier_path", str(DEFAULT_EN_DOCX_REL)),
            "carrier_sha256_short": docx_info.get("carrier_sha256_short", docx_info.get("docx_sha256_short", "N/A")),
        },
        "check5_prose_synonym_errata_exemptions_used": rev_en_v1_errata,
        "sheet_names": sheet_names,
        "total_data_rows": len(records),
        "summary": {
            "pass_count": pass_count,
            "warn_count": warn_count,
            "fail_count": fail_count,
            "overall_verdict": "FAIL" if fail_count > 0 else ("PASS_WITH_WARNINGS" if warn_count > 0 else "PASS"),
            "vi3_gate_status": vi3_gate_status,
            "vi3_gate_reason": vi3_gate_reason,
            "sections_i_to_v_covered": len(units_i_to_v) - len(missing_i_to_v),
            "sections_i_to_v_total": len(units_i_to_v),
        },
        "checks": checks,
    }


# ==============================================================================
# 3. 輸出 Markdown 與 JSON 稽核報告
# ==============================================================================

def render_audit_markdown(ts_display: str, audit: dict[str, Any]) -> str:
    s = audit["summary"]
    rel_ver = audit.get("release_version", "v1.0")
    proc_label = "HGPI-SSCI-CHECK (v1.0: API-SSCI-CHECK)" if rel_ver == "v1.1" else "API-SSCI-CHECK"
    carrier = audit.get("outline_carrier", {})
    lines: list[str] = [
        f"# OAIF 確定性 16 點術語鎖稽核報告 ({proc_label} Report)",
        "",
        f"- **稽核時間 (Timestamp)**：`{ts_display}`",
        f"- **版本模式 (Release Version)**：`{rel_ver}`（Check #5 修辭豁免使用數：`{audit.get('check5_prose_synonym_errata_exemptions_used', 0)}`）",
        f"- **受檢檔案 (Target Workbook)**：`{audit['target_file']}`（SHA-256: `{audit['target_sha256_short']}`）",
        f"- **稽核模式**：`{'MASTER_CONSOLIDATED' if audit['is_master_mode'] else 'SINGLE_BATCH'}`（`04_locks_raw\\` 追溯核驗：`{audit.get('raw_files_verified', 0)}` 檔）",
        f"- **結構基準載體 (Outline Carrier)**：`{carrier.get('carrier_type', 'v1.0_en_docx')}` — `{carrier.get('carrier_path', '')}`（SHA-256: `{carrier.get('carrier_sha256_short', 'N/A')}`）",
        f"- **工作表清冊**：`{', '.join(audit['sheet_names'])}`",
        f"- **Sheet 1 術語鎖總列數**：`{audit['total_data_rows']:,}`",
        f"- **總評判定 (Overall Verdict)**：**`{s['overall_verdict']}`**（`PASS`: {s['pass_count']} / `WARN`: {s['warn_count']} / `FAIL`: {s['fail_count']}）",
        f"- **Section VI.3 Gate 判定**：**`{s['vi3_gate_status']}`** — {s['vi3_gate_reason']}",
        "",
        "## 1. 16 點確定性檢查總表 (16-Point Checklist)",
        "",
        "| # | 檢查項目 (Criterion) | 判定 | 異常數 | 檢查摘要 |",
        "| ---: | :--- | :--- | ---: | :--- |",
    ]
    for c in audit["checks"]:
        badge = {"PASS": "✅ PASS", "WARN": "⚠️ WARN", "FAIL": "❌ FAIL"}[c["status"]]
        lines.append(
            f"| {c['check_no']} | {c['name']} | {badge} | {c['issue_count']} | {c['summary'].replace('|', '\\|')} |"
        )

    lines.extend(["", "## 2. WARN / FAIL 項目明細（供 AST 審閱與後續收斂）", ""])
    flagged = [c for c in audit["checks"] if c["status"] != "PASS"]
    if not flagged:
        lines.append("- 全部 16 項檢查皆為 `PASS`，零異常與零警告。")
    else:
        for c in flagged:
            lines.append(f"### Check #{c['check_no']}: {c['name']} (`{c['status']}`, 共 {c['issue_count']} 筆)")
            lines.append("")
            lines.append(f"- **摘要**：{c['summary']}")
            for idx, sample in enumerate(c["samples"], start=1):
                lines.append(f"  {idx}. `{json.dumps(sample, ensure_ascii=False)}`")
            if c["issue_count"] > len(c["samples"]):
                lines.append(f"  - *（僅列出前 {len(c['samples'])} 筆，完整清單請見同時間戳記之 `.json` 報告。）*")
            lines.append("")

    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="OAIF 確定性 16 點術語鎖稽核腳本 (v1.0 API-SSCI-CHECK / v1.1 HGPI-SSCI-CHECK)。預設稽核 05_locks_master\\ 最新主表。"
    )
    parser.add_argument(
        "--workspace-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="授權工作區根目錄（預設 C:\\OAIF_Project）",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="選填：指定要稽核的單一 .xlsx 路徑（未指定時自動挑選 05_locks_master\\ 最新主表）",
    )
    parser.add_argument(
        "--release-version",
        choices=("v1.0", "v1.1"),
        default="v1.0",
        help="指定稽核語料版本（預設 v1.0；v1.1 嚴格停用 ERR-EN-003..007 五組修辭豁免）",
    )
    parser.add_argument(
        "--master-mode",
        action="store_true",
        help="明確強制以 Master 主表模式稽核（含 04_locks_raw\\ 97 檔完整追溯，不受父目錄名稱限制）",
    )
    parser.add_argument(
        "--outline-carrier",
        type=Path,
        default=None,
        help="選填：指定結構大綱載體（v1.0 為 .docx；v1.1 為 migration_manifest_v1_0_to_v1_1.json）",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="選填：指定報告輸出目錄（預設 07_audit_logs\\）",
    )
    parser.add_argument(
        "--out-stem",
        type=str,
        default=None,
        help="選填：指定固定輸出檔名前綴（未指定時為 audit_16pt_report_YYYYMMDD_HHMMSS）",
    )
    return parser.parse_args()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    args = parse_args()
    workspace_root = args.workspace_root.resolve()
    raw_dir = ensure_inside_workspace(workspace_root / DEFAULT_RAW_DIR_REL, workspace_root)
    master_dir = ensure_inside_workspace(workspace_root / DEFAULT_MASTER_DIR_REL, workspace_root)
    out_dir = (
        ensure_inside_workspace(args.out_dir, workspace_root)
        if args.out_dir is not None
        else ensure_inside_workspace(workspace_root / DEFAULT_OUT_DIR_REL, workspace_root)
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.target is not None:
        target_xlsx = ensure_inside_workspace(args.target, workspace_root)
        is_master_mode = bool(args.master_mode) or (target_xlsx.parent.resolve() == master_dir.resolve())
    else:
        target_xlsx = find_latest_master_workbook(master_dir)
        if target_xlsx is None:
            print("[ERROR] 05_locks_master\\ 內找不到任何含 'Terminology Locks' 工作表的主表。", file=sys.stderr)
            return 1
        is_master_mode = True

    if args.outline_carrier is not None:
        carrier_path = ensure_inside_workspace(args.outline_carrier, workspace_root)
        if carrier_path.suffix.lower() == ".json":
            docx_info = load_v1_1_outline_carrier(carrier_path)
        else:
            docx_info = extract_docx_outline(carrier_path)
            docx_info["carrier_type"] = "v1.0_en_docx"
            docx_info["carrier_path"] = str(carrier_path)
            docx_info["carrier_sha256_short"] = compute_sha256_short(carrier_path)
    else:
        en_docx = ensure_inside_workspace(workspace_root / DEFAULT_EN_DOCX_REL, workspace_root)
        docx_info = extract_docx_outline(en_docx)
        docx_info["carrier_type"] = "v1.0_en_docx"
        docx_info["carrier_path"] = str(en_docx)
        docx_info["carrier_sha256_short"] = compute_sha256_short(en_docx)

    now = datetime.now()
    ts_display = now.strftime("%Y-%m-%d %H:%M:%S")
    ts_file = now.strftime("%Y%m%d_%H%M%S")
    stem = args.out_stem if args.out_stem else f"audit_16pt_report_{ts_file}"

    proc_name = "HGPI-SSCI-CHECK" if args.release_version == "v1.1" else "API-SSCI-CHECK"
    print(f"=== OAIF 確定性 16 點稽核開始 ({proc_name} / {args.release_version}) ===")
    print(f"  受檢檔案 : {target_xlsx.name} (master_mode={is_master_mode})")
    audit = run_16pt_audit(
        target_xlsx,
        docx_info,
        raw_dir,
        is_master_mode=is_master_mode,
        release_version=args.release_version,
    )

    out_md = ensure_inside_workspace(out_dir / f"{stem}.md", workspace_root)
    out_json = ensure_inside_workspace(out_dir / f"{stem}.json", workspace_root)

    out_md.write_text(render_audit_markdown(ts_display, audit), encoding="utf-8")
    out_json.write_text(
        json.dumps(
            {
                "schema_version": "oaif_ssci_16pt_audit_v2.1",
                "generated_at": ts_display,
                **audit,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    s = audit["summary"]
    print("")
    print("=== 16 點稽核結果摘要 ===")
    for c in audit["checks"]:
        print(f"  [{c['status']:4s}] #{c['check_no']:02d} {c['name']:46s} | issues={c['issue_count']}")
    print("")
    print(f"  總評判定 (Overall Verdict) : {s['overall_verdict']} (PASS={s['pass_count']}, WARN={s['warn_count']}, FAIL={s['fail_count']})")
    print(f"  Section VI.3 Gate          : {s['vi3_gate_status']}")
    print(f"  Sections I-V 涵蓋進度      : {s['sections_i_to_v_covered']} / {s['sections_i_to_v_total']}")
    print(f"  [OUTPUT MD]   {out_md}")
    print(f"  [OUTPUT JSON] {out_json}")

    # 若存在硬性 FAIL 則回傳非零退出碼（便於未來自動化管線或 MCP 閘門攔截）
    return 0 if s["fail_count"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
