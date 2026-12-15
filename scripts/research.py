"""Version 2 exchange format and editorial release checks."""

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Literal, Self

import yaml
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
    model_config = ConfigDict(
        extra="forbid", allow_inf_nan=False, hide_input_in_errors=True
    )


Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
SubjectID = Annotated[str, Field(pattern=r"^SUB-[A-Z0-9]+(-[A-Z0-9]+)*$")]
Identity = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._@-]{1,100}$"
    ),
]
ReviewDate = Annotated[date, Field(strict=True)]


class Record(Model):
    schema_version: Literal["2"]
    clearance: Literal["public"]
    author: Identity
    reviewer: Identity | None = None
    reviewer_kind: Literal["agent", "human", "professional"] | None = None
    reviewed_on: ReviewDate | None = None
    review_digest: Digest | None = None
    notes: Text | None = None
    limitations: list[Text]
    replaces: list[Text] = []

    @model_validator(mode="after")
    def independent(self) -> Self:
        signature = [
            self.reviewer,
            self.reviewer_kind,
            self.reviewed_on,
            self.review_digest,
        ]
        if self.status in ("pending", "draft", "in-review"):
            if any(signature):
                raise ValueError("clear stale review when reopening")
        elif not (all(signature) and self.notes):
            raise ValueError("missing review evidence or disposition notes")
        if self.reviewer and self.author.casefold() == self.reviewer.casefold():
            raise ValueError("self-review prohibited")
        if self.reviewed_on and self.reviewed_on > date.today():
            raise ValueError("future review date")
        return self


class Research(Record):
    status: Literal["pending", "verified", "disputed", "rejected", "superseded"]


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
    published: ReviewDate | None
    effective: ReviewDate | None
    accessed: ReviewDate
    url: HttpUrl
    rights: Text
    sharing: Literal["public", "metadata-only", "excerpt-only"]
    digest: Digest | None

    @model_validator(mode="after")
    def public_url(self) -> Self:
        if (
            self.url.username
            or self.url.password
            or self.url.query is not None
            or self.url.fragment
        ):
            raise ValueError(
                "use a canonical URL without credentials, query or fragment"
            )
        if (
            self.accessed > date.today()
            or self.reviewed_on
            and self.reviewed_on < self.accessed
        ):
            raise ValueError("invalid source access date")
        return self


class Measurement(Model):
    value: Annotated[
        str,
        Field(
            strict=True,
            pattern=r"^[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?$",
        ),
    ]
    original: Text
    measurement_type: Text
    unit: Text
    relation: Literal["<", "<=", "=", ">=", ">", "±"]
    conditions: Text
    statistic: Text | None = None
    confidence: Text | None = None
    dimensionality: Text | None = None
    reference_frame: Text | None = None
    procedure: Text | None = None
    survey_class: Text | None = None
    methodology: Text | None = None

    @property
    def decimal(self) -> Decimal:
        return Decimal(self.value)


class Provision(Model):
    jurisdiction: Text
    activity: Text
    actors: list[Text] = Field(min_length=1)
    trigger: Text
    exemptions: list[Text]
    effective: ReviewDate | None
    expires: ReviewDate | None
    incorporated: list[SourceID] = []
    binding: Literal["unknown", "binding", "advisory", "conditional"]

    @model_validator(mode="after")
    def period(self) -> Self:
        if self.expires and self.effective and self.expires < self.effective:
            raise ValueError("invalid effective period")
        return self


class Evidence(Research):
    id: EvidenceID
    source: SourceID
    section: Text | None
    page: Text | None
    discipline: Text
    subject_id: SubjectID
    subject: Text
    finding: Text
    classification: Literal["fact", "legal", "standard", "practice", "historical"]
    applicability: Text
    exceptions: list[Text]
    measurement: Measurement | None = None
    provision: Provision | None = None
    locator: Text
    conflicts: list[EvidenceID] = []


