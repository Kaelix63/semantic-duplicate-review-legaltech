from legal_deduper import LegalRecord, find_near_duplicates


def test_same_matter_review_accepts_close_signed_document_and_rejects_deadline() -> None:
    records = [
        LegalRecord("intake", "m-1", "intake", "lease dispute intake"),
        LegalRecord("signed", "m-1", "signed_document", "signed lease dispute delivery"),
        LegalRecord("deadline", "m-1", "deadline", "filing deadline follow-up"),
    ]
    vectors = {
        "lease dispute intake": (1.0, 0.0),
        "signed lease dispute delivery": (0.99, 0.1),
        "filing deadline follow-up": (0.0, 1.0),
    }

    decisions = find_near_duplicates(records, vectors.__getitem__)

    assert decisions[0].near_duplicate is True
    assert decisions[1].near_duplicate is False
    assert decisions[0].first_id == "intake"
