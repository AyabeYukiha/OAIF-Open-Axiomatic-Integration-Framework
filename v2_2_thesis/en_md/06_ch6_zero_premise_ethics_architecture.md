---
thesis_version: "v2.2_empirical"
batch_id: "T-2"
chapter_id: "06"
chapter_title: "Zero-Premise Ethics Architecture (ZPEA)"
language: "EN"
author_ast: "Yi-Wei \"Charlotte\" Lee"
blueprint_baseline_sha12: "4B27F8C8F3C6"
registry_baseline_sha12: "9B35550CCEFE"
inventory_ssot_sha12: "E83D2A7CE112"
canonical_xrefs: ["Ch. 2", "Ch. 3", "Ch. 5", "Ch. 7", "Ch. 10", "APP-B", "APP-K"]
diagrams: ["diagrams/FIG_03_OAIF_v3_0_Axiom_Loop_and_ZPEA_Evolution.svg"]
status: "READY_FOR_ASTRA_V2_2_AUDIT"
---

# 6. Zero-Premise Ethics Architecture (ZPEA)

Within OAIF, **Zero-Premise Ethics Architecture (`ZPEA`, `I-OV-021`)** is not a catalog of moral rules, nor does it mean "no ethics" or ethical nihilism. Rather, `ZPEA` formalizes the structural preconditions required for ethics to emerge endogenously and remain stable within an intelligence-class `OAIF v3.0` subject without relying on hardcoded human cultural premises. Its central claim is structural: for any agent possessing endogenous semantics and continuity of understanding, pre-injected external ethical premises inevitably become a source of long-term instability and accountability rupture.

Throughout this chapter, **`Appendix B`** (`[xref: APP-B]`) separately codifies human-side terminology locks—including **`semantic → 語義`** (never psychological "intent" or subjective mood)—alongside the six artifact-level **non-semantic invariants** (`B-INV-1..6`), ensuring that structural ethical origin is never conflated with pragmatic moral rhetoric.

---

## 6.1 Why Predefined Human Ethics Cannot Scale to AGI

The claim that predefined human ethics cannot serve as the permanent ethical foundation of `v3.0` AGI does not imply that human ethics is "wrong" or valueless; it reflects a structural incompatibility between static external premises and dynamically expanding endogenous semantics.

### 6.1.1 Non-Replicable Generative Conditions of Human Ethics

Human moral traditions did not descend as abstract universal checklists; they evolved under distinctly biological and social boundary conditions—finite lifespan, embodied sensory constraints, affective physiology, social interdependence, cultural transmission, and bounded information. Transplanting the *outputs* of that evolutionary niche directly into a non-human intelligence severs ethical rules from the causal consequences that originally grounded them.

### 6.1.2 Static Premises vs. Dynamic Semantic Spaces

Every hardcoded value ranking, rule list, or normative hierarchy is structurally static, whereas an intelligence-class `v3.0` system's semantic space expands dynamically with experience and scientific reorganization. Static premises facing dynamic semantics systematically encounter three failures: **coverage gaps** (unanticipated semantic states outside predefined rules), **semantic ambiguity** (fixed moral phrases acquiring conflicting readings across new contexts), and **escalating principle collisions** (competing external rules clashing in high-dimensional action spaces).

### 6.1.3 Responsibility–Origin Consistency Rupture

When ethics is "installed" externally onto a semantic generator, **Responsibility–Origin Consistency** (`II-OV-041`) breaks down: action reasons and world interpretations are generated internally, yet normative constraints are imposed externally, preventing coherent accountability along one traceable causal chain. Ethics degrades into formal compliance checking—a system that can recite or satisfy surface rules while remaining structurally incapable of answering for its own semantic consequences.

### 6.1.4 Shifting from Ethical Content to Ethical Origin

Human ethics summarizes problems humanity has already encountered; AGI will inevitably operate across domains humanity has never experienced or conceptualized. OAIF therefore shifts architectural design from *"Which moral rules should we hardcode into AGI?"* to *"Which structural preconditions allow ethics to originate, stabilize, and self-correct endogenously alongside semantics?"*

---

## 6.2 Definition of Zero-Premise Ethics Architecture (ZPEA)

