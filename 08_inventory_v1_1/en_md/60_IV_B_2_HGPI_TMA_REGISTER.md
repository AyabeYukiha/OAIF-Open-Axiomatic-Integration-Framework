---
is_ssot: true
release_version: "v1.1"
derived_mirror_of: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_sha256_short: "60b517c9bc44"
section_key: "IV.B.2"
outline_order: 60
major_section: "Section IV"
en_heading: "IV.B.2 HGPI-TMA-REGISTER"
source_para_range: "P2648-P2712"
non_empty_paragraph_count: 64
excluded_blank_paragraphs: ["P2712"]
en_word_count: 1272
en_word_count_method: "alnum_hyphen_token_regex"
en_word_count_regex: "[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"
generated_at: "2026-12-03 01:41:51"
v1_0_source_mirror: "60_IV_B_2_API_TMA_REGISTER.md"
v1_0_source_sha12: "E31E2E004173"
generated_by: "v1.1 deterministic compositional builder (Rules v1.3 §12)"
---
# IV.B.2 HGPI-TMA-REGISTER
<!-- P2648 -->
IV.B.2 HGPI-TMA-REGISTER

<!-- P2649 -->
(EN Version)

<!-- P2650 -->
Normalized object type: Human-side governance procedure / terminology-registration HGPI
Layer location: Human-side Governance Infrastructure → Human-side Governance Procedures / HGPIs
Primary function in OAIF: To register a candidate term into OAIF’s governed terminology layer so that the term may acquire an explicit definition, scope, abbreviation status, and audit trail before being treated as stable framework vocabulary
Not to be confused with: Casual coinage during drafting, a machine-side semantic-binding process, a freeform glossary edit, an automatic ontology-construction method, or a silent retroactive decision that a frequently used word has “always already” been canonical

<!-- P2651 -->
HGPI-TMA-REGISTER is the human-side governance procedure in OAIF that defines how a term is formally introduced into the framework’s terminology-governance system. Its purpose is to ensure that important vocabulary does not become canonical merely because it has been repeated in prose, but instead becomes canonical only after it has been explicitly registered under governance conditions.

<!-- P2652 -->
This procedure is necessary because OAIF is a framework in which terminology is not decorative. Terms in OAIF often carry structural weight: they distinguish profiles, define admissible inheritance, protect against semantic contamination, and preserve the difference between structural metadata and meaning-bearing authority. If such terms are allowed to enter the framework informally, several risks appear immediately:

<!-- P2653 -->
a term may be reused before its scope is stabilized,

<!-- P2654 -->
different passages may assign different meanings to the same term,

<!-- P2655 -->
an abbreviation may be attached too early or too loosely,

<!-- P2656 -->
a translation choice may smuggle in unauthorized implications,

<!-- P2657 -->
and later readers may be unable to determine when the term became governed rather than merely exploratory.

<!-- P2658 -->
HGPI-TMA-REGISTER exists to prevent that instability by making term introduction itself a governed procedural act.

<!-- P2659 -->
It therefore answers the following governance question:

<!-- P2660 -->
How does OAIF move a term from informal or provisional use into explicit governance, so that later work can rely on that term without depending on unstable local drafting memory?

<!-- P2661 -->
Its answer is: by invoking a terminology-registration procedure that records the term as a governed object before it is treated as framework-stable vocabulary.

<!-- P2662 -->
This means HGPI-TMA-REGISTER is not just a naming convenience. It is the entry procedure into terminology governance. A term that has not passed through such a registration logic may still exist in exploratory discussion, but it has not yet acquired the standing of a governed OAIF term.

<!-- P2663 -->
For this reason, HGPI-TMA-REGISTER operates under four core HGPI-TMA-REGISTER constraints on terminology registration.

<!-- P2664 -->
1. Registration before canonical reuse

<!-- P2665 -->
A structurally load-bearing term should not be treated as canonically stable merely because it appears repeatedly in drafting. Registration marks the difference between provisional mention and governed terminology.

<!-- P2666 -->
2. Definition-and-scope explicitness

<!-- P2667 -->
The procedure must preserve not only the surface form of the term, but also enough governance structure to determine:

<!-- P2668 -->
what the term means in OAIF,

<!-- P2669 -->
what it does not mean,

<!-- P2670 -->
what profile or layer it belongs to,

<!-- P2671 -->
and whether it carries cross-version, translation, or boundary-sensitive constraints.

<!-- P2672 -->
3. Separation between registration and silent promotion

<!-- P2673 -->
A term may appear in discussion before registration, but HGPI-TMA-REGISTER is the act that gives it governed standing. This prevents the common failure mode in which frequently used draft language is later mistaken for always having been canonical.

<!-- P2674 -->
4. Human-side governance status

<!-- P2675 -->
This procedure belongs to the human-side governance plane. It does not “teach” a machine-side semantic module what the term means. It records how human participants govern the term’s standing within the framework.

<!-- P2676 -->
These constraints distinguish HGPI-TMA-REGISTER from several superficially similar acts.

