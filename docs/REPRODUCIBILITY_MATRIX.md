# Reproducing the CIKM results

Run these commands from the repository root. The scripts for Tables 2 and 3
use the Python standard library. The examples and adapter commands use the
[installed package](../README.md#quickstart).

```bash
python tools/build_paper_tables.py --output-dir runs/paper_tables
python tools/verify_reproducibility_matrix.py
```

The first command writes `table2_musical_diagnostic.csv` and
`table3_probe_calibration.csv`. The second rebuilds both from the released
summaries in a temporary directory and compares every row with the checked-in
CSV files.

| Paper result | What you can check | Released evidence |
| --- | --- | --- |
| Table 1, artifact catalog | Inspect the item counts, seeds, and provenance of each row. | [Evidence catalog](reproducibility/table1_evidence_catalog.csv) |
| Table 2, Musical Instruments | Rebuild the same-catalog comparison from metric summaries and run manifests. The GRID-style capacity row has 18,482 items sharing a full code out of 23,742 (D2 = 0.778452). The paper prints 0.779. | [Table 2](reproducibility/table2_musical_diagnostic.csv) · [Source summaries](reproducibility/sources/) |
| Table 3, mechanism probes | Rebuild the aliasing, capacity, and variable-depth comparisons from their paired summaries. | [Table 3](reproducibility/table3_probe_calibration.csv) |
| LETTER and LC-Rec | Run D1–D5 after obtaining the official Instruments files. | [Commands and downloads](VALIDATED_ADAPTERS.md) · [Recorded results](reproducibility/official_adapter_metrics_snapshot.csv) |
| RQ-min | Inspect the reference configuration and recorded diagnostic values. | [Reference snapshot](reproducibility/rqmin_reference_snapshot.csv) |
| D3, fixed-reranker, portability, and churn checks | Inspect the published summaries. Repeating these runs requires the original mappings and histories. | [Extension results](reproducibility/extension_checks_snapshot.csv) |

## Check the installation

```bash
python tools/verify_package.py
```

This runs the toy diagnostic, the 12-item quickstart, table reconstruction, and
the unit tests. Inputs, commands, outputs, and data requirements are also
listed in the [machine-readable matrix](reproducibility_matrix.csv).
