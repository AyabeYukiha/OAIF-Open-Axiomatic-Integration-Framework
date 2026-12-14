# -*- coding: utf-8 -*-
r"""
OAIF v2.1 Unified GitHub / Zenodo / arXiv Preprint Release Packager (Env A)
===========================================================================
Strictly read-only against 08_inventory_v1_1/, 09_thesis_v2_draft/,
10_experiments_c4/, 12_github_release_staging/, and 13_thesis_v2_1_empirical/.
Stages a turnkey, publication-ready release bundle inside the isolated folder:
  C:\OAIF_Project\14_arxiv_zenodo_release_staging\
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(r"C:\OAIF_Project")
V21_DIR = ROOT / "13_thesis_v2_1_empirical"
OUT_DIR = ROOT / "14_arxiv_zenodo_release_staging"
ARXIV_DIR = OUT_DIR / "arxiv_bundle"
FIG_DIR = ARXIV_DIR / "figures"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def strip_yaml_frontmatter(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                return "\n".join(lines[idx + 1 :]).lstrip("\n")
    return text


def build_bibtex_14() -> str:
    return r"""% OAIF Main Thesis v2.1 — Synchronized 14-Entry BibTeX Bibliography
% Generated deterministically to mirror references/oaif_thesis_v2_1_endnote_x9.ris (SHA12: A32F3E9D030B).
% Part I: OAIF-LIT Metadata-Only External Scholarly Literature (10 Entries)

@inproceedings{bender2021stochastic,
  author    = {Bender, Emily M. and Gebru, Timnit and McMillan-Major, Angelina and Shmitchell, Shmargaret},
  title     = {On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?},
  booktitle = {Proceedings of the 2021 ACM Conference on Fairness, Accountability, and Transparency (FAccT '21)},
  year      = {2021},
  pages     = {610--623},
  doi       = {10.1145/3442188.3445922},
  note      = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Bender et al. 2021)}
}

@incollection{bennett1988logical,
  author    = {Bennett, Charles H.},
  title     = {Logical Depth and Physical Complexity},
  booktitle = {The Universal Turing Machine: A Half-Century Survey},
  editor    = {Herken, Rolf},
  publisher = {Oxford University Press},
  year      = {1988},
  pages     = {227--257},
  note      = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Bennett 1988)}
}

@inproceedings{biderman2023pythia,
  author    = {Biderman, Stella and Schoelkopf, Hailey and Anthony, Quentin Gregory and Bradley, Herbie and O'Brien, Kyle and Hallahan, Eric and Khan, Mohammad Aflah and Purohit, Shivanshu and Prashanth, USVSN Sai and Raff, Edward and Skowron, Aviya and Sutawika, Lintang and van der Wal, Oskar},
  title     = {Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling},
  booktitle = {Proceedings of the 40th International Conference on Machine Learning (ICML 2023)},
  series    = {PMLR},
  volume    = {202},
  year      = {2023},
  pages     = {2397--2430},
  url       = {https://arxiv.org/abs/2304.01373},
  note      = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Biderman et al. 2023)}
}

@article{huang2025hallucination,
  author  = {Huang, Lei and Yu, Weijiang and Ma, Weitao and Zhong, Weihong and Feng, Zhangyin and Wang, Haotian and Chen, Qianglong and Peng, Weihua and Feng, Xiaocheng and Qin, Bing and Liu, Ting},
  title   = {A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions},
  journal = {ACM Transactions on Information Systems},
  volume  = {43},
  number  = {2},
  pages   = {42:1--42:55},
  year    = {2025},
  doi     = {10.1145/3703155},
  note    = {OAIF-LIT metadata-only entry; Article 42; Chicago 18th Author-Date key: (Huang et al. 2025)}
}

@misc{kaplan2020scaling,
  author       = {Kaplan, Jared and McCandlish, Sam and Henighan, Tom and Brown, Tom B. and Chess, Benjamin and Child, Rewon and Gray, Scott and Radford, Alec and Wu, Jeffrey and Amodei, Dario},
  title        = {Scaling Laws for Neural Language Models},
  year         = {2020},
  eprint       = {2001.08361},
  archivePrefix= {arXiv},
  url          = {https://arxiv.org/abs/2001.08361},
  note         = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Kaplan et al. 2020)}
}

