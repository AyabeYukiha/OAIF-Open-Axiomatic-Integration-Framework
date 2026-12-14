# OAIF Main Thesis (`v2.0_draft`) — Standing Production Standards (Citations, Word 2016 / EndNote X9, and IIE Visio-Compatible Logic Diagrams)

- **Effective Scope**: All chapters (`00`–`12`), appendices (`A`–`K`), diagrams, and references inside `C:\OAIF_Project\09_thesis_v2_draft\`
- **Authorized by**: Human AST Yi-Wei "Charlotte" Lee（李翊維）(`2026-12-13` GMT / `2026-12-14` +08:00)
- **Governing Canonical Anchor**: `08_inventory_v1_1\` (`E83D2A7CE112`) + Blueprint `v1.2` (`4B27F8C8F3C6`, Astra `PASS`) + Registry `v0.2` (`9B35550CCEFE`, Astra `PASS`)

---

## 1. Anti-Forced-Citation & Evidence Hygiene Rule
1. **Drop Unnecessary or Overfitted Legacy Citations**: Early citations proposed by lower-compute models during 2025–2026 exploratory drafts must NEVER be inherited uncritically. If a claim stands directly as an OAIF architectural argument or does not require an external citation, drop any forced citation cleanly.
2. **Scope-Accurate Attribution**: Every retained external citation must be scoped accurately to the models, datasets, methods, and experimental conditions actually studied in the primary work (never generalizing conditional empirical observations into universal laws).
3. **Verification Honesty Tag**: Every bibliography record in `references/oaif_thesis_v2_endnote_x9.ris` records whether its primary-source page/DOI was directly verified or remains flagged for final pre-arXiv primary-page check.

## 2. Chicago 18th Edition Author-Date Citation Style & Original AI-Co-Developed Discourse (Human AST Option 1 Locked `2026-12-14`)
1. **Uniform Style**: Use **Chicago Manual of Style 18th Edition (Author-Date)** consistently across EN and ZH-TW manuscripts—with **no comma between author and year** in parenthetical citations, e.g., `(Kaplan et al. 2020)`, `(Bender et al. 2021)`, `(Huang et al. 2025)`, `(Yan et al. 2025)`, `(Bennett 1988; Xu et al. 2020)`. The same EndNote X9 `.ris` store supports 1-click switching to **APA 7th** when required by a target venue.
2. **Original AI-Co-Developed Formulations (Zero Overlap with External Published Literature)**:
   - Whenever a distinct original structural formulation, architectural formalization, or engineering verification scheme in OAIF was produced by OpenAI or Google DeepMind model lineages and does **not** overlap with pre-existing published literature, cite it per model generation in Chicago 18th Author-Date format, with **exact model name, version, session lineage, writing period, and internal archive verification status** permanently recorded across `TI`, `ET`, `PB`, and `N1` of `references/oaif_thesis_v2_endnote_x9.ris` (and mirrored in the Appendix A / H AI Provenance Ledger):
     - **`(OpenAI 2025)`** — *ChatGPT (GPT-5.1 / GPT-5.2)*, December 2025 initial manuscript and appendix blueprints;
     - **`(OpenAI 2026)`** — *ChatGPT (ChatGPT 6.2, Astra Read-Only Audit Lineage)*, 2026 red-team audits and `Inventory v1.1` / `Thesis v2.0` verification;
     - **`(DeepMind 2026a)`** — *Gemini (Gemini 3.1 Pro)*, 2026 early Open Exploration Pillar and `IIE` structural formalizations;
     - **`(DeepMind 2026b)`** — *Gemini (Gemini 4, Argon and Neon Session Lineages)*, 2026 bilingual normalization (`Inventory v1.1`), cross-platform audit adaptation, and `Thesis v2.0` drafting.
   - **Accountability Invariant (`Appendix H`, `AST_CONFIG`)**: Citing `(OpenAI 2025, 2026)` or `(DeepMind 2026a, 2026b)` records transparent academic provenance for generated structural artifacts without conferring legal authorship, moral agency, or ethical responsibility on any `v2.1` tool-class system; 100% of publication accountability remains solely with the Human AST.

## 3. Microsoft Word 2016 + EndNote X9 Compatibility Standard
1. **EndNote X9 Native Bibliography Store**: Maintain `09_thesis_v2_draft/references/oaif_thesis_v2_endnote_x9.ris` in clean UTF-8 **RIS format** (natively importable via EndNote X9 `File → Import → File → Reference Manager (RIS)` and formatted with the **Chicago 18th Author-Date** output style—or equivalent no-comma Chicago Author-Date `.ens` template).
2. **Word 2016 Structural Compatibility (for future `C-5` `.docx` assembly)**:
   - Avoid Word 2019+/365-only OOXML extensions (e.g., modern threaded comments, SVG-only embedded draws without PNG fallback, unsupported font features);
   - Use standard heading hierarchy (`Heading 1`–`Heading 3`), clean non-nested Markdown/OOXML tables, standard LaTeX math convertible to Word 2016 OMML equations, and clean Chicago Author-Date citations directly mappable to EndNote X9 Cite While You Write (CWYW).

## 4. IIE Grammar-Stripped Logic Diagrams & Office Visio 2016 Compatibility
1. **Mandatory Visual Principle (IIE Tier 1)**: Whenever a chapter or appendix specifies **inter-module relationships, data flows, pipeline boundaries, or governance loops**, represent the topology using a **grammar-stripped minimal logic diagram** alongside concise prose so finite-compute readers and ASTs can parse structural relations without parsing nested natural-language clauses.
2. **Honest Technical Format Standard for Office Visio 2016**:
   - Raw hand-written `.vsdx` OOXML archives generated without Visio COM automation are prone to connector routing corruption in Visio 2016.
   - Instead, **Microsoft Office Visio 2016 natively opens standard `.svg` (Scalable Vector Graphics 1.1)** via `File → Open → *.svg` and allows direct vector editing (`Ungroup`) with crisp coordinates and UTF-8 labels.
   - Therefore, every diagram in `09_thesis_v2_draft/diagrams/` is emitted deterministically in **dual format**:
     1. **`FIG_XX_<Name>.mmd`** — canonical plain-text Mermaid graph source (Git-diffable, Tier 1 machine-readable specification);
     2. **`FIG_XX_<Name>.svg`** — strict **Visio 2016–compatible SVG 1.1** vector diagram (A4 landscape fragmented B&W atomic-box style modeled on Human AST's original teaching flowcharts; ZERO `<defs>`, ZERO `<marker>`, ZERO `url(#...)`, ZERO SVG 2.0 `orient="auto-start-reverse"`, explicit geometric `<polygon>` arrowheads, and single installed Windows font `Microsoft JhengHei` empirically verified directly openable and crisp in **Office Visio 2016 Professional** by Human AST `2026-12-14`, avoiding Visio 2016 CSS multi-font fallback parser bugs; web/Mermaid renders handle cross-OS CJK sans-serif fallbacks). Every diagram explicitly declares its human-side `Pipeline A` status whenever depicting `Pipeline B` workflows.
