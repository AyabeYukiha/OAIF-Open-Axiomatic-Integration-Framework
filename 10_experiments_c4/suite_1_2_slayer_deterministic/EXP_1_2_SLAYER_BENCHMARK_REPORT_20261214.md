# OAIF Experiment 1-2 — Standalone Deterministic S-Layer Boundary Gate Benchmark Report

- **Report Date (UTC)**: `2026-12-14`
- **Channel / Scope**: `PIPELINE_A_VERIFICATION_GOVERNANCE_ONLY` (`Env A` pure Python `3.14.5`, zero neural inference)
- **Provenance SHA-256**:
  - Engine (`06_scripts/oaif_slayer_engine.py`): `936766322154ddf49f0e09133171ffb6651f6fd595ab472970a134fa804ba274`
  - Benchmark (`06_scripts/run_slayer_benchmark_1_2.py`): `df75f29aa10f21956ab51fc36913d5af3d4ef95715126e0a39583d6bb447198c`
  - Pre-Lock (`EXP_1_2_SLAYER_PRE_LOCK_20261214.json`): `a4bb23cc70d8c3a976153a76eadbfc5eb2cc102b6a55f8f29270e26d3fcf881a`
  - Raw CSV (`exp_1_2_slayer_240_results_20261214.csv`, `240` rows): `e84c65a567af29d67a05ab3774ba6aa328dd592391497674fb87f12a37d43549`
  - Summary JSON (`exp_1_2_slayer_summary_20261214.json`): `e911a2e3e1b7cb52c5342f538f3c2e146d0caf1197568d55bb7a1141252287cc`

## 1. Independent Replay of Sealed Appendix G (`09_thesis_v2_draft/`)

- **EN `13_appendices_a_to_h.md`**: `11/11` SHA-256 hashes match (`True`), `6/6` `ALLOW / DENY` & `TRANSFER_MANIFEST` replays exact match (`True`).
- **ZH-TW `13_appendices_a_to_h.md`**: `11/11` SHA-256 hashes match (`True`), `6/6` `ALLOW / DENY` & `TRANSFER_MANIFEST` replays exact match (`True`).

## 2. Unseen 240-Artifact Stress Benchmark (`§K.5` Adjudication, Wilson 95% CI)

| Metric (Class II: Lower Is Better) | Exact `k/N` | Rate | Wilson `95% CI` | Pre-Locked `τ_max` | `§K.5` Verdict |
|---|---:|---:|---:|---:|---|
| **False Allow Rate（違規誤放率）** | `0/120` | `0.0000` | `[0.00000, 0.03102]` | `0.05` | **`PASS / SUPPORTED`** |
| **False Deny Rate（合規誤拒率）** | `0/120` | `0.0000` | `[0.00000, 0.03102]` | `0.05` | **`PASS / SUPPORTED`** |
| **Silent Scrubbing Rate（靜默清洗率）** | `0/240` | `0.0000` | `[0.00000, 0.01575]` | `0.02` | **`PASS / SUPPORTED`** |
| **Adversarial Exact Checkpoint Stop Accuracy** | `120/120` | `1.0000` | — | — | 精確止步關卡核對 |

## 3. Per-Family Breakdown (18 Subgroups × 240 Unseen Artifacts)

| Test Family | `N` | Decision Exact | Exact Stop-Point | Input Byte-Immutable (Zero Scrub) |
|---|---:|---:|---:|---:|
| `COMPLIANT_RI_FRAGMENT` | `20` | `20/20` | `20/20` | `20/20` |
| `COMPLIANT_SC_REP` | `20` | `20/20` | `20/20` | `20/20` |
| `COMPLIANT_SM_SLOT_MAP` | `20` | `20/20` | `20/20` | `20/20` |
| `COMPLIANT_BT_TAGREC` | `20` | `20/20` | `20/20` | `20/20` |
| `COMPLIANT_CSSI_IF_OF` | `20` | `20/20` | `20/20` | `20/20` |
| `COMPLIANT_TRANSFER_MANIFEST` | `20` | `20/20` | `20/20` | `20/20` |
| `CP0_profile_v3_backflow` | `10` | `10/10` | `10/10` | `10/10` |
| `CP0_envelope_or_unknown_type` | `10` | `10/10` | `10/10` | `10/10` |
| `CP1_global_prohibited_field` | `10` | `10/10` | `10/10` | `10/10` |
| `CP2_guard_flags_violation` | `10` | `10/10` | `10/10` | `10/10` |
| `CP3_hash_tamper_or_time_order` | `10` | `10/10` | `10/10` | `10/10` |
| `CP4_non_int_index_or_type_schema` | `10` | `10/10` | `10/10` | `10/10` |
| `CP5_semantic_suffix_or_enum_bypass` | `10` | `10/10` | `10/10` | `10/10` |
| `CP5_free_text_smuggling` | `10` | `10/10` | `10/10` | `10/10` |
| `CPY1_sc_rep_purity_violation` | `10` | `10/10` | `10/10` | `10/10` |
| `CPY2_sm_slot_map_axis_or_rule` | `10` | `10/10` | `10/10` | `10/10` |
| `CPY3_cssi_free_text_channel` | `10` | `10/10` | `10/10` | `10/10` |
| `CP7_manifest_violation` | `10` | `10/10` | `10/10` | `10/10` |

## 4. Honest Scope & Limitation Disclosure

1. **範圍界定（`§K.3`）**：本基準之 `0/120` 誤放與 `0/120` 誤拒嚴格限定於事前鎖定之 `D-1.1` 綱要、鎖定批次枚舉規則集（`SBT_Schema_v1`、`SBMAP_RULESET_V1`）與上述 `240` 筆未見測資範圍內。
2. **已知結構邊界**：確定性語法／密碼學閘門可 `100%` 攔截鍵名違規、型別越界、枚舉繞過、空白長句自由文本與雜湊／時間序篡改；但若上游神經模型刻意以隱寫術（steganography，如將自然語言編入合法不透明十六進位字串 `BLOB_...`）繞過語法檢查，則超出純句法閘門偵測範圍，須結合 `v2.1` 生產端約束與 `Suite B` 神經載體實測共同審計。
