# Reproduction guide

## Verified run (10 December 2026)

A clean data-cache run was performed on the original IPIN archive with the exact source matching the GitHub blob of `src/comap_fusion.py`. No cached radio candidates, navigation nodes or magnetic fingerprints were reused. Preparation was executed separately for trials 01 through 04, followed by replay. This check is separate from the earlier cached-input replay.

| Verification | Observed |
|---|---|
| Git blob SHA-1 (source) | `eb555f22583b9bdfd7c6e76afeaac30fac42f439` |
| Source SHA-256 | `48e7360c072c55362d117607cf4eab04e9a28385f365857b41c4130ec36bf7cc` |
| Dataset SHA-256 | `f5b73f97064360b8498c1f651685bab2f46fcb95763c7fc2ebb2fc4986c0300d` |
| Python | 3.13.5 |
| NumPy / pandas | 2.3.5 / 2.2.3 |
| SciPy / pyproj | 1.17.0 / 3.7.2 |
| BLAS / OMP threads | 1 / 1 |
| Radio map shape | 6505 × 1291 |
| Navigation nodes / edges | 1207 / 1213 |
| Normal + blackout replay rows | 22,910 |
| Regression | PASS: 21 rows, 231 numeric values |
| Tolerance | rtol=1e-8, atol=1e-8 |
| Largest absolute numeric difference | 2.425e-8 (relative tolerance also applies) |
| Clean-run metrics CSV SHA-256 | `5fcb6fbd49c015a448733e7ba4ce123170bae43c3c033e223c4456093e031ffe` |

This verifies **raw archive to metrics**, using the existing Linux Python environment. The exact GitHub regression script was subsequently executed against the completed clean run and passed. The chart generator and its input CSV were also reconstructed from the archived metrics; execution regenerated the exact published SVG Git blob (`7c251d4ebc3bdb3ef1fe450b7d9d39530c841dc9`). The one-command shell wrapper passed syntax checking and started a second fresh-cache run, but the execution environment timed out during preparation; the equivalent staged commands below completed successfully. It does not prove installation of the pinned dependencies in a newly created virtual environment, byte-identical output across operating systems/BLAS builds, or independent final-scoring accuracy. Floating-point comparisons use a tolerance; the output CSV hash records the specific run rather than a universal requirement.

## Manual reproduction

From the repository root, with the tested package versions installed, download the original ZIP from [Zenodo](https://zenodo.org/records/23037701). Do not unzip it. Use a fresh cache path that does not already exist.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
DATASET=/absolute/path/to/2026_IPIN_Competition_Track03.zip
sha256sum "$DATASET"
RUN=$(mktemp -d)
for TRIAL in 01 02 03 04; do
  python src/comap_fusion.py "$DATASET" --stage prepare --trial "$TRIAL" \
    --cache "$RUN/cache" --output "$RUN/outputs"
done
python src/comap_fusion.py "$DATASET" --stage replay \
  --cache "$RUN/cache" --output "$RUN/outputs"
python tests/regression.py --actual "$RUN/outputs/fusion_metrics.csv"
```

Or use `bash scripts/reproduce.sh "$DATASET"`, which creates a clean run directory and writes environment, dataset and source hashes and logs.

Expected output files: `fusion_metrics.csv`, `fusion_predictions.csv`, `fusion_diagnostics.csv`, `replay.csv.gz`, `timing.csv`. The latter reports replay-loop time, not end-to-end latency. Cache files are locally generated pickle files; never load untrusted pickles. Do not redistribute raw or coordinate-derived data without checking the dataset terms.

## Benchmark provenance

[Classical benchmark CSV](../results/classical_benchmarks.csv) records the method configuration and experiment identifier for each historical baseline. The chart is regenerated from this table; `python scripts/render_benchmark.py`. E005/E006/E010 baselines and E011 CoMap-Fusion use the same development references; the separate classical baseline source is intentionally excluded from this release. Thus **CoMap-Fusion's own metrics are end-to-end reproducible**, whereas the baseline comparison is documented from archived runs but cannot all be independently rerun from this repository alone. Official IPIN competition scores use a different split.

The published E011 metrics were reconciled with the original archive: Trial 03 under the imposed-blackout full-recording scenario had two incorrectly transcribed distance-threshold rates. They are restored to archived values (within 2 m: 4/51; within 5 m: 11/51). No model, source code, P75, RMSE or floor-accuracy values were changed.
