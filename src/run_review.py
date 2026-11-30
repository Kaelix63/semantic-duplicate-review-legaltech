"""Runnable offline review for the legal record example."""

import os
from typing import Sequence

from legal_deduper import LegalRecord, find_near_duplicates


def sample_embeddings(text: str) -> Sequence[float]:
    normalized = text.lower()
    if "signed" in normalized or "intake" in normalized:
        return (1.0, 0.02, 0.0)
    return (0.0, 0.1, 1.0)


def embed_text(text: str) -> Sequence[float]:
    from openai import OpenAI

    client = OpenAI(api_key=os.environ["INFRAI_API_KEY"], base_url="https://api.infrai.cc/v1")
    result = client.embeddings.create(model="text-embedding-3-small", input=text)
    return result.data[0].embedding


def main() -> None:
    records = [
        LegalRecord("matter-intake", "matter-17", "intake", "Client intake confirms the lease dispute and requested relief."),
        LegalRecord("signed-document-delivery", "matter-17", "signed_document", "Signed lease dispute documents were delivered for the requested relief."),
        LegalRecord("deadline-follow-up", "matter-17", "deadline", "Follow up with counsel before the filing deadline on Friday."),
    ]
    decisions = find_near_duplicates(records, sample_embeddings)
    for decision in decisions:
        label = "near duplicate" if decision.near_duplicate else "separate"
        print(f"{decision.first_id} + {decision.second_id}: {label} ({decision.score:.3f})")


if __name__ == "__main__":
    main()
