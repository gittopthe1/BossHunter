"""Invalid scoring options must fail before any job state is reset."""

from unittest.mock import MagicMock, patch

import pytest

from bosshunter.ai import scorer


def _patched(resume="resume"):
    db = MagicMock()
    return db, (
        patch.object(scorer, "get_db", return_value=db),
        patch.object(scorer, "_load_resume", return_value=resume),
        patch.object(scorer, "reset_ai_filtered_jobs", return_value=3),
        patch.object(scorer, "select_scoring_jobs", return_value=[]),
        patch.object(scorer, "get_jobs_by_status", return_value=[]),
    )


def test_invalid_scope_does_not_reset_filtered_jobs_first():
    _, patches = _patched()
    with patches[0], patches[1], patches[2] as reset, patches[3], patches[4]:
        with pytest.raises(ValueError, match="评分范围无效"):
            scorer.score_jobs({}, scope="bogus", rescore_filtered=True)
    reset.assert_not_called()


def test_invalid_scope_is_not_masked_by_missing_resume():
    _, patches = _patched(resume="")
    with patches[0], patches[1], patches[2] as reset, patches[3], patches[4]:
        with pytest.raises(ValueError, match="评分范围无效"):
            scorer.score_jobs({}, scope="bogus", rescore_filtered=True)
    reset.assert_not_called()


@pytest.mark.parametrize("scope", ["selected", "all_scored", "failed"])
def test_rescore_filtered_rejects_non_pending_scopes(scope):
    _, patches = _patched()
    kwargs = {"scope": scope, "rescore_filtered": True}
    if scope == "selected":
        kwargs["job_ids"] = ["job-1"]
    if scope == "all_scored":
        kwargs["force_rescore"] = True
    with patches[0], patches[1], patches[2] as reset, patches[3], patches[4]:
        with pytest.raises(ValueError, match="rescore_filtered"):
            scorer.score_jobs({}, **kwargs)
    reset.assert_not_called()


def test_rescore_filtered_must_be_a_bool():
    _, patches = _patched()
    with patches[0], patches[1], patches[2] as reset, patches[3], patches[4]:
        with pytest.raises(ValueError, match="rescore_filtered"):
            scorer.score_jobs({}, rescore_filtered="false")
    reset.assert_not_called()


def test_valid_rescore_filtered_still_resets_and_runs():
    _, patches = _patched()
    with patches[0], patches[1], patches[2] as reset, patches[3] as select, patches[4]:
        assert scorer.score_jobs({}, rescore_filtered=True) == (0, 0)
    reset.assert_called_once()
    select.assert_called_once()
