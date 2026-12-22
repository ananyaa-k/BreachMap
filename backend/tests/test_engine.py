"""
Unit tests for the BreachMap analysis engine.

These tests use the regex pattern rules in rules.py, so they do not need
Bandit, Semgrep or network access. They run anywhere `pytest` runs.
"""
import pytest

from engine import analyze_code


def owasp_ids(findings):
    return {f["owasp_id"] for f in findings}


def test_sql_concatenation_is_flagged_as_injection():
    code = 'cursor.execute("SELECT * FROM users WHERE name = \'" + name + "\'")\n'
    findings = analyze_code(code, "python")
    assert "A03:2021" in owasp_ids(findings)
    assert any(f["line_number"] == 1 and f["owasp_id"] == "A03:2021" for f in findings)


def test_shell_true_is_flagged_as_injection():
    code = "import subprocess\nsubprocess.call(cmd, shell=True)\n"
    findings = analyze_code(code, "python")
    assert any(f["line_number"] == 2 and f["owasp_id"] == "A03:2021" for f in findings)


def test_md5_is_flagged_as_weak_crypto():
    code = "import hashlib\ndigest = hashlib.md5(password.encode())\n"
    findings = analyze_code(code, "python")
    assert any(f["line_number"] == 2 and f["owasp_id"] == "A02:2021" for f in findings)


def test_hardcoded_secret_is_flagged():
    code = 'SECRET_KEY = "hardcoded_value"\n'
    findings = analyze_code(code, "python")
    assert any(f["line_number"] == 1 and f["owasp_id"] == "A05:2021" for f in findings)


def test_clean_code_has_no_findings():
    code = "def add(a, b):\n    return a + b\n"
    assert analyze_code(code, "python") == []


def test_findings_are_deduplicated_per_line_and_category():
    code = 'subprocess.call("ls " + x, shell=True)\n'
    findings = analyze_code(code, "python")
    keys = [(f["line_number"], f["owasp_id"]) for f in findings]
    assert len(keys) == len(set(keys))


def test_every_finding_has_required_fields():
    code = 'subprocess.call(cmd, shell=True)\nSECRET_KEY = "x"\n'
    for finding in analyze_code(code, "python"):
        for field in ("owasp_id", "owasp_name", "severity", "line_number", "code_snippet"):
            assert field in finding and finding[field] is not None
