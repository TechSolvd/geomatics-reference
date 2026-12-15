# Research, verification and editorial policy

## 1. Discover and prioritize

Frame one answerable question with an as-of date and place. Log searches, unsuccessful leads, source gaps and exclusions in the [coverage ledger](plan.md). For legal questions start at official enacted legislation, duly issued rules and authoritative decisions relevant to that place and date. Trace incorporated documents to the precise edition. Distinguish an agency explanation from its legal basis. Escalate ambiguous authority to a qualified reviewer.

For technical claims start with the issuing body's standard, errata and original measurement studies. For history prefer authenticated plats, notebooks, contemporary instructions and archival records with provenance. Check later scholarship against originals. Treat search results, vendor commentary, CEC and SCDOT as supplementary leads. Never derive the independent outline or conclusions from the existing manual.

## 2. Register sources and rights

Use one UTF-8 YAML mapping per file in the matching collection under [research](../research/). Copy the structure of the [synthetic records](../tests/fixtures/valid). Replace all example content. The [Pydantic models](../scripts/research.py) define required keys, allowed values and relations. Use schema_version "2", unquoted ISO calendar dates, stable uppercase IDs and exactly matching filenames such as SRC-SC-001.yaml. Reserve a new ID for each edition. Never recycle a withdrawn ID.

Record the official publisher, canonical URL, version, actual access date, publication and effective dates and rights. Use explicit null for unknown or inapplicable nullable values and explain why in notes. Do not infer commencement from publication or treat retrieval as evidence of current force. Record repeal, transition and supersession in notes with successor IDs. Preserve prior editions through Git history and reassess every dependent record and page on change.

Record rights holder, applicable terms, permitted use and attribution in rights. Default to citation and original paraphrase when permission is uncertain. Verify permission separately for quotation, figures, tables, adaptations, provider processing and redistribution. Keep licensed documents, scans and raw captures outside tracked content. Never bypass access controls. A paywall or inaccessible edition is a verification blocker. Route licensing questions to the maintainer. No project-wide reuse license is granted here.

## 3. Extract evidence

Create one EV record per testable proposition. Preserve section and printed page as strings, or null where unavailable. Always give a precise locator such as a clause, named subsection and paragraph or archive call number and sheet. Write original paraphrases. The public schema excludes quotation fields. Check OCR, symbols, units and tables against the original. Save the SHA-256 of the original in the source digest field when available and record extraction limitations.

Choose fact, historical, practice, standard or legal. Legal denotes a candidate obligation until verified. Record actors, place, time, triggering work, exclusions, exceptions, uncertainty and conflicting EV IDs. For measurements preserve the original decimal value, relation, unit and conditions including statistic, confidence, dimensionality, reference frame and test procedure when relevant. Use separate findings for independent limits. Empty lists indicate no entries identified within the stated scope. Document an incomplete search explicitly.

## 4. Verify independently

Codex reconciles delegated records, checks coverage and initiates Claude review of the exact integrated revision under the [agent workflow](../AGENTS.md). For each authority, obtain fresh source material independently through the trusted broker, confirm the edition and digest, and include enough permitted original context to examine qualifications and exceptions. An author's summary, inaccessible original or incomplete packet cannot establish verification. Record missing access and retain pending status.

Record the task, reviewed revision, covered record IDs, actual sources examined, findings and investigator dispositions. Keep raw review history private. Preserve cleared verification findings, disagreements, limitations and reasons for rejected interpretations in the canonical research records. Identify Claude as an agent. Human technical approval and editorial proof review remain separate.

Start sources and evidence as pending. A second investigator opens the exact original independently and records reviewer, reviewed_on and notes describing the checks and discrepancies. Compare issuer, edition, locator, transcription, amendment history, effective period, applicability, authority, exceptions, units and calculations. For history reconstruct the period evidence and plausible precision. Verify the source before its evidence. Legal evidence requires an effective date and a statute or rule. For incorporated standards cite both the adoption provision and separate standard evidence.

Mark verified only after resolution. Use disputed for unresolved contradictions and superseded for displaced material. Leave inaccessible material pending. Retain dissent and the decision trail. Reopen review on substantive edits, clear stale signatures and withdraw affected pages and recommendations together until rechecked. Codex checks reviewer independence and revision binding. The maintainer confirms identities and qualifications before professional approval. A different string in a file is insufficient proof.

## 5. Compare

Run `just compare SUB-ID` using the assigned subject identifier. Preserve the matrix interpretation in a CMP record with method, supporting evidence, analysis, disagreements and limitations. Build a matrix by jurisdiction, edition, controlling authority, activity, units, confidence, method, uncertainty, exceptions and fitness for purpose. Preserve original values alongside any explained conversions. Link conflicts both ways. For incompatible law, different statistical definitions or different field conditions, present separate cases. Seek qualified interpretation when the governing provision is uncertain.

## 6. Draft recommendations

Only synthesize guidance within the assigned stage. Use verified evidence. Propose a REC record as draft, then in-review. Explain intended use, rationale, supporting IDs, limitations, alternatives and jurisdiction-specific exceptions. The most stringent comparable value may be proposed only after demonstrating comparability, feasibility, uncertainty and benefit. A tighter number alone establishes none of these. Keep binding provisions separate from professional preferences. Leave pages empty until a page is ready.

## 7. Technical review

An independent specialist checks the comparison against the original sources, reproduces calculations, challenges assumptions and exceptions, evaluates alternative methods and verifies the proposed wording. Record disposition, reviewer, date and reasons. Return defects to draft, mark obsolete guidance withdrawn and reserve approved for complete reviews. Block publication for unresolved conflicts affecting the claim, unclear rights, missing primary support or incomplete independent checks.

