# Validated tokenizer adapters

For LETTER and LC-Rec, SIDInspector has checked the released Instruments index
against the associated item catalog and interaction histories. Both indices
cover 9,922 items and contain 9,897 distinct full codes. The recorded D3
level-1 scores are 0.109 for LETTER and 0.052 for LC-Rec.
[Recorded adapter metrics](reproducibility/official_adapter_metrics_snapshot.csv)

## Prepare the inputs

Use the index, item metadata, and interaction histories from the same method
and dataset. Place the three JSON files under the directory shown below.

| Adapter | Official Instruments files | Local directory |
| --- | --- | --- |
| LETTER | [Instruments directory](https://github.com/HonghuiBao2000/LETTER/tree/master/data/Instruments) | `data/letter/` |
| LC-Rec | [Dataset download in the upstream README](https://github.com/RUCAIBox/LC-Rec#dataset) | `data/lcrec/` |

## Run the adapter and diagnostics

Run these commands from the repository root. For LC-Rec, use `adapter=lcrec`
and `dataset=LCRec_Instruments`. Each index joins to its own side tables.

```bash
adapter=letter
dataset=LETTER_Instruments
data=data/$adapter
out=runs/${adapter}_instruments
python -m "sidinspector.adapters.$adapter" \
  --index-json "$data/Instruments.index.json" \
  --item-json "$data/Instruments.item.json" \
  --inter-json "$data/Instruments.inter.json" \
  --dataset-name "$dataset" \
  --output-dir "$out"

python -m sidinspector.preflight \
  --sid-assignments "$out/sid_assignments.parquet" \
  --item-metadata "$out/item_metadata.parquet" \
  --interactions "$out/interactions.parquet" \
  --run-metric-smoke

python -m sidinspector.metrics \
  --sid-assignments "$out/sid_assignments.parquet" \
  --item-metadata "$out/item_metadata.parquet" \
  --interactions "$out/interactions.parquet" \
  --d3-top-k 20 --d3-max-pair-events 2000000 --d3-max-user-items 200 \
  --output-dir "$out/diagnostics"
```

Read the `weighted_collab_prefix_recall` value at `prefix_depth=1` in
`diagnostics/d3_alignment.csv` to compare with the recorded D3 scores.

An additional named adapter qualifies for this catalog when its official
item-level codes join to the supporting data and pass preflight and D1–D5.
