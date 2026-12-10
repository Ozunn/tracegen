import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "r00_d01_biblioteca"))
from Tracegen_core.morph import analyze_tokens
from Tracegen_core.tokenize import tokenize

for t in ["nell'acqua del presente", "ascoltarci nel silenzio", "la un", "Je suis là."]:
    toks = analyze_tokens(tokenize(t))
    words = [x for x in toks if x.get("kind") == "WORD"]
    print("==", t)
    for w in words:
        an = w.get("analyses") or []
        print(w["surface"], w["status"], [a.get("raw") or a.get("pos") for a in an][:4])
