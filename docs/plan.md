# Geomatics Reference roadmap

## Track R — Research and publication

Codex_Main retains the research stages, records, ledgers, chapter assignments and delivery reconciliation. Continue the pilot and nationwide state work, outstanding jurisdiction checks, federal studies and follow-ups, historical investigations, industry standards, technical methods and measurement science. Preserve the existing dependencies for consolidation, technical writing, original illustrations and worked examples, professional review, editorial proof, publication and maintenance. See the [lifecycle](https://github.com/TechSolvd/geomatics-reference/issues/16) and [verification backlog](https://github.com/TechSolvd/geomatics-reference/issues/21).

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

## Track A — Application and education development

Codex_PM coordinates platform planning. A0 covers documentation and coordination only. A1–A11 await architecture approval and explicit assignment. A merged planning PR alone grants no implementation authority. Coordinate shared edits with the current owner before changing any chapter or ledger.

Review the proposed [platform](adr/0005-platform.md), [services](adr/0006-services.md), [SurveyCalc](adr/0007-surveycalc.md), [curriculum](adr/0008-education.md), [data boundaries](adr/0009-data.md) and [release controls](adr/0010-application-release.md) together. Only acceptance of 0006 would amend the runtime decision in 0001.

| Milestone                                                        | Prerequisites for the selected scope | Acceptance                                                                                                                                                                                              |
| ---------------------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A0 — Architecture approval and application planning              | Maintainer direction                 | Record the charter, roadmap, six proposals, independent review and explicit maintainer dispositions. Stop before implementation.                                                                        |
| A1 — SurveyCalc inventory and integration design                 | A0                                   | Confirm the source revision, rights and build inputs. Document reuse decisions, migration sequence and first method boundary.                                                                           |
| A2 — Go computational library and tests                          | A1                                   | Reproduce independent reference cases for each supported method, including units, invalid inputs, edge cases and justified tolerances.                                                                  |
| A3 — API contracts and application services                      | A2                                   | Verify the versioned OpenAPI contract against the Go service, including invalid requests, limits and error responses.                                                                                   |
| A4 — Interactive calculator frontend integration                 | A3 and A5                            | Demonstrate accessible standalone and embedded use with equivalent results. Prove static reading survives service and script failure.                                                                   |
| A5 — Citation and methodology integration                        | A2                                   | Resolve each method to current evidence and assumptions. Detect stale references. Define the withdrawal mapping, owner and maximum delay under 0009.                                                    |
| A6 — Surveying fundamentals curriculum                           | A0                                   | Map objectives, prerequisites and assessed skills to existing subjects and supported manual passages. Identify gaps separately.                                                                         |
| A7 — Interactive lessons and practice questions                  | A6                                   | Independently check original solutions, accessible interactions and reproducible variants. Require A4 and A5 for embedded calculators.                                                                  |
| A8 — FS examination preparation                                  | A7                                   | Verify the applicable official blueprint, coverage, original practice forms, scoring and independent technical and editorial reviews.                                                                   |
| A9 — Optional accounts, progress tracking and saved calculations | A0 and approved need                 | Document necessity, privacy, retention, access control and deletion. Test isolation and recovery before enabling storage.                                                                               |
| A10 — Advanced geomatics computational tools                     | A2 and A5                            | Validate each advanced method, domain limits and data rights against independent cases. Require A3 and A4 for interactive delivery.                                                                     |
| A11 — Professional review and application release readiness      | Selected deliverables only           | Bind independent reviews, CI, accessibility, security, provenance and rollback evidence to the exact release. Populate and test the withdrawal mapping under 0009. Obtain separate human authorization. |

Require acceptance of each decision a feature relies on. A deferred or rejected proposal keeps that capability blocked. In particular, A1 and A2 require 0007, services and embeds require 0006, and A6–A8 require 0008. Apply 0009 to evidence use. Apply 0010 from the first test through implementation and release.

Dependencies apply to the selected calculation, lesson or subject. A2 and A6 can progress independently once their own prerequisites are met. Require verified support, rights and a bounded assignment for each technical claim. For example, a missing transformation grid blocks the affected operation while a supported plane geometry exercise can proceed. Keep authentication, personalization and storage deferred until A9 is justified. A11 applies per release. Require A5 for calculators. For lessons, require the relevant education gates and define the same evidence mapping, withdrawal owner and maximum delay at A6, independent of A2 and A5.

### Proposed evidence dependencies

Use these links to existing work when scoping a future assignment. Numbers in the middle column refer to the [unchanged publication outline](../src/content/docs/outline.md). Curriculum sequencing belongs to A6. Issue numbers are selective leads. Verify support separately. Check the applicable records and editions first. Refer uncovered questions to Codex_Main for deduplication and authorization.

| Topic and evidence needed                                                                                | Subjects            | Related issues                                      |
| -------------------------------------------------------------------------------------------------------- | ------------------- | --------------------------------------------------- |
| Coordinate geometry and trigonometry — axes, bearing conventions, quadrants and degenerate cases         | 4, 6, 9             | #105, #116, #118, #121                              |
| Units and dimensional analysis — lineage, powers and independent conversions                             | 2, 4, 5, 25         | #103, #106, #116, #140, #165                        |
| Traverse computations and adjustments — closure, weights and residuals                                   | 4, 6, 11, 21        | #106, #116, #118, #123, #133                        |
| Leveling — reductions, misclosure, datums and applicable checks                                          | 4, 5, 6, 7, 21      | #117, #118, #119, #133, #154                        |
| Curve geometry — stationing, horizontal and vertical conventions                                         | 4, 9, 10            | #105, #116, #121, #122                              |
| Area and volume — orientation, surfaces and dimensional assumptions                                      | 4, 9, 19            | #116, #121, #131, #165                              |
| Probability, statistics and measurement uncertainty — estimators, confidence, covariance and propagation | 4, 7, 14, 21, 24    | #106, #119, #126, #133, #139                        |
| Geodesy and transformations — frames, epochs, grids, coverage and test points                            | 5, 6, 16, 20        | #117, #118, #128, #132, #154, #155                  |
| Professional practice and boundary principles — jurisdiction, date, adoption and tract context           | 2, 3, 8, 22, 23, 24 | #21, #103, #104, #115, #120, #137, #138, #139, #156 |
