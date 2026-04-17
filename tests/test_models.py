"""Tests for acumen.models module."""

import pytest

from acumen.models import (
    COMPLEXITY_BANDS,
    FunctionInfo,
    ModuleInfo,
    ProjectScan,
    TestigramPoint,
    TestigramResult,
    SRTResult,
    SRTCandidate,
    CompanogramPoint,
    CompanogramResult,
    FlakegramModuleResult,
    FlakegramResult,
    ConductionStage,
    ConductionResult,
    IsolationSweepPoint,
    IsolationModuleResult,
    IsolationResult,
    FullDiagnostic,
    band_for_complexity,
)


class TestComplexityBands:
    """Test complexity band classification."""

    def test_band_1_to_5(self):
        assert band_for_complexity(1) == "1-5"
        assert band_for_complexity(3) == "1-5"
        assert band_for_complexity(5) == "1-5"

    def test_band_6_to_10(self):
        assert band_for_complexity(6) == "6-10"
        assert band_for_complexity(8) == "6-10"
        assert band_for_complexity(10) == "6-10"

    def test_band_11_to_15(self):
        assert band_for_complexity(11) == "11-15"
        assert band_for_complexity(13) == "11-15"
        assert band_for_complexity(15) == "11-15"

    def test_band_16_to_20(self):
        assert band_for_complexity(16) == "16-20"
        assert band_for_complexity(18) == "16-20"
        assert band_for_complexity(20) == "16-20"

    def test_band_over_20(self):
        assert band_for_complexity(21) == ">20"
        assert band_for_complexity(50) == ">20"
        assert band_for_complexity(100) == ">20"

    def test_band_zero(self):
        assert band_for_complexity(0) == "1-5"

    def test_bands_count(self):
        assert len(COMPLEXITY_BANDS) == 5


class TestFunctionInfo:
    """Test FunctionInfo dataclass."""

    def test_basic_creation(self):
        fi = FunctionInfo(
            name="my_func",
            filepath="src/app.py",
            lineno=10,
            cyclomatic_complexity=7,
            is_test=False,
        )
        assert fi.name == "my_func"
        assert fi.cyclomatic_complexity == 7
        assert fi.complexity_band == "6-10"

    def test_test_function(self):
        fi = FunctionInfo(
            name="test_something",
            filepath="tests/test_app.py",
            lineno=5,
            cyclomatic_complexity=2,
            is_test=True,
            test_type="unit",
        )
        assert fi.is_test is True
        assert fi.test_type == "unit"

    def test_complexity_band_auto_computed(self):
        fi = FunctionInfo(
            name="f", filepath="a.py", lineno=1,
            cyclomatic_complexity=22, is_test=False,
        )
        assert fi.complexity_band == ">20"


class TestModuleInfo:
    """Test ModuleInfo dataclass."""

    def test_avg_complexity_computed(self):
        funcs = [
            FunctionInfo(name="a", filepath="x.py", lineno=1, cyclomatic_complexity=4, is_test=False),
            FunctionInfo(name="b", filepath="x.py", lineno=5, cyclomatic_complexity=8, is_test=False),
        ]
        mod = ModuleInfo(filepath="x.py", functions=funcs)
        assert mod.avg_complexity == 6.0

    def test_empty_module(self):
        mod = ModuleInfo(filepath="empty.py")
        assert mod.avg_complexity == 0.0
        assert mod.functions == []


class TestProjectScan:
    """Test ProjectScan dataclass."""

    def test_timestamp_auto_set(self):
        scan = ProjectScan(root="/tmp/test")
        assert scan.timestamp != ""
        assert "T" in scan.timestamp  # ISO format

    def test_with_modules(self):
        scan = ProjectScan(
            root="/tmp/test",
            source_modules=[ModuleInfo(filepath="src/a.py")],
            test_modules=[ModuleInfo(filepath="tests/test_a.py")],
        )
        assert len(scan.source_modules) == 1
        assert len(scan.test_modules) == 1


