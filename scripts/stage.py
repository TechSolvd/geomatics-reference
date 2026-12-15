"""Prepare bounded native-agent assignments and audit their research handoff."""

import argparse
import json
from graphlib import TopologicalSorter
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from scripts.publication import directory, reports
from scripts.research import (
    Evidence,
    EvidenceID,
    Identity,
    Model,
    RecommendationID,
    ReviewDate,
    Source,
    SourceID,
    SubjectID,
    Text,
    read_yaml,
    records,
    validate,
)

PackageID = Annotated[str, Field(pattern=r"^[a-zA-Z0-9]+(-[a-zA-Z0-9]+)*$")]
ComparisonID = Annotated[str, Field(pattern=r"^CMP-[A-Z0-9]+(-[A-Z0-9]+)*$")]
PublicationID = Annotated[str, Field(pattern=r"^PUB-[A-Z0-9]+(-[A-Z0-9]+)*$")]


class Package(Model):
    id: PackageID
    owner: Identity
    role: Literal["regulatory", "technical", "historical"]
    question: Text
    jurisdiction: Text
    discipline: Text
    subject_id: SubjectID
    authority: Text
    records: list[SourceID | EvidenceID] = Field(min_length=1)
    expected: dict[
        SourceID | EvidenceID,
        Literal["verified", "pending", "disputed", "rejected", "superseded"],
    ] = Field(default_factory=dict)
    depends_on: list[PackageID] = Field(default_factory=list)
    status: Literal["queued", "running", "blocked", "integrated"] = "queued"
    limitations: list[Text] = Field(default_factory=list)
    blocker: Text | None = None
    escalation: (
        Literal[
            "scope",
            "architecture",
            "policy",
            "interpretation",
            "rights",
            "security",
            "credentials",
            "cost",
            "destructive",
            "review-limit",
            "professional",
        ]
        | None
    ) = None

    @property
    def files(self):
        return [
            f"research/{'sources' if key.startswith('SRC-') else 'evidence'}/{key}.yaml"
            for key in self.records
        ]

    @model_validator(mode="after")
    def check_state(self) -> Self:
        if self.expected.keys() - set(self.records):
            raise ValueError("expected dispositions must refer to assigned records")
        if (
            set(self.expected.values()) - {"verified", "pending"}
            and not self.limitations
        ):
            raise ValueError("negative outcomes require package limitations")
        if bool(self.blocker) != (self.status == "blocked") or (
            self.escalation and not self.blocker
        ):
            raise ValueError("record a reason for blocked packages only")
        return self

    def check_records(self, data, *, handoff=False):
        for key in self.records:
            status = "pending" if handoff else self.expected.get(key, "verified")
            record = data.get(key)
            if not record or record.status != status or record.author != self.owner:
                raise ValueError(f"{self.id}: expected {status} {key} by {self.owner}")
            if isinstance(record, Source) and (
                record.jurisdiction != self.jurisdiction
                or record.publisher != self.authority
            ):
                raise ValueError(f"{key}: outside assigned authority")
            if isinstance(record, Evidence):
                if (
                    record.subject_id != self.subject_id
                    or record.discipline != self.discipline
                ):
                    raise ValueError(f"{key}: outside assigned subject or discipline")
                if not handoff or record.source in data:
                    source = data[record.source]
                    if (
                        source.jurisdiction != self.jurisdiction
                        or source.publisher != self.authority
                    ):
                        raise ValueError(f"{key}: outside assigned authority")

    def check_handoff(self, folder: Path):
        """Inspect an isolated return before integration. Never copy or execute its files."""
        if self.status != "running" or folder.is_symlink() or not folder.is_dir():
            raise ValueError(
                "expected a running package and an isolated research directory"
            )
        actual = set()
        for path in folder.rglob("*"):
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError("unsafe package path")
            if path.is_file():
                actual.add("research/" + path.relative_to(folder).as_posix())
        if actual != set(self.files):
            raise ValueError("return must contain exactly the assigned files")
        self.check_records(records(folder), handoff=True)


