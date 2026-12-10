# CoMap-Fusion v1.0

**Confidence-Aware Map-Guided Multisensor Fusion for Resilient Indoor Localization**

A classical, CPU-based engineering prototype for converting noisy radio and motion measurements into indoor position and floor estimates. The system selects an absolute radio fix whenever available and falls back to step-based motion, pressure and magnetic map matching when every absolute fix disappears.

## Results at a glance

| Development KPI | Result |
|---|---:|
| Combined P50 / P75 / P95 | 4.618 / **6.601** / 22.895 m |
| Horizontal RMSE | 8.685 m |
| Floor classification | 92.57% |
| Reference waypoints | 148 |
| Normal replay updates | 11,455 |
| Normal + outage replay updates | 22,910 |
| Position output rate | 2 Hz |
| Imposed-outage P75 | 58.702 m |

**Reproducibility:** fresh-cache preparation and replay verified against all 21 archived aggregate result rows (231 numeric values). See [verification record](docs/reproduction.md).

## 1. System architecture

```mermaid
flowchart TD
    TRAIN["Offline: 72 training recordings"] --> RM["Wi-Fi / BLE fingerprint database"]
    TRAIN --> NM["Learned navigation map"]
    TRAIN --> MM["Magnetic sequence map + stride calibration"]
    RADIO["Wi-Fi RSSI · BLE RSSI · GNSS"] --> FE["Causal feature windows / 2 Hz timeline"]
    MOTION["STEP · AHRS · MAGN · PRES"] --> FE
    FE --> KNN["Wi-Fi / BLE WKNN + GNSS candidates"]
    RM --> KNN
    KNN --> GATE{"Any accepted absolute fix?"}
    GATE -->|Yes| FUSE["Inverse-variance fusion + radio floor vote"]
    FUSE --> SOFT["Confidence-weighted nearest-node correction"]
    NM --> SOFT
    GATE -->|No| INIT{"Prior accepted position?"}
    INIT -->|No| UNINIT["Uninitialized"]
    INIT -->|Yes| PDR["Calibrated step / heading PDR + pressure floor change"]
    FE --> PDR
    NM --> PDR
    PDR --> DTW["Magnetic sequence DTW correction"]
    MM --> DTW
    SOFT --> OUT["X, Y · floor · operating mode · map confidence"]
    DTW --> OUT
    OUT -. "Next 0.5 s update: re-evaluate availability" .-> GATE
    classDef proposed fill:#fff1df,stroke:#ea580c,color:#7c2d12,stroke-width:2px
    class SOFT,DTW,OUT proposed
```

- **Normal mode:** Wi-Fi and BLE weighted KNN candidates plus accepted GNSS; inverse-variance fusion, floor voting and a soft map correction. If one radio sensor disappears, the remaining accepted absolute measurements are used.
- **Fallback mode:** last accepted position, calibrated pedestrian dead reckoning from STEP and AHRS, pressure-derived floor changes, learned map correction and magnetic DTW. Radio recovery returns the system to absolute positioning.
- **Supporting features:** ACCE, GYRO, MAGU and GNSR are extracted but are not independent measurement updates in the frozen engine. Cellular positioning is not available in this dataset.

See [architecture and mathematical formulation](docs/architecture.md) and [implementation](src/comap_fusion.py). Map confidence is heuristic; it is not a calibrated probability.

## 2. Classical algorithms vs. CoMap-Fusion

![P75 comparison of 12 classical configurations and CoMap-Fusion on the same development split](results/benchmark.svg)

All methods in this chart use the **same four development recordings and 148 reference waypoints**. The orange bar is our selected architecture; green text identifies the best result. The classical baseline values are archived local implementations, not third-party published scores. The current source-only release intentionally excludes separate baseline implementations.

| Selected method | P50 (m) | P75 (m) | P90 (m) | P95 (m) | XY RMSE (m) | Floor accuracy |
|---|---:|---:|---:|---:|---:|---:|
| WKNN (Euclidean, 5s) | 5.03 | 7.31 | 12.77 | 23.62 | 12.82 | 92.57% |
| WKNN + HMM (cosine, 3s) | **4.47** | 7.45 | **11.10** | 22.03 | 10.38 | **94.59%** |
| Inverse-variance fusion | 4.52 | 6.615 | 11.86 | 23.02 | 8.692 | 92.57% |
| Adaptive EKF (1s) | 5.21 | 7.75 | 16.36 | **20.08** | 10.93 | 92.57% |
| Adaptive UKF (1s) | 5.20 | 7.82 | 15.48 | 21.75 | 10.90 | 92.57% |
| **CoMap-Fusion v1.0** | 4.62 | **6.601** | 11.82 | 22.90 | **8.685** | 92.57% |

