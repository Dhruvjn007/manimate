# 37 - Database replication and sharding

Vertical Reel, ~2.5 min. Running example: an orders database outgrowing one machine.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | 30 app servers, 1 database; reads + writes pile up; DB CPU red | 12 s |
| 2 | Replicas | Primary + 3 read replicas; writes -> primary, changes stream to replicas; reads spread out | 22 s |
| 3 | Lag | Replication lag: user updates address, next read hits a replica that's 2 s behind -> old address; read-your-writes fix | 20 s |
| 4 | Failover | Primary dies; a replica is promoted; async replication may lose the last few writes | 16 s |
| 5 | Sharding | Too many writes / too much data: split rows by shard key: user_id % 4 -> 4 shards, each with its own replicas | 22 s |
| 6 | Pain | Cross-shard queries and joins, hot shards (celebrity / one big seller), resharding is hard | 20 s |
| 7 | WhenNot | Replicas first (cheap); shard only when writes or size truly outgrow one primary | 12 s |
| 8 | Recap | Next: message queues | 10 s |
