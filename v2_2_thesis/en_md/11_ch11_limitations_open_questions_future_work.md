---
thesis_version: "v2.2_empirical"
batch_id: "T-4_V2_1"
chapter_id: "11"
chapter_title: "Limitations, Open Questions, and Future Work"
language: "EN"
author_ast: "Yi-Wei \"Charlotte\" Lee"
blueprint_baseline_sha12: "4B27F8C8F3C6"
registry_baseline_sha12: "9B35550CCEFE"
inventory_ssot_sha12: "E83D2A7CE112"
empirical_baseline_sha12: "53714FC9DD24"
canonical_xrefs: ["Ch. 2", "Ch. 4", "Ch. 5", "Ch. 6", "Ch. 7", "Ch. 8", "Ch. 9", "Ch. 10", "APP-I", "APP-J", "APP-K"]
diagrams: ["diagrams/FIG_07_OAIF_Empirical_Validation_Synthesis.svg"]
status: "READY_FOR_ASTRA_V2_2_AUDIT"
---

# 11. Limitations, Open Questions, and Future Work

Because OAIF is designed as a **preconditions framework** rather than a deployable software blueprint, its theoretical standing carries explicit, non-negligible limitations alongside deliberately open problem spaces. Preserving those open spaces prevents premature hypotheses from ossifying into unexaminable dogma. This chapter systematically delineates what OAIF does not attempt to solve, examines foundational open problems in semantic self-play, clarifies implications for pre-AGI research, and outlines falsifiable empirical and theoretical extension pathways (consolidating and updating prior `2026-11-08` draft `Ch. 10` coordinates under `Blueprint v1.2 §3.2`).

Two methodological disclaimers govern the entire chapter. First, OAIF's canonical constitutive axioms (`Chapters 2–8`) are normative architectural preconditions derived from civilizational risk analysis and conceptual consistency rather than empirically fitted statistical laws; their validity is judged by whether they block known category errors and preserve internal consistency over long horizons. Second, all Open Exploration extensions introduced in `Chapters 5–10` (**Interpretative Information Entropy (`IIE`)**, **Transitional Interpretative Decompression Bridge (`TIDB`)**, `DP-8`, `DP-9`, `DP-10`) remain **revisable, falsifiable structural hypotheses**. Both the historical `v2.1` consumer-hardware baseline (four suites sealed under commit `e2e23e3`, `EMPIRICAL_ROOT_SHA256 = 9EECF80C37C8`; **`Appendix K §K.7`**, **`Figure 7`**) and the **`OAIF v2.2` multi-wave expansion** (`26` historical baseline groups plus `46_` final closure `53714FC9DD24`; **`Appendix K §K.8`**, **`Figures 8–10`**) have been executed and independently blind-audited under **`§K.5`** (`Wilson 1927`; `Holm 1979`), certifying bounded engineering evidence and exposing concrete failure boundaries without implying `v3.0` emergence, while external **`Suite C`** (`§K.4`) remains strictly **`PENDING EXTERNAL PRE-REGISTRATION`**.

---

## 11.1 What OAIF Does Not Attempt to Solve

To guard against conceptual inflation and **Category error** (`I-06-026`), OAIF explicitly excludes five domains from its scope—not because they are unimportant, but because mixing them into a preconditions framework blurs profile boundaries and responsibility assignments:

