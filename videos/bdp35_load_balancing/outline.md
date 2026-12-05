# 35 - Load balancing algorithms

Vertical Reel, ~2.4 min. Running example: three app servers behind one load balancer during a Hotstar match.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Round robin sends requests 1,2,3,1,2,3; server 2 gets the slow reports and turns red while others idle | 16 s |
| 2 | RoundRobin | Simple rotation; weighted round robin for a bigger server (weights 1:1:2) | 18 s |
| 3 | LeastConn | Least connections: live counters per server; new request goes to the lowest | 18 s |
| 4 | Latency | Least response time / power of two choices: pick 2 random, take the less busy | 18 s |
| 5 | Hash | IP/consistent hashing: same user -> same server (cache locality); adding a server moves few keys | 20 s |
| 6 | Health | Health checks: server fails /health, LB stops sending; slow start when it returns | 18 s |
| 7 | WhenNot | L4 vs L7 in one line; most apps: least connections or P2C; sticky only when you must | 12 s |
| 8 | Recap | Next: horizontal vs vertical scaling | 10 s |