class Synthesis(Record):
    subject_id: SubjectID
    subject: Text
    evidence: list[EvidenceID] = Field(min_length=1)
    status: Literal[
        "draft",
        "in-review",
        "approved",
        "rejected",
        "withdrawn",
        "historical",
        "superseded",
    ]


class Comparison(Synthesis):
    id: Annotated[str, Field(pattern=r"^CMP-[A-Z0-9]+(-[A-Z0-9]+)*$")]
    method: Text
    analysis: Text
    disagreements: list[Text]


class Recommendation(Synthesis):
    id: RecommendationID
    proposal: Text
    classification: Literal["recommendation", "alternative"]
    rationale: Text
    applicability: Text
    alternatives: list[Text]
    jurisdiction_exceptions: list[Text]
    comparisons: list[Text] = []
    pages: list[Text]


class Proof(Record):
    id: Annotated[str, Field(pattern=r"^PUB-[A-Z0-9]+(-[A-Z0-9]+)*$")]
    page: Text
    citations: list[EvidenceID | RecommendationID] = Field(min_length=1)
    status: Literal["approved", "withdrawn", "rejected", "superseded"]
    editorial_status: Literal["approved", "withdrawn", "rejected"]
    editor: Identity
    edited_on: ReviewDate
    editorial_notes: Text
    content_digest: Digest

    @model_validator(mode="after")
    def editorial(self) -> Self:
        if self.editor.casefold() in {self.author.casefold(), self.reviewer.casefold()}:
            raise ValueError("editor must be independent")
        if self.edited_on > date.today() or self.edited_on < self.reviewed_on:
            raise ValueError("invalid editorial date")
        if self.status == "approved" and (
            self.reviewer_kind != "professional" or self.editorial_status != "approved"
        ):
            raise ValueError("professional and editorial approval required")
        return self


TYPES = {
    "sources": Source,
    "evidence": Evidence,
    "recommendations": Recommendation,
    "comparisons": Comparison,
    "publications": Proof,
}


def records(root, *, preparing=False):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("no links in research")
        if path.is_dir():
            continue
        if (
            path.parent.name == "reports"
            and path.parent.parent == root
            and path.suffix == ".md"
        ):
            continue
        if path.name == ".gitkeep" and not path.stat().st_size:
            continue
        try:
            if path.suffix != ".yaml" or path.parent.parent != root:
                raise ValueError("expected research/<collection>/<id>.yaml")
            raw = read_yaml(path.read_text(encoding="utf-8"))
            if preparing and isinstance(raw, dict):
                if raw.get("status") not in ("pending", "draft", "in-review"):
                    raw.setdefault("review_digest", "0" * 64)
                if path.parent.name == "publications":
                    raw.setdefault("content_digest", "0" * 64)
            item = TYPES[path.parent.name].model_validate(raw)
            if item.id in result:
                raise ValueError(f"duplicate ID {item.id}")
            if path.stem != item.id:
                raise ValueError("filename must match ID")
            result[item.id] = item
        except (KeyError, ValueError, yaml.YAMLError) as error:
            raise ValueError(f"{path}: {error}") from error
    return result


def dependencies(item):
    if isinstance(item, Evidence):
        return [item.source, *(item.provision.incorporated if item.provision else [])]
    if isinstance(item, Synthesis):
        return [
            *item.evidence,
            *(item.comparisons if isinstance(item, Recommendation) else []),
        ]
    if isinstance(item, Proof):
        return item.citations
    return []


def digest(value):
    import hashlib
    import json

    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def review_digest(item, data):
    content = item.model_dump(
        mode="json", exclude={"review_digest", "accessed", "pages"}
    )
    if item.status in ("verified", "approved"):
        content["support"] = {
            key: review_digest(data[key], data) for key in dependencies(item)
        }
        if isinstance(item, Evidence) and item.conflicts:
            # Conflicts are reciprocal. Bind the other decision without recursing.
            content["conflict_decisions"] = {
                key: digest(
                    data[key].model_dump(mode="json", exclude={"review_digest"})
                )
                for key in item.conflicts
            }
    return digest(content)