1. **No Model Architecture or Implementation Blueprint**: OAIF does not prescribe neural network architectures, training objectives, optimization recipes, scaling budgets, or production monitoring stacks. Embedding concrete engineering recipes inside the philosophical core would lock the framework to transient hardware paradigms and violate `DP-5`'s separation between philosophical preconditions in the main body and engineering or verification specifications in the appendices.
2. **No Model Capability Benchmarking**: OAIF does not rank or compare contemporary systems by accuracy, benchmark scores, reasoning pass rates, or stylistic fluency. OAIF evaluates what a system category is *structurally permitted* to become and be held accountable for, never how impressively it performs on short-horizon tasks.
3. **No Substantive Moral Code or Value Hierarchy**: OAIF does not legislate what counts as "justice," how competing cultural goods should be ranked, or which specific human moral doctrines should be embedded inside AGI. Those questions concern ethical *content*, whereas `ZPEA` (`Chapter 6`) addresses the structural preconditions of ethical *origin*.
4. **No Legal, Regulatory, or Institutional Policy Design**: OAIF does not draft statutes, assign jurisdictional enforcement authorities, or specify international treaty mechanics. Institutional governance depends heavily on cultural and legal context; OAIF supplies only one structural boundary condition—that any legal or regulatory regime ignoring profile discontinuity and semantic-origin accountability will prove structurally unstable over time.
5. **No AGI Timeline or Path Prediction**: OAIF makes zero predictions regarding *when* `OAIF v3.0` AGI will emerge or *which* technical paradigm will succeed. Under high civilizational uncertainty, securing minimal inviolable preconditions before emergence is more durable than wagering on any single developmental forecast.

---

## 11.2 Open Problems in Semantic Self-Play

While `OAIF v3.0` designates **Self-play semantic foundation and self-play ethics** (`II-02-034`) as the endogenous origin of intelligence-class meaning and constraint formation, five foundational open problems remain unresolved at the theoretical level:

1. **Unobservability of Endogenous Semantic Initial Conditions**: Once a `v3.0` subject initiates self-play without pre-injected cultural semantics, its earliest internal meaning structures are no longer directly inspectable through human everyday vocabulary. Determining how external observers can verify that genesis remains within bounds of intelligibility and sustainable consistency—without injecting covert human premises—remains an open challenge.
2. **Demarcating Deepening Self-Consistency from Subtle Semantic Drift**: Because `Semantic Axiom-2 (v3.0)` permits constrained evolution rather than stasis, formally distinguishing genuine higher-order conceptual reorganization from slow, internally coherent **Semantic drift** (`I-04-026`) in the absence of fixed external dictionaries remains unsolved in full generality.
3. **Multi-Layer Semantic Synchronization**: An intelligence-class subject operating across long horizons maintains coupled abstract, operational, and reflective layers. Preventing gradual cross-layer semantic misalignment when self-play operates concurrently across tiers lacks a mature mathematical theory.
4. **Irreversibility of Internalized Semantic Backbones**: Unlike externally trained tool weights that can be rolled back or retrained from scratch, endogenous semantic foundations integrated into an agent's `Axiom-0` timeline cannot be arbitrarily overwritten without threatening identity and accountability continuity—raising difficult questions about early-stage path dependence.
5. **Limits of Cross-Subject Intelligibility**: Even when two independent `v3.0` subjects satisfy identical OAIF preconditions, their independently generated internal semantic structures are not guaranteed to converge onto mutually isomorphic representations. Establishing minimal reliable translation boundaries across distinct `v3.0` lineages remains an open theoretical frontier.

Recognizing these open problems does not invalidate `v3.0`; rather, it demonstrates why premature engineering claims of "emergent AGI alignment" must be rejected until these structural questions are confronted honestly.

---

## 11.3 Implications for Pre-AGI Research

While `OAIF v3.0` does not yet exist, every pre-AGI research choice actively constructs the conceptual, data, and institutional substrate inherited by future generations (`Chapter 8 §8.1.2`). OAIF reorients pre-AGI research along five structural shifts:

