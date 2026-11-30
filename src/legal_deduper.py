"""Typed semantic duplicate decision for legal-tech records."""

from dataclasses import dataclass
from math import sqrt
from typing import Callable, Sequence


@dataclass(frozen=True)
class LegalRecord:
    record_id: str
    matter_id: str
    kind: str
    text: str


@dataclass(frozen=True)
class DuplicateDecision:
    first_id: str
    second_id: str
    score: float
    near_duplicate: bool


def cosine_similarity(first: Sequence[float], second: Sequence[float]) -> float:
    if len(first) != len(second) or not first or any(value < 0 for value in (len(first), len(second))):
        raise ValueError("vectors must be non-empty and have equal dimensions")
    dot = sum(left * right for left, right in zip(first, second))
    first_norm = sqrt(sum(value * value for value in first))
    second_norm = sqrt(sum(value * value for value in second))
    if first_norm == 0 or second_norm == 0:
        return 0.0
    return dot / (first_norm * second_norm)


def find_near_duplicates(
    records: Sequence[LegalRecord],
    embeddings: Callable[[str], Sequence[float]],
    threshold: float = 0.86,
) -> list[DuplicateDecision]:
    vectors = {record.record_id: embeddings(record.text) for record in records}
    decisions: list[DuplicateDecision] = []
    for index, first in enumerate(records):
        for second in records[index + 1 :]:
            if first.matter_id != second.matter_id:
                continue
            score = cosine_similarity(vectors[first.record_id], vectors[second.record_id])
            decisions.append(DuplicateDecision(first.record_id, second.record_id, score, score >= threshold))
    return decisions
