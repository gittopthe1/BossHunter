"""_normalize_job_ids must enforce MAX_JOB_IDS without consuming unbounded input."""

from __future__ import annotations

import pytest

from bosshunter.db import MAX_JOB_IDS, _normalize_job_ids


def test_oversized_input_rejected_without_consuming_it_all() -> None:
    consumed = 0

    def ids():
        nonlocal consumed
        for index in range(MAX_JOB_IDS * 50):
            consumed += 1
            yield f"job-{index}"

    with pytest.raises(ValueError, match="最多处理"):
        _normalize_job_ids(ids(), required=True)

    # The bound must trip as soon as it is exceeded, not after the whole
    # (potentially huge) input has been materialised and de-duplicated.
    assert consumed <= MAX_JOB_IDS + 1


def test_duplicates_and_blanks_still_normalised() -> None:
    assert _normalize_job_ids([" job-a ", "job-a", "", "job-b"], required=True) == [
        "job-a",
        "job-b",
    ]


def test_exactly_at_bound_accepted() -> None:
    ids = [f"job-{index}" for index in range(MAX_JOB_IDS)]
    assert _normalize_job_ids(ids, required=True) == ids


def test_duplicates_do_not_count_toward_bound() -> None:
    ids = ["job-a"] * (MAX_JOB_IDS + 5)
    assert _normalize_job_ids(ids, required=True) == ["job-a"]
