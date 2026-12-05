# 18 - How indexes work, with B-trees animated

Vertical Reel, ~2.4 min. Running example: finding one phone number in 50 lakh users.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | WHERE phone = '98290...' takes 4 s; scanner checks every row (Seq Scan) | 14 s |
| 2 | Book | Textbook index at the back: look up "Kafka" -> page 312 instead of reading every page | 12 s |
| 3 | BTree | B-tree built: root [M], internal [D H] [R W], leaves; search for "P" walks root -> internal -> leaf in 3 hops | 28 s |
| 4 | Explain | EXPLAIN before: Seq Scan 4000 ms; CREATE INDEX; EXPLAIN after: Index Scan 0.8 ms | 24 s |
| 5 | Leaves | Leaves are linked: range queries (price BETWEEN) walk sideways | 14 s |
| 6 | Cost | Writes update every index; indexes take disk; low-selectivity columns (gender) don't help | 18 s |
| 7 | Recap | Next: transactions and ACID | 10 s |
