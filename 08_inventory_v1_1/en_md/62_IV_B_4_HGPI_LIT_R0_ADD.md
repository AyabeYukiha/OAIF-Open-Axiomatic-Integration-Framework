---
is_ssot: true
release_version: "v1.1"
derived_mirror_of: "OAIF Inventory normalization table_v1.0_EN_20260428.docx"
source_sha256_short: "60b517c9bc44"
section_key: "IV.B.4"
outline_order: 62
major_section: "Section IV"
en_heading: "IV.B.4 HGPI-LIT-R0-ADD"
source_para_range: "P2796-P2881"
non_empty_paragraph_count: 85
excluded_blank_paragraphs: ["P2881"]
en_word_count: 1313
en_word_count_method: "alnum_hyphen_token_regex"
en_word_count_regex: "[A-Za-z0-9]+(?:[-'’][A-Za-z0-9]+)*"
generated_at: "2026-12-03 01:41:51"
v1_0_source_mirror: "62_IV_B_4_API_LIT_R0_ADD.md"
v1_0_source_sha12: "A1778C0DE781"
generated_by: "v1.1 deterministic compositional builder (Rules v1.3 §12)"
---
# IV.B.4 HGPI-LIT-R0-ADD
<!-- P2796 -->
IV.B.4 HGPI-LIT-R0-ADD

<!-- P2797 -->
(EN Version)

<!-- P2798 -->
Normalized object type: Human-side governance procedure / reference-index registration HGPI
Layer location: Human-side Governance Infrastructure → Human-side Governance Procedures / HGPIs
Primary function in OAIF: To add a literature source into the LIT-R0 metadata-only reference layer through an explicit governance procedure, so that the source becomes traceable and reusable for citation work without being silently promoted into OAIF’s semantic architecture
Not to be confused with: A literature-summary procedure, a machine-side knowledge ingestion routine, a theory-adoption command, a related-work writing step, or a general-purpose note-taking action for external papers

<!-- P2799 -->
HGPI-LIT-R0-ADD is the human-side governance procedure in OAIF that defines how one external literature source is formally added to the LIT-R0 reference-index layer. Its purpose is to ensure that literature registration does not occur through vague memory, casual mention, or scattered draft notes, but through an explicit, auditable, metadata-governed act.

<!-- P2800 -->
This procedure is necessary because OAIF sharply distinguishes between:

<!-- P2801 -->
encountering a source,

<!-- P2802 -->
mentioning a source,

<!-- P2803 -->
indexing a source,

<!-- P2804 -->
discussing a source,

<!-- P2805 -->
and adopting anything from a source.

<!-- P2806 -->
In ordinary research practice, these often blur together. A paper is read, then casually referenced in notes, then later treated as if it had already entered the framework’s conceptual field. OAIF rejects that looseness, because literature is one of the main routes by which external terminology and external conceptual assumptions can enter a framework without adequate governance. HGPI-LIT-R0-ADD exists to make source indexing explicit before source discussion becomes semantically risky.

<!-- P2807 -->
It therefore answers the following governance question:

<!-- P2808 -->
How does OAIF formally register an external source into its Reference Index Layer (LIT-R0) without letting that act of registration become a hidden act of conceptual adoption?

<!-- P2809 -->
Its answer is: by invoking a metadata-only addition procedure that places the source into LIT-R0 under controlled reference conditions.

<!-- P2810 -->
This means HGPI-LIT-R0-ADD is not simply a convenience command for “save this paper.” It is the procedural entry point into governed literature indexing. A source that has not passed through such a procedure may still be known informally, but it has not yet acquired structured standing inside OAIF’s literature-governance workflow.

<!-- P2811 -->
This distinction is important:

<!-- P2812 -->
HGPI-LIT-R0-ADD is the procedure by which a source is registered into the index.

<!-- P2813 -->
LIT_R0_ENTRY is the artifact created or updated through that registration.

<!-- P2814 -->
LIT-R0 is the governance layer that defines the metadata-only indexing regime.

<!-- P2815 -->
In simpler terms:

<!-- P2816 -->
the HGPI defines the procedural surface through which human participants perform the registration act,

<!-- P2817 -->
the Entry preserves the individual source record,

<!-- P2818 -->
the Layer defines the indexing logic.

<!-- P2819 -->
OAIF requires all three.

<!-- P2820 -->
For this reason, HGPI-LIT-R0-ADD operates under four core HGPI-LIT-R0-ADD constraints on reference-index addition.

<!-- P2821 -->
1. Registration must remain metadata-first

<!-- P2822 -->
The procedure must add the source as a reference object, not as a semantically interpreted object. The act of addition should preserve bibliographic and retrieval-level information—such as title, author, year, DOI, venue, section coverage, or internal reference ID—without turning the source into an already-understood conceptual component of OAIF.

<!-- P2823 -->
2. Addition must not imply adoption

<!-- P2824 -->
A source added through HGPI-LIT-R0-ADD is registered, not endorsed, not semantically integrated, and not canonically incorporated. The procedure exists precisely to keep these acts separate.

<!-- P2825 -->
3. Traceability must precede later comparison

<!-- P2826 -->
The source should become auditable and retrievable before it is used in:

<!-- P2827 -->
related-work discussion,

<!-- P2828 -->
reviewer-facing comparison,

<!-- P2829 -->
structural contrast,

<!-- P2830 -->
or citation-heavy drafting.

<!-- P2831 -->
This preserves a clean order of operations: index first, interpret later under separate governance.

<!-- P2832 -->
4. The procedure remains human-side governance

<!-- P2833 -->
HGPI-LIT-R0-ADD belongs to the human-side governance plane. It does not function as a machine-side knowledge ingestion routine and does not teach an AI-side semantic layer what the source means. It governs how humans register the source into OAIF’s literature workflow.