class TestTestigramResult:
    """Test TestigramResult dataclass."""

    def test_pta_computed(self):
        points = [
            TestigramPoint(complexity_band="6-10", test_type="unit", detection_threshold=15.0),
            TestigramPoint(complexity_band="11-15", test_type="unit", detection_threshold=20.0),
            TestigramPoint(complexity_band="16-20", test_type="unit", detection_threshold=25.0),
            TestigramPoint(complexity_band=">20", test_type="unit", detection_threshold=30.0),
        ]
        result = TestigramResult(points=points)
        assert result.pta_unit == pytest.approx(22.5, abs=0.1)

    def test_empty_result(self):
        result = TestigramResult()
        assert result.pta_unit == 0.0
        assert result.shape == ""


class TestSRTResult:
    """Test SRTResult dataclass."""

    def test_creation(self):
        result = SRTResult(
            srt_value=0.4,
            has_rollover=False,
            pta_value=22.5,
            is_consistent=True,
        )
        assert result.srt_value == 0.4
        assert result.is_consistent is True

    def test_timestamp_auto_set(self):
        result = SRTResult()
        assert result.timestamp != ""


class TestCompanogramResult:
    """Test CompanogramResult dataclass."""

    def test_creation(self):
        result = CompanogramResult(
            peak_type="As",
            tolerance_width=0.8,
            rigidity_score=1.25,
        )
        assert result.peak_type == "As"

    def test_broken_result(self):
        result = CompanogramResult(peak_type="B")
        assert result.tolerance_width == 0.0


class TestFlakegramResult:
    """Test FlakegramResult dataclass."""

    def test_overall_alpha_computed(self):
        modules = [
            FlakegramModuleResult(module_name="a", growth_alpha=0.8, health_status="healthy"),
            FlakegramModuleResult(module_name="b", growth_alpha=1.2, health_status="healthy"),
        ]
        result = FlakegramResult(modules=modules)
        assert result.overall_alpha == pytest.approx(1.0, abs=0.01)
        assert result.overall_health == "healthy"

    def test_fragile_health(self):
        modules = [
            FlakegramModuleResult(module_name="a", growth_alpha=2.0, health_status="fragile"),
        ]
        result = FlakegramResult(modules=modules)
        assert result.overall_health == "fragile"

    def test_insensitive_health(self):
        modules = [
            FlakegramModuleResult(module_name="a", growth_alpha=0.3, health_status="insensitive"),
        ]
        result = FlakegramResult(modules=modules)
        assert result.overall_health == "insensitive"


class TestConductionResult:
    """Test ConductionResult dataclass."""

    def test_creation(self):
        stages = [
            ConductionStage(name="Wave_I", stage_type="unit", latency_ms=5.0,
                           assertion_count=10, code_covered_pct=80.0),
            ConductionStage(name="Wave_V", stage_type="integration", latency_ms=45.0,
                           assertion_count=5, code_covered_pct=50.0),
        ]
        result = ConductionResult(stages=stages, interstage_latencies=[40.0],
                                  vi_ratio=0.5, bottleneck_stage="Wave_V")
        assert len(result.stages) == 2
        assert result.vi_ratio == 0.5


class TestIsolationResult:
    """Test IsolationResult dataclass."""

    def test_creation(self):
        result = IsolationResult(
            dilemmas=["a|b"],
            overmocked_modules=["a"],
            undermasked_modules=[],
        )
        assert len(result.dilemmas) == 1
        assert len(result.overmocked_modules) == 1


class TestFullDiagnostic:
    """Test FullDiagnostic dataclass."""

    def test_creation(self):
        diag = FullDiagnostic(project_root="/tmp/test")
        assert diag.testigram is None
        assert diag.srt is None

    def test_timestamp(self):
        diag = FullDiagnostic()
        assert diag.timestamp != ""

    def test_with_results(self):
        diag = FullDiagnostic(
            project_root="/tmp/test",
            testigram=TestigramResult(shape="sloping"),
            srt=SRTResult(srt_value=0.5),
        )
        assert diag.testigram is not None
        assert diag.testigram.shape == "sloping"
