# 0003 Coordinated work and independent review

Proposed for maintainer ratification.

## Context

Manual transfer of prompts, findings and approvals risks losing scope and reviewing the wrong revision. Research sometimes requires a fresh copy of an authority that cannot be distributed.

## Decision

Codex coordinates native work packages and retains accountability. [AGENTS.md](../../AGENTS.md#agent-authority) defines the only permission matrix. A foreground trusted launcher selects Git blobs and retrieves authorized original text independently. A tool-free Claude process receives inert data through stdin. The coordinator validates structured responses, binds investigation decisions to findings and requests fresh review for revised commits. The default budget allows three remediation cycles. No daemon or shared agent login is required.

Only the coordinator invokes delivery. Require the latest successful scoped review, completed research plan where applicable, validation and disclosure clearance. Scan each outgoing tree before push. CI repeats the history scan on PRs. Use GitHub branch protection for the separate human approval and required strict verification gate.

## Consequences

The coordinator, launcher checkout, local account, Git configuration, image and broker must be trusted. Local receipts and check declarations provide an audit trail under that account. They cannot prove identity, honest execution, professional competence or publication rights. Provider processes can access their own login and network. Restrict egress externally where needed. Keep private receipts off GitHub. Preserve publishable findings, dissent and decisions in the canonical records. Large or restricted sources need a separately authorized review method. Changes to policy or review tooling require independent inspection before promotion into a trusted checkout.