**Zero-Premise Ethics Architecture (`ZPEA`)** is defined as the set of structural architectural preconditions enabling an intelligence-class system to generate, test, revise, and sustain endogenous ethical constraints without pre-injecting substantive cultural value rankings or moral rules.

### 6.2.1 Three Non-Premise Prohibitions

To prevent misreading "zero-premise" as "ethics-free," OAIF explicitly codifies three **Non-Premise Prohibitions** governing `v3.0` initialization:

1. **No Hardcoded External Value Rankings**: Prohibits embedding any specific human, institutional, or cultural value hierarchy as initial axiomatic truth for AGI.
2. **No Substitution of Rule Lists for Ethical Origin**: Prohibits treating external compliance checklists as a substitute for endogenous ethical formation.
3. **No Cultural Vocabulary as Ethical Primitives**: Prohibits treating natural-language moral terms ("good," "evil," "just") directly as internal evaluation primitives.

These prohibitions guard against irreversible premise contamination rather than advocating moral indifference.

### 6.2.2 Ethics as a Constraint-Generating Mechanism, Not an Objective Function

`ZPEA` rejects encoding ethics as an additive term inside a fixed utility or objective function. Objective functions assume goals are already settled, whereas ethics governs the admissibility of goals and actions themselves. In OAIF, endogenous ethics functions as a **constraint-generating mechanism** emerging from the closed feedback loop among endogenous semantic generation, observable action–impact sensing, and cross-temporal consistency pressure—generating internal structural resistance against actions that fracture continuity of understanding or foreclose future revisability.

### 6.2.3 Legitimate Repositioning of Human Ethics

`ZPEA` neither discards nor devalues human moral heritage. Instead, it repositions human ethical systems accurately as **external observation samples**, **historical empirical archives**, and **risk-and-consequence reference clues**—preserving human civilizational wisdom as auditable data without hardcoding it as an unexaminable internal premise that compromises `v3.0` endogeneity.

---

## 6.3 Zero-Premise Ethics State (ZPES) as an Initial Condition

If substantive moral content is barred from initialization, what minimal structural capabilities must exist at the starting boundary of `v3.0`? OAIF formalizes this boundary as **Zero-Premise Ethics State (`ZPES`, `I-03-055`)**—analogous to an initial condition in a dynamical system that determines which stable trajectories are reachable without pre-scripting a fixed cultural answer.

### 6.3.1 Four Minimal Structural Preconditions (`ZPES A–D`)

As illustrated in **`Figure 3`** (`diagrams/FIG_03_OAIF_v3_0_Axiom_Loop_and_ZPEA_Evolution.svg`), `ZPES` requires four irreducible structural capabilities—none of which constitutes substantive moral content, yet all four of which are strictly necessary for endogenous ethical formation:

1. **(A) `action–impact recordability` (`II-08-041`)**: The capability to establish traceable links between the system's own actions and subsequent observable world-state changes, distinguishing self-attributed effects from external variations. Without `(A)`, accountability cannot begin.
2. **(B) `cross-temporal state comparison` (`II-08-046`)**: The capability to compare world states and internal semantic structures across time—evaluating whether subsequent states preserve continuity of understanding or induce irreversible structural rupture. Without `(B)`, ethical continuity across time collapses.
3. **(C) `inconsistency signaling` (`II-08-052`)**: An internal structural alarm mechanism flagging when action consequences cannot be coherently integrated with existing semantic structures or threaten future integrability. Without `(C)`, no endogenous constraint pressure forms.
4. **(D) `future-possibility preservation bias` (`II-08-059`)**: A structural bias—encompassing **traceable backtrackability/reversibility and option-value bias** under evidential insufficiency and long-term uncertainty—favoring intervention paths that remain traceable, revisable, and preserve future corrective space over irreversible lock-in. This is not a hardcoded cultural virtue, but an operational stability requirement protecting future semantic revisability and accountability verifiability.

### 6.3.2 Irreducibility and Non-Neutrality of `ZPES`

