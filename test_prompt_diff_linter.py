"""Tests for prompt_diff_linter.py.

Run with either:
    python3 -m pytest -q
    python3 -m unittest discover
"""

import unittest
from pathlib import Path

import prompt_diff_linter as pdl


class TestExtractPlaceholders(unittest.TestCase):
    def test_single_brace(self):
        assert pdl.extract_placeholders("Hello {name}!") == {"name"}

    def test_double_brace(self):
        assert pdl.extract_placeholders("Hello {{name}}!") == {"name"}

    def test_multiple(self):
        assert pdl.extract_placeholders("{a} and {b} and {a}") == {"a", "b"}

    def test_empty(self):
        assert pdl.extract_placeholders("No placeholders here.") == set()


class TestDiffTemplates(unittest.TestCase):
    def test_added_and_removed(self):
        old = "{user} says {message}"
        new = "{user} sends {attachment}"
        result = pdl.diff_templates(old, new)
        assert result["added"] == ["attachment"]
        assert result["removed"] == ["message"]
        assert result["common"] == ["user"]

    def test_no_change(self):
        text = "{a} {b}"
        result = pdl.diff_templates(text, text)
        assert result["added"] == []
        assert result["removed"] == []
        assert result["common"] == ["a", "b"]


class TestBudget(unittest.TestCase):
    def test_within_budget(self):
        result = pdl.check_budget("one two three", budget=10)
        assert result["ok"] is True
        assert result["usage"] == 3
        assert result["exceeded_by"] == 0

    def test_exceeds_budget(self):
        result = pdl.check_budget("one two three four five", budget=3)
        assert result["ok"] is False
        assert result["usage"] == 5
        assert result["exceeded_by"] == 2

    def test_no_budget(self):
        result = pdl.check_budget("any amount of words", budget=None)
        assert result["ok"] is True
        assert result["budget"] is None
        assert result["exceeded_by"] == 0


class TestDuplicateSections(unittest.TestCase):
    def test_finds_duplicate(self):
        text = "Line one\nLine two\nLine one\nLine two"
        dups = pdl.find_duplicate_sections(text, min_lines=2)
        assert len(dups) == 1
        assert dups[0]["occurrences"] == [1, 3]

    def test_no_duplicate(self):
        text = "A\nB\nC\nD"
        assert pdl.find_duplicate_sections(text, min_lines=2) == []

    def test_case_insensitive(self):
        text = "Hello World\nhello world"
        dups = pdl.find_duplicate_sections(text, min_lines=1)
        assert len(dups) == 1


class TestLintTemplate(unittest.TestCase):
    def test_full_report(self):
        old = "System: {system_prompt}\nUser: {user}"
        new = (
            "System: {system_prompt}\n"
            "User: {user}\n"
            "Context: {context}\n"
            "System: {system_prompt}\n"
            "User: {user}"
        )
        report = pdl.lint_template(old, new, budget=8, min_duplicate_lines=2)
        assert report["diff"]["added"] == ["context"]
        assert report["diff"]["removed"] == []
        assert report["new_budget"]["ok"] is False
        assert report["new_budget"]["exceeded_by"] > 0
        assert len(report["duplicates"]) == 1
        assert len(report["issues"]) == 3  # added, budget, duplicate

    def test_clean_report(self):
        old = "{a}"
        new = "{a}"
        report = pdl.lint_template(old, new, budget=None)
        assert report["issues"] == []
        assert report["new_budget"]["ok"] is True


class TestLintFiles(unittest.TestCase):
    def test_files(self):
        old = Path("_test_old.txt")
        new = Path("_test_new.txt")
        try:
            old.write_text("{old_var}", encoding="utf-8")
            new.write_text("{new_var}", encoding="utf-8")
            report = pdl.lint_files(old, new)
            assert report["diff"]["added"] == ["new_var"]
            assert report["diff"]["removed"] == ["old_var"]
        finally:
            old.unlink(missing_ok=True)
            new.unlink(missing_ok=True)


class TestCLI(unittest.TestCase):
    def test_cli_clean(self):
        old = Path("_cli_old.txt")
        new = Path("_cli_new.txt")
        try:
            old.write_text("{x}", encoding="utf-8")
            new.write_text("{x}", encoding="utf-8")
            code = pdl.main([str(old), str(new)])
            assert code == 0
        finally:
            old.unlink(missing_ok=True)
            new.unlink(missing_ok=True)

    def test_cli_with_issues(self):
        old = Path("_cli_old.txt")
        new = Path("_cli_new.txt")
        try:
            old.write_text("{x}", encoding="utf-8")
            new.write_text("{y} one two three", encoding="utf-8")
            code = pdl.main([str(old), str(new), "--budget", "2"])
            assert code == 1
        finally:
            old.unlink(missing_ok=True)
            new.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
