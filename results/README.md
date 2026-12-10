# CoMap-Fusion v1.0 results

## Development benchmark

All local algorithms were evaluated on the same four development recordings (148 GT waypoints). Baseline numbers come from earlier local implementations, not published scores for those algorithms.

| Method | P50 (m) | P75 (m) | P90 (m) | P95 (m) | Horizontal RMSE (m) | Floor accuracy |
|---|---:|---:|---:|---:|---:|---:|
| WKNN | 5.03 | 7.31 | 12.77 | 23.62 | 12.82 | 92.57% |
| WKNN + HMM | **4.47** | 7.45 | **11.10** | 22.03 | 10.38 | **94.59%** |
| Inverse-variance fusion | 4.52 | 6.61 | 11.86 | 23.02 | 8.69 | 92.57% |
| Adaptive EKF | 5.21 | 7.75 | 16.36 | **20.08** | 10.93 | 92.57% |
| Adaptive UKF | 5.20 | 7.82 | 15.48 | 21.75 | 10.90 | 92.57% |
| **CoMap-Fusion v1.0** | 4.62 | **6.60** | 11.82 | 22.90 | **8.69** | 92.57% |

Bold indicates best result (RMSE difference before rounding: 8.6854 vs 8.6919). The gain over inverse-variance fusion is only 0.014 m P75, not a statistically established improvement.

![Development P75 benchmark](benchmark.svg)

[Full 13-method benchmark CSV](classical_benchmarks.csv). Historical classical experiments are documented, not included as separately executable baseline code. The figure is regenerated using `python scripts/render_benchmark.py`. See [raw-to-output verification](../docs/reproduction.md) for the frozen CoMap-Fusion engine.

## Per-floor performance

| Floor | GT waypoints | Combined P75 (m) | Floor accuracy |
|---|---:|---:|---:|
| 2 | 28 | 5.89 | 96.43% |
| 3 | 56 | 6.13 | 94.64% |
| 4 | 38 | 10.41 | 84.21% |
| 5 | 24 | 7.99 | 100% |
| 6 | 2 | 20.26 | 50% |

Floor 4 is the main weakness; Floor 6 sample is too small for inference.

## Radio failure

Three imposed 300-second intervals per recording, beginning at 20%, 40% and 60% of the timeline. Intervals may overlap. Only 76 distinct development GT observations are within outages.

| Metric | Normal replay (148 GT) | Outage only (76 GT) |
|---|---:|---:|
| Combined P50 | 4.62 m | 41.39 m |
| Combined P75 | 6.60 m | 58.70 m |
| Combined P90 | 11.82 m | 78.54 m |
| Combined P95 | 22.90 m | 85.54 m |
| Horizontal RMSE | 8.69 m | 49.33 m |
| Floor accuracy | 92.57% | 100% |
| Horizontal within 5 m | 52.70% | 5.26% |
| Timing compliance | 100% | 100% |

Hold-last-fix control P75 was 83.91 m on the same outage observations; the integrated fallback reduces it by about 30%. This is graceful degradation, not room-level radio-free accuracy. Blackouts mask processed observations, not raw packets.

## External published reference (different split)

| Team | Combined P75 (m) |
|---|---:|
| DLR | 3.30 |
| BUAA-IPNav | 5.70 |
| OmniLoc | 6.30 |
| NUAA-FCRI | 6.80 |
| THWS | 10.60 |

Source: [Official IPIN competition results](https://competition.ipin-conference.org/current-competition/results). These scores are on competition scoring recordings, unlike CoMap-Fusion's development benchmark. Do not rank the local method against the official participants. Other external metrics are not available in our verified reference. See [aggregate CSV](metrics.csv) for the full local scorecard, and [external references](external_reference.csv) for published P75 values.

## Evaluation protocol

Horizontal WGS84 local tangent distance plus 15 m per floor difference; Hazen percentiles. Predictions emitted at 2 Hz; match each GT waypoint to the preceding estimate (within the 0.5 s timing requirement). No dense interpolated testing GT is used. Final scoring remains held out. Uncertainty calibration and raw-sensor end-to-end latency are pending.
