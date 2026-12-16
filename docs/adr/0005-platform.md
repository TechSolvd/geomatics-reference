# 0005 Unified research, reference and education platform

Status: Proposed

## Context

A surveyor checking a method and a learner practicing it need the same assumptions, limitations and sources. Maintaining separate explanations and evidence collections risks divergent answers when an edition changes.

## Decision

Organize Geomatics Reference around four areas with distinct responsibilities.

1. Research investigators register authorities, evidence, comparisons and proposed recommendations under the [existing methodology](../research.md). Only authorized investigators change the register.
2. The Survey & Geomatics Reference Manual explains professional decisions and procedures in independently reviewed chapters, illustrations and examples.
3. SurveyCalc provides standalone tools and interactive demonstrations backed by reusable calculation modules.
4. Education arranges manual material into learning paths and adds original exercises, feedback and assessments.

Keep research execution, publication builds and software implementation separate. Resolve references through generated indexes at a known revision. A chapter can explain a method before a calculator exists. A change to an exercise cannot revise the underlying evidence. Start with modules within one application boundary and introduce deployment boundaries only for demonstrated requirements.

## Consequences

Preserve all stage numbers, ledgers, subject assignments, review dispositions, identifiers and Python tooling. Track A consumes cleared work from Track R under the [roadmap](../plan.md). Unsupported claims stay pending and block their dependents. Each area retains separate acceptance and release decisions. Approval of this scope alone authorizes no software delivery.
