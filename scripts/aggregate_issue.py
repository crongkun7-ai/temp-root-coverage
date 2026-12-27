#!/usr/bin/env python3
"""把 device-report Issue 里的上报 JSON 汇总进 coverage/coverage.json。"""
import json
import os
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
coverage_path = root / "coverage/coverage.json"
body = os.environ.get("ISSUE_BODY", "")
match = re.search(r"```json\s*(\{.*?\})\s*```", body, re.S)
if not match:
    print("no report json in issue body")
    sys.exit(0)
report = json.loads(match.group(1))
if report.get("schema") != "temproot-device-report-v1":
    print("invalid schema, skipped")
    sys.exit(0)
device = report.get("device") or {}
for field in ("model", "kernel", "fingerprint"):
    if not device.get(field):
        print(f"missing {field}, skipped")
        sys.exit(0)

coverage = json.loads(coverage_path.read_text())
records = coverage.get("records", [])
key = (device["fingerprint"], device["kernel"], device["model"])
for record in records:
    if (record.get("fingerprint"), record.get("kernel"), record.get("model")) == key:
        record["report_count"] = int(record.get("report_count", 1)) + 1
        record["last_seen"] = device.get("last_seen", record.get("last_seen", ""))
        record["match_status"] = device.get("match_status", record.get("match_status", "no-match"))
        break
else:
    device = dict(device)
    device["report_count"] = 1
    records.append(device)

records.sort(key=lambda r: (-int(r.get("report_count", 1)), r.get("model", ""), r.get("kernel", "")))
coverage["records"] = records
coverage["summary"] = {
    "records": len(records),
    "unique_models": len({r.get("model") for r in records}),
    "unique_kernels": len({r.get("kernel") for r in records}),
    "exact": sum(r.get("match_status") == "exact" for r in records),
    "family_beta": sum(r.get("match_status") == "family-beta" for r in records),
    "patched": sum(r.get("match_status") == "patched" for r in records),
    "no_match": sum(r.get("match_status") == "no-match" for r in records),
    "total_reports": sum(int(r.get("report_count", 1)) for r in records),
}
coverage_path.write_text(json.dumps(coverage, ensure_ascii=False, indent=2) + "\n")
print(f"aggregated: {len(records)} records")
