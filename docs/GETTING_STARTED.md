# CoMap-Fusion v1.0 — file-by-file guide and runbook

This is the practical starting point for anyone exploring or reproducing the frozen CoMap-Fusion indoor localization prototype. Start with the [visual presentation](CoMap_Fusion_Visual_Presentation.pdf) for a building-level walkthrough, then follow the commands below. The repository contains our integrated estimator and aggregate evidence, not the original IPIN archive or separate executable classical baseline implementations.

## 1. Repository file inventory

Every tracked file is listed below, including this guide. Links open the actual files; paths are relative to the repository root.

### Root files

| File | Purpose | Run or read? |
|---|---|---|
| [`README.md`](../README.md) | Project overview, architecture diagram, results, dataset, setup and limitations. | Read first |
| [`requirements.txt`](../requirements.txt) | Minimum dependency versions for general development. | Install only if experimenting with other versions |
| [`requirements-lock.txt`](../requirements-lock.txt) | Pinned NumPy, pandas, SciPy and pyproj versions from the verified Linux run. | Install for reproduction |
| [`LICENSE`](../LICENSE) | MIT license for the repository's original software and documentation; external data has separate terms. | Read |
| [`CITATION.cff`](../CITATION.cff) | Software author, version, title and citation metadata. Cite the dataset separately. | Read/cite |
| [`CONTRIBUTING.md`](../CONTRIBUTING.md) | Research contribution, validation, versioning and data-sharing expectations. | Read before contributing |
| [`.gitignore`](../.gitignore) | Excludes virtual environments, generated data, output directories, archives and pickle caches from Git. | Configuration |

### Implementation and executable utilities

| File | Purpose | Entry point |
|---|---|---|
| [`src/comap_fusion.py`](../src/comap_fusion.py) | The entire frozen v1.0 estimator: ZIP parsing, training-only fingerprints, sensor feature extraction, WKNN candidate estimates, map construction, reliability-weighted fusion, PDR/pressure/magnetic fallback, replay and metric generation. | `python src/comap_fusion.py --help` |
| [`scripts/reproduce.sh`](../scripts/reproduce.sh) | One-command Linux/Bash wrapper. Checks the original archive hash, creates a fresh run, prepares four trial caches, runs replay and performs regression. | `bash scripts/reproduce.sh "$DATASET"` |
| [`scripts/render_benchmark.py`](../scripts/render_benchmark.py) | Renders the comparison SVG from the archived classical-method CSV; does not execute localization. | `python scripts/render_benchmark.py` |
| [`scripts/render_floor_layout.py`](../scripts/render_floor_layout.py) | Renders the five-floor training-derived navigation graph from local `nodes.csv`, `edges.csv` and aggregate floor counts; standard library only. | `python scripts/render_floor_layout.py --cache "$RUN/cache"` |
| [`tests/regression.py`](../tests/regression.py) | Checks schema, unique scenario/method/scope rows and all numeric metrics against the archived reference CSV with `rtol=atol=1e-8`. | `python tests/regression.py --actual "$RUN/outputs/fusion_metrics.csv"` |

### Documentation and visual assets

| File | Purpose |
|---|---|
| [`docs/GETTING_STARTED.md`](GETTING_STARTED.md) | This file: inventory, setup, run commands, generated outputs and troubleshooting. |
| [`docs/CoMap_Fusion_Visual_Presentation.pdf`](CoMap_Fusion_Visual_Presentation.pdf) | Nine-slide visual introduction: dataset, radio anchoring, signal loss, fallback, recovery and results. The building illustration is conceptual. |
| [`docs/architecture.md`](architecture.md) | Sensor roles, processing flow, mathematical formulation and estimator limits. |
| [`docs/dataset.md`](dataset.md) | IPIN archive link, actual split, floors, graph size, reference counts and data-handling restrictions. |
| [`docs/dataset_sensor_counts.csv`](dataset_sensor_counts.csv) | Raw per-recording counts of radio, motion and environmental sensor records; counts are not accepted-fix coverage. |
| [`docs/floor_layout.svg`](floor_layout.svg) | Shared-scale visualization of the five-floor training-derived graph. It is not a surveyed architectural floor plan. |
| [`docs/provenance.md`](provenance.md) | Relationship to the earlier E011 RC1 implementation, source hashes and release scope. |
| [`docs/reproduction.md`](reproduction.md) | Verified clean-cache experiment, tested package versions, hashes, detailed manual workflow and limitations. |
| [`docs/research_roadmap.md`](research_roadmap.md) | Proposed v2.0 experiments, ablations, uncertainty calibration and independent evaluation; targets are not measured results. |

