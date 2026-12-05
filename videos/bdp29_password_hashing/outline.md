# 29 - Password hashing with bcrypt and salting

Vertical Reel, ~2.3 min. Running example: a users table leaked from a breach.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Leaked users table with plain passwords; attackers try them on Gmail and banks | 14 s |
| 2 | Hash | Password -> one-way hash function -> fixed digest; can't go back; login compares hashes | 18 s |
| 3 | Rainbow | Plain SHA-256: same password = same hash; precomputed table cracks "123456" instantly; many users share a hash | 18 s |
| 4 | Salt | Random salt per user: same password -> different hashes; rainbow tables useless | 18 s |
| 5 | Slow | Fast hashes = billions of guesses/sec on a GPU; bcrypt cost factor makes each guess ~100 ms | 18 s |
| 6 | Code | bcrypt.hash(pw, 12) on signup; bcrypt.compare(pw, hash) on login; stored hash string anatomy $2b$12$salt+hash | 22 s |
| 7 | WhenNot | Never encrypt passwords, never roll your own; prefer argon2id/bcrypt; raise cost over time | 12 s |
| 8 | Recap | Next: CORS | 10 s |
