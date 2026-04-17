# Acumen — Audiological Diagnostics for Test Suite Hearing Acuity

**Is your test suite deaf and you don't know it?**

Acumen applies clinical audiology — the science of measuring hearing — to test suite diagnostics. It produces a **Testigram** (audiogram analog) showing your test suite's "hearing" profile, plus five additional diagnostic instruments that reveal pathologies no coverage tool or mutation scorer can detect.

## Why Acumen?

Coverage says 90%. Pass rate says 98%. But:

- **Frequency-specific deafness**: Your suite may be completely "deaf" to bugs in high-complexity code — like someone who hears low frequencies but not high ones.
- **Environment dependency**: Integration tests that pass with full mocking may fail in production — like hearing words in a quiet room but not in noise.
- **Self-noise drowning signal**: 30% flakiness means your fault detection signal is buried in noise — like measuring hearing with tinnitus.
- **Isolation pathologies**: Over-isolated (mocked into meaninglessness) or under-isolated (shared state contamination) — too much masking or crosstalk.
- **Chain conduction loss**: Signal degrades through test chain stages — like neural conduction loss along the auditory pathway.

## Six Diagnostic Instruments

### 1. Testigram (Pure-Tone Audiometry)
Plots test detection threshold across cyclomatic complexity bands. Reveals the "audiogram shape" — sloping (deaf at high complexity), notched (one blind spot), or flat (uniform detection). Generates PTA (Pure-Tone Average) for unit and integration tests.

### 2. SRT — Speech Reception Test (Integration Effectiveness)
Measures the minimum environment fidelity at which 50% of integration tests pass. Detects **roll-over** — pathological finding where tests only pass in *simplified* environments (a race-condition time bomb). Cross-validates against Testigram PTA.

### 3. Companogram (Tympanometry → Config Compliance)
Sweeps configuration parameters and plots test pass rate. Classifies into four types:
- **Type As** (narrow peak) → over-rigid, brittle on config drift
- **Type Ad** (wide peak) → over-compliant, no real assertions  
- **Type B** (no peak) → broken, always fails
- **Type C** (off-center peak) → config drift, passes in CI not prod

### 4. Flakegram (Otoacoustic Emissions → Test Self-Noise)
Spectral analysis of test pass/fail time series. Computes fault-detection SNR against flakiness background. The **growth function α** distinguishes healthy (linear response), insensitive (compresses faults), and fragile (over-amplifies) tests.

### 5. Conduction Study (ABR → Test Chain Latency)
Traces test chain stages (unit → service → integration) measuring inter-stage latency and signal preservation. **Fsp** metric detects non-deterministic stages. **V/I ratio** reveals signal loss or redundant amplification.

### 6. Isolation Audiometry (Masking → Test Isolation)
Quantifies the isolation sweet spot between undermocking and overmocking. The **plateau method** systematically sweeps isolation levels to find correct test behavior. Detects **isolation dilemmas** — modules that fundamentally can't be tested independently.

## Installation

```bash
pip install acumen
```

Or from source:

```bash
git clone https://github.com/mojomast/acumenussy.git
cd acumenussy
pip install -e .
```

## Usage

```bash
# Generate audiogram of test sensitivity
acumen testigram /path/to/project

# Measure integration SRT + roll-over detection
acumen srt /path/to/project

# Config perturbation compliance profile
acumen companogram /path/to/project

# Self-noise spectral analysis + SNR
acumen flakegram /path/to/project

# Test chain latency study
acumen conduction /path/to/project

# Isolation effectiveness + plateau sweep
acumen isolation /path/to/module

# Complete audiological workup (all instruments)
acumen full-diagnostic /path/to/project
```

### JSON Output

All commands support `--json` for machine-readable output:

```bash
acumen testigram /path/to/project --json
```

### Storage

Results are stored in `.acumen/` within the project directory as SQLite databases, enabling historical trend analysis across runs.

## Architecture

```
acumen/
├── models.py          # Data models (TestigramPoint, SRTResult, CompanogramProfile, etc.)
├── scanner.py         # Project scanner — discovers test files, modules, complexity
├── utils.py           # Shared utilities (complexity bands, thresholds, etc.)
├── testigram.py       # Testigram (Pure-Tone Audiometry) analyzer
├── srt.py             # Speech Reception Test analyzer
├── companogram.py     # Companogram (Tympanometry) analyzer
├── flakegram.py       # Flakegram (Otoacoustic Emissions) analyzer
├── conduction.py      # Conduction Study (ABR) analyzer
├── isolation.py       # Isolation Audiometry (Masking) analyzer
├── storage.py         # SQLite storage for historical data
└── cli.py             # CLI interface with argparse
```

## Key Metrics

| Instrument | Key Metric | Interpretation |
|-----------|-----------|----------------|
| Testigram | PTA (Pure-Tone Average) | Lower = better detection across complexity bands |
| Testigram | Shape (flat/sloping/notched) | Where the suite loses acuity |
| SRT | SRT value | Minimum environment fidelity for 50% pass rate |
| SRT | Roll-over | Tests that fail MORE in realistic environments |
| Companogram | Type (As/Ad/B/C) | Rigidity classification |
| Companogram | Tolerance Width | How much config drift is tolerated |
| Flakegram | SNR | Fault detection signal vs flakiness noise |
| Flakegram | Growth function α | Healthy (~1.0), insensitive (<1), fragile (>1) |
| Conduction | Fsp | Stage determinism (<2.5 = non-deterministic) |
| Conduction | V/I ratio | Signal preservation through chain |
| Isolation | Plateau region | Correct isolation range |
| Isolation | Crosstalk | Inter-module test interference |

## Dependencies

- Python 3.10+
- No external dependencies (stdlib only)

Built via automated spec tournament. Spec: `~/specs/86-acumen-audiological-test-suite-diagnostics.md`