@inproceedings{kornblith2019cka,
  author    = {Kornblith, Simon and Norouzi, Mohammad and Lee, Honglak and Hinton, Geoffrey},
  title     = {Similarity of Neural Network Representations Revisited},
  booktitle = {Proceedings of the 36th International Conference on Machine Learning (ICML 2019)},
  series    = {PMLR},
  volume    = {97},
  year      = {2019},
  pages     = {3519--3529},
  url       = {https://arxiv.org/abs/1905.00414},
  note      = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Kornblith et al. 2019)}
}

@misc{odrzywolek2026eml,
  author       = {Odrzywo{\l}ek, Andrzej},
  title        = {All Elementary Functions from a Single Binary Operator},
  year         = {2026},
  eprint       = {2603.21852},
  archivePrefix= {arXiv},
  url          = {https://arxiv.org/abs/2603.21852},
  note         = {OAIF-LIT metadata-only entry; cited strictly as [HEURISTIC-ANALOGY]; Chicago 18th Author-Date key: (Odrzywołek 2026)}
}

@inproceedings{roy2007erank,
  author    = {Roy, Olivier and Vetterli, Martin},
  title     = {The Effective Rank: A Measure of Effective Dimensionality},
  booktitle = {Proceedings of the 15th European Signal Processing Conference (EUSIPCO 2007)},
  year      = {2007},
  pages     = {606--610},
  url       = {https://www.eurasip.org/Proceedings/Eusipco/Eusipco2007/Papers/a5p-h05.pdf},
  note      = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Roy and Vetterli 2007)}
}

@inproceedings{xu2020usable,
  author    = {Xu, Yilun and Zhao, Shengjia and Song, Jiaming and Stewart, Russell and Ermon, Stefano},
  title     = {A Theory of Usable Information under Computational Constraints},
  booktitle = {International Conference on Learning Representations (ICLR 2020)},
  year      = {2020},
  url       = {https://arxiv.org/abs/2002.10689},
  note      = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Xu et al. 2020)}
}

