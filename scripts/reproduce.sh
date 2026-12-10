#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 1 ]]; then
  echo "Usage: bash scripts/reproduce.sh /path/to/2026_IPIN_Competition_Track03.zip" >&2
  exit 2
fi
root="$(cd "$(dirname "$0")/.." && pwd)"
archive="$(realpath "$1")"
expected="f5b73f97064360b8498c1f651685bab2f46fcb95763c7fc2ebb2fc4986c0300d"
actual="$(sha256sum "$archive" | cut -d ' ' -f1)"
if [[ "$actual" != "$expected" ]]; then
  echo "Dataset checksum mismatch: $actual" >&2
  exit 1
fi
cd "$root"
mkdir -p outputs
run="$(mktemp -d "$root/outputs/reproduction-XXXXXX")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -c 'import sys,numpy,pandas,scipy,pyproj; print(sys.version); print("numpy",numpy.__version__,"pandas",pandas.__version__,"scipy",scipy.__version__,"pyproj",pyproj.__version__)' | tee "$run/environment.txt"
echo "$actual  $archive" > "$run/dataset.sha256"
sha256sum src/comap_fusion.py > "$run/source.sha256"
for trial in 01 02 03 04; do
  python -u src/comap_fusion.py "$archive" --stage prepare --trial "$trial" --cache "$run/cache" --output "$run/outputs" | tee -a "$run/prepare.log"
done
python -u src/comap_fusion.py "$archive" --stage replay --cache "$run/cache" --output "$run/outputs" | tee "$run/replay.log"
python tests/regression.py --actual "$run/outputs/fusion_metrics.csv" | tee "$run/regression.log"
echo "Reproduction complete: $run"
