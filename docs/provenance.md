# Reproducibility and provenance

Original E011 RC1 source SHA-256: `dce934e99eeffd53a862fe8b3cdb73e6d6c15edf8db8cc82e303d6217388f6c5`

Repackaged source SHA-256: `48e7360c072c55362d117607cf4eab04e9a28385f365857b41c4130ec36bf7cc`

Repackaged source retains the selected localization algorithm and preprocessing logic but changes paths, orchestration, naming and removes control runs. Archived RC1 cached inputs were used to execute a fresh replay and reproduce all 21 aggregate result rows. The regression test compares every metric with numerical tolerance 1e-8. Raw-to-cache reproduction from an empty directory has not been independently verified in this publication step.

No final scoring ground truth or logs were opened. No new parameter tuning was performed. No external competition submission is claimed. The repo contains source and aggregate statistics, not raw logs or cached fingerprints. Original release and source dataset are separate.
