import pytest

from rules import get_owasp_details, map_rule_to_owasp
from scorer import calculate_cvss


@pytest.mark.parametrize(
    "severity, expected_score, expected_color",
    [
        ("Critical", 9.5, "red"),
        ("High", 7.5, "orange"),
        ("Medium", 5.0, "yellow"),
        ("Low", 2.0, "green"),
    ],
)
def test_cvss_scores_follow_severity(severity, expected_score, expected_color):
    finding = calculate_cvss({"severity": severity})
    assert finding["cvss_score"] == expected_score
    assert finding["color_code"] == expected_color
    assert finding["severity_label"] == severity


def test_unknown_severity_falls_back_to_base_score():
    finding = calculate_cvss({"severity": "Unknown", "base_cvss_score": 6.1})
    assert finding["cvss_score"] == 6.1


def test_known_bandit_rule_maps_to_owasp():
    assert map_rule_to_owasp("B608") == "A03:2021"


def test_unknown_bandit_rule_returns_none():
    assert map_rule_to_owasp("B999999") is None


def test_owasp_details_include_a_name():
    details = get_owasp_details("A03:2021")
    assert details is not None
    assert details.get("name")


def test_unknown_owasp_category_returns_none():
    assert get_owasp_details("A99:2021") is None
