# 50 - Build a URL shortener (3/3): deploy

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Works on the laptop; now make it real for millions | 10 s |
| 2 | Docker | Dockerfile (node:20-slim, npm ci, CMD) + compose with Postgres + Redis | 20 s |
| 3 | Config | DATABASE_URL / REDIS_URL from env; secrets manager in prod | 12 s |
| 4 | CI | GitHub Actions: test -> build image -> migrate -> deploy; canary 5% | 22 s |
| 5 | Arch | Final diagram built up: users -> CDN -> LB -> 3 stateless API servers -> Redis + Postgres primary/replica; queue + worker for clicks | 26 s |
| 6 | Watch | /health endpoint, p99 latency + error rate dashboard, alert | 14 s |
| 7 | Series | 50 videos recap: foundations -> APIs -> concurrency -> DBs -> security -> scaling -> production | 14 s |
| 8 | Outro | Thanks, follow | 10 s |