<!-- P2834 -->
These constraints distinguish HGPI-LIT-R0-ADD from several superficially similar actions.

<!-- P2835 -->
It is not a literature-summary procedure, because summarizing a source already begins to import semantic content.

<!-- P2836 -->
It is not a related-work writing procedure, because related-work prose belongs to later handling at the pragmatic layer of scholarly discourse in OAIF-LIT under the Literature SOP.

<!-- P2837 -->
It is not a theory-adoption act, because adding a source to LIT-R0 does not mean that OAIF has incorporated the source’s ontology, vocabulary, or arguments.

<!-- P2838 -->
It is not a general note-taking shortcut, because the purpose is not merely convenience but governance traceability.

<!-- P2839 -->
Its identity is therefore specific: HGPI-LIT-R0-ADD is the procedure for registering one external source into OAIF’s metadata-only literature index.

<!-- P2840 -->
This procedure is especially important because literature handling is one of the places where scholarly rigor and semantic contamination can easily become entangled. A framework may wish to become more academically responsible by citing more sources, but without proper indexing discipline, citation growth can also become a hidden route for external conceptual takeover. HGPI-LIT-R0-ADD helps OAIF solve this problem by ensuring that the first step in literature engagement is controlled registration, not concept assimilation.

<!-- P2841 -->
In practical OAIF workflow, HGPI-LIT-R0-ADD may be used when:

<!-- P2842 -->
a paper is identified as relevant to a chapter,

<!-- P2843 -->
a reviewer or collaborator names a source that must be tracked,

<!-- P2844 -->
a literature cluster is being assembled for a future related-work section,

<!-- P2845 -->
a source may need later APA formatting,

<!-- P2846 -->
or a paper must be documented now even if deeper analysis will occur much later.

<!-- P2847 -->
This last case matters especially in long-range OAIF work. A source may need to be preserved in the workflow before there is time or bandwidth to fully analyze it. HGPI-LIT-R0-ADD allows that preservation without forcing premature semantic engagement.

<!-- P2848 -->
The procedure also supports later scholarly ethics. Because OAIF explicitly seeks to distinguish original internal concepts from external comparison sources, the framework needs a way to record that:

<!-- P2849 -->
a source was found,

<!-- P2850 -->
a source was registered,

<!-- P2851 -->
a source is part of the auditable literature field,

<!-- P2852 -->
but no semantic adoption has yet occurred merely because the source is now in the registry.

<!-- P2853 -->
HGPI-LIT-R0-ADD helps preserve that distinction cleanly.

<!-- P2854 -->
This procedure works closely with several other artifacts and governance objects.

<!-- P2855 -->
It operates within the LIT-R0 layer, which defines the metadata-only indexing regime.

<!-- P2856 -->
It produces or updates a LIT_R0_ENTRY, which stores the source-specific artifact record.

<!-- P2857 -->
It belongs to the broader OAIF-LIT Subsystem, which governs literature handling overall.

<!-- P2858 -->
It precedes the Literature SOP, under which indexed sources may later be discussed at the pragmatic layer of scholarly discourse in OAIF-LIT.

<!-- P2859 -->
It is indirectly constrained by Appendix B terminology locks, because adding a source must not be mistaken for importing that source’s vocabulary into OAIF’s canonical meanings.

<!-- P2860 -->
It may become relevant to SSCI_REPORT if literature registration is followed by semantically risky comparison or wording drift.

<!-- P2861 -->
At the same time, HGPI-LIT-R0-ADD must not be overread. It does not mean every fleeting mention of a source in informal discussion must be formally indexed. Its importance is highest when the source is likely to matter for:

<!-- P2862 -->
citation workflow,

<!-- P2863 -->
later chapter comparison,

<!-- P2864 -->
reviewer response,

<!-- P2865 -->
scholarly auditability,

<!-- P2866 -->
or reproducible literature handling.

<!-- P2867 -->
In those cases, explicit addition is part of responsible framework governance.

<!-- P2868 -->
Within the OAIF workflow, HGPI-LIT-R0-ADD is especially useful for:

<!-- P2869 -->
building a traceable literature base before formal citation writing,

<!-- P2870 -->
separating source registration from source interpretation,

<!-- P2871 -->
supporting later reference formatting and reviewer transparency,

<!-- P2872 -->
reducing confusion about whether a source has only been noted or actually integrated,

<!-- P2873 -->
and protecting OAIF from literature-driven semantic contamination at the entry stage.

<!-- P2874 -->
For reviewer use, the key interpretive rule is:

<!-- P2875 -->
HGPI-LIT-R0-ADD is the human-side procedure for explicitly registering an external source into OAIF’s metadata-only reference layer; it creates traceable reference presence, but it does not semantically integrate the source into OAIF.

<!-- P2876 -->
A reader has understood this procedure correctly if they can distinguish all three of the following:

<!-- P2877 -->
HGPI-LIT-R0-ADD performs source registration, not source interpretation.

<!-- P2878 -->
Its output is entry-level traceability inside LIT-R0, not theory adoption.

<!-- P2879 -->
It belongs to the human-side governance procedure layer because OAIF requires literature intake to remain explicit, auditable, and semantically restrained.

<!-- P2880 -->
If this distinction is lost, OAIF’s literature workflow will begin to blur registration and adoption, and external sources will gradually acquire more internal authority than the framework’s governance layer actually permits. Therefore, HGPI-LIT-R0-ADD must always be interpreted as the normalized literature-index registration procedure of OAIF’s human-side governance layer, not as a summary command and not as a machine-side knowledge ingestion routine.
