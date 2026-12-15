# Research record REC-FED-UNIT

Disposition **draft**

This report documents a research decision. Only reviewed manual pages provide guidance.

[Canonical YAML](../recommendations/REC-FED-UNIT.yaml)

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

    SUB-UNITS

## Subject

    Preserve the incoming unit

## Evidence

    [
      "EV-US-FOOT-01",
      "EV-US-FOOT-02"
    ]

## Status

    draft

## Id

    REC-FED-UNIT

## Proposal

    If a source column says only feet, keep the original values intact. Identify the system, zone, source date and unit definition from the originating records. Ask the producer to resolve uncertainty before conversion. Deliver the original identifier, confirmed input unit, output unit and conversion record with a check value. Recreate one output independently from the stored input. A unit conversion alone leaves the question of vertical datum unanswered.

## Classification

    recommendation

## Rationale

    Changing a unit label without resolving the definition can change the represented distance.

## Applicability

    Legacy coordinates and new foot-based deliverables.

## Alternatives

    [
      "Exchange in meters with a documented transformation history where accepted."
    ]

## Jurisdiction exceptions

    [
      "Verify the actual legacy system, state definition and contract."
    ]

## Comparisons

    []

## Pages

    [
      "chapters/height-transfer.md"
    ]
