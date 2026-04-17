"""Tests for acumen.scanner module."""

import os
import pytest

from acumen.scanner import ProjectScanner, scan_project


class TestProjectScanner:
    """Test project scanning functionality."""

    def test_scan_sample_project(self, sample_project_path):
        scan = scan_project(sample_project_path)
        assert scan.root == os.path.abspath(sample_project_path)
        assert len(scan.source_modules) > 0
        assert len(scan.test_modules) > 0

    def test_scan_finds_test_files(self, sample_project_path):
        scan = scan_project(sample_project_path)
        test_names = [os.path.basename(m.filepath) for m in scan.test_modules]
        assert any("test_" in n for n in test_names)

    def test_scan_finds_source_files(self, sample_project_path):
        scan = scan_project(sample_project_path)
        source_names = [os.path.basename(m.filepath) for m in scan.source_modules]
        assert any("module" in n for n in source_names)

    def test_scan_extracts_functions(self, sample_project_path):
        scan = scan_project(sample_project_path)
        all_funcs = []
        for mod in scan.source_modules:
            all_funcs.extend(mod.functions)
        assert len(all_funcs) > 0

    def test_scan_function_info(self, sample_project_path):
        scan = scan_project(sample_project_path)
        if scan.source_modules:
            mod = scan.source_modules[0]
            if mod.functions:
                func = mod.functions[0]
                assert func.name != ""
                assert func.lineno > 0
                assert func.cyclomatic_complexity >= 1

    def test_scan_test_classification(self, sample_project_path):
        scan = scan_project(sample_project_path)
        test_funcs = []
        for mod in scan.test_modules:
            test_funcs.extend(mod.functions)
        # At least some tests should be classified
        classified = [f for f in test_funcs if f.test_type]
        assert len(classified) > 0

    def test_scan_timestamp(self, sample_project_path):
        scan = scan_project(sample_project_path)
        assert scan.timestamp != ""

    def test_scan_temp_project(self, temp_project):
        scan = scan_project(temp_project)
        assert len(scan.source_modules) >= 1
        assert len(scan.test_modules) >= 1

    def test_scan_module_avg_complexity(self, temp_project):
        scan = scan_project(temp_project)
        for mod in scan.source_modules:
            if mod.functions:
                assert mod.avg_complexity >= 1.0

    def test_scan_skips_hidden_dirs(self, tmp_path):
        hidden = tmp_path / ".hidden"
        hidden.mkdir()
        (hidden / "test_x.py").write_text("def test_foo(): pass\n")
        scan = scan_project(str(tmp_path))
        hidden_found = any(".hidden" in m.filepath for m in scan.test_modules)
        assert not hidden_found

    def test_scan_skips_pycache(self, tmp_path):
        cache = tmp_path / "__pycache__"
        cache.mkdir()
        (cache / "test_x.py").write_text("def test_foo(): pass\n")
        scan = scan_project(str(tmp_path))
        cache_found = any("__pycache__" in m.filepath for m in scan.test_modules)
        assert not cache_found

    def test_scan_nonexistent_dir(self):
        scan = scan_project("/nonexistent/path/12345")
        assert len(scan.source_modules) == 0
        assert len(scan.test_modules) == 0
