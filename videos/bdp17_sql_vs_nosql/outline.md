# 17 - SQL vs NoSQL: when to use which

Vertical Reel, ~2.3 min. Running example: a food delivery app's data.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Team picks a NoSQL DB "because it scales"; 6 months later: refunds need orders JOIN payments -> painful app-side joins | 16 s |
| 2 | SQL | users and orders tables, foreign key line, a JOIN query, "ACID" chip | 24 s |
| 3 | Kinds | Four NoSQL kinds, one per row: document, key-value, wide-column, graph with an example each | 20 s |
| 4 | Document | Restaurant document with nested menu array: one read gets the whole screen | 18 s |
| 5 | Tradeoffs | Two columns: SQL strengths vs NoSQL strengths | 18 s |
| 6 | Failure | Schemaless drift: 3 versions of the same field across documents | 14 s |
| 7 | WhenNot | Default to Postgres; reach for NoSQL for a specific access pattern or scale; most apps use both | 14 s |
| 8 | Recap | Next: how indexes work (B-trees) | 10 s |
