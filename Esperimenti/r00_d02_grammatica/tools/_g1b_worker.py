
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from verifier.g1_engine import verify
texts = [
    "Il tempo cura le ferite",
    "La memoria curiamo ricordi",
    "Il tempo cura ogni ferita",
    "Il tempo cura le ferite e",
    "I sogni apre nuove strade",
    "Il tempo cura xyz",
]
rows = []
for t in texts:
    r = verify(t)
    rows.append({
        "text": t,
        "status": r["status"],
        "surfaces": r.get("surfaces"),
        "unanalyzed": r.get("unanalyzed_words"),
        "n_trees": (r.get("fg") or {}).get("n_trees"),
        "tree0": (r.get("fg") or {}).get("trees_head"),
    })
Path(sys.argv[2]).write_text(json.dumps(rows, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
