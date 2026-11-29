# Adapter Template

An adapter turns an existing item-to-code export into the mapping table used by
SIDInspector. The example below uses the five-item catalog in `examples/sample_data/`.

## Minimal Input

For a tokenizer that already provides item-level codes, prepare a CSV with one
row per item:

```text
item_id,sid_0,sid_1
1,0,0
2,0,1
3,1,0
4,1,1
5,1,1
```

From the repository root, normalize the example mapping.

```bash
python3 examples/minimal_adapter.py \
  --input-csv examples/sample_data/sid_codes.csv \
  --output-dir runs/my_tokenizer/normalized \
  --method my_tokenizer \
  --dataset toy
```

The output is:

```text
runs/my_tokenizer/normalized/sid_assignments.parquet
```

with columns:

```text
item_id, sid_level_0, ..., sid_level_L, sid, method, dataset
```

The mapping determines utilization, collision counts, and SID structure.
The full diagnostic command also takes two files you supply from the same catalog.
See the [runnable example](../README.md#inspect-your-own-mapping).

## Diagnostic inputs

- `item_metadata`: one row per `item_id`; category or other semantic fields are
  optional and enable metadata slices.
- `interactions` contains `user_id` and `item_id`. With explicit train/test
  splits, the diagnostics use training events for collision popularity, D3
  co-occurrence neighborhoods, and D4 popularity buckets. For a single
  reference history, omit `split` or label the rows `all`.
- Refresh pair: old and new normalized SID tables with the same item keys for D6.
- Generator outputs: trace rows supplied by an external generator for D7.

The adapter does not implement a metric. It emits normalized tables and
provenance; the shared validator and probe engine do the rest.

## Integration Checklist

1. Export one stable `item_id` and one discrete value per SID level.
2. Run `examples/minimal_adapter.py` or write an equivalent thin normalizer.
3. Record method, dataset, upstream source, and checkpoint or artifact version.
4. Run the preflight command in the [mapping example](../README.md#inspect-your-own-mapping).
5. Resolve duplicate keys, missing mappings, inconsistent depths, and failed
   side-table joins before reporting metrics.
6. Run D1-D5 and compare the result with the intended codebook budget and
   same-dataset controls.

For a tokenizer that already exposes item-level codes, integration is a schema
normalization task. Checkpoint-only releases require method-specific export
logic upstream and should not be listed as validated named-method coverage
until item-level codes pass preflight.

## Contract Boundary

- A named tokenizer row counts as method evidence only when the item-level export
  comes from that public method path and passes SIDInspector validation.
- A local reference adapter or controlled mechanism probe can test the interface
  or a diagnostic mechanism, but it is not named-method coverage.
- If an upstream repository exposes only checkpoints or intermediate features,
  the adapter should record that provenance and avoid claiming faithful support
  until a validated item-to-code export is available.
