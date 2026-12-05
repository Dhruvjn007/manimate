# 25 - Database migrations

Vertical Reel, ~2.3 min. Running example: adding a phone column and renaming a field in a live users table.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Dev runs ALTER TABLE by hand on prod; staging and a teammate's laptop differ; deploy breaks | 16 s |
| 2 | Idea | Migrations = numbered, versioned schema changes in git; DB keeps a table of applied versions | 20 s |
| 3 | Code | 003_add_phone migration with up and down (Knex/SQL); `migrate up` applies it everywhere | 24 s |
| 4 | Ledger | schema_migrations table: 001, 002 applied; 003 pending -> applied | 14 s |
| 5 | Failure | Rename column in one step: old app instances still read the old name during deploy -> errors; big table lock | 20 s |
| 6 | Expand | Expand/contract: add new column, write both, backfill, switch reads, drop old | 20 s |
| 7 | WhenNot | Never edit an applied migration; down migrations can't restore dropped data | 12 s |
| 8 | Recap | Part 4 done. Next: authentication vs authorization | 10 s |