def primary_evidence(item, data):
    return {
        ref
        for ref in item.evidence
        if data[data[ref].source].source_type != "supplement"
    }


def check_approval(item, data):
    """Only comparisons may use supplementary material alongside primary evidence."""
    if isinstance(item, Comparison) and not primary_evidence(item, data):
        raise ValueError(f"{item.id}: comparison requires primary support")
    for ref in dependencies(item):
        finding = data[ref]
        if not isinstance(finding, Evidence):
            continue
        if (
            not isinstance(item, Comparison)
            and data[finding.source].source_type == "supplement"
        ):
            raise ValueError(
                f"{item.id}: supplementary evidence cannot support a claim directly"
            )
        for conflict in finding.conflicts:
            decision = data[conflict]
            if decision.status not in ("rejected", "superseded") or not decision.notes:
                raise ValueError(
                    f"{item.id}: unresolved conflict between {ref} and {conflict}"
                )
            if decision.reviewed_on > item.reviewed_on:
                raise ValueError(
                    f"{item.id}: approval predates conflict decision {conflict}"
                )


def check_graph(data):
    for key, item in data.items():

        def require(ref, kind, key=key):
            if not isinstance(data.get(ref), kind) or ref == key:
                raise ValueError(f"{key}: unknown reference or wrong type {ref}")
            return data[ref]

        for ref in item.replaces:
            if require(ref, type(item)).status not in (
                "superseded",
                "withdrawn",
                "rejected",
                "historical",
            ):
                raise ValueError(f"{key}: replacement requires retired predecessor")
        if isinstance(item, Evidence):
            for ref in item.conflicts:
                if key not in require(ref, Evidence).conflicts:
                    raise ValueError(f"{key}: conflict must be reciprocal")
            if (
                item.classification == "standard"
                and item.status == "verified"
                and require(item.source, Source).source_type != "standard"
            ):
                raise ValueError(
                    f"{key}: standard provision requires a standard source"
                )
            if item.classification == "legal" and item.status == "verified":
                provision = item.provision
                if (
                    not provision
                    or not provision.effective
                    or provision.binding not in ("binding", "conditional")
                    or require(item.source, Source).source_type
                    not in ("statute", "rule")
                ):
                    raise ValueError(f"{key}: missing dated legal authority")
            if item.provision:
                for ref in item.provision.incorporated:
                    if require(ref, Source).source_type != "standard":
                        raise ValueError("expected incorporated standard")
        if isinstance(item, Recommendation):
            for ref in item.comparisons:
                require(ref, Comparison)
            if item.status == "approved" and item.reviewer_kind != "professional":
                raise ValueError("professional approval required")
        active = item.status in ("verified", "approved", "draft", "in-review")
        for ref in dependencies(item):
            other = require(ref, Record)
            if active and other.status not in ("verified", "approved"):
                raise ValueError(f"{key}: unverified evidence or source {ref}")
            if active and item.reviewed_on and other.reviewed_on > item.reviewed_on:
                raise ValueError(f"{key}: review predates supporting review")
            if active and isinstance(other, Evidence) and other.provision:
                p = other.provision
                if (
                    p.effective
                    and p.effective > date.today()
                    or p.expires
                    and p.expires < date.today()
                ):
                    raise ValueError(f"{key}: inactive provision")
        if active and item.reviewer:
            pending = list(dependencies(item))
            seen = set()
            while pending:
                ref = pending.pop()
                if ref in seen:
                    continue
                seen.add(ref)
                other = require(ref, Record)
                reviewers = {item.reviewer.casefold()}
                if isinstance(item, Proof):
                    reviewers.add(item.editor.casefold())
                if other.author.casefold() in reviewers:
                    raise ValueError(f"{key}: reviewer contributed underlying research")
                pending.extend(dependencies(other))
        chain = list(item.replaces)
        seen = set()
        while chain:
            ref = chain.pop()
            if ref == key:
                raise ValueError("replacement cycle")
            if ref not in seen:
                seen.add(ref)
                chain.extend(require(ref, type(item)).replaces)
    for key, item in data.items():
        if isinstance(item, Recommendation):
            for ref in item.comparisons:
                if not primary_evidence(data[ref], data) <= set(item.evidence):
                    raise ValueError("comparison support missing")
        if item.status == "approved":
            check_approval(item, data)
        if item.review_digest and item.review_digest != review_digest(item, data):
            raise ValueError(f"{key}: stale review digest, reopen review")