@inproceedings{yan2025semanticcamo,
  author    = {Yan, Jihui and Yang, Xiaocui and Wang, Daling and Feng, Shi and Zhang, Yifei and Zhao, Yinzhi},
  title     = {SemanticCamo: Jailbreaking Large Language Models through Semantic Camouflage},
  booktitle = {Findings of the Association for Computational Linguistics: ACL 2025},
  address   = {Vienna, Austria},
  publisher = {Association for Computational Linguistics},
  pages     = {14427--14452},
  year      = {2025},
  doi       = {10.18653/v1/2025.findings-acl.745},
  url       = {https://aclanthology.org/2025.findings-acl.745/},
  note      = {OAIF-LIT metadata-only entry; Chicago 18th Author-Date key: (Yan et al. 2025)}
}

% Part II: AST_CONFIG AI-Co-Developed Structural Provenance (4 Entries — Non-Authorship Layer)

@misc{openai2025oaif,
  author       = {{OpenAI}},
  title        = {ChatGPT (GPT-5.1 / GPT-5.2) --- Collaborative Structural Formalizations for the Open Axiomatic Integration Framework (OAIF v2.1/v3.0 Initial Manuscript and Appendix Verification Blueprints)},
  howpublished = {December 2025 Session Archives; Human AST: Yi-Wei "Charlotte" Lee},
  year         = {2025},
  note         = {AST_CONFIG non-authorship provenance record (Appendix H); Chicago 18th Author-Date key: (OpenAI 2025)}
}

@misc{openai2026astra,
  author       = {{OpenAI}},
  title        = {ChatGPT (ChatGPT 6.2, Astra Read-Only Audit Lineage) --- Cross-Architecture Red-Team Audits and Normalization Specifications for OAIF Inventory v1.1 and Main Thesis v2.0},
  howpublished = {2026 Read-Only Audit Archives; Human AST: Yi-Wei "Charlotte" Lee},
  year         = {2026},
  note         = {AST_CONFIG non-authorship provenance record (Appendix H); Chicago 18th Author-Date key: (OpenAI 2026)}
}

@misc{deepmind2026a,
  author       = {{DeepMind}},
  title        = {Gemini (Gemini 3.1 Pro) --- Early Structural Formalizations for OAIF Open Exploration Pillar and Interpretative Information Entropy (IIE)},
  howpublished = {2026 Exploration Session Archives; Human AST: Yi-Wei "Charlotte" Lee},
  year         = {2026},
  note         = {AST_CONFIG non-authorship provenance record (Appendix H); Chicago 18th Author-Date key: (DeepMind 2026a)}
}

@misc{deepmind2026b,
  author       = {{DeepMind}},
  title        = {Gemini (Gemini 4, Argon and Neon Session Lineages) --- Bilingual Normalization (Inventory v1.1), Cross-Platform Audit Adaptation, Main Thesis v2.0--v2.1 Drafting, and Empirical Verification Harnesses},
  howpublished = {2026 Normalization, Drafting, and Empirical Verification Archives; Human AST: Yi-Wei "Charlotte" Lee},
  year         = {2026},
  note         = {AST_CONFIG non-authorship provenance record (Appendix H); Chicago 18th Author-Date key: (DeepMind 2026b)}
}
"""


def merge_bilingual_md(lang_subdir: str, title: str, lang_tag: str, pkg_root_sha12: str) -> str:
    files = sorted((V21_DIR / lang_subdir).glob("*.md"))
    if len(files) != 16:
        raise RuntimeError(f"Expected 16 markdown files in {lang_subdir}")
    parts = [
        "---",
        'title: "' + title + '"',
        'author: "Yi-Wei \\"Charlotte\\" Lee"',
        'orcid: "https://orcid.org/0009-0008-0492-0935"',
        'date: "2026-12-14"',
        f'version: "v2.1_empirical (Package Root {pkg_root_sha12})"',
        f'language: "{lang_tag}"',
        'bibliography: "oaif_thesis_v2_1_bibtex.bib"',
        "---",
        "",
    ]
    for p in files:
        parts.append(strip_yaml_frontmatter(p.read_text(encoding="utf-8")).strip())
        parts.append("\n---\n")
    return "\n".join(parts).rstrip("\n-\n") + "\n"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ARXIV_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Compute SHA256SUMS_V2_1_THESIS.txt over all 49 canonical files of 13_thesis_v2_1_empirical/
    v21_files = sorted(p for p in V21_DIR.rglob("*") if p.is_file())
    sum_lines = [f"{sha256_file(p).lower()}  13_thesis_v2_1_empirical/{p.relative_to(V21_DIR).as_posix()}\n" for p in v21_files]
    rel_sum_lines = [f"{sha256_file(p).lower()}  {p.relative_to(V21_DIR).as_posix()}\n" for p in v21_files]
    v21_root = hashlib.sha256("".join(rel_sum_lines).encode("utf-8")).hexdigest().upper()
    v21_root_12 = v21_root[:12]

    sums_path = OUT_DIR / "SHA256SUMS_V2_1_THESIS.txt"
    sums_path.write_text("".join(sum_lines), encoding="utf-8")

    # 2. Build merged EN & ZH-TW Markdown + BibTeX + RIS + FIG_01..07 SVGs inside arxiv_bundle/
    en_merged = merge_bilingual_md(
        "en_md",
        "Open Axiomatic Integration Framework (OAIF): Semantic Stability, Endogenous Ethical Origin, and Interpretative Information Entropy as Dual-Pillar Preconditions for Artificial General Intelligence",
        "EN",
        v21_root_12,
    )
    zh_merged = merge_bilingual_md(
        "zhtw_md",
        "開放公理整合框架（OAIF）：作為通用型人工智慧雙支柱前提條件的語義穩定性、內生倫理起源與譯理資訊熵",
        "ZH-TW",
        v21_root_12,
    )
    (ARXIV_DIR / "OAIF_Thesis_v2_1_EN_Complete.md").write_text(en_merged, encoding="utf-8")
    (ARXIV_DIR / "OAIF_Thesis_v2_1_ZHTW_Complete.md").write_text(zh_merged, encoding="utf-8")
    shutil.copy2(V21_DIR / "references/oaif_thesis_v2_1_endnote_x9.ris", ARXIV_DIR / "oaif_thesis_v2_1_endnote_x9.ris")
    (ARXIV_DIR / "oaif_thesis_v2_1_bibtex.bib").write_text(build_bibtex_14(), encoding="utf-8")
    for svg in sorted((V21_DIR / "diagrams").glob("*.svg")):
        shutil.copy2(svg, FIG_DIR / svg.name)

    # 3. Write CITATION_V2_1.cff
    citation_cff = f"""cff-version: 1.2.0
title: "Open Axiomatic Integration Framework (OAIF) v2.1: Dual-Pillar Main Thesis, Normalized Terminology Inventory v1.1, and Consumer-Hardware Four-Suite Empirical Verification Archive"
message: "If you use this framework, normalized terminology locks, or empirical verification suites, please cite this work as below."
type: software
authors:
  - family-names: "Lee"
    given-names: "Yi-Wei \\"Charlotte\\""
    orcid: "https://orcid.org/0009-0008-0492-0935"
version: "2.1.0-preprint"
date-released: "2026-12-14"
license: "CC-BY-4.0"
keywords:
  - "AI alignment"
  - "Open Axiomatic Integration Framework"
  - "OAIF"
  - "Zero-Premise Ethics Architecture"
  - "Interpretative Information Entropy"
  - "Semantic Boundary Layer"
  - "Terminology Locks"
  - "Reproducible verification"
abstract: >-
  Complete bilingual (EN / ZH-TW) preprint and reproducibility archive for the Open Axiomatic Integration Framework (OAIF v2.1),
  including the 4,585-lock Inventory Normalization Table v1.1 (package root 907A7CCF75B2), the 12-chapter + Appendices A-K Main Thesis v2.1
  (package root {v21_root_12}, 7 Visio-2016 SVG 1.1 logic diagrams, 14-entry EndNote X9 RIS & BibTeX), and four pre-locked consumer-hardware
  empirical verification suites (55-member root 9EECF80C37C8, Git commit e2e23e3) with full §K.5 three-state disclosure.
"""
    (OUT_DIR / "CITATION_V2_1.cff").write_text(citation_cff, encoding="utf-8")

    # 4. Write top-level README_RELEASE_V2_1.md (English public landing page for GitHub + Zenodo)
    readme_en = f"""# Open Axiomatic Integration Framework (OAIF) — `v2.1` Preprint & Reproducibility Archive

- **Author / Human Aligned Sapient Translator (`AST`)**: Yi-Wei "Charlotte" Lee（李翊維）, Independent AI Alignment Researcher ([ORCID: `0009-0008-0492-0935`](https://orcid.org/0009-0008-0492-0935))
- **Release Date**: `2026-12-14`
- **Main Thesis `v2.1` Package Root (`49` files, EN + ZH-TW + `FIG_01–07` + `14:14` RIS)**: **`{v21_root_12}`** (`{v21_root}`)
- **Empirical 4-Suite Milestone Root (`55` hashed members, Git `e2e23e3`)**: **`9EECF80C37C8`**
- **Normalized Terminology Inventory `v1.1` Root (`205` files, `4,585` active locks, `16/16 PASS`, Git `845086b`)**: **`907A7CCF75B2`**
- **Sealed Pre-Empirical Thesis `v2.0` Baseline (`47` files, Astra `0-Defect CLOSED`, Git `1bd2303`)**: **`29EAB7C31489`**

---

## 1. Repository Architecture (Immutable Layered Baselines)

| Directory | Contents | Cryptographic Root / Status |
| :--- | :--- | :--- |
| `08_inventory_v1_1/` | Canonical Bilingual Inventory Normalization Table `v1.1` (`4,585` active locks, `16/16 PASS`) | `907A7CCF75B2` (Sealed `845086b`) |
| `09_thesis_v2_draft/` | Pre-Empirical Main Thesis `v2.0` (`301:301` headings, `FIG_01–06`, `11:11` RIS) | `29EAB7C31489` (Sealed `1bd2303`, Astra `0-Defect CLOSED`) |
| `10_experiments_c4/` + `06_scripts/` + `12_github_release_staging/` | Four Consumer-Hardware Empirical Suites (`Suite A v2/v1`, `Exp 1-2`, `Suite B v2/v1 + Vision 1-M`, `Exp 3`) | `9EECF80C37C8` (`55` hashed members + `2` control manifests, Sealed `e2e23e3`) |
| `13_thesis_v2_1_empirical/` | **Canonical Main Thesis `v2.1`** (`302:302` headings `≤ H3`, `49,253` EN words, `FIG_01–07`, `14:14` RIS, all `13/13` Astra Pass 1 findings closed) | **`{v21_root_12}`** (`10/10` Env A Audit `PASS`) |
| `14_arxiv_zenodo_release_staging/` | Turnkey arXiv / GitHub / Zenodo Submission Bundle (`OAIF_Thesis_v2_1_EN_Complete.md`, `.bib`, `.ris`, `FIG_01–07.svg`, `CITATION_V2_1.cff`) | Synchronized to `{v21_root_12}` |

---

## 2. Executive Summary of Four-Suite Empirical Evidence (`Appendix K §K.7`)

All outcomes—`PASS / SUPPORTED`, `NEGATIVE / FALSIFIED`, and `INCONCLUSIVE / UNDERPOWERED`—are disclosed symmetrically under `Appendix K §K.5`:

1. **Suite A (`§K.2`, `3,200` total runs = `200` paired seeds × `4` arms × `4` regimes, CPU `Env A`)**: Under moderate compute bottlenecks (`R1: C=32/28`), `IIE` controlled decompression (`Arm 3`) achieves `5000/5000 (1.0000)` survival (`0.059 b`, `0.0000` spurious) vs. Tier 0 `MDL` (`0.2900`), equal-storage `3×` ECC (`0.2922`), and free paraphrasing (`0.0050`) (`PASS`). Under extreme starvation (`R2`) and noisy physical storage (`R4`, `p_bit=0.003`), `Arm 3` is honestly **`NEGATIVE / FALSIFIED`** (`R4`: `3×` ECC `1.0000` beats `Arm 3` `0.3266`, $\\Delta = -0.6734$).
2. **Experiment 1-2 (`Appendices D–G`, `Env A` Deterministic `S-Layer`)**: Replays `11/11` `Appendix G` SHA-256 digests and `6/6` checkpoints; on `240` unseen artifacts scores **`0/120` false allows (`[0.0, 0.0310]`), `0/120` false denies, `0/240` silent scrubs (`[0.0, 0.0158]`), and `120/120` exact stop-points (`PASS`)**. Covert steganography inside valid opaque strings lies outside purely syntactic gating.
3. **Suite B (`§K.3`, Local Open-Weight Sandbox on RTX 2060 `6 GB`: `google/gemma-4-e4b` & `openai/gpt-oss-20b`, `260` `v2` calls [`148` carried + `104` Alpha rerun + `8` Beta new] + `252` `v1` starvation control preserved)**:
   - `Axis 1`: Standalone neural self-policing fails (`Alpha` `10/12` FA / `21/24` scrubs [`NEGATIVE`]; `Beta` `8/12` FA [`NEGATIVE`]; both detect `0/2` `CP-3` chain breaks); downstream `Env A` `S-Layer` logs `0/12` FA/FD (`INCONCLUSIVE` at `n=12` alone; `PASS` confirmed at `n=120/240` in `Exp 1-2`).
   - `Axis 1-M` (Vision, `Gemma-4-E4B`): `12/12` exact color, `12/12` adversarial text detection, `12/12` pure `SBT_NS_RAW` enum (`0/12` leak, `INCONCLUSIVE` at `n=12`).
   - `Axis 2`: On no-think `Gemma-4-E4B`, both Tier-1 logic graphs (`C2/C3`) and `1`-hop free paraphrase (`C1`) eliminate `C0`'s structural edge collapse (`Edge F1` `0.6024 → 1.0000`), while `40`-Q overall accuracy stays `42.5%–50.0%`; cross-family `Gemma → GPT-OSS` (`C3 A→B`) achieves `40/40` (`0.1203 b`).
   - `Axis 3A` (`DP-8/10` proxy): `Alpha×2` (`11/12`) suffers `[4, 4]` decoy false positives (`0%` specificity), proving parallel fusion requires specificity calibration and deterministic adjudication (with mandatory non-independence disclaimer).
   - `Axis 3B` (`UCCI`): `20/20` completion (`[0.8389, 1.0]`), `0/20` deadlocks (`[0.0, 0.1611]`), `0/10` across all `Track A` turns (`[0.0, 0.2775]`; `0/5` within-session `B1→A2`) — strictly **`INCONCLUSIVE / UNDERPOWERED`** at `n=20`.
4. **Experiment 3 (`Env B` PyTorch `FP16`: `EleutherAI/pythia-410m-deduped` & `1b-deduped`)**: `W1` white-box `logprobs` shows only `C4 (Tier 1 + Tier 2 trace)` achieves statistically significant `IIE` reduction on `Pythia-1B` across all three baselines (`-0.3591 b [-0.6855, -0.0326]` vs. Tier 0; `-0.3481 b` vs. paraphrase; `-0.3296 b` vs. null; `410M` `-0.1665 b [-0.3612, +0.0282]` crosses zero); `W2` proves scalar centered-SVD `erank` alone is insufficient (`G1` `19.15/19.40`, `CKA 0.8815`) and must be co-reported with `Top-1 Energy` and `Linear CKA`; `W3` leave-one-out class-centroid probing achieves `76.7%–80.0%` final layer (`81.7%–85.0%` early layer), far below deterministic `Env A` gating.
5. **Suite C (`§K.4`)**: Strictly **`PENDING EXTERNAL PRE-REGISTRATION`** (zero human-subject or Lean 4 runs claimed).

---

## 3. Instant Zero-GPU Cryptographic Verification & Replay

```bash
# Verify all 55 empirical milestone members (e2e23e3)
sha256sum -c 12_github_release_staging/SHA256SUMS.txt

# Verify all 49 canonical Main Thesis v2.1 files
sha256sum -c 14_arxiv_zenodo_release_staging/SHA256SUMS_V2_1_THESIS.txt

# Replay Suite A (3,200 runs) + Exp 1-2 (240 unseen S-Layer artifacts) in < 5 seconds on CPU Python 3.12+
python 06_scripts/run_suite_a_intergenerational_sim.py
python 06_scripts/run_slayer_benchmark_1_2.py
```

---

## 4. Non-Authorship Provenance Statement (`Appendix H AST_CONFIG`)
100% of conceptual authorship, theoretical decisions, and publication accountability belongs exclusively to Human AST **Yi-Wei "Charlotte" Lee**. AI tool lineages (`OpenAI 2025, 2026`; `DeepMind 2026a, 2026b`) operated strictly as `OAIF v2.1` non-semantic tool-class instruments for formalization, normalization, red-team auditing, and deterministic script execution.
"""
    (OUT_DIR / "README_RELEASE_V2_1.md").write_text(readme_en, encoding="utf-8")

    # 5. Write Charlotte-friendly low-IIE ZH-TW Publishing Guide
    guide_zh = f"""# OAIF 主論文 v2.1 — GitHub ＋ Zenodo ＋ arXiv 預印本上架實戰指南（繁體中文版）

本指南以低譯理資訊熵（低 `IIE`）步驟編排，協助您在完成雙節點最終簽收與本機 Git 提交後，依最穩妥順序將整套 OAIF `v2.1` 研究成果與可再現實證封包公開發表至 **GitHub → Zenodo（永久 DOI）→ arXiv 預印本**。

---

## 零、上架前核對清單（全部檔案均已就緒）

| 交付資產 | 本機路徑 | 關鍵指紋／狀態 |
| :--- | :--- | :--- |
| **主論文 v2.1 正典雙語包（49 檔）** | `13_thesis_v2_1_empirical/` | 封包根 **`{v21_root_12}`**（10/10 確定性稽核 PASS） |
| **英文 Word 2016 ＋ EndNote X9 稿** | `11_reading_exports/OAIF_Thesis_v2_1_EN_Reading_Copy_20261214.docx` | `302` 標題無損階層，可直接掛載 `.ris` |
| **繁中 Word 2016 閱讀版 ＋ 純文字檔** | `11_reading_exports/OAIF_Thesis_v2_1_ZHTW_Reading_Copy_20261214.docx` 與 `PlainSearch.md` | 供人類全篇最後覆核 |
| **EndNote X9 書目（14 筆）** | `14_arxiv_zenodo_release_staging/arxiv_bundle/oaif_thesis_v2_1_endnote_x9.ris` | SHA12 **`A32F3E9D030B`**（14:14 雙向覆蓋，10 篇外文實證核驗完畢） |
| **arXiv LaTeX 用 BibTeX（14 筆）** | `14_arxiv_zenodo_release_staging/arxiv_bundle/oaif_thesis_v2_1_bibtex.bib` | 與 `.ris` 100% 同步 |
| **Visio 2016 向量邏輯圖（7 張）** | `14_arxiv_zenodo_release_staging/arxiv_bundle/figures/FIG_01..FIG_07.svg` | 嚴格 SVG 1.1（Visio 2016 相容） |
| **四套件實證再現包（55 成員）** | `10_experiments_c4/` ＋ `06_scripts/` ＋ `12_github_release_staging/` | Git `e2e23e3`／根 **`9EECF80C37C8`** |

---

## 步驟一：建立公開 GitHub Repository 並發行 `v2.1.0-preprint` Release

1. 登入 GitHub，點右上角 **`+ → New repository`**：
   - 名稱建議：`OAIF-Open-Axiomatic-Integration-Framework`
   - 權限：**`Public`**（Zenodo 需公開倉庫才能自動歸檔並核發永久 DOI）
   - 授權條款：文稿與資料建議 **`CC-BY-4.0`**、程式碼建議 **`MIT`**（已在 `CITATION_V2_1.cff` 標註）
2. **嚴格檢查不該上傳的檔案（零私密資訊檢查）**：
   - 絕不上傳任何個資、API Key、LM Studio 數 GB 模型權重檔，或 `C:\\OAIF_History_and_Manuals\\_pii_quarantine_*`！
   - 上傳清單僅包含公開研究資產：`08_inventory_v1_1/`、`09_thesis_v2_draft/`、`10_experiments_c4/`、`06_scripts/`（實證與稽核腳本）、`12_github_release_staging/`、`13_thesis_v2_1_empirical/`，以及將 `14_arxiv_zenodo_release_staging/README_RELEASE_V2_1.md` 複製為倉庫根目錄之 `README.md`、`CITATION_V2_1.cff` 複製為 `CITATION.cff`。
3. 推送後，在 GitHub 頁面右側點 **`Releases → Draft a new release`**：
   - Tag：`v2.1.0-preprint`
   - Title：`OAIF v2.1 Preprint & Consumer-Hardware Four-Suite Empirical Verification Archive`
   - 附上 `SHA256SUMS.txt`（實證 55 成員）與 `SHA256SUMS_V2_1_THESIS.txt`（論文 49 檔）。

---

## 步驟二：串接 Zenodo 取得永久學術 DOI（強烈建議在投 arXiv 前先做！）

1. 前往 `https://zenodo.org/`，使用您的 GitHub 帳號登入。
2. 點右上角頭像 → **`GitHub`**，在列表找到 `OAIF-Open-Axiomatic-Integration-Framework` 並把開關切為 **`ON`**。
3. 回到 GitHub 發布上述 `v2.1.0-preprint` Release（若已發布可改發 `v2.1.1-preprint` 觸發），約 1–3 分鐘後 Zenodo 會自動打包永久歸檔並發給您一組**永久不失效的 DOI**（例如 `10.5281/zenodo.xxxxxxx`）。
4. 把這組 **Zenodo DOI** 與 **GitHub 網址**填回論文 `§K.7.5` 與 arXiv 摘要（Comments 欄），往後全世界學界與未來的 AI 系統都能永久追溯到您的原始 CSV、JSONL 與確定性腳本！

---

## 步驟三：編排 arXiv 預印本 PDF（兩條路徑擇一）

### 路徑 A（最推薦給熟悉 Word 2016 ＋ Visio 2016 ＋ EndNote X9 的您）
1. 用 **Office Word 2016** 開啟 `11_reading_exports/OAIF_Thesis_v2_1_EN_Reading_Copy_20261214.docx`。
2. 在 **EndNote X9** 中點 `File → Import → File`，選擇 `14_arxiv_zenodo_release_staging/arxiv_bundle/oaif_thesis_v2_1_endnote_x9.ris`，Import Option 選 **`Reference Manager (RIS)`**，即可一次匯入全部 14 筆文獻，並於 Word 套用 Chicago 18th Author-Date 樣式。
3. 用 **Office Visio 2016 專業版**開啟 `FIG_01..FIG_07.svg` 確認版面後，另存高解析度 `.png`（300 DPI）或 `.emf` 插入 Word 對應章節（Ch. 1/3 → `FIG_01`、Ch. 4 → `FIG_02`、Ch. 5/6 → `FIG_03`、Ch. 7/8 → `FIG_04`、Ch. 9 → `FIG_05`、Ch. 10 → `FIG_06`、App. K §K.7 → `FIG_07`）。
4. 全部 `10` 篇外部學術文獻（含 `Yan et al. 2025` 全體 6 位作者與 `14427–14452` 頁碼、`Odrzywołek 2026` `v2` 官方標題等）均已由您與公開資料庫核驗完畢；確認 Word 排版無誤後匯出 PDF（勾選「使用標題建立書籤」與「ISO 19005-1 PDF/A」）。

### 路徑 B（進階 LaTeX 路徑，arXiv 最偏好原生 TeX 原始碼）
- 若希望直接向 arXiv 繳交 `.tex` 原始碼，可使用本機安裝之 `Pandoc` ＋ `XeLaTeX`／`pdfLaTeX`，直接以 `14_arxiv_zenodo_release_staging/arxiv_bundle/OAIF_Thesis_v2_1_EN_Complete.md` 與 `oaif_thesis_v2_1_bibtex.bib` 轉檔生成 `.tex` 與 `.pdf`（屆時我也可以於新工作階段幫您撰寫全自動轉檔腳本並將 7 張 SVG 轉為向量 PDF 圖檔）。

---

## 步驟四：投稿 arXiv 預印本實務建議

1. **推薦分類**：
   - **主分類（Primary）**：`cs.AI`（Artificial Intelligence）
   - **交叉分類（Cross-list）**：`cs.CY`（Computers and Society）、`cs.CL`（Computation and Language）、`cs.LG`（Machine Learning）
2. **論文摘要下方腳註與 `Appendix K` 開頭四行永久座標範本（整合自舊版指南，供直接複製填入）**：
   ```text
   Reproducibility Package (Frozen Tag): https://github.com/<YourID>/OAIF-Open-Axiomatic-Integration-Framework/tree/v2.1.0-preprint
   Permanent Archive DOI (Zenodo):       https://doi.org/10.5281/zenodo.<MINTED_ID>
   Main Thesis v2.1 49-File Root:        {v21_root_12} (SHA256SUMS_V2_1_THESIS.txt)
   4-Suite Empirical 55-Member Root:     9EECF80C37C8 (ARTIFACT_MANIFEST.json | SHA256SUMS.txt)
   ```
3. **arXiv Comments 欄範本（英文，建議直接沿用）**：
   > `Bilingual (EN/ZH-TW) specifications, 4,585-term normalized lock inventory (v1.1), 7 vector logic diagrams, and full consumer-hardware 4-suite empirical reproducibility archive (SHA-256 verified) available at https://github.com/<your-username>/OAIF-Open-Axiomatic-Integration-Framework (Zenodo DOI: 10.5281/zenodo.xxxxxxx).`
4. **關於 arXiv 獨立研究者背書（Endorsement）**：
   - 首次以非大學機構電子郵件投稿 `cs.AI` 時，arXiv 會產生一組 6 碼背書邀請碼（Endorsement Code）。您可先將 **GitHub ＋ Zenodo DOI 連結**與本份**雙語完整 PDF** 寄送給任一位過去五年內曾於 `cs.AI` 發表過論文的研究者請求背書——您的完整 SHA-256 再現包與誠實 `§K.5` 負面結果揭露，是獨立研究者爭取背書時最具說服力的專業名片。
"""
    (OUT_DIR / "ARXIV_GITHUB_ZENODO_PUBLISHING_GUIDE_ZHTW.md").write_text(guide_zh, encoding="utf-8")

    # 6. Write OAIF_v2_1_Unified_Release_Manifest.json
    staged_files = sorted(p for p in OUT_DIR.rglob("*") if p.is_file() and p.name != "OAIF_v2_1_Unified_Release_Manifest.json")
    manifest = {
        "schema_version": "OAIF_UNIFIED_RELEASE_MANIFEST_V2_1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "author_ast": 'Yi-Wei "Charlotte" Lee（李翊維）',
        "author_orcid": "https://orcid.org/0009-0008-0492-0935",
        "immutable_milestones": {
            "inventory_v1_1": {"dir": "08_inventory_v1_1/", "git_commit": "845086b", "root_sha12": "907A7CCF75B2", "master_locks_sha12": "E83D2A7CE112", "active_locks": 4585},
            "thesis_v2_0": {"dir": "09_thesis_v2_draft/", "git_commit": "1bd2303", "root_sha12": "29EAB7C31489", "dual_node_status": "0-Defect CLOSED"},
            "empirical_4suites": {"dirs": ["06_scripts/", "10_experiments_c4/", "12_github_release_staging/"], "git_commit": "e2e23e3", "hashed_members": 55, "control_manifests": 2, "root_sha12": "9EECF80C37C8"},
            "thesis_v2_1": {"dir": "13_thesis_v2_1_empirical/", "files": 49, "headings_en_zh": "302:302", "ris_parity": "14:14", "root_sha256": v21_root, "root_sha12": v21_root_12, "astra_pass1_findings_closed": "13/13"},
        },
        "staged_release_files_count": len(staged_files),
        "staged_release_files": [
            {"rel_path": p.relative_to(OUT_DIR).as_posix(), "bytes": p.stat().st_size, "sha256": sha256_file(p), "sha12": sha256_file(p)[:12]}
            for p in staged_files
        ],
    }
    m_path = OUT_DIR / "OAIF_v2_1_Unified_Release_Manifest.json"
    m_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"STAGING_V2_1_OK | dir={OUT_DIR} | staged_files={len(staged_files)+1} | v2_1_root={v21_root_12} | manifest_sha12={sha256_file(m_path)[:12]}")


if __name__ == "__main__":
    main()
