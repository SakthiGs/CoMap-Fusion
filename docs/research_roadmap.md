# CoMap-Fusion research roadmap

**Status:** proposed v2.0 research program. v1.0 remains the frozen, verified baseline. All targets and candidate methods below are hypotheses to evaluate, not completed work or publication claims.

## Research question

Can confidence-adaptive, map-constrained fusion maintain useful indoor position and floor estimates during intermittent or missing absolute radio observations, without sacrificing nominal accuracy, while producing reliable uncertainty estimates?

CoMap-Fusion v1.0 integrates established algorithms; simply adding another classical filter is not sufficient evidence of novelty. The central objective is to demonstrate an independently validated reduction in outage drift and better calibrated localization confidence.

## Baseline and candidate development targets

| Metric | Measured v1.0 | Aspirational v2.0 target |
|---|---:|---:|
| Combined P75, natural replay (148 references) | 6.601 m | 3–4 m |
| Floor accuracy, natural replay | 92.57% | >97% |
| Combined P75, imposed blackout (76 matched references) | 58.702 m | <20 m under the same mask protocol |

These are stretch goals for comparable experiments, not acceptance thresholds, predictions or independent results. Measure improvement against both v1.0 and strong baselines; preserve the full distribution, coverage and operating-mode diagnostics. Historical same-development-split gains over inverse-variance fusion are negligible (0.014 m P75). Blackout reduction of 30.06% is relative to the weak but interpretable hold-last-fix control, not a strong dead-reckoning baseline.

## Work packages

| ID | Research task | Expected evidence |
|---|---|---|
| R01 | Freeze v1.0 and audit split/labels; define primary metrics, comparator and tuning budget before changes | Versioned parameters, dataset hashes, baseline run manifest; official scoring protocol or genuinely independent test set |
| R02 | Reconstruct fair executable classical comparators, e.g. WKNN, inverse-variance fusion, EKF/UKF, PDR+barometer and map/magnetic variants | Same inputs, prior information, masks and tuning budget; reproducible comparisons |
| R03 | Characterize failures by sensor, duration, route, floor and time since last accepted fix | Sensor availability, coverage, error-vs-outage-duration, drift and recovery curves |
| R04 | Develop candidate confidence-adaptive weighting and drift-aware PDR; investigate graph-constrained correction | Separate implementation from frozen baseline; causal inputs; controlled component ablations |
| R05 | Calibrate positional uncertainty and abstention; evaluate confidence/error, coverage/radius and precision/availability trade-offs | Reliability plots and calibration on separate data; empirical interval coverage, radius and failure rates |
| R06 | Evaluate independent trajectories and a second building/device if available; profile full pipeline | Independent train/tune/test protocol, route-level paired effects and uncertainty, measured latency/memory, complete failure reporting |
| R07 | Consolidate paper and reproducibility package | Method equations, related work, artifact versions, benchmark and ablation tables, limitations, citation and documentation |

## Evaluation protocol

1. Preserve the existing source, configuration, aggregate statistics and archived baseline commit. Do not silently overwrite v1.0 results.
2. Use training-only radio, magnetic and navigation maps. Separate model selection from final test evaluation; do not score or tune against the held-out labels until the protocol is frozen. If scoring labels are not accessible, document the official evaluation route or select a suitable independent benchmark.
3. For each experiment, record dataset/version/hash, train/tune/test identifiers, software revision, environment, seed(s), feature windows, tuning budget, mask definition and ground-truth alignment. Exclude data derived from test labels from model construction and calibration.
4. Compare per-modality loss (Wi-Fi/BLE/GNSS), joint radio loss, and natural intermittency. Match reference waypoints and initial conditions between methods. Separately report 10, 30, 60, 120 and 300 s outage windows where possible; distinguish synthetic processed-observation dropout from raw packet loss and actual physical outages. Avoid treating overlapping windows as independent samples.
5. Report combined P50/P75/P90/P95, horizontal RMSE, horizontal within 2/5 m, floor accuracy, availability, error growth with outage duration, recovery time, calibrated uncertainty coverage/radius, and actual end-to-end compute cost.
6. Assess generalization with independent routes and devices/buildings. Report paired uncertainty at route or recording level with adequate independent sample counts; do not bootstrap dense replay ticks as independent measurements.
7. Perform incremental and leave-one-component-out ablations (adaptive weighting, calibration, pressure, map and magnetic correction). Compare to strong recent methods if feasible under aligned inputs/data splits. Report negative or inconclusive results and distinguish study limitations.

## Publication readiness

A research paper should establish a specific contribution beyond composing known methods, avoid cross-split state-of-the-art claims, and provide robust independent evidence. A Q1 journal submission can be considered only after the new results and related-work review support that case. No journal submission or acceptance is claimed.

## References and starting points

- [Frozen v1.0 implementation and README](../README.md)
- [Architecture](architecture.md), [dataset inventory](dataset.md), [reproduction guide](reproduction.md), [provenance](provenance.md)
- [Development benchmark and blackout analysis](../results/README.md)
- [IPIN 2026 Track 3](https://zenodo.org/records/23037701)
- Bahl and Padmanabhan, RADAR, IEEE INFOCOM 2000, [DOI](https://doi.org/10.1109/INFCOM.2000.832252).
- Davidson and Piché, survey of smartphone indoor positioning, IEEE Communications Surveys & Tutorials 2017, [DOI](https://doi.org/10.1109/COMST.2016.2637663).
- Kuang et al., indoor positioning based on pedestrian dead reckoning and magnetic field matching for smartphones, Sensors (2018). Verify and expand recent related work before submission.
