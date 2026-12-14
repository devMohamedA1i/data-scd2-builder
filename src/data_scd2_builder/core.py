"""Slowly Changing Dimension Type-2 history from daily snapshots."""

from __future__ import annotations

import copy


def build_scd2(snapshots, key_field="key"):
    """snapshots: [{date, rows:[{key_field: id, ...attrs}]}] -> SCD2 rows."""
    ordered = sorted(snapshots or [], key=lambda s: str(s.get("date", "")))
    history = []
    open_rows = {}
    for snap in ordered:
        date = str(snap.get("date", ""))
        current = {str(r.get(key_field)): r for r in snap.get("rows", [])}
        for key, row in list(open_rows.items()):
            if key not in current or current[key] != row["_attrs"]:
                row["valid_to"] = date
                row["is_current"] = False
                del open_rows[key]
        for key, row in current.items():
            if key not in open_rows:
                entry = {
                    "key": key,
                    "attrs": copy.deepcopy({k: v for k, v in row.items() if k != key_field}),
                    "valid_from": date,
                    "valid_to": None,
                    "is_current": True,
                    "_attrs": copy.deepcopy(row),
                }
                history.append(entry)
                open_rows[key] = entry
    out = []
    for entry in history:
        out.append(
            {
                "key": entry["key"],
                "attrs": entry["attrs"],
                "valid_from": entry["valid_from"],
                "valid_to": entry["valid_to"],
                "is_current": entry["is_current"],
            }
        )
    return {"history": out, "open": len(open_rows), "snapshots": len(ordered)}


def changes_between(history):
    """Count versions per key."""
    counts = {}
    for row in history or []:
        counts[row["key"]] = counts.get(row["key"], 0) + 1
    return counts
