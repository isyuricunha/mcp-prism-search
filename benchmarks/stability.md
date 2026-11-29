# 24-hour stability test

Completed on 2026-11-28. This historical run used the isolated build
`0.17.2.dev100+gd37c23bba` (source recorded as `d37c23bbaca9`).
It predates RRF and concurrent cache-miss coordination; it does not certify
v0.17.3 or later builds. The original build lacks an OCI revision label,
so source attribution comes from the historical build record.

## Workload and outcome

| Metric | Measured result |
|---|---:|
| Elapsed time | 86,400.03 s |
| Samples | 1,440 / 1,440 |
| Synthetic calls | 11,520 / 11,520 |
| Live keyless calls | 24 / 24 |
| Expected warm cache hits | 5,760 / 5,760 |
| Failures / OOM | 0 / 0 |
| Container exit code | 0 |
| Mean CPU (one core) | 1.157% |
| Peak cgroup memory | 128.60 MiB |
| Final cgroup memory | 115.41 MiB |
| Final cache | 195.84 KiB / 76 files |
| Peak cache | 227.14 KiB / 85 files |

The Linux Docker container had a one-core CPU limit, a 512 MiB memory
limit and a 64 PID limit. An MCP client and server ran together in the
container. Every minute, four concurrent synthetic FreeSerp fixture
queries (20 ms adapter delay) were followed by four repetitions. Once
per hour, one real Keenable keyless query was sent. Native AI was disabled.
Search cache TTL was 900 seconds, pruning interval 300 seconds and
cache size limit 32 MiB. No paid calls were made.

| Latency (ms) | Cold synthetic | Warm synthetic | Live Keenable |
|---|---:|---:|---:|
| P50 | 51.23 | 17.50 | 1,055.77 |
| P95 | 55.86 | 27.11 | 1,088.25 |
| P99 | 57.34 | 28.45 | 1,095.43 |

Warm median latency was 65.84% lower than cold median latency.
Nearest-rank percentiles are calculated over all observations per category.

## Interpretation

Memory rose from 103.78 MiB to 115.41 MiB; the intermediate sample at
minute 565 was 114.93 MiB. The later plateau and consistent CPU usage
are encouraging, not proof of the absence of leaks. Cgroup memory includes
the client, server and accounted filesystem memory. CPU is the difference
between initial and final cgroup usage divided by elapsed time.

Cache remained bounded during the periodic workload. The 24 live
requests are too few to establish upstream reliability or a service SLA.
The earlier short load benchmark used a different CPU limit and workload;
the observed differences are not controlled evidence of a regression.
This run was periodic, not a sustained saturation test.

## Evidence

- [Machine-readable summary](results/2026-11-28-soak-report.json)
- [Compressed per-request events](results/2026-11-28-soak-events.json.gz)
- [Historical benchmark methodology and other results](README.md)

The events contain only timestamps, numeric resource measurements,
cache status and latency, not searches, snippets, credentials or operator
infrastructure. The summary includes the SHA-256 of the compressed file.

To inspect or independently recalculate the historical measurements,
run from the repository root:

```bash
python benchmarks/verify_soak.py
```
