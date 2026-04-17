"""Tests for acumen.srt module."""

import pytest

from acumen.srt import SRTAnalyzer, run_srt
from acumen.models import SRTResult, ProjectScan


class TestSRTAnalyzer:
    """Test Speech Reception Test analysis."""

    def test_analyze_with_explicit_data(self, sample_scan):
        analyzer = SRTAnalyzer(sample_scan)
        fidelity_data = {
            0.0: 0.1,
            0.2: 0.3,
            0.4: 0.5,
            0.6: 0.7,
            0.8: 0.85,
            1.0: 0.95,
        }
        result = analyzer.analyze(fidelity_pass_rates=fidelity_data)
        assert isinstance(result, SRTResult)
        assert 0.0 <= result.srt_value <= 1.0

    def test_srt_finds_50_percent(self, sample_scan):
        """SRT should be the minimum fidelity with >= 50% pass rate."""
        analyzer = SRTAnalyzer(sample_scan)
        fidelity_data = {
            0.0: 0.1,
            0.2: 0.3,
            0.4: 0.55,
            0.6: 0.75,
            0.8: 0.9,
            1.0: 0.95,
        }
        result = analyzer.analyze(fidelity_pass_rates=fidelity_data)
        assert result.srt_value == 0.4

    def test_rollover_detected(self, sample_scan):
        """Roll-over: pass rate decreases at higher fidelity."""
        analyzer = SRTAnalyzer(sample_scan)
        fidelity_data = {
            0.0: 0.1,
            0.2: 0.5,
            0.4: 0.8,
            0.6: 0.9,
            0.8: 0.6,  # Drop! Roll-over
            1.0: 0.4,
        }
        result = analyzer.analyze(fidelity_pass_rates=fidelity_data)
        assert result.has_rollover is True

    def test_no_rollover(self, sample_scan):
        """Monotonically increasing → no roll-over."""
        analyzer = SRTAnalyzer(sample_scan)
        fidelity_data = {
            0.0: 0.1,
            0.2: 0.3,
            0.4: 0.55,
            0.6: 0.7,
            0.8: 0.85,
            1.0: 0.95,
        }
        result = analyzer.analyze(fidelity_pass_rates=fidelity_data)
        assert result.has_rollover is False

    def test_pta_agreement_consistent(self, sample_scan):
        """When SRT-PTA delta is small, result is consistent."""
        analyzer = SRTAnalyzer(sample_scan)
        fidelity_data = {
            0.0: 0.1,
            0.3: 0.5,
            0.6: 0.8,
            1.0: 0.95,
        }
        result = analyzer.analyze(
            fidelity_pass_rates=fidelity_data,
            pta_value=3.0,  # SRT*10 = 3.0
            delta=10.0,
        )
        assert result.is_consistent is True

    def test_pta_agreement_mismatch(self, sample_scan):
        """When SRT-PTA delta is large, result is inconsistent."""
        analyzer = SRTAnalyzer(sample_scan)
        fidelity_data = {
            0.0: 0.1,
            0.8: 0.5,
            1.0: 0.7,
        }
        result = analyzer.analyze(
            fidelity_pass_rates=fidelity_data,
            pta_value=1.0,
            delta=5.0,
        )
        assert result.is_consistent is False

    def test_heuristic_analysis(self, sample_scan):
        """Test analysis with heuristic data (no explicit pass rates)."""
        analyzer = SRTAnalyzer(sample_scan)
        result = analyzer.analyze()
        assert result.srt_value >= 0.0
        assert len(result.candidates) > 0

    def test_never_reaches_50_percent(self, sample_scan):
        """If never reaches 50%, SRT should be > max fidelity."""
        analyzer = SRTAnalyzer(sample_scan)
        fidelity_data = {
            0.0: 0.05,
            0.2: 0.1,
            0.4: 0.15,
            0.6: 0.2,
            0.8: 0.25,
            1.0: 0.3,
        }
        result = analyzer.analyze(fidelity_pass_rates=fidelity_data)
        assert result.srt_value > 1.0

    def test_run_srt_convenience(self, sample_project_path):
        result = run_srt(sample_project_path)
        assert isinstance(result, SRTResult)
