# 0001 Independent evidence and static publication

Status is accepted for the foundation.

## Context

A technical publication needs independently reviewable claims, a public reading experience and reproducible checks. The reference template at hbabb/agentic-dev-template revision d830d74 assumes software implementation and test agents.

## Decision

Keep versioned YAML in Git with strict Pydantic models and independent dispositions. Require explicit citation links into hand-authored Astro and Starlight pages. Python handles retrieval, extraction, comparison and release checks. No runtime backend or automatic promotion exists.

Retain the template's pinned base, non-root user, dropped capabilities, privilege restrictions, per-worktree Compose project, isolated provider volumes, UID checks, Socket Firewall, hooks, read-only CI credentials and offline test boundary. Supply UID and GID at build time and disable automatic editor UID rewriting to preserve volume compatibility.

Replace writable implementation clones, test writers and automatic import with read-only committed archives for both providers. This removes the agent write path to Git, policy, tests and host commands. Local implementation occurs separately under contributor controls. Keep Claude web tools disabled and restrict Codex to read-only operation. Pass reviewed extracts through a bounded retrieval process. Separate human and independent technical reviews replace external review bots and application acceptance orchestration.

## Consequences

Reviewers inspect exact revisions and manually reconcile proposals. Verification uses disposable image storage for generated artifacts while the checkout stays read-only. Dependency acquisition needs a network during image construction. Rebuild on lock changes. MDX stays on the compatible 8.1 line for Starlight's Markdown parser peer. Recheck the peer graph on upgrades.

The system cannot determine authority, detect every uncited sentence or authenticate a reviewer from YAML. Human review remains essential. Add a new numbered decision and a migration plan before breaking the exchange format.

## Amendment

[ADR 0002](0002-transparency.md) supersedes the archive mount, provider execution and version 1 publication details. Use a trusted launcher, inert selected blobs on standard input and independent, content-bound publication reviews. The offline check and static architecture remain in force.
