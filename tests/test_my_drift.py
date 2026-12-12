import pytest

from lab.drift import drift_level, psi


def test_psi_is_zero_for_identical_distributions():
    distribution = {"a": 0.7, "b": 0.3}
    assert psi(distribution, distribution) == 0


def test_psi_treats_missing_categories_as_zero_with_epsilon():
    assert psi({"a": 1.0}, {"b": 1.0}) > 0


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0.099, "stable"), (0.1, "watch"), (0.2, "watch"), (0.201, "drift")],
)
def test_drift_level_thresholds(value, expected):
    assert drift_level(value) == expected
