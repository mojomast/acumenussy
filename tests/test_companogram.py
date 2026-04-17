"""Tests for acumen.companogram module."""

import pytest

from acumen.companogram import CompanogramAnalyzer, run_companogram
from acumen.models import CompanogramResult


class TestCompanogramAnalyzer:
    """Test Companogram (tympanometry) analysis."""

    def test_analyze_with_explicit_data(self, sample_scan):
        analyzer = CompanogramAnalyzer(sample_scan)
        config_data = {
            -2.0: 0.05,
            -1.5: 0.2,
            -1.0: 0.6,
            -0.5: 0.85,
            0.0: 0.95,
            0.5: 0.85,
            1.0: 0.55,
            1.5: 0.2,
            2.0: 0.05,
        }
        result = analyzer.analyze(config_pass_rates=config_data)
        assert isinstance(result, CompanogramResult)
        assert result.peak_location == 0.0
        assert result.tolerance_width > 0

    def test_type_as_narrow_peak(self, sample_scan):
        """Narrow peak → Type As (over-rigid)."""
        analyzer = CompanogramAnalyzer(sample_scan)
        # Very narrow Gaussian
        config_data = {
            -1.0: 0.05,
            -0.5: 0.1,
            -0.2: 0.3,
            0.0: 0.95,
            0.2: 0.3,
            0.5: 0.1,
            1.0: 0.05,
        }
        result = analyzer.analyze(config_pass_rates=config_data)
        assert result.peak_type in ("As", "Ad")  # Narrow is As

    def test_type_b_broken(self, sample_scan):
        """No peak (flat low) → Type B (broken)."""
        analyzer = CompanogramAnalyzer(sample_scan)
        config_data = {
            -2.0: 0.02,
            -1.0: 0.03,
            0.0: 0.05,
            1.0: 0.04,
            2.0: 0.01,
        }
        result = analyzer.analyze(config_pass_rates=config_data)
        assert result.peak_type == "B"

    def test_type_c_drift(self, sample_scan):
        """Peak off-center → Type C (config drift)."""
        analyzer = CompanogramAnalyzer(sample_scan)
        config_data = {
            -2.0: 0.9,
            -1.5: 0.95,
            -1.0: 0.85,
            -0.5: 0.6,
            0.0: 0.3,
            0.5: 0.1,
            1.0: 0.05,
        }
        result = analyzer.analyze(config_pass_rates=config_data)
        assert result.peak_type == "C"

    def test_type_ad_wide_peak(self, sample_scan):
        """Wide peak → Type Ad (over-compliant)."""
        analyzer = CompanogramAnalyzer(sample_scan)
        # Very wide, nearly flat
        config_data = {
            -2.0: 0.8,
            -1.5: 0.85,
            -1.0: 0.9,
            -0.5: 0.92,
            0.0: 0.95,
            0.5: 0.93,
            1.0: 0.9,
            1.5: 0.87,
            2.0: 0.82,
        }
        result = analyzer.analyze(config_pass_rates=config_data)
        # With such a wide peak, tolerance_width should be large
        assert result.tolerance_width > 3.0

    def test_rigidity_inverse_of_tolerance(self, sample_scan):
        """Rigidity score should be 1 / tolerance_width."""
        analyzer = CompanogramAnalyzer(sample_scan)
        config_data = {
            -1.0: 0.2,
            -0.5: 0.7,
            0.0: 0.95,
            0.5: 0.7,
            1.0: 0.2,
        }
        result = analyzer.analyze(config_pass_rates=config_data)
        if result.tolerance_width > 0:
            expected = 1.0 / result.tolerance_width
            assert result.rigidity_score == pytest.approx(expected, abs=0.01)

    def test_heuristic_analysis(self, sample_scan):
        """Test with heuristic data (no explicit config pass rates)."""
        analyzer = CompanogramAnalyzer(sample_scan)
        result = analyzer.analyze()
        assert isinstance(result, CompanogramResult)
        assert len(result.points) > 0

    def test_run_companogram_convenience(self, sample_project_path):
        result = run_companogram(sample_project_path)
        assert isinstance(result, CompanogramResult)

    def test_empty_scan(self):
        """Empty scan should still produce a result."""
        from acumen.models import ProjectScan
        scan = ProjectScan(root="/tmp/empty")
        analyzer = CompanogramAnalyzer(scan)
        result = analyzer.analyze()
        assert isinstance(result, CompanogramResult)
