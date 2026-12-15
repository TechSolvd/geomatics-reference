---
title: Research methodology
description: From a bounded question to an independently reviewed page.
kind: information
citations: []
---

We begin with one question, place and date. An investigator records search boundaries, exclusions and gaps, checks [source authority and rights](/research/sources/) and registers the edition before extracting a finding. A second investigator locates the original independently and checks the passage, dates, exceptions, units and interpretation.

For Stage 01, specialized researchers returned pending records. An independent Claude review checked selected passages retrieved separately by the source broker. This checks a specific reading and edition. It cannot establish complete legal coverage, current applicability or professional approval. For the ASPRS pilot, review covered issuer information and limited journal commentary. The full standard and its errata remain outside the verification.

## Comparing findings

We group findings by a stable subject identifier. A comparison records methods, assumptions, differences, dissent and limitations. We check whether authority, measurement definitions, statistical confidence, reference frames and field conditions permit comparison. A more stringent value needs a defensible benefit. Incompatible cases remain separate. Historical evidence is evaluated in its own period.

## Reproducing a result

Follow the claim identifier to its decision report, YAML and cited passage. Inspect the original edition and any digest, repeat the extraction and compare your result with the verification notes. A restricted original may require independent licensed access. We document that limitation.

Use the [research index](/research/) to inspect earlier decisions. To reproduce a release, check out its linked commit, use the locked toolchain, and run `just validate`, `just compare SUB-ID` with the actual subject identifier, and `just build`. Local previews use local record files. Publication requires a separate [technical and editorial review](/research/review/).
