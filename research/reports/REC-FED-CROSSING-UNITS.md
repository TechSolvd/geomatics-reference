# Research record REC-FED-CROSSING-UNITS

Disposition **draft**

This report documents a research decision. Only reviewed manual pages provide guidance.

[Canonical YAML](../recommendations/REC-FED-CROSSING-UNITS.yaml)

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

    Reconstruct the incoming coordinate pair

## Evidence

    [
      "EV-US-FOOT-01",
      "EV-US-FOOT-02",
      "EV-US-GEO-SPCAPI-01"
    ]

## Status

    draft

## Id

    REC-FED-CROSSING-UNITS

## Proposal

    An old riverbank survey arrives with eastings and northings labelled feet. Preserve the original pair. Check the originating survey, zone and datum for the foot definition and test a known point before overlaying the design. Set the input unit explicitly to prevent an unintended default to meters in the documented State Plane service. Record the output definition separately.

## Classification

    recommendation

## Rationale

    The federal deprecation date informs new work. A service that still accepts two definitions can process correctly identified older inputs. Selecting an input unit calls for evidence about the coordinates as supplied. Record the output definition separately.

## Applicability

    Illustrative planning exercise for a federally assisted tidal crossing. Confirm each trigger before use.

## Alternatives

    [
      "Request a documented export in meters and verify a common position before use."
    ]

## Jurisdiction exceptions

    [
      "A service option establishes neither state adoption nor the unit in an unlabeled file."
    ]

## Comparisons

    []

## Pages

    [
      "chapters/tidal-crossing.md"
    ]