class Stage(Model):
    id: PackageID
    scope: Text
    as_of: ReviewDate
    acceptance: list[Text] = Field(min_length=1)
    concurrency: int = Field(default=2, strict=True, ge=1)
    packages: list[Package] = Field(min_length=1)
    comparisons: list[ComparisonID] = Field(default_factory=list)
    coordinator_records: list[ComparisonID | RecommendationID | PublicationID] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def check_assignments(self) -> Self:
        by_id = {p.id: p for p in self.packages}
        if len(by_id) != len(self.packages):
            raise ValueError("duplicate package ID")
        owned = (
            [key for p in self.packages for key in p.records]
            + self.comparisons
            + self.coordinator_records
        )
        if len(set(owned)) != len(owned):
            raise ValueError("duplicate record ownership")
        scopes = set()
        running = set()
        for p in self.packages:
            scope = tuple(
                " ".join(s.casefold().split())
                for s in (
                    p.jurisdiction,
                    p.discipline,
                    p.subject_id,
                    p.authority,
                    p.question,
                )
            )
            if scope in scopes:
                raise ValueError("duplicate research assignment")
            scopes.add(scope)
            if set(p.depends_on) - by_id.keys():
                raise ValueError(f"{p.id}: unknown dependency")
            if p.status in ("running", "integrated") and any(
                by_id[dep].status != "integrated" for dep in p.depends_on
            ):
                raise ValueError(f"{p.id}: unmet dependency")
            if p.status == "running":
                if p.owner.casefold() in running:
                    raise ValueError("owner already running another assignment")
                running.add(p.owner.casefold())
        TopologicalSorter({p.id: p.depends_on for p in self.packages}).prepare()
        if len(running) > self.concurrency:
            raise ValueError("concurrency exceeded")
        return self

    def progress(self):
        groups = {
            state: [p.id for p in self.packages if p.status == state]
            for state in ("running", "integrated", "blocked")
        }
        used = {p.owner.casefold() for p in self.packages if p.status == "running"}
        ready = []
        waiting = {}
        for p in self.packages:
            if p.status != "queued":
                continue
            unmet = [dep for dep in p.depends_on if dep not in groups["integrated"]]
            if unmet or p.owner.casefold() in used or len(used) >= self.concurrency:
                waiting[p.id] = unmet or ["capacity"]
            else:
                ready.append(p.id)
                used.add(p.owner.casefold())
        return {
            **self.model_dump(mode="json"),
            **groups,
            "ready": ready,
            "waiting": waiting,
            "escalations": {p.id: p.escalation for p in self.packages if p.escalation},
            "files": {p.id: p.files for p in self.packages},
        }

    def check_integration(
        self, root=Path("research"), docs=Path("src/content/docs"), *, changed=()
    ):
        """Check research coverage only. Claude review and PR gates are separate."""
        if any(p.status != "integrated" for p in self.packages):
            raise ValueError("unfinished work packages")
        data = validate(root, docs)
        reports(root, data)
        subjects = {}
        for package in self.packages:
            package.check_records(data)
            for key in package.records:
                if isinstance(data[key], Evidence) and data[key].status == "verified":
                    subjects.setdefault(package.subject_id, set()).add(key)
        for key in self.comparisons:
            item = data.get(key)
            if (
                not item
                or item.status != "approved"
                or not subjects.get(item.subject_id, set()).intersection(item.evidence)
            ):
                raise ValueError(
                    f"{key}: missing reviewed comparison for assigned evidence"
                )
        owned = {path for package in self.packages for path in package.files}
        for key in self.comparisons + self.coordinator_records:
            if key not in data:
                raise ValueError(f"{key}: missing coordinator record")
            owned.add(f"research/{directory(data[key])}/{key}.yaml")
        for path in changed:
            name = Path(path).as_posix()
            if (
                name.startswith("research/")
                and name.endswith(".yaml")
                and name not in owned
            ):
                raise ValueError(f"{name}: unassigned research change")
        return data


def load_plan(path: Path) -> Stage:
    return Stage.model_validate(read_yaml(path.read_text(encoding="utf-8")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--integrated", action="store_true")
    mode.add_argument("--handoff", nargs=2, metavar=("PACKAGE", "DIRECTORY"))
    args = parser.parse_args()
    stage = load_plan(args.plan)
    if args.integrated:
        stage.check_integration()
    if args.handoff:
        key, folder = args.handoff
        by_id = {p.id: p for p in stage.packages}
        if key not in by_id:
            parser.error("unknown package")
        by_id[key].check_handoff(Path(folder))
    print(json.dumps(stage.progress(), indent=2))


if __name__ == "__main__":
    main()
