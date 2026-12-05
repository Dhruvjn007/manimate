# 16 - MVC and layered architecture (controller -> service -> repository)

Vertical Reel, ~2.3 min. Running example: "place order" in a food delivery backend.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | One 400-line route handler: HTTP parsing, discount rules and raw SQL tangled; can't test, can't reuse | 14 s |
| 2 | MVC | Model, View, Controller boxes; in an API the view is just JSON | 16 s |
| 3 | Layers | Controller -> Service -> Repository -> DB stack; each with its one job; request flows down, result up | 24 s |
| 4 | Folders | Folder tree: controllers/, services/, repositories/, models/ for orders | 18 s |
| 5 | Code | 3 tiny snippets: controller calls service, service applies rule and calls repo, repo runs the query | 24 s |
| 6 | Failure | Layer skipping (controller calling SQL), and the opposite: pass-through layers that add nothing | 16 s |
| 7 | WhenNot | A 200-line script or prototype doesn't need 4 layers | 10 s |
| 8 | Recap | Part 3 done. Next: SQL vs NoSQL | 10 s |
