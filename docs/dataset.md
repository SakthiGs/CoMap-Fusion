# Dataset analysis

Source: [IPIN 2026 Track 3 archive](https://zenodo.org/records/23037701). The bundled README identifies data collected for IPIN 2025 in Tampere, Finland. Cite the source dataset [DOI](https://doi.org/10.5281/zenodo.17087349) and the 2026 record. Follow source license and citation conditions.

| Property | Value |
|---|---:|
| Compressed archive | 177.9 MB |
| Uncompressed archive | 679.1 MB |
| Training recordings | 72 |
| Development recordings | 4 |
| Held-out scoring recordings | 2 |
| Development reference waypoints | 148 |
| Floor IDs | 2–6 |
| Navigation nodes | 1,207 |
| Candidate edges | 1,213 |
| Magnetic fingerprints | 6,505 |
| Valid magnetic sequences | 5,968 |
| Magnetic contributing training recordings | 56 |

The older bundled README describes a two-test split; the actual archive contains four development recordings and two scoring recordings. Four development recordings represent two repeated routes, so observations are not independent. Final scoring files are not used in v1.0.

## Floor layout: training-derived navigation graph

![IPIN Track 3 floor-by-floor navigation graph, with shared local scale and counts](floor_layout.svg)

The graph contains 1,207 nodes and 1,213 candidate edges. Of those edges, 1,204 connect nodes on the same floor and 9 are candidate links between adjacent floors (three between floors 2–3, two between 3–4, three between 4–5 and one between 5–6). All panels use a common local coordinate scale and orientation; orange rings identify candidate cross-floor edge endpoints. The graph derives from training traces and quantized positions, **not an architectural floor plan**. The ground-truth positions of development waypoints are not plotted; only their counts are shown. Floor 6 is sparsely represented.

### Regenerate the floor layout

Run the [reproduction guide](reproduction.md) with the original IPIN archive to generate a clean cache containing `nodes.csv` and `edges.csv`. Then from the repository root:

```bash
python scripts/render_floor_layout.py --cache /path/to/clean/run/cache
```

The standard-library-only script regenerates `docs/floor_layout.svg` from the generated training graph and the floor-level reference counts in `results/metrics.csv`. The published SVG was verified by regenerating twice from the archived E007 navigation graph whose node CSV is byte-identical to the frozen E011 RC1 archive. No raw sensor logs, node/edge CSVs, geographic origin or test coordinates are included in Git.

## Development reference distribution

| Floor | Waypoints | Navigation nodes | Magnetic fingerprints |
|---|---:|---:|---:|
| 2 | 28 | 127 | 724 |
| 3 | 56 | 444 | 2,140 |
| 4 | 38 | 301 | 1,912 |
| 5 | 24 | 314 | 1,575 |
| 6 | 2 | 21 | 154 |

See [sensor counts by recording](dataset_sensor_counts.csv). Counts refer to raw records, not positioning coverage or independent observations. GNSS is absent in Trial 01; the raw GNSS record counts are nonzero in Trials 02–04. An accepted GNSS fix additionally depends on the estimator's validity and reported-accuracy gate.

## Data handling

Training-only reference positions are interpolated within same-floor segments; the learned map is not an architectural floor plan. Exact floor plans are available only on request according to the dataset README. Testing reference positions are used for evaluation, not map building. Sensor timestamps are aligned on a 0.5 s output timeline. Missing sensors are explicitly handled.

Raw logs, access-point identifiers, coordinate-level predictions, caches and model databases are not redistributed. The user must download the source archive separately.
