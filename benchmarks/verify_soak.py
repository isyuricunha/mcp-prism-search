"""Verify the archived 24-hour stability report without network access."""
import gzip
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "results"


def verify():
    report = json.loads((ROOT / "2026-11-28-soak-report.json").read_text())
    blob = (ROOT / "2026-11-28-soak-events.json.gz").read_bytes()
    if hashlib.sha256(blob).hexdigest() != report["events_sha256"]:
        raise ValueError("Archived event checksum mismatch")
    events = json.loads(gzip.decompress(blob))
    start, *samples, end = events
    assert start["event"] == "start" and end["event"] == "end"
    assert [row["minute"] for row in samples] == list(range(report["samples"]))
    assert len(samples) == 1440
    assert end["elapsed_seconds"] == report["duration_seconds"] >= 86400
    for category, expected in (("cold", False), ("warm", True), ("live", False)):
        rows = [
            call
            for sample in samples
            for call in (
                sample[category] if category != "live"
                else ([sample[category]] if sample[category] else [])
            )
        ]
        times = sorted(call["ms"] for call in rows)
        actual = {
            "n": len(rows),
            "ok": sum(call["ok"] for call in rows),
            "hits": sum(call["cached"] for call in rows),
            **{
                key: round(times[math.ceil(len(times) * fraction) - 1], 2)
                for key, fraction in (("p50", .5), ("p95", .95), ("p99", .99))
            },
        }
        assert actual == report[category]
        assert len(rows) == (24 if category == "live" else 5760)
        assert all(call["ok"] and call["cached"] == expected for call in rows)
    cpu = (end["cpu_usec"] - start["cpu_usec"]) / 1e6
    assert round(cpu, 6) == report["cpu_seconds"]
    assert round(cpu / end["elapsed_seconds"] * 100, 6) == report["cpu_mean_one_core_percent"]
    assert round(end["memory_bytes"] / 2**20, 2) == report["memory_final_mib"]
    assert round(max(row["memory_peak_bytes"] for row in samples) / 2**20, 2) == (
        report["memory_peak_mib"]
    )
    assert max(row["cache_bytes"] for row in samples) == report["cache_peak_bytes"]
    assert max(row["cache_files"] for row in samples) == report["cache_peak_files"]
    assert report["state"] == "exited" and report["exit_code"] == 0
    assert report["complete"] and not report["oom"]
    print("Verified: 1440 samples, 11544 successful requests, checksum and metrics")


if __name__ == "__main__":
    verify()
