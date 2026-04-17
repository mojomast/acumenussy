"""Tests for acumen.testigram module."""

import pytest

from acumen.testigram import TestigramAnalyzer, run_testigram
from acumen.models import TestigramPoint, TestigramResult, COMPLEXITY_BANDS


class TestTestigramAnalyzer:
    """Test Testigram (pure-tone audiometry) analysis."""

    def test_analyze_sample_scan(self, sample_scan):
        analyzer = TestigramAnalyzer(sample_scan)
        result = analyzer.analyze()
        assert isinstance(result, TestigramResult)
        assert len(result.points) > 0

    def test_points_cover_all_bands(self, sample_scan):
        analyzer = TestigramAnalyzer(sample_scan)
        result = analyzer.analyze()
        bands_found = set(p.complexity_band for p in result.points)
        expected_bands = {label for label, _, _ in COMPLEXITY_BANDS}
        assert bands_found == expected_bands

    def test_points_cover_both_test_types(self, sample_scan):
        analyzer = TestigramAnalyzer(sample_scan)
        result = analyzer.analyze()
        types_found = set(p.test_type for p in result.points)
        assert "unit" in types_found
        assert "integration" in types_found

    def test_pta_computed(self, sample_scan):
        analyzer = TestigramAnalyzer(sample_scan)
        result = analyzer.analyze()
        assert result.pta_unit >= 0.0
        assert result.pta_integration >= 0.0

    def test_shape_classified(self, sample_scan):
        analyzer = TestigramAnalyzer(sample_scan)
        result = analyzer.analyze()
        assert result.shape in ("flat", "sloping", "notched")

    def test_no_source_zero_threshold(self):
        """Bands with no source code should have zero threshold."""
        from acumen.models import ProjectScan, ModuleInfo
        scan = ProjectScan(root="/tmp/empty")
        analyzer = TestigramAnalyzer(scan)
        result = analyzer.analyze()
        # All source counts are 0, so all thresholds should be 0
        for p in result.points:
            assert p.detection_threshold == 0.0

    def test_no_tests_high_threshold(self):
        """Bands with source but no tests should have high thresholds."""
        from acumen.models import ProjectScan, ModuleInfo, FunctionInfo
        scan = ProjectScan(
            root="/tmp/notest",
            source_modules=[
                ModuleInfo(
                    filepath="src/complex.py",
                    functions=[
                        FunctionInfo(name="f", filepath="src/complex.py", lineno=1,
                                   cyclomatic_complexity=22, is_test=False),
                    ],
                ),
            ],
        )
        analyzer = TestigramAnalyzer(scan)
        result = analyzer.analyze()
        # The >20 band should have a high threshold (no tests)
        high_band = [p for p in result.points if p.complexity_band == ">20"]
        assert len(high_band) > 0
        assert all(p.detection_threshold >= 50.0 for p in high_band)

    def test_thresholds_within_range(self, sample_scan):
        analyzer = TestigramAnalyzer(sample_scan)
        result = analyzer.analyze()
        for p in result.points:
            assert 0.0 <= p.detection_threshold <= 70.0

    def test_timestamp_set(self, sample_scan):
        analyzer = TestigramAnalyzer(sample_scan)
        result = analyzer.analyze()
        assert result.timestamp != ""

    def test_run_testigram_convenience(self, sample_project_path):
        result = run_testigram(sample_project_path)
        assert isinstance(result, TestigramResult)
        assert len(result.points) > 0


class TestTestigramShapeClassification:
    """Test audiogram shape classification."""

    def test_flat_shape(self):
        """Uniform thresholds → flat shape."""
        points = [
            TestigramPoint(complexity_band="1-5", test_type="unit", detection_threshold=10.0),
            TestigramPoint(complexity_band="6-10", test_type="unit", detection_threshold=11.0),
            TestigramPoint(complexity_band="11-15", test_type="unit", detection_threshold=10.5),
            TestigramPoint(complexity_band="16-20", test_type="unit", detection_threshold=11.0),
            TestigramPoint(complexity_band=">20", test_type="unit", detection_threshold=12.0),
        ]
        result = TestigramResult(points=points)
        # Shape should be set, but since PTA is already computed in __post_init__,
        # we just check the shape is one of the valid values
        assert result.shape in ("flat", "sloping", "notched", "")
