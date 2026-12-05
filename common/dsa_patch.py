"""Patch an action in a DSA script.json after TTS reformatted it.
   python -m common.dsa_patch videos/X <seg_id> <action_index> key=value ...   (values are JSON)"""
import json, sys
from pathlib import Path
p = Path(sys.argv[1]) / "script.json"
s = json.loads(p.read_text())
seg = next(x for x in s["segments"] if x["id"] == sys.argv[2])
a = seg["do"][int(sys.argv[3])]
for kv in sys.argv[4:]:
    k, v = kv.split("=", 1)
    a[k] = json.loads(v)
p.write_text(json.dumps(s, indent=2) + "\n")
print(a)
