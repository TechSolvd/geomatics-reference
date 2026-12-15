# 0004 Bounded source passages and cited drafts

Proposed for maintainer ratification after Stage 01.

## Problem

The initial reviewer accepted entire plain text and HTML documents only. The first state rules arrived as PDFs. A North Carolina session law exceeded three megabytes and declared Windows-1252 inside the HTML. The issuer catalogue and NIST returned different raw bytes on repeated downloads. The original publication validator could either suppress all draft citations or require professional approval before citing a single observation.

## Decisions

Keep the version 2 graph, statuses, digest and approval rules. Extend the source sharing field with excerpt-only. It denies full packets and requires explicit review selections. Existing metadata-only restrictions remain. Treat public availability and permission to share as separate decisions. See the [methodology](../research.md).

From a separately trusted launcher pass `--excerpts FILE` with a privately inspected JSON object mapping authorized source IDs to selections such as `{"ranges":[[2,4],[8,9]]}`. These are one-based inclusive physical PDF pages or lines after deterministic plain-text or HTML extraction. Optional pdf_lines selects line ranges in raw reading order from one PDF span. Select surrounding conditions and exceptions. Treat omitted portions as unexamined. Preserve raw hashes, selected ranges and retrieval times in the private receipt. Run the Linux broker with Bubblewrap and Poppler available. PDF conversion uses a separate network namespace, read-only system tools and no checkout or provider state. An unavailable sandbox blocks extraction. Text extraction can lose strikeouts, layout, symbols or diagrams. Check disputed marks against the rendered original. Use enacted session laws for dates and check consolidated reading text separately.

Require an exact original hash by default. For dynamic HTML only, the trusted reviewer may set visible_match to true after checking that markup carries no relevant meaning. Keep the previously registered original privately in the broker cache by its digest. The broker checks those bytes against the registered hash and re-extracts both documents. The complete visible text has to match. The receipt distinguishes both raw hashes and the visible-text hash. Never use this method to resolve changes to legislation or formulas.

Demand the full research dependency chain, including conflicts and predecessors. Before omitting duplicate Markdown from the provider input, independently regenerate each report in the trusted checkout and check byte equality. Send the canonical record and a digest of its rendering. A mismatch stops review.

Allow a labelled draft to link directly to its supporting records through the same component as a reviewed page. Only a separate professional and editorial review can authorize a reviewed page. The human maintainer decides whether to release the site.

With reviewed metadata, even the partial integrated packet exceeded 520,000 bytes. Bound the complete request at 650,000 bytes. This change leaves publisher, original download size, passage limits, isolation, credential and review gates intact. Split future assignments at planning time when the complete evidence would exceed the limit.
