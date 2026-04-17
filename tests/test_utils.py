"""Tests for acumen.utils module."""

import math
import pytest

from acumen.utils import (
    cyclomatic_complexity,
    functions_from_source,
    classify_test_function,
    is_test_file,
    mean,
    stdev,
    dft_magnitudes,
    psd,
    linear_regression,
    format_threshold,
    severity_label,
)


class TestCyclomaticComplexity:
    """Test McCabe cyclomatic complexity computation."""

    def test_simple_function(self):
        source = "def f():\n    return 1\n"
        assert cyclomatic_complexity(source) == 1

    def test_if_statement(self):
        source = "def f(x):\n    if x > 0:\n        return 1\n    return 0\n"
        assert cyclomatic_complexity(source) == 2

    def test_for_loop(self):
        source = "def f(items):\n    for item in items:\n        pass\n"
        assert cyclomatic_complexity(source) == 2

    def test_while_loop(self):
        source = "def f(x):\n    while x > 0:\n        x -= 1\n"
        assert cyclomatic_complexity(source) == 2

    def test_multiple_conditions(self):
        source = (
            "def f(a, b, c):\n"
            "    if a and b:\n"
            "        return 1\n"
            "    elif c or not b:\n"
            "        return 2\n"
            "    return 0\n"
        )
        cc = cyclomatic_complexity(source)
        assert cc >= 4  # if + and + elif + or + 1

    def test_try_except(self):
        source = "def f():\n    try:\n        pass\n    except Exception:\n        pass\n"
        assert cyclomatic_complexity(source) >= 2

    def test_empty_source(self):
        assert cyclomatic_complexity("") == 1

    def test_syntax_error(self):
        assert cyclomatic_complexity("def f(\n") == 1


class TestFunctionsFromSource:
    """Test function extraction from source."""

    def test_extracts_functions(self):
        source = "def foo():\n    pass\n\ndef bar(x):\n    return x\n"
        funcs = functions_from_source(source, "test.py")
        assert len(funcs) == 2
        assert funcs[0]["name"] == "foo"
        assert funcs[1]["name"] == "bar"

    def test_extracts_line_numbers(self):
        source = "def foo():\n    pass\n\ndef bar():\n    pass\n"
        funcs = functions_from_source(source, "test.py")
        assert funcs[0]["lineno"] == 1
        assert funcs[1]["lineno"] == 4

    def test_complexity_per_function(self):
        source = (
            "def simple():\n    return 1\n\n"
            "def complex(x):\n    if x:\n        return 1\n    return 0\n"
        )
        funcs = functions_from_source(source, "test.py")
        assert funcs[0]["complexity"] >= 1
        assert funcs[1]["complexity"] >= 2

    def test_syntax_error_returns_empty(self):
        assert functions_from_source("def f(\n", "test.py") == []


class TestClassifyTestFunction:
    """Test test function classification."""

    def test_unit_by_default(self):
        assert classify_test_function("test_something") == "unit"

    def test_integration_keyword(self):
        assert classify_test_function("test_integration_flow") == "integration"

    def test_e2e_keyword(self):
        assert classify_test_function("test_e2e_login") == "integration"

    def test_system_keyword(self):
        assert classify_test_function("test_system_health") == "integration"

    def test_functional_keyword(self):
        assert classify_test_function("test_functional_requirement") == "integration"

    def test_smoke_keyword(self):
        assert classify_test_function("test_smoke_startup") == "integration"

    def test_acceptance_keyword(self):
        assert classify_test_function("test_acceptance_criteria") == "integration"


class TestIsTestFile:
    """Test test file detection."""

    def test_test_prefix(self):
        assert is_test_file("test_module.py") is True

    def test_test_suffix(self):
        assert is_test_file("module_test.py") is True

    def test_not_test_file(self):
        assert is_test_file("module.py") is False

    def test_conftest(self):
        assert is_test_file("conftest.py") is False


class TestMathHelpers:
    """Test math utility functions."""

    def test_mean_empty(self):
        assert mean([]) == 0.0

    def test_mean_single(self):
        assert mean([5.0]) == 5.0

    def test_mean_multiple(self):
        assert mean([1.0, 2.0, 3.0, 4.0]) == 2.5

    def test_stdev_single(self):
        assert stdev([5.0]) == 0.0

    def test_stdev_two(self):
        result = stdev([1.0, 3.0])
        assert result == pytest.approx(1.0, abs=0.01)

    def test_stdev_constant(self):
        assert stdev([5.0, 5.0, 5.0]) == 0.0

    def test_dft_empty(self):
        assert dft_magnitudes([]) == []

    def test_dft_constant(self):
        mags = dft_magnitudes([1.0, 1.0, 1.0, 1.0])
        assert len(mags) == 3
        assert mags[0] > 0  # DC component

    def test_psd_returns_list(self):
        result = psd([0, 1, 0, 1, 0, 1, 0, 1])
        assert isinstance(result, list)
        assert len(result) > 0

    def test_linear_regression_perfect(self):
        x = [1.0, 2.0, 3.0, 4.0]
        y = [2.0, 4.0, 6.0, 8.0]
        slope, intercept = linear_regression(x, y)
        assert slope == pytest.approx(2.0, abs=0.01)
        assert intercept == pytest.approx(0.0, abs=0.01)

    def test_linear_regression_flat(self):
        x = [1.0, 2.0, 3.0]
        y = [5.0, 5.0, 5.0]
        slope, intercept = linear_regression(x, y)
        assert slope == pytest.approx(0.0, abs=0.01)
        assert intercept == pytest.approx(5.0, abs=0.01)

    def test_linear_regression_single_point(self):
        slope, intercept = linear_regression([1.0], [5.0])
        assert slope == 0.0


class TestFormatHelpers:
    """Test formatting helpers."""

    def test_format_threshold(self):
        assert format_threshold(25.3) == "25.3 dB"

    def test_severity_normal(self):
        assert severity_label(5.0) == "normal"

    def test_severity_mild(self):
        assert severity_label(15.0) == "mild loss"

    def test_severity_moderate(self):
        assert severity_label(25.0) == "moderate loss"

    def test_severity_moderately_severe(self):
        assert severity_label(35.0) == "moderately-severe loss"

    def test_severity_severe(self):
        assert severity_label(45.0) == "severe loss"

    def test_severity_profound(self):
        assert severity_label(55.0) == "profound loss"
