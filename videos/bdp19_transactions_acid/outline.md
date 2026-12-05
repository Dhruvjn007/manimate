# 19 - Transactions and ACID

Vertical Reel, ~2.4 min. Running example: a UPI transfer of Rs 500 from Asha to Ravi.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Balances Asha 2000 / Ravi 500; debit runs, server crashes before credit; Rs 500 vanishes | 16 s |
| 2 | Txn | BEGIN, two UPDATEs, COMMIT code; all-or-nothing box around both updates | 22 s |
| 3 | Rollback | Crash mid-transaction -> ROLLBACK; Asha back to 2000; nothing half-done | 16 s |
| 4 | ACID | Four letters one by one: Atomic, Consistent (balance >= 0 check), Isolated, Durable (write-ahead log) | 30 s |
| 5 | Failure | Long transaction holding locks (calls a payment API inside) -> other requests queue | 16 s |
| 6 | WhenNot | Can't span two services/databases (sagas later); keep transactions short, no network calls inside | 14 s |
| 7 | Recap | Next: isolation levels and race conditions | 10 s |
