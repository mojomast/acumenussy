"""Shared test fixtures for acumen test suite."""

import os
import tempfile
import shutil
from typing import Generator

import pytest

from acumen.models import (
    FunctionInfo,
    ModuleInfo,
    ProjectScan,
)


FIXTURES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "fixtures", "sample_project"
)


@pytest.fixture
def fixtures_dir() -> str:
    """Return path to fixture project."""
    return FIXTURES_DIR


@pytest.fixture
def sample_project_path() -> str:
    """Return path to the sample project fixture."""
    return FIXTURES_DIR


@pytest.fixture
def temp_project(tmp_path) -> Generator[str, None, None]:
    """Create a temporary project with some source and test files."""
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()

    # Source file
    (src_dir / "calculator.py").write_text(
        'def add(a, b):\n    return a + b\n\n'
        'def divide(a, b):\n'
        '    if b == 0:\n'
        '        raise ValueError("division by zero")\n'
        '    return a / b\n'
    )

    # Test file
    (tests_dir / "test_calculator.py").write_text(
        'def test_add():\n'
        '    from src.calculator import add\n'
        '    assert add(1, 2) == 3\n\n'
        'def test_divide():\n'
        '    from src.calculator import divide\n'
        '    assert divide(6, 3) == 2.0\n\n'
        'def test_integration_add_divide():\n'
        '    from src.calculator import add, divide\n'
        '    result = divide(add(4, 2), 3)\n'
        '    assert result == 2.0\n'
    )

    yield str(tmp_path)


@pytest.fixture
def sample_scan() -> ProjectScan:
    """Create a sample ProjectScan with realistic data."""
    source_funcs = [
        FunctionInfo(name="calculate_price", filepath="src/module_a.py", lineno=3,
                     cyclomatic_complexity=1, is_test=False),
        FunctionInfo(name="apply_discount", filepath="src/module_a.py", lineno=8,
                     cyclomatic_complexity=4, is_test=False),
        FunctionInfo(name="validate_user", filepath="src/module_b.py", lineno=3,
                     cyclomatic_complexity=8, is_test=False),
        FunctionInfo(name="validate_password", filepath="src/module_b.py", lineno=14,
                     cyclomatic_complexity=12, is_test=False),
        FunctionInfo(name="process_order", filepath="src/module_c.py", lineno=10,
                     cyclomatic_complexity=22, is_test=False),
    ]

    test_funcs = [
        FunctionInfo(name="test_calculate_price", filepath="tests/test_a.py", lineno=3,
                     cyclomatic_complexity=1, is_test=True, test_type="unit"),
        FunctionInfo(name="test_apply_discount", filepath="tests/test_a.py", lineno=8,
                     cyclomatic_complexity=1, is_test=True, test_type="unit"),
        FunctionInfo(name="test_validate_user", filepath="tests/test_b.py", lineno=3,
                     cyclomatic_complexity=1, is_test=True, test_type="unit"),
        FunctionInfo(name="test_integration_workflow", filepath="tests/test_b.py", lineno=10,
                     cyclomatic_complexity=3, is_test=True, test_type="integration"),
        FunctionInfo(name="test_process_order", filepath="tests/test_c.py", lineno=3,
                     cyclomatic_complexity=2, is_test=True, test_type="integration"),
    ]

    return ProjectScan(
        root="/tmp/sample_project",
        source_modules=[
            ModuleInfo(filepath="src/module_a.py", functions=source_funcs[:2]),
            ModuleInfo(filepath="src/module_b.py", functions=source_funcs[2:4]),
            ModuleInfo(filepath="src/module_c.py", functions=source_funcs[4:]),
        ],
        test_modules=[
            ModuleInfo(filepath="tests/test_a.py", functions=test_funcs[:2]),
            ModuleInfo(filepath="tests/test_b.py", functions=test_funcs[2:4]),
            ModuleInfo(filepath="tests/test_c.py", functions=test_funcs[4:]),
        ],
    )
