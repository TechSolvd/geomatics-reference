"""Version 1 exchange format and editorial release checks."""

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Literal, Self

import yaml
from markdown_it import MarkdownIt
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StringConstraints,
    model_validator,
)

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
SourceID = Annotated[str, Field(pattern=r"^SRC-[A-Z0-9]+(-[A-Z0-9]+)*$")]
EvidenceID = Annotated[str, Field(pattern=r"^EV-[A-Z0-9]+(-[A-Z0-9]+)*$")]
RecommendationID = Annotated[str, Field(pattern=r"^REC-[A-Z0-9]+(-[A-Z0-9]+)*$")]


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep)
        if len(mapping) != len(node.value):
            raise ValueError(f"duplicate YAML key near {node.start_mark}")
        return mapping


def read_yaml(data):
    return yaml.load(data, Loader=Loader)


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Record(Model):
    schema_version: Literal["1"]
    author: Text
    reviewer: Text | None = None
    reviewed_on: date | None = None
    notes: Text | None = None

    @model_validator(mode="after")
    def independent(self) -> Self:
        if self.reviewer and self.author.casefold() == self.reviewer.casefold():
            raise ValueError("self-review prohibited")
        if self.status in ("verified", "approved") and not (
            self.reviewer and self.reviewed_on and self.notes
        ):
            raise ValueError("missing review evidence")
        return self


class Research(Record):
    status: Literal["pending", "verified", "disputed", "superseded"]


class Source(Research):
    id: SourceID
    title: Text
    publisher: Text
    source_type: Literal[
        "statute",
        "rule",
        "agency",
        "standard",
        "archive",
        "treatise",
        "study",
        "supplement",
    ]
    jurisdiction: Text
    edition: Text | None
    published: date | None
    effective: date | None
    accessed: date
    url: HttpUrl
    rights: Text

    @model_validator(mode="after")
    def public_url(self) -> Self:
        if self.url.username or self.url.password:
            raise ValueError("credentials prohibited in source URLs")
        return self


class Measurement(Model):
    value: Decimal
    unit: Text
    relation: Literal["<", "<=", "=", ">=", ">", "±"]
    conditions: Text


class Evidence(Research):
    id: EvidenceID
    source: SourceID
    section: Text | None
    page: Text | None
    discipline: Text
    subject: Text
    finding: Text
    classification: Literal["fact", "legal", "standard", "practice", "historical"]
    applicability: Text
    exceptions: list[Text]
    measurement: Measurement | None = None
    locator: Text
    quotation: Text | None = None
    conflicts: list[EvidenceID] = []


class Recommendation(Record):
    id: RecommendationID
    subject: Text
    proposal: Text
    classification: Literal["recommendation", "alternative"]
    rationale: Text
    evidence: list[EvidenceID] = Field(min_length=1)
    applicability: Text
    limitations: list[Text]
    alternatives: list[Text]
    jurisdiction_exceptions: list[Text]
    status: Literal["draft", "in-review", "approved", "withdrawn"]
    pages: list[Text]


class Page(BaseModel):
    title: Text
    description: Text
    citations: list[EvidenceID | RecommendationID]


def records(root):
    result = {}
    types = {"sources": Source, "evidence": Evidence, "recommendations": Recommendation}
    for path in sorted(root.rglob("*")):
        if path.is_dir() or path.name == ".gitkeep":
            continue
        try:
            if path.suffix != ".yaml" or path.parent.parent != root:
                raise ValueError("expected research/<collection>/<id>.yaml")
            item = types[path.parent.name].model_validate(read_yaml(path.read_text()))
            if item.id in result:
                raise ValueError(f"duplicate ID {item.id}")
            if path.stem != item.id:
                raise ValueError("filename must match ID")
            result[item.id] = item
        except (KeyError, ValueError, yaml.YAMLError) as error:
            raise ValueError(f"{path}: {error}") from error
    return result


def validate(root=Path("research"), docs=Path("src/content/docs")):
    data = records(root)
    pages = {}
    for path in docs.rglob("*"):
        if path.suffix not in (".md", ".mdx"):
            continue
        name = path.relative_to(docs).as_posix()
        start, header, body = path.read_text().split("---", 2)
        if start:
            raise ValueError(f"{name}: missing frontmatter")
        page = Page.model_validate(read_yaml(header))
        mentioned = set(re.findall(r"\b(?:EV|REC)-[A-Z0-9]+(?:-[A-Z0-9]+)*\b", body))
        if mentioned != set(page.citations):
            raise ValueError(f"{name}: citation IDs disagree with body")
        pages[name] = (page, body)

    def lookup(key, owner):
        if key not in data:
            raise ValueError(f"{owner}: unknown reference {key}")
        return data[key]

    for key, item in data.items():
        if isinstance(item, Evidence):
            source = lookup(item.source, key)
            for conflict in item.conflicts:
                lookup(conflict, key)
                if conflict == key:
                    raise ValueError(f"{key}: self conflict")
            if item.status == "verified":
                if source.author.casefold() == item.reviewer.casefold():
                    raise ValueError(f"{key}: source author cannot verify extraction")
                if source.status != "verified":
                    raise ValueError(f"{key}: unverified source")
                if item.classification == "legal" and (
                    not source.effective
                    or source.source_type not in ("statute", "rule")
                ):
                    raise ValueError(f"{key}: missing dated legal authority")
        if isinstance(item, Recommendation):
            for ref in item.evidence:
                evidence = lookup(ref, key)
                if evidence.status != "verified":
                    raise ValueError(f"{key}: unverified evidence {ref}")
                if item.reviewer and item.reviewer.casefold() in {
                    evidence.author.casefold(),
                    data[evidence.source].author.casefold(),
                }:
                    raise ValueError(f"{key}: reviewer contributed underlying research")
            for name in item.pages:
                if name not in pages or key not in pages[name][0].citations:
                    raise ValueError(f"{key}: missing page backlink {name}")

    for name, (page, body) in pages.items():
        if (
            name not in {"index.md", "outline.md", "disclaimer.mdx"}
            and not page.citations
        ):
            raise ValueError(f"{name}: uncited page")
        links = {
            token.attrGet("href")
            for block in MarkdownIt().parse(body)
            for token in block.children or []
            if token.type == "link_open"
        }
        for key in page.citations:
            item = lookup(key, name)
            if item.status not in ("approved", "verified"):
                raise ValueError(f"{name}: missing or unreviewed citation {key}")
            if isinstance(item, Recommendation):
                if name not in item.pages or not set(item.evidence) <= set(
                    page.citations
                ):
                    raise ValueError(f"{name}: incomplete recommendation trail {key}")
            elif str(data[item.source].url) not in links or item.locator not in body:
                raise ValueError(f"{name}: missing source URL or locator for {key}")
    return data


if __name__ == "__main__":
    print(f"Validated {len(validate())} research records")
