"""Data models for acumen audiological diagnostics."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


# ---------------------------------------------------------------------------
# Complexity band definitions
# ---------------------------------------------------------------------------

COMPLEXITY_BANDS = [
    ("1-5", 1, 5),
    ("6-10", 6, 10),
    ("11-15", 11, 15),
    ("16-20", 16, 20),
    (">20", 21, None),
]


def band_for_complexity(cc: int) -> str:
    """Return the complexity-band label for a given cyclomatic complexity value."""
    for label, lo, hi in COMPLEXITY_BANDS:
        if hi is None:
            if cc >= lo:
                return label
        elif lo <= cc <= hi:
            return label
    return "1-5"


# ---------------------------------------------------------------------------
# Scanner models
# ---------------------------------------------------------------------------

@dataclass
class FunctionInfo:
    """Information about a single function / method."""
    name: str
    filepath: str
    lineno: int
    cyclomatic_complexity: int
    complexity_band: str = ""
    is_test: bool = False
    test_type: str = ""  # "unit" | "integration" | ""

    def __post_init__(self) -> None:
        if not self.complexity_band:
            self.complexity_band = band_for_complexity(self.cyclomatic_complexity)


@dataclass
class ModuleInfo:
    """Aggregated information about a Python module."""
    filepath: str
    functions: list[FunctionInfo] = field(default_factory=list)
    avg_complexity: float = 0.0

    def __post_init__(self) -> None:
        if self.functions and not self.avg_complexity:
            self.avg_complexity = sum(f.cyclomatic_complexity for f in self.functions) / len(
                self.functions
            )


@dataclass
class ProjectScan:
    """Full scan result for a project."""
    root: str
    source_modules: list[ModuleInfo] = field(default_factory=list)
    test_modules: list[ModuleInfo] = field(default_factory=list)
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Testigram (Pure-Tone Audiometry) models
# ---------------------------------------------------------------------------

@dataclass
class TestigramPoint:
    """A single point on the Testigram (audiogram)."""
    __test__ = False
    complexity_band: str
    test_type: str  # "unit" | "integration"
    detection_threshold: float  # lower is better


@dataclass
class TestigramResult:
    """Complete Testigram result for a project."""
    __test__ = False
    points: list[TestigramPoint] = field(default_factory=list)
    pta_unit: float = 0.0
    pta_integration: float = 0.0
    shape: str = ""  # "flat" | "sloping" | "notched"
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()
        if self.points and not self.pta_unit:
            self._compute_pta()

    def _compute_pta(self) -> None:
        core_bands = ["6-10", "11-15", "16-20", ">20"]
        unit_thresholds = [
            p.detection_threshold
            for p in self.points
            if p.test_type == "unit" and p.complexity_band in core_bands
        ]
        int_thresholds = [
            p.detection_threshold
            for p in self.points
            if p.test_type == "integration" and p.complexity_band in core_bands
        ]
        if unit_thresholds:
            self.pta_unit = sum(unit_thresholds) / len(unit_thresholds)
        if int_thresholds:
            self.pta_integration = sum(int_thresholds) / len(int_thresholds)


# ---------------------------------------------------------------------------
# SRT (Speech Reception Test) models
# ---------------------------------------------------------------------------

@dataclass
class SRTCandidate:
    """A single fidelity-level test result."""
    environment_fidelity: float
    pass_rate: float


@dataclass
class SRTResult:
    """Speech Reception Test result."""
    srt_value: float = 0.0
    candidates: list[SRTCandidate] = field(default_factory=list)
    has_rollover: bool = False
    rollover_point: Optional[float] = None
    word_recognition_scores: list[float] = field(default_factory=list)
    pta_value: float = 0.0
    agreement_delta: float = 0.0
    is_consistent: bool = True
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Companogram (Tympanometry) models
# ---------------------------------------------------------------------------

@dataclass
class CompanogramPoint:
    """A single point on the Companogram curve."""
    config_value: float
    pass_rate: float


@dataclass
class CompanogramResult:
    """Complete Companogram result."""
    points: list[CompanogramPoint] = field(default_factory=list)
    peak_type: str = ""  # "As" | "Ad" | "B" | "C"
    tolerance_width: float = 0.0
    rigidity_score: float = 0.0
    peak_location: float = 0.0
    peak_pass_rate: float = 0.0
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Flakegram (Otoacoustic Emissions) models
# ---------------------------------------------------------------------------

@dataclass
class FlakegramModuleResult:
    """Flakegram result for a single module."""
    module_name: str
    soae_index: float = 0.0
    soae_present: bool = False
    snr_value: float = 0.0
    growth_alpha: float = 0.0
    health_status: str = ""  # "healthy" | "insensitive" | "fragile"


@dataclass
class FlakegramResult:
    """Complete Flakegram (self-noise analysis) result."""
    modules: list[FlakegramModuleResult] = field(default_factory=list)
    overall_alpha: float = 0.0
    overall_health: str = ""
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()
        if self.modules and not self.overall_alpha:
            self.overall_alpha = sum(m.growth_alpha for m in self.modules) / len(self.modules)
            self._classify_health()

    def _classify_health(self) -> None:
        a = self.overall_alpha
        if a < 0.5:
            self.overall_health = "insensitive"
        elif a > 1.5:
            self.overall_health = "fragile"
        else:
            self.overall_health = "healthy"


# ---------------------------------------------------------------------------
# Conduction Study (ABR) models
# ---------------------------------------------------------------------------

@dataclass
class ConductionStage:
    """A single stage in the test chain."""
    name: str
    stage_type: str  # "unit" | "service" | "integration"
    latency_ms: float
    assertion_count: int
    code_covered_pct: float


@dataclass
class ConductionResult:
    """Complete conduction study result."""
    stages: list[ConductionStage] = field(default_factory=list)
    interstage_latencies: list[float] = field(default_factory=list)
    fsp_values: dict[str, float] = field(default_factory=dict)
    vi_ratio: float = 0.0
    bottleneck_stage: Optional[str] = None
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Isolation Audiometry models
# ---------------------------------------------------------------------------

@dataclass
class IsolationSweepPoint:
    """A single point in the isolation plateau sweep."""
    isolation_level: int
    pass_rate: float
    assertion_count: int
    code_covered_pct: float


@dataclass
class IsolationModuleResult:
    """Isolation result for a single module pair."""
    module_a: str
    module_b: str
    crosstalk: float = 0.0
    attenuation: float = 0.0
    plateau_range: tuple[int, int] = (0, 0)
    is_overmocked: bool = False
    is_undermasked: bool = False
    is_dilemma: bool = False
    sweep_points: list[IsolationSweepPoint] = field(default_factory=list)


@dataclass
class IsolationResult:
    """Complete isolation audiometry result."""
    module_results: list[IsolationModuleResult] = field(default_factory=list)
    dilemmas: list[str] = field(default_factory=list)
    overmocked_modules: list[str] = field(default_factory=list)
    undermasked_modules: list[str] = field(default_factory=list)
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Full Diagnostic (complete audiological workup)
# ---------------------------------------------------------------------------

@dataclass
class FullDiagnostic:
    """Complete audiological workup combining all instruments."""
    project_root: str = ""
    testigram: Optional[TestigramResult] = None
    srt: Optional[SRTResult] = None
    companogram: Optional[CompanogramResult] = None
    flakegram: Optional[FlakegramResult] = None
    conduction: Optional[ConductionResult] = None
    isolation: Optional[IsolationResult] = None
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()