INFO = {
    "index.md",
    "outline.md",
    "disclaimer.mdx",
    "research/index.mdx",
    "research/methodology.md",
    "research/sources.md",
    "research/review.md",
}
LABELS = {
    "fact": "Verified fact",
    "legal": "Regulatory requirement",
    "standard": "Industry standard provision",
    "practice": "Professional practice",
    "historical": "Historical practice",
    "recommendation": "Reviewed recommendation",
    "alternative": "Alternative method",
}


class Page(Model):
    title: Text
    description: Text
    citations: list[EvidenceID | RecommendationID]
    kind: Literal["information", "reviewed", "educational-draft", "proposal", "example"]
    proof: Text | None = None


def read_page(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(
        r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|$)", text, re.MULTILINE | re.DOTALL
    )
    if not match:
        raise ValueError(f"{path}: missing or malformed frontmatter")
    return Page.model_validate(read_yaml(match[1])), text[match.end() :]


def page_digest(page, body):
    return digest([page.model_dump(), body.strip()])


DRAFT_CLAIMS = {
    "educational-draft": ("Observation", Evidence, "verified"),
    "proposal": ("Draft proposal", Recommendation, "draft"),
}


def draft_claim(name, kind, label, item, data):
    expected, record_type, status = DRAFT_CLAIMS[kind]
    if label != expected:
        raise ValueError(f"{name}: wrong draft claim classification")
    if not isinstance(item, record_type) or item.status != status:
        raise ValueError(f"{name}: expected {status} {record_type.__name__}")
    if isinstance(item, Recommendation):
        if name not in item.pages:
            raise ValueError(f"{name}: missing proposal backlink")
        findings = [data[key] for key in item.evidence]
    else:
        findings = [item]
    for finding in findings:
        if data[finding.source].source_type == "supplement":
            raise ValueError(f"{name}: primary evidence required")
        provision = finding.provision
        if provision and (
            provision.effective
            and provision.effective > date.today()
            or provision.expires
            and provision.expires < date.today()
        ):
            raise ValueError(f"{name}: inactive provision")


def claims(name, body, page, data):
    from markdown_it import MarkdownIt

    parser = MarkdownIt()
    if page.kind in DRAFT_CLAIMS:
        parser.enable("strikethrough")
    tokens = parser.parse(body)
    found = set()
    for index, token in enumerate(tokens):
        if token.type in (
            "heading_open",
            "heading_close",
            "paragraph_open",
            "paragraph_close",
        ):
            continue
        if token.type != "inline":
            raise ValueError(f"{name}: use plain claim paragraphs")
        text = token.content.strip()
        children = token.children or []
        if tokens[index - 1].type == "heading_open":
            heading = " ".join("".join(t.content for t in children).casefold().split())
            if (
                not heading
                or any(t.type != "text" for t in children)
                or re.search(r"\b(?:src|ev|rec|cmp|pub)-[a-z0-9]", heading)
                or any(label.casefold() in heading for label in LABELS.values())
            ):
                raise ValueError(
                    f"{name}: headings must be plain and free of claim labels and IDs"
                )
            continue
        if token.children and any(
            x.type not in ("text", "strong_open", "strong_close", "softbreak")
            for x in token.children
        ):
            raise ValueError(f"{name}: unsupported markup in claim")
        match = re.fullmatch(
            r"\*\*(.+?)\*\*\s+(.+?)\s+\(((?:EV|REC)-[A-Z0-9-]+)\)", text, re.DOTALL
        )
        if not match or re.search(r"\b(?:EV|REC)-", match[2]):
            raise ValueError(f"{name}: each claim needs its own label and citation")
        if sum(t.type == "strong_open" for t in children) != 1:
            raise ValueError(f"{name}: exactly one strong claim label required")
        label, _, key = match.groups()
        item = data.get(key)
        if page.kind in DRAFT_CLAIMS:
            draft_claim(name, page.kind, label, item, data)
            found.add(key)
            continue
        if not isinstance(item, (Evidence, Recommendation)) or item.status not in (
            "verified",
            "approved",
        ):
            raise ValueError(f"{name}: missing or unreviewed citation {key}")
        if label != LABELS[item.classification]:
            raise ValueError(f"{name}: wrong claim classification")
        if isinstance(item, Recommendation) and (
            name not in item.pages or not set(item.evidence) <= set(page.citations)
        ):
            raise ValueError(f"{name}: incomplete recommendation trail")
        found.add(key)
    if not found or found != set(page.citations):
        raise ValueError(f"{name}: citation IDs disagree with claims")