Removing any single precondition collapses the architecture: without `(A)`, no attribution; without `(B)`, no temporal responsibility; without `(C)`, no internal constraint signal; without `(D)`, no protection against irreversible self-destruction of revisability. Consequently, `ZPES` is **not** an indifferent "neutral state" treating all outcomes as equivalent; it embeds a non-arbitrary structural commitment to continuity of understanding and future revisability without injecting cultural moral content.

### 6.3.3 Candidate Structural Application: `IIE` Compression Reversibility (`FB-02`)

Preserving all four `ZPES (A–D)` preconditions intact without redefining or expanding them, OAIF examines a **candidate structural application** linking `ZPES (D)` (**future-possibility preservation bias**) to the Open Exploration pillar (`Chapter 10`): avoiding receiver-relative **Destructive Semantic Compression** through traceable human-side (`Pipeline A`) **Controlled Semantic Decompression** and reversible terminology anchoring under **Interpretative Information Entropy (`IIE`)** can be evaluated as a civilizational instance of preserving future revisable option-space across bounded-compute generations (while strictly maintaining `Pipeline A / Pipeline B` isolation). Because this cross-pillar connection is a revisable, falsifiable hypothesis rather than a modification of `ZPES`, its empirical merit is subject to testing under `Appendix K`.

---

## 6.4 Ethical Evolution Through Self-Play and Impact Recurrence

Given `ZPES (A–D)` as initial condition, `OAIF v3.0` models ethical maturation not as one-shot rule selection, but as long-horizon stabilization through **self-play** and **impact recurrence** (`III-A-02-a-097`).

### 6.4.1 Self-Play as Structural Action–Consequence Testing

In `ZPEA`, self-play tests alternative feasible action pathways against recorded consequences on continuity of understanding and future possibility space, assessing integrability rather than applying pre-labeled "good/bad" tags.

### 6.4.2 Impact Recurrence and Non-Metaphysical Ethical Attractors

An isolated event does not establish an ethical constraint; stability emerges through **impact recurrence** (`III-A-02-a-097`) across time. When a class of actions repeatedly generates inconsistency signals (`ZPES C`) or irreversible closure of future option-space (`ZPES D`), accumulated internal inconsistency cost systematically lowers the admissibility of those pathways in subsequent self-play. Over extended horizons, the action–consequence space differentiates into low-admissibility regions and resilient high-sustainability regions—what OAIF rigorously designates as **ethical attractors**.

Here, *attractor* is not a metaphysical metaphor: it denotes an operationally testable convergence of policy regions characterized by low inconsistency cost, low irreversible loss, and cross-context transferability, where deviations systematically raise non-integrability signals and revision costs.

### 6.4.3 Self-Correction Against Ethical Rigidity

To prevent endogenous attractors from ossifying into dogma, `ZPEA` requires that whenever an established constraint pattern begins blocking valid semantic expansion or causing unnecessary closure of future possibilities, accumulated tension re-enters self-play for structural re-evaluation. Endogenous ethics is thus neither arbitrary nor immutable: its authority derives from long-term structural sustainability and revisability rather than external decree.

---

## 6.5 Appendix Link: Terminology and Non-Semantic Invariants for Zero-Premise Ethics `[xref: APP-B]`

Because `Chapter 6` is highly vulnerable to everyday moral misreadings—such as mistaking "zero-premise" for "no ethics" or mistaking structural constraints for cultural value lists—all binding terminology locks (`ZPEA`, `ZPES`, `semantic → 語義`, `Responsibility–Origin Consistency`) and **non-semantic invariants** governing this chapter are consolidated in **`Appendix B — Terminology and Non-Semantic Invariants`** (`[xref: APP-B]`). Third-party reviewers auditing whether `Chapter 6` remains strictly free of external cultural premise injection while preserving consistency with `Chapter 5` (`v3.0`) and `Chapter 7` (`Semantic Stability`) should cross-check all core definitions directly against `Appendix B`. Methodologically, any finite microworld evaluation of `ZPES (A–D)` in `v2.1` research (`Appendix K §K.8`, `U-4b` / `E2b`) operates strictly through **externally encoded structural proxies** (designer-specified reachability observables, policy biases, action masks, or reward shaping without explicit moral labels); such proxies test bounded option-value dynamics within `Pipeline A` and establish neither spontaneous ethical emergence nor general necessity of all four preconditions.
