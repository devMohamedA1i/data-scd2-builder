import json

from data_scd2_builder import build_scd2, changes_between
from data_scd2_builder.cli import main

SNAPSHOTS = [
    {
        "date": "2026-01-01",
        "rows": [{"key": "u1", "city": "Oslo"}, {"key": "u2", "city": "Bergen"}],
    },
    {
        "date": "2026-01-02",
        "rows": [{"key": "u1", "city": "Oslo"}, {"key": "u2", "city": "Trondheim"}],
    },
    {"date": "2026-01-03", "rows": [{"key": "u1", "city": "Tromso"}]},
]


def test_scd2_versions():
    result = build_scd2(SNAPSHOTS)
    history = result["history"]
    assert len(history) == 4
    assert changes_between(history) == {"u1": 2, "u2": 2}
    current = [r for r in history if r["is_current"]]
    assert len(current) == 1 and current[0]["key"] == "u1"
    u2_old = [r for r in history if r["key"] == "u2" and r["attrs"]["city"] == "Bergen"][0]
    assert u2_old["valid_to"] == "2026-01-02"


def test_cli(tmp_path, capsys):
    snaps = tmp_path / "snaps.jsonl"
    snaps.write_text("\n".join(json.dumps(s) for s in SNAPSHOTS))
    assert main([str(snaps), "--json"]) == 0
    assert '"history"' in capsys.readouterr().out
