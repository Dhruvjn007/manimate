# 20 - Isolation levels and race conditions

Vertical Reel, ~2.5 min. Running example: the last seat at a BookMyShow show.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | 1 seat left; Asha and Ravi both read "1 left", both book -> sold twice | 16 s |
| 2 | Dirty | Lifelines T1 / DB / T2: T1 writes uncommitted, T2 reads it, T1 rolls back -> T2 saw a ghost | 22 s |
| 3 | NonRepeat | T2 reads price 200, T1 commits 250, T2 reads again: 250 inside one transaction | 18 s |
| 4 | Phantom | T2 counts free seats = 5, T1 inserts a row, T2 counts again = 6 | 18 s |
| 5 | Levels | Table: 4 levels x 3 anomalies; Postgres default marked | 22 s |
| 6 | Fix | The hook's bug: SELECT ... FOR UPDATE or one atomic UPDATE ... WHERE seats_left > 0 | 20 s |
| 7 | WhenNot | Stronger isolation = more waiting and retries; use it only where money/inventory is at stake | 12 s |
| 8 | Recap | Next: normalization vs denormalization | 10 s |