The selected architecture has the lowest P75 and horizontal RMSE among these configurations, but its approximately 1.4 cm P75 advantage over inverse-variance fusion is not statistically established. The HMM and EKF configurations win other metrics. [Full machine-readable baseline table](results/classical_benchmarks.csv) · [Evaluation details](results/README.md).

### Published IPIN competition reference (different split)

| Team / method | Combined P75 | Evaluation split |
|---|---:|---|
| DLR | 3.30 m | Official scoring |
| BUAA-IPNav | 5.70 m | Official scoring |
| OmniLoc | 6.30 m | Official scoring |
| NUAA-FCRI | 6.80 m | Official scoring |
| THWS | 10.60 m | Official scoring |
| CoMap-Fusion v1.0 | 6.601 m | Development |

Source: [official IPIN results](https://competition.ipin-conference.org/current-competition/results). External competition results are **not a like-for-like ranking**; CoMap-Fusion has not been evaluated on the held-out scoring trials.

## 3. Dataset and evaluation

[IPIN 2026 Track 3](https://zenodo.org/records/23037701): 72 training recordings, four development recordings, two held-out scoring recordings and five floors. Training-derived maps contain 1,207 navigation nodes and 6,505 magnetic fingerprints. Accuracy is measured only at sparse ground-truth references, not all replay updates. No raw logs, cached fingerprints or coordinate-level predictions are redistributed.

[Dataset analysis](docs/dataset.md) · [Sensor counts](docs/dataset_sensor_counts.csv) · [Aggregate CoMap-Fusion metrics](results/metrics.csv).

## 4. Reproduce from a clean checkout

Tested with Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and pyproj 3.7.2 on Linux CPU. Other versions may work; the tested versions are pinned below.

```bash
git clone https://github.com/SakthiGs/CoMap-Fusion.git
cd CoMap-Fusion
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
```

Download the original ZIP from the [IPIN dataset record](https://zenodo.org/records/23037701) separately. Run:

```bash
bash scripts/reproduce.sh /absolute/path/to/2026_IPIN_Competition_Track03.zip
```

The script verifies the archive SHA-256, creates a new cache directory, builds the training-only maps and four trial caches, runs normal and blackout replay, and checks all aggregate metrics. It does not read final scoring ground truth or overwrite existing runs. Outputs remain under gitignored `outputs/`.

Expected terminal summary (rounded):

| Scenario / scope | n | P75 (m) | Horizontal RMSE (m) | Floor accuracy |
|---|---:|---:|---:|---:|
| Natural / all | 148 | 6.600826 | 8.685372 | 0.925676 |
| Imposed blackout / all | 148 | 45.212445 | 35.766994 | 0.966216 |
| Imposed blackout / outage only | 76 | 58.701917 | 49.327654 | 1.000000 |

Expected regression result: `PASS: all archived aggregate metrics reproduced (21 rows, 231 numeric values)`.

For manual commands, exact source and dataset hashes, expected output files and verification limits, see [Reproduction guide](docs/reproduction.md) and [Provenance](docs/provenance.md). The chart can be regenerated from the archived classical CSV with `python scripts/render_benchmark.py`.

## 5. Engineering limitations

Research replay, not live hardware inference. Four development recordings cover two repeated routes; the architecture was selected on these data and final scoring is held out. The combined metric is WGS84 local tangent horizontal distance plus 15 m per floor difference, with Hazen quantiles. The artificial blackout masks processed observations; fallback requires a prior fix and long radio-free horizontal errors remain large. The learned map is not an architectural floor plan. No calibrated coverage guarantee or end-to-end live latency claim is made. Established methods are used; novelty of their integration is not claimed. A clean dependency installation has not been separately tested; the raw-to-output regression was run in the stated existing environment.

Separate E012/E013 uncertainty and clustering experiments, dashboard and baseline implementations are not part of this source-only release.
