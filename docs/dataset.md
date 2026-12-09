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

## Development reference distribution

| Floor | Waypoints | Navigation nodes | Magnetic fingerprints |
|---|---:|---:|---:|
| 2 | 28 | 127 | 724 |
| 3 | 56 | 444 | 2,140 |
| 4 | 38 | 301 | 1,912 |
| 5 | 24 | 314 | 1,575 |
| 6 | 2 | 21 | 154 |

See [sensor counts by recording](dataset_sensor_counts.csv). Counts refer to raw records, not positioning coverage or independent observations. GNSS is absent in Trial 01; raw GNSS is available in two development recordings.

## Data handling

Training-only reference positions are interpolated within same-floor segments; the learned map is not an architectural floor plan. Exact floor plans are available only on request according to the dataset README. Testing reference positions are used for evaluation, not map building. Sensor timestamps are aligned on a 0.5 s output timeline. Missing sensors are explicitly handled.

Raw logs, access-point identifiers, coordinate-level predictions, caches and model databases are not redistributed. The user must download the source archive separately.
