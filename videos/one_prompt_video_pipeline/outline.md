# How we built a one-prompt video pipeline: outline

About 6 minutes, 13 scenes, 35 narration segments. Voice: local (Kokoro, am_michael).

| # | Scene | Role | On screen | Time |
|---|---|---|---|---|
| 1 | Problem | problem | A 5-minute video topic; six manual tasks pile up while "time spent" climbs to a week; "One sentence?" | 0:27 |
| 2 | Studio | analogy | Writer, voice actor, animator, editor in a row, director checking between them; all collapse into one AI agent with a playbook | 0:22 |
| 3 | Pipeline | mechanism (anchor) | Prompt, Outline, Script, Voice, Animate, Build appear one at a time; three Approve gates; cheap-to-expensive arrow | 0:42 |
| 4 | Script | mechanism | script.json splits into segments; one segment opens to id / scene / text; the same text becomes the subtitle | 0:20 |
| 5 | Voice | mechanism | Segments go through a speech model and come back as clips; durations flow back; one edited line is re-spoken, the rest are cached | 0:24 |
| 6 | Sync | mechanism (core idea) | Voice squeezed to fit animation, then flipped; a playhead follows the real narration and the server turns red at 60%; a long animation pushes the next line later | 0:33 |
| 7 | Components | mechanism | Blank canvas crossed out; Client, Server, Database, Cache, Queue; the four theme colors demonstrated | 0:22 |
| 8 | Build | mechanism | Four scenes render in parallel, join into a strip; timing ticks become subtitles; Preview, Approve, Final | 0:23 |
| 9 | Failure | failure case | Requests count to 10 / 10; the next one is lost; the pipeline sleeps; "No error. Just silence." | 0:23 |
| 10 | KeyPool | fix + caveat | .env with numbered keys; round-robin ring; a dry key is skipped; all dry means STOP; quota is per account; then the local model | 0:47 |
| 11 | Preflight | fix | Checklist turns green; one red item stops the pipeline before wasted work | 0:23 |
| 12 | Tradeoffs | trade-offs / when NOT | "Great for" and "Wrong tool for" cards; overlapping labels fixed by watching frames | 0:28 |
| 13 | Recap | recap | Pipeline lights up green; Small. Cached. Checkable. One step fails and only it is redone | 0:24 |
