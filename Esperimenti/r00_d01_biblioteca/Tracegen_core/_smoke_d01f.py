import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from Tracegen_core.language_check import check_language
from Tracegen_core.morph import analyze_tokens
from Tracegen_core.tokenize import tokenize
from Tracegen_core.vendor import morph_it


print("MORPH", morph_it.MORPH, morph_it.MORPH.exists())
cases = [
    "La paix est dans le silence.",
    "La calma es una forma de fuerza.",
    "Je suis là.",
    "La pace nasce dentro di noi. 爱是一种力量",
    "Il tempo cura. Мир приходит тихо.",
]
for c in cases:
    r = check_language(c)
    print(c, "->", r["status"], r["reason"])
w = next(t for t in analyze_tokens(tokenize("nell'acqua")) if t.get("kind") == "WORD")
print("nell", w["status"], bool(w.get("components")))
