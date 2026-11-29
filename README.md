# SIDInspector

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/downloads/)

SIDInspector checks exported item-to-semantic-ID mappings before you train or
evaluate a downstream generator. Use it to find collisions, check which
prefixes preserve item neighborhoods, and see how unique codes are distributed
across popular and rare items.

[ACM paper](https://doi.org/10.1145/3799682.3840174) |
[arXiv preprint](https://arxiv.org/abs/2606.10375) |
[Project page](https://jdding.github.io/sidinspector) |
[CIKM 2026 Resource Track](https://cikm2026.diag.uniroma1.it/resource-papers/) |
[Release v1.0.1](https://github.com/jdding/sidinspector/tree/sidinspector-cikm2026-resource-v1.0.1)

## Quickstart

The demo runs on CPU with Python 3.9 or later. On macOS or Linux, install it
in a virtual environment and run the bundled example.

```bash
git clone https://github.com/jdding/sidinspector.git
cd sidinspector
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python examples/run_quickstart.py
```

On the 12-item music example, two items share a full code (D2 = 0.167).
Open `runs/quickstart/preflight_summary.json` to check item coverage and
`runs/quickstart/diagnostics/` for the D1–D5 reports. The
[notebook](examples/quickstart.ipynb) walks through the same example.
The [CIKM artifact tag](https://github.com/jdding/sidinspector/tree/sidinspector-cikm2026-resource-v1.0.1)
preserves the paper's original code and instructions.

## Key findings

On the same catalog of 23,742 Musical Instruments items, a larger GRID-style
budget reduced aliasing and ReSID/GAOQ had no full-code collisions. The
category-prefix control scored highest on neighborhood alignment (D3).

| Artifact | Unique SIDs | D2 full-code aliasing | D3 level-1 neighborhood alignment |
| --- | ---: | ---: | ---: |
| GRID-style feature-text (seed 42, widths 64/64/64) | 3,749 | 0.977 | 0.055 |
| GRID-style capacity (budget 32/1280/1280) | 9,874 | 0.779 | 0.080 |
| ReSID/GAOQ | 23,742 | 0.000 | 0.154 |
| Category-prefix control | 23,742 | 0.000 | 0.447 |

For the GRID-style capacity row, Table 2 prints D2 as 0.779. The released
counts give 18,482 / 23,742 = 0.778452.
[Table 2 data](docs/reproducibility/table2_musical_diagnostic.csv) ·
[Collision counts](docs/reproducibility/sources/grid_cap_metrics/d2_collision.csv)

The GRID-style feature-text row is a controlled
export from a released residual k-means module; it does not reproduce GRID end
to end. The deterministic category-prefix row calibrates D3. Recommendation
quality requires downstream evaluation.

On the same catalog, the RQ-min reference has 17,247 unique SIDs (D2: 0.440;
D3: 0.065). On a separate Instruments index of 9,922 items, LETTER and LC-Rec
each have 9,897 unique full SIDs, with D3 of 0.109 and 0.052, respectively.

Rebuild Tables 2 and 3 from the released metric summaries and check every row
against the repository copies.

```bash
python tools/build_paper_tables.py --output-dir runs/paper_tables
python tools/verify_reproducibility_matrix.py
```

The [reproducibility matrix](docs/REPRODUCIBILITY_MATRIX.md) identifies the
inputs available for each result and the rows that require upstream data.

## Diagnostics

![SIDInspector workflow. Adapters turn GRID-style, ReSID/GAOQ, LETTER, and LC-Rec exports into one item-to-code table. A validation gate checks schema, joins, and provenance. The probe engine then writes D1–D5 reports, with optional D6 churn and a D7 trace hook.](assets/sidinspector_workflow.png)

*Workflow figure from Ding et al., CIKM 2026 ([arXiv:2606.10375](https://arxiv.org/abs/2606.10375)), reproduced under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*

| Probe | Signal | Typical next check |
| --- | --- | --- |
| D1 utilization | Per-level code use, entropy, and imbalance | Compare active codes with the intended budget. |
| D2 aliasing | Full-code and prefix collisions | Inspect duplicate groups and capacity settings. |
| D3 neighborhood alignment | Prefix recovery of co-occurrence neighborhoods | Compare same-dataset controls and candidate exposure. |
| D4 popularity allocation | Head/mid/tail allocation of unique SIDs | Check whether tail items are disproportionately compressed. |
| D5 structural cost | SID depth, unique IDs, and active prefixes | Inspect fan-out and depth before choosing a decoding stack. |
| D6 churn (optional) | Refresh-to-refresh mapping stability | Trace changed items and affected prefixes. |

The workflow validates `sid_assignments`, `item_metadata`, and `interactions`
before running the probes. D7 accepts optional generator traces; the CIKM paper
does not report D7 results.

## Inspect your own mapping

Start with the five-item example below. To use your own data, point `data` at
a directory containing your item codes (`item_id,sid_0,sid_1,...`), item
metadata (`item_id`), and interactions (`user_id,item_id`). Use the same
integer item IDs across all three files. If the side tables have a `dataset`
column, pass its value to `--dataset`.

```bash
data=examples/sample_data
python examples/minimal_adapter.py \
  --input-csv "$data/sid_codes.csv" \
  --output-dir runs/my_tokenizer \
  --method my_tokenizer \
  --dataset toy

python -m sidinspector.preflight \
  --sid-assignments runs/my_tokenizer/sid_assignments.parquet \
  --item-metadata "$data/item_metadata.csv" \
  --interactions "$data/interactions.csv" \
  --run-metric-smoke

python -m sidinspector.metrics \
  --sid-assignments runs/my_tokenizer/sid_assignments.parquet \
  --item-metadata "$data/item_metadata.csv" \
  --interactions "$data/interactions.csv" \
  --output-dir runs/my_tokenizer/diagnostics
```

See the [adapter template](docs/ADAPTER_TEMPLATE.md),
[validated adapters](docs/VALIDATED_ADAPTERS.md), and
[probe interpretation guide](docs/PROBE_INTERPRETATION.md) for the full
contract and supported official artifact paths.

## Interpreting the results

- D2 measures code sharing. It cannot establish causal harm to recommendations.
- D3 depends on the dataset. Compare against controls on the same catalog.
- D5 describes structure. Measure serving latency separately.
- The fixed-reranker probe measures candidate exposure. Assess trained
  generator quality downstream.

Run the package, quickstart, table, and test checks with:

```bash
python3 tools/verify_package.py
```

The software is released under the [MIT License](LICENSE).

## Citation

```bibtex
@inproceedings{ding2026sidinspector,
  author    = {Jiandong Ding and Heng Chang and Huijie Qin and Tianying Liu},
  title     = {{SIDInspector}: A Mapping-First Diagnostic Resource for
               Semantic-ID Tokenizers},
  booktitle = {Proceedings of the 35th ACM International Conference on
               Information and Knowledge Management},
  series    = {CIKM '26},
  year      = {2026},
  address   = {New York, NY, USA},
  location  = {Rome, Italy},
  publisher = {ACM},
  doi       = {10.1145/3799682.3840174},
  url       = {https://doi.org/10.1145/3799682.3840174},
  isbn      = {979-8-4007-2539-5},
  pages     = {8890--8894},
  numpages  = {5}
}
```

GitHub's **Cite this repository** uses the same reference from
[`CITATION.cff`](CITATION.cff). The proceedings cover 7–11 November 2026 in
Rome, including the main conference on 9–11 November.
