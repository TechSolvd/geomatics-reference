# 0011 Base-only review refreshes

Status: Accepted by maintainer direction for qualifying refreshes

## Context

An approved branch can fall behind main during concurrent work. A fresh review is necessary even when the task contribution is unchanged. Charging that review as remediation can exhaust the budget without a substantive defect.

## Decision

Keep the original task journal append-only. A signed refresh has exactly two parents, the approved candidate and current origin/main. Require an unambiguous recorded merge base, a strict advance, a clean Git merge and the exact resulting tree. Check complete path, mode and blob changes. Reject overlaps with reviewed inputs except an identical, independently examined section appended by main to AGENTS.md or CONTRIBUTING.md with the entire original task text retained. Check declared unchanged dependencies by object identity. Require explicit impact analysis of every upstream path and fresh review of changed controls and relevant context.

The coordinator and independent reviewer must examine semantic effects that Git cannot infer, including indirect dependencies. Incomplete evidence, changed behavior or conflicts disqualify the exception. Keep normal source retrieval, review scope, disposition, signature, verification, disclosure and delivery gates. Never grant approval from a matching tree alone.

## Consequences

Qualifying reviews retain the previous substantive cycle and add a separate refresh entry. A legacy approval is eligible only if its removal map establishes the unique prior base. Limit refresh attempts to three per task and retain infrastructure limits. Failed attempts cannot narrow scope or skip intervening revisions. The latest exact approval, rerun checks and human authority remain mandatory. See the [operating procedure](../../CONTRIBUTING.md#refresh-an-approved-task-branch).

Deleted controls, changes to previously reviewed context outside the narrow append rule, attribute changes and custom merge drivers deliberately disqualify the exception. A second refresh can qualify when new changes leave all previously supplied controls intact. Include governing documents and tooling in scope. Supply disclosure-checked before and after differences for changed controls in the bounded reviewer packet. Block when the original state is material and absent. Keep the host signing trust store outside the candidate. Verify the authorized signers independently before accepting the signatures.
