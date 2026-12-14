# data-scd2-builder

Builds Slowly Changing Dimension Type-2 history tables from daily snapshot diffs, tracking valid_from/valid_to windows per key. Written in Python for data pipelines, data quality, and analytics, it runs locally and its test suite is fully testable offline.

## Problem

Warehouses need history, not just today's values. This builder diffs consecutive daily snapshots and emits versioned rows: unchanged keys stay open, changed or vanished keys close with `valid_to` set to the snapshot date.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Build history JSONL from snapshots:

```bash
data-scd2-builder snapshots.jsonl --output history.jsonl
```

3. Or inspect the full result as JSON:

```bash
data-scd2-builder snapshots.jsonl --json
```

## Architecture

Snapshots carry `{date, rows}`; rows compare by full attribute equality (excluding the key field). Each version records `attrs`, `valid_from`, `valid_to` (null while current), and `is_current`. `changes_between` counts versions per key.

## Usage

```python
from data_scd2_builder import build_scd2

result = build_scd2(snapshots)
print(result["history"])
```

CLI flags: positional `snapshots` (or `-`), `--key`, `--output/-o`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