## 8. Edit and publish

Author a separate Markdown page under src/content/docs. Reserve MDX for reviewed components. Use title, description and citations in frontmatter. Use kind information only on the seven designated nontechnical pages. Label facts and recommendations explicitly. Reserve mandatory language for verified obligations with authority, place, effective period and exceptions. Distinguish a standard's normative text from its legal adoption. Define terms and units, provide accessible descriptions, and describe alternatives without promoting products.

Follow the [page fixture](../tests/fixtures/pages/exercise.md). Use kind reviewed and a PUB proof ID for technical Markdown. Give each paragraph one labelled proposition and end with one parenthesized EV or REC identifier. Use a separate paragraph for each supporting EV. Declare those same IDs in citations. Do not insert source URLs or locators by hand. The reference component resolves the direct link, edition, locator, comparison and review trail. Include the filename relative to src/content/docs in each cited recommendation's pages list. Add navigation in astro.config.ts where appropriate. Every discovered content file is checked even without a sidebar entry.

Use the exact labels Verified fact, Regulatory requirement, Industry standard provision, Professional practice, Historical practice, Reviewed recommendation and Alternative method. For unreviewed Markdown choose educational-draft, example or proposal. These carry visible qualification. Examples and drafts with no claims have an empty citation list. An educational draft may cite verified primary evidence in paragraphs beginning with **Observation** and ending with an EV identifier in parentheses. A proposal may instead use **Draft proposal** and a draft REC identifier with a page backlink. Match frontmatter citations exactly and keep legal interpretations and mandatory language out of drafts. The automated wording screen cannot infer meaning. Keep binding and approved claims out of them. MDX is reserved for reviewed infrastructure on designated informational pages. Do not insert retrieved markup. Only .md and .mdx files are accepted.

Create a PUB record for the exact page with filename, citations, author, professional technical reviewer, status, review date, review notes, limitations, distinct editor, editorial status, proof date and editorial notes. Check the final rendered claim beside each passage. Withdraw old proof records before replacing them. See [the publication record](../tests/fixtures/valid/publications/PUB-DEMO.yaml).

## Exchange and disposition rules

Use one cleared record per identifier. Include clearance public on every record only after [rights review](licensing.md). Record rights and attribution even for metadata-only sources. Set sharing to metadata-only for a restricted original. Set it to public only when full provider sharing is authorized. Use excerpt-only for an independently cleared, narrowly selected passage from an otherwise unshareable publication. Keep the rights basis and attribution with the record. The 300-word launcher ceiling is an additional safeguard and grants no permissions. Use less where warranted. Do not transfer commercial standards, tables, session data or subscriber material. A news release or technical column establishes only what it reports. Do not store source text. Preserve original bytes privately when allowed. Keep unknown edition and source digest null with a reason. Use no credentials, fragments or queries in source URLs.

Assign SUB identifiers independently of the display subject. Use a quoted decimal string for measurement.value and retain the source transcription in original. Do not convert through float. Record type, operator, unit, applicable conditions and available statistic, confidence, dimensionality, reference frame, procedure, survey class and methodology. Record missing qualifiers as limitations. Legal evidence needs provision jurisdiction, activity, actors, trigger, exemptions, effective date, expiration if any, binding status and incorporated source IDs before verification. A source-wide effective date cannot substitute for a provision date.

Declare stable accountable author and reviewer handles. Use reviewer_kind agent, human or professional. Distinguish agent evidence checks from professional approval. Include notes, reviewed_on and review_digest on every completed disposition, including disputed, rejected and superseded findings. Record the actual disagreement, limitation and reason. Link conflicts reciprocally and cite predecessors in replaces. Preserve historical, withdrawn and rejected syntheses even when supporting findings retire. Only current verified support can feed an active synthesis or proof. An expired provision can stay in the archive. Resolve incompatible active claims independently.

## Reproducing review

The digest covers normalized version 2 fields including status, notes, attribution, reviewer declarations, dates, rights, methods, limitations and decisions. Exclusions are review_digest itself, the administrative source access date and recommendation page backlinks. These still have date or reference checks. YAML order, comments and layout do not affect the digest. Active reviews also cover each dependency's substantive digest. A historical disposition preserves its own support IDs without requiring those authorities to stay current. The page content digest covers parsed metadata and the Markdown body with outer whitespace stripped. Treat internal body changes conservatively and review them again.

1. On substantive edits, clear signatures and reopen as pending, draft or in-review. Remove dependent live guidance and retire its proof when prior support becomes obsolete. Preserve previous decisions through Git. Never reuse approval by simply recomputing a hash.
2. After the named investigators have performed their reviews, enter disposition details. Run `just digests` to display proposed digests for review, including new decisions with digest fields omitted. It never signs or edits records. Confirm each value with the reviewer and enter it in YAML. Schema checks cannot authenticate signatures, qualifications or the sequence of external decisions.
3. Run `just reports`, stage the canonical records and generated Markdown together and run `just validate`. The public register includes negative results and limitations. Its contents never automatically become guidance.
4. Perform the [release checks](../CONTRIBUTING.md) against the final revision. Require separate human publication authorization. Public readers can follow the [methodology](../src/content/docs/research/methodology.md) and [index](../src/content/docs/research/index.mdx).

## Conflict and proof checks

Record reciprocal conflicts before synthesis. A conflict partner must have a documented rejection or supersession by the approval date before the active finding can support approved synthesis or publication. Recompute dependent digests after a decision. Preserve supplementary evidence in mixed comparisons. Cite primary evidence directly for reviewed claims. A standard provision needs a standard source. Use plain headings for organization and a single strong classification label per claim paragraph.
