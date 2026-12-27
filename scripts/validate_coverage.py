#!/usr/bin/env python3
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
coverage = json.loads((root / "coverage/coverage.json").read_text())
pack = json.loads((root / "coverage/profile-pack.json").read_text())
assert coverage["schema"] == "temproot-coverage-db-v1"
assert pack["schema"] == "temproot-profile-pack-v1"
assert pack["exact_profiles"] == len(pack["kernel_releases"])
assert coverage["catalog"]["exact_profiles"] == pack["exact_profiles"]
seen = set()
for record in coverage["records"]:
    for field in ("model", "kernel", "fingerprint", "match_status"):
        assert record.get(field), f"missing {field}: {record}"
    key = (record["fingerprint"], record["kernel"], record["model"])
    assert key not in seen, f"duplicate record: {key}"
    seen.add(key)
print(f"ok: {pack['exact_profiles']} exact profiles, {len(coverage['records'])} device records")
