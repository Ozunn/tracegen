import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifier"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "r00_d01_biblioteca"))
from g1_verifier import verify

print(json.dumps(verify("nell'acqua del presente"), indent=2, ensure_ascii=False))