def invalid_draft(page, body):
    from markdown_it import MarkdownIt

    tokens = MarkdownIt().parse(body)

    def has_html(token):
        return token.type in ("html_inline", "html_block") or any(
            has_html(child) for child in token.children or []
        )

    if any(has_html(token) for token in tokens):
        return True

    # Check visible text too, including labels split by inline formatting.
    visible = [
        "".join(
            " " if child.type in ("softbreak", "hardbreak") else child.content
            for child in token.children
        )
        for token in tokens
        if token.children
    ]
    text = " ".join(
        " ".join([page.title, page.description, body, *visible]).casefold().split()
    )
    if page.citations and re.search(
        r"\b(?:must|shall|mandatory|required|approved|obligations?|legally binding)\b",
        text,
    ):
        return True
    return any(
        label.casefold() in text for label in (*LABELS.values(), "approved guidance")
    )


def validate(root=Path("research"), docs=Path("src/content/docs")):
    data = records(root)
    check_graph(data)
    pages = {}
    for path in docs.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"{path}: symlink")
        if path.is_dir():
            continue
        name = path.relative_to(docs).as_posix()
        if path.suffix not in (".md", ".mdx") or path.name.startswith("_"):
            raise ValueError(f"{name}: unsupported content extension or hidden page")
        page, body = read_page(path)
        if page.kind in ("proposal", "educational-draft", "example") and (
            path.suffix != ".md" or invalid_draft(page, body)
        ):
            raise ValueError(
                f"{name}: unreviewed content requires Markdown without raw HTML, reviewed labels or claims of obligation"
            )
        pages[name] = page
        if page.kind == "reviewed":
            if path.suffix != ".md":
                raise ValueError("reviewed pages require Markdown")
            claims(name, body, page, data)
            proof = data.get(page.proof)
            if (
                not isinstance(proof, Proof)
                or proof.status != "approved"
                or proof.page != name
                or proof.citations != page.citations
                or proof.content_digest != page_digest(page, body)
            ):
                raise ValueError(f"{name}: missing or stale publication review")
        elif page.kind in DRAFT_CLAIMS and (
            page.citations
            or any(f"**{label}**" in body for label, _, _ in DRAFT_CLAIMS.values())
        ):
            if page.proof or name in INFO:
                raise ValueError(f"{name}: unexpected review metadata or reserved page")
            claims(name, body, page, data)
        elif (
            (page.kind == "information") != (name in INFO)
            or page.proof
            or page.citations
            or re.search(r"\b(?:EV|REC)-[A-Z0-9]", body)
        ):
            raise ValueError(f"{name}: unexpected review metadata or uncited page")
    for item in data.values():
        if (
            isinstance(item, Proof)
            and item.status == "approved"
            and (item.page not in pages or item.id != pages[item.page].proof)
        ):
            raise ValueError("missing proof backlink")
        if isinstance(item, Recommendation) and item.status == "approved":
            for name in item.pages:
                if name not in pages or item.id not in pages[name].citations:
                    raise ValueError("missing page backlink")
    return data


if __name__ == "__main__":
    print(f"Validated {len(validate())} research records")