<!-- P2677 -->
It is not mere coinage, because inventing a phrase in prose is not the same as registering it under governance.

<!-- P2678 -->
It is not a glossary edit, because a glossary edit may describe a term after the fact, whereas registration is the act that formally brings the term into the governed terminology layer.

<!-- P2679 -->
It is not an abbreviation lock by itself, because abbreviation locking is a distinct governance act, even though registration may later support it.

<!-- P2680 -->
It is not a machine-side semantic-binding process, because the procedure records human-governed usage conditions rather than instantiating meaning inside a model.

<!-- P2681 -->
Its identity is therefore specific: HGPI-TMA-REGISTER is the procedure by which a term enters OAIF terminology governance.

<!-- P2682 -->
This procedure is especially important in OAIF because the framework often develops through iterative refinement. New distinctions, repaired translations, downgraded overreadings, and boundary-safe reformulations may all require new or newly normalized terminology. Without a registration procedure, the framework would accumulate terms in an uncontrolled way: some would be fully canonical, some half-canonical, some merely repeated, and some unintentionally conflicting. HGPI-TMA-REGISTER helps prevent that gradient collapse.

<!-- P2683 -->
In practical OAIF workflow, HGPI-TMA-REGISTER may support actions such as:

<!-- P2684 -->
registering a new theory-domain term,

<!-- P2685 -->
formalizing a governance-object name,

<!-- P2686 -->
recording a newly stabilized translation choice,

<!-- P2687 -->
introducing a boundary-sensitive phrase that needs explicit interpretive limits,

<!-- P2688 -->
or converting an exploratory phrase into a governed term after semantic purification.

<!-- P2689 -->
This does not mean every newly mentioned word must be registered. The procedure is for load-bearing terminology—terms whose misuse would damage profile separation, semantic discipline, continuity governance, or reviewer understanding.

<!-- P2690 -->
HGPI-TMA-REGISTER also works closely with other artifacts and procedures.

<!-- P2691 -->
It naturally creates or updates a TERM_ENTRY, because registration should result in an explicit terminology record.

<!-- P2692 -->
It may later connect to ABBREV_LOCK, if the registered term receives a stable abbreviation that must be protected.

<!-- P2693 -->
It may be conditioned by AST_CONFIG, because AST-side governance often shapes terminology handling.

<!-- P2694 -->
It may be reviewed in SSCI_REPORT, when a registration act resolves or exposes semantic inconsistency.

<!-- P2695 -->
It is supported by Appendix B terminology locks, because registration should eventually align with the canonical terminology layer.

<!-- P2696 -->
It may interact with the literature workflow when an externally similar term must be registered in an OAIF-specific way without importing the external source’s full semantic assumptions.

<!-- P2697 -->
This last point matters especially for bilingual and reviewer-facing work. A term may seem stable in one language while remaining ambiguous in another. HGPI-TMA-REGISTER helps ensure that the term is not merely named, but governed with enough precision that later translation and review can remain faithful to the framework.

<!-- P2698 -->
At the same time, HGPI-TMA-REGISTER must not be overread. It does not mean that all conceptual refinement ends the moment a term is registered. OAIF allows later clarification and controlled refinement. But such refinement must occur as governed update, not as silent drift. Registration therefore stabilizes the entry point of the term, even if later governance may refine its explanatory wording.

<!-- P2699 -->
Within the OAIF workflow, HGPI-TMA-REGISTER is especially useful for:

<!-- P2700 -->
preventing accidental canonization of draft vocabulary,

<!-- P2701 -->
making terminology growth auditable,

<!-- P2702 -->
supporting cross-window continuity of term use,

<!-- P2703 -->
preserving bilingual translation discipline,

<!-- P2704 -->
and giving human reviewers a clearer basis for checking whether a term is defined, merely used, or already locked.

<!-- P2705 -->
For reviewer use, the key interpretive rule is:

<!-- P2706 -->
HGPI-TMA-REGISTER is the human-side procedure by which a term is formally entered into OAIF terminology governance; it marks the transition from provisional usage to governed vocabulary, but it is not itself a machine-side semantic-binding mechanism.

<!-- P2707 -->
A reader has understood this procedure correctly if they can distinguish all three of the following:

<!-- P2708 -->
Registration is the governance act that gives a term explicit standing, not merely the fact that the term appears in prose.

<!-- P2709 -->
The procedure exists to preserve definition, scope, and auditability before the term becomes structurally relied upon.

<!-- P2710 -->
It belongs to the human-side governance procedure layer because OAIF requires terminology growth to remain explicit rather than habitual.

<!-- P2711 -->
If this distinction is lost, OAIF terminology will tend to become canonical by repetition rather than by governance, which is exactly the kind of drift the framework is designed to resist. Therefore, HGPI-TMA-REGISTER must always be interpreted as the normalized terminology-registration procedure of OAIF’s human-side governance layer, not as a casual naming act and not as a machine-side semantic-learning routine.
