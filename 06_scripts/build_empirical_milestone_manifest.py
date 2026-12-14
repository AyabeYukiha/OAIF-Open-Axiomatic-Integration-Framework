r"""
OAIF Four-Suite Empirical Milestone & GitHub/Zenodo Artifact Manifest Builder
=============================================================================
純確定性 Python 標準函式庫（Env A），直接從磁碟原始位元組計算完整 64 碼 SHA-256，
自動產出：
  1. `07_audit_logs/OAIF_Milestone_4Suites_Empirical_Closure_20261214.json`
  2. `12_github_release_staging/ARTIFACT_MANIFEST.json`
  3. `12_github_release_staging/SHA256SUMS.txt`
並隨即重讀驗證每筆雜湊 100% 吻合（零手工抄寫錯誤）。
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List


ROOT = Path(r"C:\OAIF_Project")
EXP_ROOT = ROOT / "10_experiments_c4"
STAGE_DIR = ROOT / "12_github_release_staging"
MILESTONE_OUT = ROOT / "07_audit_logs" / "OAIF_Milestone_4Suites_Empirical_Closure_20261214.json"

NEW_SCRIPTS = [
    "06_scripts/run_suite_a_intergenerational_sim.py",
    "06_scripts/oaif_slayer_engine.py",
    "06_scripts/run_slayer_benchmark_1_2.py",
    "06_scripts/build_suite_b_prelock_package.py",
    "06_scripts/probe_lmstudio_suite_b.py",
    "06_scripts/probe_gemma_thinking_v2.py",
    "06_scripts/run_suite_b_lmstudio.py",
    "06_scripts/run_exp3_pytorch_whitebox.py",
    "06_scripts/export_thesis_v2_reading_copies.py",
    "06_scripts/build_empirical_milestone_manifest.py",
]

RELEASE_DOCS = [
    "12_github_release_staging/README.md",
    "12_github_release_staging/REPRODUCIBILITY.md",
    "12_github_release_staging/CITATION.cff",
    "12_github_release_staging/GITHUB_ZENODO_PUBLISHING_GUIDE_ZHTW.md",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_entry(rel_posix: str, category: str) -> Dict[str, Any]:
    p = ROOT / rel_posix
    if not p.exists():
        raise FileNotFoundError(f"Missing expected artifact: {p}")
    return {
        "path": rel_posix,
        "category": category,
        "bytes": p.stat().st_size,
        "sha256": sha256_file(p),
    }


def main():
    generated_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. 蒐集 10_experiments_c4 全部實證檔案（依子套件分類）
    suite_map = {
        "suite_a_intergenerational": "EXP_SUITE_A_INTERGENERATIONAL",
        "suite_1_2_slayer_deterministic": "EXP_1_2_SLAYER_DETERMINISTIC",
        "suite_b_sandbox": "EXP_SUITE_B_LOCAL_OPEN_WEIGHT",
        "exp3_pytorch_whitebox": "EXP_3_PYTORCH_WHITEBOX",
    }
    exp_entries: List[Dict[str, Any]] = []
    for sub, cat in suite_map.items():
        sub_dir = EXP_ROOT / sub
        for p in sorted([x for x in sub_dir.rglob("*") if x.is_file()]):
            rel = p.relative_to(ROOT).as_posix()
            exp_entries.append(file_entry(rel, cat))

    script_entries = [file_entry(s, "SCRIPT_DETERMINISTIC_OR_HARNESS") for s in sorted(NEW_SCRIPTS)]
    doc_entries = [file_entry(d, "RELEASE_STAGING_DOC") for d in sorted(RELEASE_DOCS)]

    all_entries = sorted(exp_entries + script_entries + doc_entries, key=lambda e: e["path"])

    # 計算決定性封包根雜湊（對 (path, sha256) 依路徑排序緊湊 JSON 計算 SHA-256）
    root_basis = [[e["path"], e["sha256"]] for e in all_entries]
    empirical_root_sha256 = hashlib.sha256(
        json.dumps(root_basis, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()

    # 2. 寫出 SHA256SUMS.txt（標準 sha256sum 雙空白格式）
    sums_path = STAGE_DIR / "SHA256SUMS.txt"
    sums_lines = [f"{e['sha256']}  {e['path']}" for e in all_entries]
    sums_path.write_text("\n".join(sums_lines) + "\n", encoding="utf-8")
    sums_sha = sha256_file(sums_path)

    # 3. 寫出機讀總入口 ARTIFACT_MANIFEST.json（專為未來 LLM 與自動化驗證代理設計）
    artifact_manifest = {
        "schema_version": "OAIF_ARTIFACT_MANIFEST_V1",
        "project": "Open Axiomatic Integration Framework (OAIF)",
        "author_ast": "Yi-Wei \"Charlotte\" Lee（李翊維）",
        "generated_utc": generated_utc,
        "empirical_package_root_sha256": empirical_root_sha256,
        "sha256sums_file": {"path": "12_github_release_staging/SHA256SUMS.txt", "sha256": sums_sha},
        "sealed_canonical_baselines_unmodified": {
            "inventory_v1_1": {
                "dir": "08_inventory_v1_1/",
                "git_commit": "845086b",
                "package_root_sha12": "907A7CCF75B2",
                "master_locks_json_sha12": "E83D2A7CE112",
                "active_locks": 4585,
                "audit_16pt": "16/16 PASS",
            },
            "thesis_v2_0": {
                "dir": "09_thesis_v2_draft/",
                "git_commit": "1bd2303",
                "package_root_sha12": "29EAB7C31489",
                "files": 47,
                "dual_node_closure": "0-Defect CLOSED (Astra 2026-12-14 02:02:24 GMT)",
                "empirical_integration_status": "PENDING_THESIS_V2_1_MERGE",
            },
        },
        "empirical_suites": {
            "suite_a_intergenerational": {
                "appendix_ref": "Appendix K §K.2",
                "status": "COMPLETED_V2_SYMMETRIC (v1 diagnostic preserved)",
                "report": "10_experiments_c4/suite_a_intergenerational/SUITE_A_V2_EXECUTION_REPORT_20261214.md",
                "pre_lock_v2": "10_experiments_c4/suite_a_intergenerational/SUITE_A_PRE_EXECUTION_LOCK_v2_20261214.json",
                "summary_v2": "10_experiments_c4/suite_a_intergenerational/suite_a_v2_execution_summary_20261214.json",
                "raw_csv_v2": "10_experiments_c4/suite_a_intergenerational/suite_a_v2_raw_replicates_20261214.csv",
                "runs": 3200,
            },
            "exp_1_2_slayer_deterministic": {
                "appendix_ref": "Appendix D / E / F / G",
                "status": "COMPLETED_ENV_A_DETERMINISTIC",
                "report": "10_experiments_c4/suite_1_2_slayer_deterministic/EXP_1_2_SLAYER_BENCHMARK_REPORT_20261214.md",
                "pre_lock": "10_experiments_c4/suite_1_2_slayer_deterministic/EXP_1_2_SLAYER_PRE_LOCK_20261214.json",
                "summary": "10_experiments_c4/suite_1_2_slayer_deterministic/exp_1_2_slayer_summary_20261214.json",
                "raw_csv": "10_experiments_c4/suite_1_2_slayer_deterministic/exp_1_2_slayer_240_results_20261214.csv",
                "unseen_artifacts": 240,
            },
            "suite_b_local_open_weight": {
                "appendix_ref": "Appendix K §K.3",
                "status": "COMPLETED_V2_SYMMETRIC_260_CALLS (v1 512-tok starvation control preserved)",
                "carriers": ["google/gemma-4-e4b (Q4_K_M, VLM)", "openai/gpt-oss-20b (MXFP4, LLM)"],
                "report": "10_experiments_c4/suite_b_sandbox/SUITE_B_EXECUTION_REPORT_20261214.md",
                "pre_lock_v2": "10_experiments_c4/suite_b_sandbox/SUITE_B_PRE_EXECUTION_LOCK_v2_20261214.json",
                "summary_v2": "10_experiments_c4/suite_b_sandbox/suite_b_v2_execution_summary_20261214.json",
                "summary_v1_starvation": "10_experiments_c4/suite_b_sandbox/suite_b_v1_starvation_summary_20261214.json",
                "raw_ledger_v2": "10_experiments_c4/suite_b_sandbox/raw_logs/suite_b_v2_calls_ledger.jsonl",
                "calls": 260,
            },
            "exp_3_pytorch_whitebox": {
                "appendix_ref": "Appendix K §K.1 / Ch. 10 (White-Box Logprobs, SVD erank, CKA)",
                "status": "COMPLETED_ENV_B_PYTORCH_FP16",
                "models": ["EleutherAI/pythia-410m-deduped", "EleutherAI/pythia-1b-deduped"],
                "report": "10_experiments_c4/exp3_pytorch_whitebox/EXP_3_PYTORCH_WHITEBOX_REPORT_20261214.md",
                "pre_lock": "10_experiments_c4/exp3_pytorch_whitebox/EXP_3_PYTORCH_PRE_EXECUTION_LOCK_20261214.json",
                "summary": "10_experiments_c4/exp3_pytorch_whitebox/exp3_pytorch_whitebox_summary_20261214.json",
                "raw_w1_csv": "10_experiments_c4/exp3_pytorch_whitebox/exp3_w1_whitebox_logprobs_raw_20261214.csv",
                "w1_rows": 400,
            },
            "suite_c_external_human_and_lean4": {
                "appendix_ref": "Appendix K §K.4",
                "status": "PENDING_EXTERNAL_PRE_REGISTRATION",
            },
        },
        "files_count": len(all_entries),
        "total_bytes": sum(e["bytes"] for e in all_entries),
        "files": all_entries,
    }
    manifest_path = STAGE_DIR / "ARTIFACT_MANIFEST.json"
    manifest_path.write_text(json.dumps(artifact_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest_sha = sha256_file(manifest_path)

    # 4. 寫出正式里程碑封存檔至 07_audit_logs/
    milestone = {
        "milestone_id": "OAIF_MILESTONE_4SUITES_EMPIRICAL_CLOSURE_20261214",
        "generated_utc": generated_utc,
        "empirical_package_root_sha256": empirical_root_sha256,
        "artifact_manifest_sha256": manifest_sha,
        "sha256sums_sha256": sums_sha,
        "file_counts": {
            "experiments_10_experiments_c4": len(exp_entries),
            "scripts_06_scripts": len(script_entries),
            "release_docs_12_github_release_staging": len(doc_entries) + 2,
            "indexed_entries": len(all_entries),
        },
        "total_indexed_bytes": sum(e["bytes"] for e in all_entries),
        "prior_sealed_milestones": {
            "inventory_v1_1_commit": "845086b",
            "thesis_v2_0_commit": "1bd2303",
        },
    }
    MILESTONE_OUT.write_text(json.dumps(milestone, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    milestone_sha = sha256_file(MILESTONE_OUT)

    # 5. 立即獨立重讀 SHA256SUMS.txt 自我複驗
    verify_lines = [l.strip().split("  ", 1) for l in sums_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    mismatches = [rel for h, rel in verify_lines if sha256_file(ROOT / rel) != h]
    if mismatches:
        raise RuntimeError(f"SELF-VERIFY FAILED: {mismatches}")

    print(f"MILESTONE_BUILT | indexed={len(all_entries)} | bytes={sum(e['bytes'] for e in all_entries)} | verify={len(verify_lines)}/{len(verify_lines)} MATCH")
    print(f"EMPIRICAL_ROOT_SHA256 | {empirical_root_sha256}")
    print(f"ARTIFACT_MANIFEST     | sha12={manifest_sha[:12].upper()}")
    print(f"SHA256SUMS            | sha12={sums_sha[:12].upper()}")
    print(f"MILESTONE_JSON        | sha12={milestone_sha[:12].upper()}")


if __name__ == "__main__":
    main()
