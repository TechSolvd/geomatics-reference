# Research workstreams and roadmap

## Stage planning and handoff

A roadmap entry is a proposed scope. Begin work only on an assigned stage. Codex follows the [coordinator workflow](../AGENTS.md), records acceptance criteria and dependencies, and divides independent work into [owned packages](roles.md). Track completed coverage, unresolved gaps, blocked dependencies and changes to the evidence base in the ledger.

Before marking a stage complete, account for every acceptance criterion and required authority, integrate validated records, retain unresolved or rejected findings, finish any authorized comparisons and draft recommendations, refresh reports and verify publication references. Record limitations and independent review outcomes for the exact revision. Missing required coverage, incomplete verification, unresolved blockers or failed gates prevent completion. Follow the PR through required checks. Professional approval and release remain separate.

## Stage 01 ledger · December 15, 2026

The assigned pilot expanded the original one-element registration exercise to five workstreams. Three native researchers worked concurrently. The South Carolina and Texas researchers took the historical and ASPRS assignments after their first handoffs. Author handles below designate packages. Claude performed the independent checks. Codex integrated 41 subject and source groups and owns the comparisons and proposals.

| Author and prefix | Sources | Findings | Scope and limits                                                                                                                                                                                                    |
| ----------------- | ------: | -------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| codex-sc · SC     |       3 |       19 | Chapter 22, Act 58 and Chapter 49. Tier A, entry, exceptions, closure, plats and mapping. Federal authorization still depends on the actual assignment.                                                             |
| codex-nc · NC     |       6 |       29 | Chapters 89C and 47, three session laws and board rules. The OAH broker timed out. The Board copy establishes the cited snapshot only.                                                                              |
| codex-tx · TX     |       4 |       20 | Occupations Code, board rules, public lands and GLO archival context. The legacy legislative site returned an application shell. Use the registered legislative reading text.                                       |
| codex-hi · HI     |       6 |       18 | Federal instructions, agency tables, Stanley and Four Corners. An oversized Library of Congress file and inaccessible museum record were excluded. No universal historical field accuracy follows from these texts. |
| codex-as · AS     |       3 |       12 | Published standards listing, adoption announcement and technical commentary. USGS access failed. Full normative text, errata and incorporation require separate examination before specifying compliance.           |

### Decision trail

- At 0a5056b Claude compared the pending register with independently retrieved excerpts. Seven medium findings concerned an overbroad NC commencement date, NOAA accuracy terminology, NC reference points, two unsupported extensions to commentary, chain wear and the Texas public-land certification date. Codex narrowed the first claims, corrected terminology and supplied missing passages. Low findings led to extended section histories, announcement dates, attribution and clearer Board-copy provenance.
- At 922c278 Claude confirmed all 22 source records and supported 94 of 97 findings within those limits. EV-SC-LAW-04 and EV-NC-LAW-07 and 08 remain pending because dates are unresolved. They contribute to no synthesis. Follow-up checks covered the NC recording exceptions and class reference points. The coordinator read the 1871 title page visually, checked the journal byline and distinguished provision dates from section versions. The effective date is the identified clause or amended section date described in each record. It does not independently establish continuing force.
- The review tools were separately inspected by Claude at bea3896 and 35bd3fb before use. See [the packet decision](adr/0004-pilot-evidence.md). Research records identify the reviewer as an agent. Retain the private attempt history under task stage01. The PR records the final review revision and CI results.

At 6124386 Claude checked the post-922c278 limitations in EV-SC-LAW-05 and EV-NC-LAW-06, the NC rule page references, the added NC recording exclusions and the amended 1871 title record. The title itself relies on visual inspection by the coordinator. The integrated review identified a narrow Texas usage of construction estimate. The coordinator registered EV-TX-RULE-07 and Claude independently checked the definition, date and fixed-work language at 7754ac5. The register now contains 98 findings including 95 supported observations and three pending cases. Earlier notes identify the initial evidence review. The PR identifies the final integrated revision.

### Limits and follow-up

The eight CMP reports cover scope, exclusions, technology, accuracy, plats, units, historical interpretation and digital assessment. The four REC drafts cite verified findings directly. Related comparison links identify shared evidence without granting the comparisons approval. Keep unverified material out of technical guidance. Seek professional interpretation of ambiguous scope, incorporated standards and historical conflicts. Check for later amendments, local requirements and edition changes before applying any pilot observation.

## Development sequence

1. Exercise registration, rejection, independent review and correction on the first pilot. Record schema gaps and amend versioning before expanding.
2. Repeat independently for North Carolina and Texas. Produce a comparison matrix only after verifying each case. Keep incomparable obligations separate.
3. Run the historical and ASPRS cases to test provenance, alternative methods, measurement qualifiers and licensing constraints.
4. Have an independent specialist review a scoped synthesis. Prepare one cited page and inspect the rendered proof. Recheck rights, accessibility and traceability.
5. Obtain explicit human release approval, a canonical site URL and publishing arrangements before deploying. Schedule source rechecks with responsible owners when an edition changes or a governing authority issues an update.

Expansion beyond the pilot requires a separate scope decision. Use the [publication outline](../src/content/docs/outline.md) for coverage planning.

## Nationwide research

See the [Stage 02 assignments and coverage contract](stage-02.md) for regional work, scope limits and pilot follow-up.

## Federal research

See the [Stage 03 ledger](stage-03.md) for the first federal investigations and open questions.

## Historical research

[Stage 04](stage-04.md) begins with interpretation of field books, instrument checks and dimensional consistency. Use the pilot record identifiers for earlier studies and keep documentary verification separate from a decision on an actual boundary.
