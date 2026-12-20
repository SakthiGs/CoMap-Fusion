# Contributing to CoMap-Fusion

CoMap-Fusion is a research software project. Its frozen v1.0 implementation and published aggregate results serve as a reproducible reference; development candidates should not overwrite that evidence.

## Getting started

1. Read the [README](README.md), [architecture](docs/architecture.md), [dataset analysis](docs/dataset.md), and [reproduction guide](docs/reproduction.md).
2. Download the original dataset independently using its published source and respect its terms.
3. Reproduce v1.0 and record your environment. Follow [the research roadmap](docs/research_roadmap.md) for future experiments.

## Issues and pull requests

- Open an issue describing the research question, expected behavior, method, test conditions and observed outcome before substantial changes.
- Make focused changes on a separate branch; preserve the frozen engine and archival metrics. Label new results as development or independent test based on actual provenance.
- Include commands, configuration, data/source hashes, seed(s) where applicable, aggregate metrics, regression tests and relevant ablations. If a change affects output or speed, report both any gains and regressions.
- Never commit raw sensor logs, access-point identifiers, coordinate-level predictions, locally generated pickle caches, secrets, or material you do not have permission to share.
- Cite relevant methods, dataset authors and exact software versions. Review any AI-assisted changes for correctness and disclose assistance as appropriate for research outputs.
- Contributions must be compatible with the repository MIT License. Third-party assets and data retain their own licenses.

For a reproducibility issue, provide the command, operating system, Python/dependency versions, dataset hash and sanitized error message; do not upload private sensor data.