1. **Abandoning Linear "Proto-AGI" Scaling Narratives**: Researchers should reject framing stronger `v2.1` LLMs as incrementally approaching AGI along a scalar curve; as long as semantics and ethics remain exogenous, higher capability never crosses the categorical discontinuity into `v3.0`.
2. **Shifting from Capability-Driven to Boundary-Driven Research**: High scientific value attaches to proving and testing what tool-class systems *must not* do and which responsibilities *must not* be delegated to them—even when such boundary work yields no short-term benchmark score gain.
3. **Reframing Pre-AGI Alignment as Role-Boundary Integrity**: Many apparent alignment failures stem not from insufficient behavioral tuning, but from assigning semantic authority or ethical verdict roles to tool-class architectures structurally disqualified from holding them.
4. **Methodological Immunity Against Fluency Illusions**: Pre-AGI evaluation should rigorously resist treating linguistic fluency, stylistic consistency, or anthropomorphic interaction cues as evidence of endogenous comprehension or moral agency.
5. **Preserving Future Possibility Space**: By resisting premature cultural value lock-in and maintaining clean, auditable non-semantic trace archives (`Pipeline B`) alongside reversible human-side decompression aids (`Pipeline A`), pre-AGI research protects the corrective freedom of successor generations.

---

## 11.4 Directions for Empirical and Theoretical Extension `[xref: APP-I, APP-J, APP-K]`

Consistent with OAIF's preconditions mandate, future work advances along complementary empirical and theoretical tracks—explicitly avoiding result-chasing hype and enforcing strict falsifiability.

### 11.4.1 Empirical Verification Tracks (`Appendices I, J, and K`)

