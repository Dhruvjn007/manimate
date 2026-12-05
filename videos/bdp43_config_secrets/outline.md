# 43 - Environment config and secrets management

Vertical Reel, ~2.3 min. Running example: a shop API with a database URL and a payment gateway key.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Cloud key hard-coded and pushed to a public repo; bots find it in minutes; surprise bill | 14 s |
| 2 | Env | Same image in dev / staging / prod; only environment variables differ (DATABASE_URL etc.) | 18 s |
| 3 | DotEnv | .env file for local dev; code reads process.env; fail fast at startup if a value is missing | 24 s |
| 4 | Git | .gitignore the .env; commit .env.example with blank values | 14 s |
| 5 | Vault | Production: secrets manager injects secrets at runtime; access control, audit log, rotation | 20 s |
| 6 | Failure | Leaks: printing config to logs, secrets baked into a Docker layer, secrets shipped in the frontend bundle | 18 s |
| 7 | Recap | Next: logging, monitoring and tracing | 10 s |
