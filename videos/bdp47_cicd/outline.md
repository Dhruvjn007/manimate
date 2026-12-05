# 47 - CI/CD pipeline visualized

Vertical Reel, ~2.5 min. Running example: the orders API repo on GitHub.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Friday 6 PM manual deploy: SSH, git pull, forgot tests and migration -> outage | 14 s |
| 2 | Pipeline | Push -> install -> lint -> test -> build image -> staging -> prod; a dot flows through; a failing test stops it red | 26 s |
| 3 | Terms | CI = merge small changes often, checked automatically; CD = every green build can be (or is) deployed | 16 s |
| 4 | YAML | GitHub Actions workflow: on push, test job (checkout, npm ci, npm test), deploy job needs test, only on main | 26 s |
| 5 | Strategies | Rolling, blue-green, canary 5% -> 100%; one-click rollback | 20 s |
| 6 | Failure | 40-min pipelines get skipped; flaky tests; secrets printed in logs | 14 s |
| 7 | Recap | Part 7 done. Next: capstone URL shortener | 10 s |