### Archived results

| File | Purpose |
|---|---|
| [`results/README.md`](../results/README.md) | Explains benchmark, per-floor and matched-outage results, metric definitions and external comparison limitations. |
| [`results/metrics.csv`](../results/metrics.csv) | Frozen CoMap-Fusion results used as the regression reference: 21 rows, covering natural replay, imposed blackouts, and available aggregate scopes. |
| [`results/classical_benchmarks.csv`](../results/classical_benchmarks.csv) | Thirteen archived same-development-split configurations (12 classical configurations plus CoMap-Fusion), with experiment IDs and performance metrics. |
| [`results/benchmark.svg`](../results/benchmark.svg) | Published P75 chart generated from `classical_benchmarks.csv`. |
| [`results/matched_fallback_metrics.csv`](../results/matched_fallback_metrics.csv) | Archived comparison of hold-last-fix vs. integrated fallback over 76 matched outage references. |
| [`results/external_reference.csv`](../results/external_reference.csv) | Published external competition P75 scores on the official scoring split, not directly comparable to our development scores. |

## 2. Dataset and prerequisites

- Linux CPU, Bash, Git and Python **3.13.5** (the verified environment). On Windows, a Linux/WSL environment is a possible route, not a separately validated platform.
- Obtain the original **`2026_IPIN_Competition_Track03.zip`** independently from the [IPIN 2026 Track 3 Zenodo record](https://zenodo.org/records/23037701). Do not unzip or rename internal archive paths. Observe the source data's terms and citation requirements.
- The archive contains 72 training recordings, four development recordings and two held-out scoring recordings, across floors 2–6. The four development recordings have 148 sparse reference waypoints. The two scoring recordings are excluded from this reproduction.
- Archive size: approximately 178 MB compressed and 679 MB uncompressed; allow additional working space for caches and replay outputs. Preparation is CPU-intensive and may take time; no fixed runtime is promised.

## 3. Clone and configure

Run these commands in a Linux terminal:

```bash
git clone https://github.com/SakthiGs/CoMap-Fusion.git
cd CoMap-Fusion
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python src/comap_fusion.py --help
```

The tested direct dependencies are NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and pyproj 3.7.2. The lock file does not pin every transitive dependency. A new environment installation has not been independently validated; use [the recorded environment](reproduction.md) if installation fails. The following instructions assume the environment is activated and commands run from the repository root.

## 4. Run the full experiment

Replace the example path with the ZIP's actual absolute path:

```bash
DATASET=/absolute/path/to/2026_IPIN_Competition_Track03.zip
bash scripts/reproduce.sh "$DATASET"
```

The wrapper verifies the expected SHA-256, creates a new `outputs/reproduction-XXXXXX/` directory, records environment and hashes, prepares all four development recordings, replays both scenarios, and checks archived metrics. Copy the actual run directory path from the terminal's final `Reproduction complete:` message for subsequent commands.

**Verification scope:** a fresh-cache raw-archive-to-results run using the equivalent staged commands below completed successfully. The wrapper was syntax-checked and started, but its separate run timed out during preparation in the previous verification environment. See [the reproduction record](reproduction.md).

## 5. Run each stage manually (recommended for debugging)

Use one fresh working directory and retain it throughout all commands:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
DATASET=/absolute/path/to/2026_IPIN_Competition_Track03.zip
RUN=$(mktemp -d)
printf 'Run directory: %s\n' "$RUN"

# Exit this subshell immediately if any stage fails.
(
  set -euo pipefail
  printf '%s  %s\n' \
    f5b73f97064360b8498c1f651685bab2f46fcb95763c7fc2ebb2fc4986c0300d \
    "$DATASET" | sha256sum -c -

  # Stage A: build maps and prepare each trial's sensor candidates.
  for TRIAL in 01 02 03 04; do
    python -u src/comap_fusion.py "$DATASET" --stage prepare \
      --trial "$TRIAL" --cache "$RUN/cache" --output "$RUN/outputs"
  done

  # Stage B: replay natural availability and imposed radio blackouts.
  python -u src/comap_fusion.py "$DATASET" --stage replay \
    --cache "$RUN/cache" --output "$RUN/outputs"

  # Stage C: verify the aggregate metrics.
  python tests/regression.py --actual "$RUN/outputs/fusion_metrics.csv"
)
```

`--stage prepare` can build a selected trial with `--trial 01`, `02`, `03` or `04`, reusing the maps in the same cache. `--stage replay` replays all four development trials and requires all four caches; it is not a single-trial command. Use a new run directory when changing source or dataset so stale caches cannot silently affect results. The bare Python command defaults to replay with `data/cache` and `outputs`; it will fail on a fresh checkout with no cache.

### What happens inside `src/comap_fusion.py`?

| Code area / functions | Responsibility |
|---|---|
| `parse`, `fingerprints`, `labels`, `sensors`, `features`, `age` | Read archived logs, convert coordinates, build trailing RSSI windows and align supporting features on the replay timeline. Interpolate training reference positions within same-floor segments. |
| `candidate` | Generate separate Wi-Fi (Euclidean) and BLE (cosine) WKNN candidates with floor scores, variance and quality. |
| `--stage prepare` | Construct the training radio map, navigation graph, stride samples and magnetic sequence map; store development candidates without using their reference labels for training. |
| `anchors`, `confidence_map` | Gate available absolute measurements, fuse position by inverse variance, vote on floor and apply a bounded same-floor nearest-node correction. |
| `cal`, `robust_cal`, `snap`, `dtwcost`, `magnetic_update` | Calibrate heading/stride from prior radio anchors, apply map correction, and compare magnetic sequences (DTW) during fallback. Pressure provides relative floor change. |
| Replay loop | Use normal absolute positioning when any accepted fix exists; propagate from the last accepted position when all fixes vanish; remain uninitialized until a first accepted fix. Re-evaluate availability at every 0.5 s replay update. |
| `gt`, `ev`, `q`, `metrics` | Load development reference labels for evaluation, align sparse reference timestamps, calculate horizontal and combined errors, and summarize accuracy. |

Wi-Fi, BLE and accepted GNSS are the absolute positioning sources. STEP, AHRS, pressure (PRES), magnetic magnitude (MAGN), and the learned map support fallback. Extracted ACCE, GYRO, MAGU and GNSR features are not independent measurement updates in the frozen estimator. See [architecture](architecture.md) for formulas and gating.

## 6. Understand locally generated files

These are generated from the downloaded archive; they are not shipped with Git. With the wrapper, `RUN` is the path printed on completion (set it explicitly before using the commands below). With the manual commands, `RUN` is already set.

| Location relative to `$RUN` | Contents |
|---|---|
| `cache/map.pkl` | Training radio fingerprints, reference labels and feature vocabulary. Expected map shape: 6505 × 1291. |
| `cache/TestingTrial01.pkl` through `TestingTrial04.pkl` | Per-trial half-second timeline, Wi-Fi/BLE candidates and aligned sensor features. |
| `cache/nodes.csv` | 1,207 training-derived navigation nodes (local position and floor). |
| `cache/edges.csv` | 1,213 candidate graph edges (node-index pairs). |
| `cache/training_stride.csv` | Training-derived step-length samples. |
| `cache/magnetic_map.pkl` | Training magnetic fingerprints, sequences and heading offsets. |
| `outputs/fusion_metrics.csv` | Aggregate results; compare this file against the archived `results/metrics.csv`. |
| `outputs/fusion_predictions.csv` | Predictions and reference-aligned pointwise errors at sparse development waypoints. |
| `outputs/fusion_diagnostics.csv` | Counts of updates, missing absolute fixes, fallback updates and outage episodes per trial/scenario. |
| `outputs/replay.csv.gz` | 2 Hz estimated X/Y, floor, mode and map confidence; 22,910 combined natural/blackout replay updates. |
| `outputs/timing.csv` | Measured replay-loop time and estimate availability; not raw-sensor or end-to-end live device latency. |
| `environment.txt`, `dataset.sha256`, `source.sha256` | Environment and input/source hashes recorded by the Bash wrapper. |
| `prepare.log`, `replay.log`, `regression.log` | Wrapper stage logs for auditing and debugging. |

**Data safety:** the cache contains trusted local pickle files; never deserialize untrusted pickle files. Raw logs, identifiers, full predictions, reference coordinates and cached maps should remain local. Do not commit generated files even if Git does not ignore a newly chosen path.

## 7. Expected results and interpretation

| Scenario / scope | References | Combined P75 | Horizontal RMSE | Floor accuracy |
|---|---:|---:|---:|---:|
| Natural / all | 148 | 6.600826 m | 8.685372 m | 92.57% |
| Imposed blackout / all | 148 | 45.212445 m | 35.766994 m | 96.62% |
| Imposed blackout / outage only | 76 | 58.701917 m | 49.327654 m | 100.00% |

Expected regression message:

```text
PASS: all archived aggregate metrics reproduced (21 rows, 231 numeric values)
```

Combined P75 is the 75th percentile of horizontal distance plus a 15 m penalty per floor difference (Hazen quantile). This is not a percentage accuracy. Only 148 sparse reference waypoints are evaluated; the 22,910 replay updates are not 22,910 independent accuracy measurements. Natural and blackout results overlap in their reference set. The matched archived fallback comparison reports a 30.06% lower combined P75 than hold-last-fix during imposed outages, but 58.70 m still represents substantial absolute error.

The regression reruns our frozen estimator, not the archived separate WKNN/HMM/EKF/UKF or hold-last-fix experiments, nor the official competition scoring trials. The 0.014 m nominal P75 advantage over inverse-variance fusion is not statistically established. No room-level accuracy in long outages or calibrated uncertainty guarantee is claimed.

## 8. Regenerate the visuals

From the repository root (no original ZIP required for the benchmark SVG):

```bash
python scripts/render_benchmark.py
```

This overwrites `results/benchmark.svg` using the archived CSV. To generate the floor layout from a successfully prepared run without replacing the checked-in figure:

```bash
python scripts/render_floor_layout.py --cache "$RUN/cache" \
  --output "$RUN/floor_layout.svg"
```

The floor renderer defaults to archived `results/metrics.csv` for reference counts and `docs/floor_layout.svg` for output if `--output` is omitted. Review the generated graphics in a browser. The nine-slide PDF is a static presentation artifact and need not be recreated to reproduce the estimator.

## 9. Troubleshooting

| Symptom | Check |
|---|---|
| Dataset checksum mismatch, wrong split, or ZIP error | Download the exact Track 3 archive linked above; confirm SHA-256 and leave the internal ZIP layout intact. |
| Import error | Activate `.venv`; verify `python --version` and `python -m pip show numpy pandas scipy pyproj`. Use the pinned versions for reproduction. |
| `FileNotFoundError` during replay | Prepare all four trials using the same cache directory first. Check that the generated map and trial files exist. |
| Slow preparation | Allow the CPU-intensive ZIP parsing and radio search to finish; use the staged commands and inspect logs. Do not treat preparation time as replay latency. |
| Regression failure | Check dataset/source hashes, package versions, fresh cache, scenario and output path. Do not change archived metrics to make the test pass. |
| Cannot regenerate the floor graph | Check `nodes.csv` and `edges.csv` in the prepared cache, and the archived metrics file with floor scopes. |

For additional details, see [reproduction](reproduction.md), [dataset inventory](dataset.md), [architecture](architecture.md), [results](../results/README.md) and [contributing](../CONTRIBUTING.md). Future research should preserve the v1.0 source and archived reference results, as defined in the [research roadmap](research_roadmap.md).
