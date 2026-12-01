"""Check whether a reference explicitly contains each claim in an answer."""

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal


_CLAIM_BOUNDARY = re.compile(r"(?<=[.!?])\s+|\s*;\s*")
_BULLET_PREFIX = re.compile(r"^(?:[-*•]|\d+[.)])\s+")


@dataclass(frozen=True)
class Verdict:
    claim: str
    status: Literal["supported", "unsupported"]
    evidence: str | None


def _claims(text: str) -> list[str]:
    claims = []
    for line in text.splitlines():
        line = _BULLET_PREFIX.sub("", line.strip())
        for part in _CLAIM_BOUNDARY.split(line):
            claim = part.strip()
            if _normalize(claim):
                claims.append(claim)
    return claims


def _normalize(claim: str) -> str:
    claim = claim.rstrip(".!").replace("’", "'").casefold()
    return " ".join(claim.split())


def check_answer(reference: str, answer: str) -> list[Verdict]:
    """Return verdicts in answer order, with the first matching reference clause."""
    evidence_by_claim = {}
    for passage in _claims(reference):
        if not passage.endswith("?"):
            evidence_by_claim.setdefault(_normalize(passage), passage)

    verdicts = []
    for claim in _claims(answer):
        evidence = evidence_by_claim.get(_normalize(claim))
        status = "supported" if evidence is not None else "unsupported"
        verdicts.append(Verdict(claim, status, evidence))
    return verdicts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="UTF-8 policy document")
    parser.add_argument("answer", type=Path, help="UTF-8 answer to check")
    args = parser.parse_args()

    try:
        reference = args.reference.read_text(encoding="utf-8-sig")
        answer = args.answer.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    verdicts = check_answer(reference, answer)
    if not verdicts:
        parser.error("the answer contains no claims to check")
    print(json.dumps([asdict(verdict) for verdict in verdicts], indent=2))
    return int(any(verdict.status == "unsupported" for verdict in verdicts))


if __name__ == "__main__":
    raise SystemExit(main())
