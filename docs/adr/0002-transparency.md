# 0002 Public research, review integrity and trusted execution

Status is accepted for the framework. License adoption and publication remain separate maintainer decisions.

## Context

Review of ed311b1 demonstrated that an archived checkout could configure its reviewer. A plausible current status could also survive a changed finding. The first exchange format omitted essential comparison fields. Readers need to inspect prior decisions and reproduce a released claim.

## Decisions

1. A trusted checkout supplies the launcher and image. A distinct, explicitly resolved commit supplies selected text blobs. Send these as inert JSON data over stdin. No checkout, project settings or extracted files are mounted in provider containers. Inspect the created container before starting that exact ID. Keep the external login volume for the selected provider only. See the [probe results and residual risk](../review-ed311b1.md).
2. Use version 2 YAML and a new edition ID for source changes. The register includes SRC sources, EV evidence, CMP comparisons, REC recommendations and PUB page decisions. Review findings and dissent live on the record they qualify. Replacements point backward through replaces. Keep withdrawn and rejected records. Git provides the earlier bytes.
3. Require explicit public clearance, stable subject IDs and exact numerical strings. Join to the source for edition and digest. Record each provision's own legal scope, dates and incorporated standards. Refer to [the field and review rules](../research.md) for substantive fields and lifecycle.
4. Bind each decision to a SHA-256 digest of normalized structured fields. Bind active decisions to their dependencies transitively. An approved page also binds its frontmatter, prose, claim IDs, professional reviewer and separate editor. Recorded digests detect changes. They are reproducible by anyone and convey no proof of identity.
5. Use an Astro configuration hook to validate the complete register, reports and content before build. Generate a disposable catalog. Serve local record copies in previews, and generate immutable GitHub record and report URLs only for a release whose tracked files match the fetched main commit byte for byte. History links intentionally follow main. Publication remains manual.

## Migration and tradeoffs

No substantive version 1 records existed at migration. Synthetic fixtures were rewritten. Import any external version 1 data privately. Recover exact decimals from originals, establish rights, subject and provenance, and reopen as pending or draft. Preserve earlier dispositions as historical notes. Never invent missing digits, dates or qualifications to satisfy the schema.

Generated Markdown reports are checked into research/reports so a Git reader can inspect them without Python. A byte-for-byte regeneration check prevents a second independently edited dataset. Human-readable content requires a separate editorial process. Draft text is labelled and cannot supply a reviewed claim. Local previews cannot demonstrate GitHub availability. A release operator must confirm the fetched ref is currently public and reachable before publishing.

[ADR 0003](0003-coordination.md) extends the execution and disclosure gates. Release checks include rendering code and restrict extra routes and public files. See the [review dispositions](../review-e7b11ab.md).
