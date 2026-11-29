# Paper Table Source Summaries

The table builder reads the metric summaries and run manifests in this
directory. See the [reproducibility matrix](../../REPRODUCIBILITY_MATRIX.md)
for the inputs to each result.
The rebuilt CSVs retain the precision of the source summaries. For the
GRID-style capacity run, the collision count gives D2 = 0.778452. The paper
prints 0.779.

Run the builder from the repository root.

```bash
python3 tools/build_paper_tables.py --output-dir runs/paper_tables
python3 tools/verify_reproducibility_matrix.py
```

The GRID-style feature-text row uses seed 42 in the paper. The source summary
also includes seeds 43 and 44. `grid_ft_manifest.json`
records a three-level width-64 budget. `grid_cap_manifest.json` records the
capacity ablation budget of 32/1280/1280.

Each rebuilt row records its input files in `source_evidence`.
