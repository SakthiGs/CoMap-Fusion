# CoMap-Fusion v1.0

**Confidence-aware map-guided multisensor fusion for resilient indoor localization.**

Classical CPU-based localization prototype, frozen E011 RC1 (formerly RadioFusion v1.0). Source-only release: no separate experimental baseline implementations or datasets.

![Development benchmark](results/benchmark.svg)

| Development KPI | Result |
|---|---:|
| Combined P75 | 6.601 m |
| Combined P50 | 4.618 m |
| Combined P95 | 22.895 m |
| Horizontal RMSE | 8.685 m |
| Floor accuracy | 92.57% |
| Output rate | 2 Hz |
| Imposed-outage P75 | 58.702 m |

## Repository guide

- [Architecture and mathematical formulation](docs/architecture.md)
- [Dataset analysis](docs/dataset.md) and [sensor counts](docs/dataset_sensor_counts.csv)
- [Full evaluation and benchmark results](results/README.md) and [aggregate metrics](results/metrics.csv)
- [Frozen engine and preprocessing](src/comap_fusion.py)
- [Regression test](tests/regression.py) and [provenance](docs/provenance.md)

## Reproduce

Download the original [IPIN 2026 Track 3 archive](https://zenodo.org/records/23037701) separately. Python 3.10+:

```sh
python -m pip install -r requirements.txt
python src/comap_fusion.py /path/to/2026_IPIN_Competition_Track03.zip --stage prepare
python src/comap_fusion.py /path/to/2026_IPIN_Competition_Track03.zip --stage replay
python tests/regression.py
```

Preparation builds local caches; it may be CPU/memory intensive. Optional `--trial 01` (or 02–04) during preparation stages candidate generation one trial at a time. Replay reads all four prepared caches. Never load untrusted pickle files. Outputs and caches are gitignored.

## Limitations

Research replay, not production streaming. Development repeatedly tuned; final scoring held out. Combined error = horizontal local tangent distance + 15 m per floor difference, Hazen percentiles. Outage masks operate on cached features, windows overlap, and fallback needs a prior fix. Horizontal radio-free errors remain large. Map confidence is heuristic, not calibrated. WKNN, inverse-variance fusion, PDR and DTW are established methods; novelty of the integration is not claimed. Source is repackaged from frozen RC1; original checksum is documented in [provenance](docs/provenance.md). Cached-input replay regression verified; clean raw-to-cache reproduction not independently verified in this publication step.