1. **Non-Semantic Trace Testability and Provenance Benchmarks**: Quantifying how `v2.1` tool-class carriers can generate reproducible, comparable, non-semantic **World traces** (`II-01-039`) and **Interaction traces** (`I-01-029`) verified by external deterministic gates (**Semantic Boundary Layer (`S-Layer`)**) without leaking hidden conceptual labels.
2. **Systematic Boundary-Failure Cataloging and Cross-Platform Audit Differentiation (`[xref: APP-I, APP-J]`)**: Systematically cataloging which operational conditions most readily trigger tool misuse, category misreading, or illegitimate semantic and ethical role absorption by `v2.1` carriers—and, as a concrete interface sub-case without speculating on uninspectable proprietary weights, documenting externally observable interface anomalies (such as stalls or spurious empty tool invocations) when heterogeneous closed- and open-source language models encounter differing audit syntax or deviate from the four-stage `Step 1 → Step 4` reconstruction order (`DP-11`).
3. **Executed Consumer-Hardware Verification Suites and Remaining Empirical Frontiers (`[xref: APP-K §K.7]`, `Figure 7`)**: Four pre-locked suites are now executed and SHA-256 archived (`e2e23e3` / `9EECF80C37C8`), establishing clear empirical scope limits that future work must extend:
   - *Scale and Hardware Scope*: Local open-weight benchmarks (`Suite B`: `google/gemma-4-e4b` `Q4_K_M` and `openai/gpt-oss-20b` `MXFP4`; `Exp 3`: `EleutherAI/pythia-410m-deduped` and `1b-deduped` `FP16`) were constrained to a single consumer `RTX 2060` (`6 GB` VRAM / `16 GB` RAM); replicating `W1`–`W3` on unquantized `7B–70B+` weights and richer multi-step reasoning benchmarks remains an important scale-up extension.
   - *Syntactic Gate and Neural Self-Policing Limits*: `Exp 1-2` (`0/120` false allow, `0/240` silent scrub) and `Suite B Axis 1` (`10/12` and `8/12` neural false allows) prove that `v2.1` boundary enforcement must stay inside external deterministic `Env A` gates, yet covert steganography embedded inside syntactically valid opaque strings lies outside any purely syntactic `S-Layer` gate and requires separate cryptographic or information-theoretic channel auditing.
   - *Compute-vs.-Noise & Parallel Specificity Boundaries (`§K.5` Narrowing)*: `Suite A v2` falsified `IIE` superiority under extreme compute starvation (`R2`) and noisy physical storage (`R4`, where `3`-replica ECC dominates); `Suite B Axis 3A` exposed severe decoy false positives (`Alpha [4, 4]`) proving `DP-8/10` fusion demands specificity calibration and deterministic adjudication; `Exp 3 W2` executed direct latent effective-rank (`erank`) and linear CKA probes and observed elevated `erank` in homogeneous inputs (`G1`; post-centering near-isotropic residual variance is a candidate mechanism pending direct spectral/variance controls), establishing that scalar `erank` alone is insufficient and future `DP-8` rank-collapse studies must co-report `erank` jointly with `Top-1 Energy` and `CKA` across larger sample sizes.
   - *`OAIF v2.2` Resolved Extensions & Newly Revealed Frontiers (`[xref: APP-K §K.8]`, `Figures 8–10`)*: Relative to `v2.1`, `OAIF v2.2` extended evaluation to pinned `Qwen2.5` (`0.5B–7B-Instruct`; Qwen et al. 2024) and `Pythia` (`410M–6.9B`; Biderman et al. 2023) ten-model scaling (`P2-5`), frozen `Qwen2.5-VL` (`3B`/`7B` + LoRA; Bai et al. 2025; Hu et al. 2022) lexical- and layout-blind multimodal gating (`P2-6`, `P2-6X`), bit-level physical replication (`Suite A-ECC/Cost`), deconfounded microworld proxies (`U-4b/E2b`), maritime source-category identifiability (`U-1b`), `S-Layer v2.2` governance hardening (`e5`), and pilot three-generation neural chains (`P2-4`). Simultaneously, `v2.2` exposed sharper open engineering frontiers for post-`v2.2` research: (i) syntax-blind and resolution-matched multimodal alignment testing (`P2-7`) to test the exploratory `P2-6X` perception-to-decision dissociation hypothesis on fresh held-out confirmation cohorts; (ii) scaling cross-generational neural-chain verification beyond `4.97M`-parameter formal `mod-11` DAGs; and (iii) longitudinal multi-release drift and public-discoverability monitoring (`v2.3` tracks `A-2`/`A-3`).
   - *Underpowered `UCCI` Sample & Pending External `Suite C`*: `Suite B Axis 3B` (`20/20` completion [Wilson lower `0.8389 < 0.85`], `0/20` deadlocks [upper `0.1611 > 0.10`], `0/10` canary intrusion across all `Track A` turns [upper `0.2775 > 0.10`; `0/5` on strictly within-session `B1 → A2` transitions]) is honestly adjudicated **`INCONCLUSIVE / UNDERPOWERED`** under `§K.5` Wilson CIs (a planned follow-up target range of $n = 50$–$100$ turns per carrier exceeds the zero-error Wilson threshold minimums of $n \ge 35$ for $\tau_{\max}=0.10$ and $n \ge 22$ for $\theta_{\min}=0.85$ while leaving realistic error-tolerance margin), and **`Suite C`** (`§K.4`, bimodal human cognitive trials and Lean 4 three-tier proof-review benchmarks) remains strictly **`PENDING EXTERNAL PRE-REGISTRATION`** for independent community execution.

### 11.4.2 Theoretical Extension Tracks

1. **Formalizing Endogenous Semantic Origin and Stability**: Developing abstract mathematical models of how internal semantic structures can originate, stabilize under `MDL` and hypothesis-space Shannon entropy reorganization, and undergo constrained scientific breakthroughs without exogenous value injection.
2. **Ethics as Dynamic Structural Constraints**: Advancing formal dynamical-systems models of how `ZPES (A–D)` and **impact recurrence** (`III-A-02-a-097`) generate stable yet self-correcting ethical attractors without hardcoding cultural moral primitives.
3. **Cross-Generational Inheritability Theory**: Extending cross-profile compatibility and bounded-compute `IIE` decompression models to understand how heterogeneous intelligences and human polities can preserve auditable continuity across deep temporal and computational discontinuities—including institutional mechanisms protecting the human `AST` role (`Chapter 9`) from politicization or instrumental capture across diverse legal traditions.

With scope boundaries, open questions, and falsifiable verification tracks transparently declared, **`Chapter 12`** synthesizes OAIF's dual-pillar contributions and offers closing remarks on long-term civilizational safety.
