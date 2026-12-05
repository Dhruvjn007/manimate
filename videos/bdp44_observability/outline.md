# 44 - Logging, monitoring and tracing

Vertical Reel, ~2.4 min. Running example: "checkout is slow" complaints on a sale day.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Users tweet "checkout slow"; team SSHes into servers and greps text files; 2 hours to find it | 14 s |
| 2 | Logs | Structured JSON log line with level, request_id, user_id, latency; central search (ELK/Loki) | 22 s |
| 3 | Metrics | Dashboards: request rate, error rate, p50/p99 latency (RED); alert when p99 > 2 s | 22 s |
| 4 | Traces | One request across gateway -> orders -> payments -> DB as a waterfall; payments span 1.8 s is the culprit | 22 s |
| 5 | Together | Alert (metric) -> trace (where) -> logs (why), linked by trace id; OpenTelemetry | 16 s |
| 6 | Failure | Logging passwords/PII, logging everything at debug (bills), alerts nobody acts on (alert fatigue) | 16 s |
| 7 | Recap | Next: error handling and graceful failures | 10 s |
