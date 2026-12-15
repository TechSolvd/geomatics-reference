# 0003 Coordinated work and independent review

Proposed for maintainer ratification.

## Context

Manual transfer of prompts, findings and approvals risks losing scope and reviewing the wrong revision. Research sometimes requires a fresh copy of an authority that cannot be distributed.

## Decision

Codex coordinates native work packages and retains accountability. [AGENTS.md](../../AGENTS.md#agent-authority) defines the only permission matrix. A foreground trusted launcher selects Git blobs and retrieves authorized original text independently. A tool-free Claude process receives inert data through stdin. The coordinator validates structured responses, binds investigation decisions to findings and requests fresh review for revised commits. The default budget allows three substantive remediation cycles for each task. No daemon or shared agent login is required.

Only the coordinator invokes delivery. Require the latest successful scoped review, completed research plan where applicable, validation and disclosure clearance. Scan each outgoing tree before push. CI repeats the history scan on PRs. Use GitHub branch protection for the separate human approval and required strict verification gate.

## Failure accounting

A failed transfer once counted toward the provider limit even when Claude received nothing. Keep the private failed receipt and blocked disposition. Classify known publisher access, size and decoding failures as `source_access` with the validated source ID only. Record invalid inputs, security and integrity checks before launch as `preflight`. Correct the inputs without bypassing any gate. Neither category spends or resets infrastructure retries or substantive review cycles. Avoid repeated polling. Follow the [research procedure](../research.md#4-verify-independently) for alternatives and independent splits.

Treat a missing DNS name, connection failure or transfer timeout as provisional `source_access`. A single request cannot distinguish an unreachable publisher from local network loss. Check resolver and connectivity health before retrying or deferring a source. If unrelated publishers fail together, pause retrieval, investigate shared infrastructure and continue offline work. Preserve the observed receipts. Temporary resolver errors, unexpected curl lookup failures after address pinning and TLS failures count as infrastructure.

Identifiable local tool and transport failures, failed provider calls and unusable responses count as `infrastructure`. Three since the last completed review stop that task. Older generic failures cannot establish which phase failed. Keep counting them conservatively, without editing, deleting or restarting their journals. A completed blocked disposition still stops the task. Retries must descend from failed candidates as well as the last completed review. Report deletions against those revisions and preserve every canonical record. Every attempt retains its scope and delivery requires the examined and retrieved source IDs to match all scoped source records.

## Consequences

The coordinator, launcher checkout, local account, Git configuration, image and broker must be trusted. Local receipts and check declarations provide an audit trail under that account. They cannot prove identity, honest execution, professional competence or publication rights. Provider processes can access their own login and network. Restrict egress externally where needed. Keep private receipts off GitHub. Preserve publishable findings, dissent and decisions in the canonical records. Large or restricted sources need a separately authorized review method. Changes to policy or review tooling require independent inspection before promotion into a trusted checkout.
