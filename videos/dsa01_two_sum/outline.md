# 01 - Two Sum (LeetCode 1)

Vertical 9:16 Reel, target ~3:00 (about 420 words of narration). Python-like pseudocode.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Intro | Big "LeetCode #1" badge, title "Two Sum", chips "Arrays & Hashing" and "Easy". Hook line: the most asked first question in interviews. | 0:00-0:12 |
| 2 | Question | Array boxes `[2, 7, 11, 15]` with indices under them, `target = 9` chip. Cells 2 and 7 light green, output `[0, 1]`. Two rules as short labels: exactly one answer, can't use the same element twice. | 0:12-0:40 |
| 3 | BruteIdea | Pointer `i` fixed on a cell, pointer `j` sweeps the rest; each pair shows its sum, red when wrong, green when it hits 9. Example uses a longer array `[3, 8, 1, 6, 4]`, target 10 so a few misses show. | 0:40-1:05 |
| 4 | BruteCost | 4-line pseudocode (double loop). Then a triangle of pair checks grows -> "n²/2 checks". Chips: Time O(n²), Space O(1). One line on why this is too slow for n = 10⁴... 10⁵. | 1:05-1:25 |
| 5 | OptimalIdea | Key flip: instead of "which pair?", ask "for this number, what partner do I need?" Show `need = target - x`. Analogy (one line): looking for your matching shoe in a lost-and-found register instead of trying every shoe. | 1:25-1:45 |
| 6 | HashWalk | Walk the array once with a hash map panel on the side (value -> index). At each step: compute need, look in map (miss = grey, hit = green flash), then store current value. Ends at the hit, returns both indices. | 1:45-2:25 |
| 7 | OptimalCode | 6-line pseudocode (one loop + dict), lines highlight as narrated. Note why we check before inserting (so we never pair a number with itself). Chips: Time O(n), Space O(n). Trade-off: we spent memory to save time. | 2:25-2:50 |
| 8 | FollowUp | Follow-up card: "What if the array is sorted?" hint: two pointers, O(1) space (teases Two Pointers section). "Comment your answer below" + "Next: Contains Duplicate". | 2:50-3:05 |

Notes
- New reusable components to add to `common/components.py`: `ArrayRow` (boxes + indices, `.highlight(i, color)`), `Pointer(label)` (arrow above a cell), `HashMapPanel` (key -> value rows that can be added/flashed), `CodeBlock` (multi-line mono pseudocode with `.highlight(line)`), `ComplexityChips`. These get reused across all 78 videos.
- Every video in the playlist follows the same 8-beat skeleton; problems with no brute force worth showing (e.g. Min Stack, LRU Cache) will show the naive design instead.
