"""Display verified findings side by side without ranking or unit conversion."""

import json
import sys

from scripts.research import Evidence, validate


def compare(data, subject):
    for record in data.values():
        if (
            isinstance(record, Evidence)
            and record.status == "verified"
            and record.subject_id == subject.upper()
        ):
            source = data[record.source]
            yield {
                "jurisdiction": source.jurisdiction,
                "edition": source.edition,
                "source_digest": source.digest,
                "effective": source.effective,
                **record.model_dump(mode="json"),
            }


if __name__ == "__main__":
    print(json.dumps(list(compare(validate(), sys.argv[1])), default=str, indent=2))
