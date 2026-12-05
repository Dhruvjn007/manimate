# 36 - Horizontal vs vertical scaling

Vertical Reel, ~2.3 min. Running example: a ticket-booking backend at 10 AM Tatkal time.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | One server, traffic spike at 10:00, CPU 100%, requests time out | 12 s |
| 2 | Vertical | Scale up: server grows 4 -> 16 -> 64 cores; cost curve bends upward; a ceiling | 22 s |
| 3 | VLimits | Still one box: single point of failure; resizing needs a restart | 14 s |
| 4 | Horizontal | Scale out: 1 -> 2 -> 6 servers behind a load balancer; cost grows linearly | 20 s |
| 5 | Needs | Requires stateless app servers + shared state; the database becomes the next bottleneck | 18 s |
| 6 | Auto | Autoscaling: CPU > 70% add instances; quiet at night, remove them | 18 s |
| 7 | WhenNot | Start by scaling up (simple); scale out the stateless tier; DBs last | 12 s |
| 8 | Recap | Next: database replication and sharding | 10 s |
