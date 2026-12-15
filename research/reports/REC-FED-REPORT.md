# Research record REC-FED-REPORT

Disposition **draft**

This report documents a research decision. Only reviewed manual pages provide guidance.

[Canonical YAML](../recommendations/REC-FED-REPORT.yaml)

## Schema version

    2

## Clearance

    public

## Author

    codex-coordinator

## Limitations

    [
      "Voluntary project guidance. Confirm current authority, competence and fitness for the intended use. Independent professional and editorial decisions remain open."
    ]

## Replaces

    []

## Subject id

    SUB-ACCURACY

## Subject

    Deliver a result someone else can reproduce

## Evidence

    [
      "EV-US-FGDC-02",
      "EV-US-FGDC-03",
      "EV-US-FGDC-05"
    ]

## Status

    draft

## Id

    REC-FED-REPORT

## Proposal

    For each checkpoint retain the reference elevation, sampled elevation, sign convention and residual. Document how the crew matched positions and handled rejected observations. Give the test surface and reference system alongside the statistic. Keep the calculated error statistic, any confidence conversion and the acceptance decision in separate fields. Identify the method and units in the metadata so a later user can recover the calculation and judge suitability for another purpose.

## Classification

    recommendation

## Rationale

    Reporting conventions and contract acceptance answer separate questions.

## Applicability

    Reporting an elevation comparison.

## Alternatives

    [
      "Provide a traceable test appendix linked from the metadata."
    ]

## Jurisdiction exceptions

    [
      "Confirm the applicable metadata profile and unit definitions."
    ]

## Comparisons

    []

## Pages

    [
      "chapters/lidar-checks.md"
    ]
