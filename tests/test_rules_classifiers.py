"""Tests for classifier validation rules."""

import pytest

from pyproject_lint.models import Severity
from pyproject_lint.rules.classifiers import KNOWN_CLASSIFIERS, check_classifiers


@pytest.mark.skipif(not KNOWN_CLASSIFIERS, reason="trove-classifiers not available")
class TestClassifiers:
    def test_valid_classifiers(self):
        data = {
            "project": {
                "classifiers": [
                    "Development Status :: 3 - Alpha",
                    "Programming Language :: Python :: 3",
                ]
            }
        }
        diags = check_classifiers(data)
        assert len(diags) == 0

    def test_invalid_classifier(self):
        data = {
            "project": {
                "classifiers": ["This Is Not A Real Classifier"]
            }
        }
        diags = check_classifiers(data)
        assert len(diags) == 1
        assert diags[0].severity == Severity.ERROR

    def test_duplicate_classifier(self):
        data = {
            "project": {
                "classifiers": [
                    "Development Status :: 3 - Alpha",
                    "Development Status :: 3 - Alpha",
                ]
            }
        }
        diags = check_classifiers(data)
        assert any("Duplicate" in d.message for d in diags)

    def test_typo_suggestion(self):
        # Close enough to get a suggestion
        data = {
            "project": {
                "classifiers": ["Development Status :: 3 - Alfa"]
            }
        }
        diags = check_classifiers(data)
        assert len(diags) >= 1
        # Should either suggest a fix or report unknown

    def test_no_classifiers(self):
        data = {"project": {}}
        diags = check_classifiers(data)
        assert len(diags) == 0

    def test_classifiers_not_list(self):
        data = {"project": {"classifiers": "not a list"}}
        diags = check_classifiers(data)
        assert any("must be a list" in d.message for d in diags)
