"""A blank resume file must abort scoring like a missing one."""

from unittest.mock import MagicMock, patch

import pytest

from bosshunter.ai import scorer


@pytest.mark.parametrize("resume", ["", "   ", "\n\t\r\n", "\ufeff", "\ufeff \n"])
def test_blank_resume_aborts_before_reset_or_selection(resume):
    db = MagicMock()
    with (
        patch.object(scorer, "get_db", return_value=db),
        patch.object(scorer, "_load_resume", return_value=resume),
        patch.object(scorer, "reset_ai_filtered_jobs") as reset,
        patch.object(scorer, "select_scoring_jobs") as select,
    ):
        assert scorer.score_jobs({}, rescore_filtered=True) == (0, 0)
    reset.assert_not_called()
    select.assert_not_called()


def test_nonblank_resume_still_scores():
    db = MagicMock()
    with (
        patch.object(scorer, "get_db", return_value=db),
        patch.object(scorer, "_load_resume", return_value="\ufeff真实简历\n"),
        patch.object(scorer, "reset_ai_filtered_jobs", return_value=0),
        patch.object(scorer, "select_scoring_jobs", return_value=[]) as select,
        patch.object(scorer, "get_jobs_by_status", return_value=[]),
    ):
        assert scorer.score_jobs({}, rescore_filtered=True) == (0, 0)
    select.assert_called_once()
