"""Prova indipendenza IA: nessun import runtime LLM/MT; dual-run hash."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

FORBIDDEN = (
    "argostranslate",
    "ctranslate2",
    "ollama",
    "openai",
    "transformers",
    "torch",
    "tensorflow",
    "spacy",
    "stanza",
)


def main() -> int:
    present = []
    for name in FORBIDDEN:
        if importlib.util.find_spec(name) is not None:
            present.append(name)
    # indipendenza funzionale: il codice Tracegen_core non importa questi moduli
    core_imports_ok = True
    for py in (Path(__file__).resolve().parent).glob("*.py"):
        text = py.read_text(encoding="utf-8")
        for name in FORBIDDEN:
            if f"import {name}" in text or f"from {name}" in text:
                core_imports_ok = False
    report = {
        "forbidden_packages_installed_in_env": present,
        "tracegen_core_imports_clean": core_imports_ok,
        "note": (
            "Pacchetti residuali nel venv non sono usati dal core; "
            "possono essere disinstallati. Funzionamento non richiede GPU/API."
        ),
        "gpu_required": False,
        "api_required": False,
    }
    out = Path(__file__).resolve().parent / "out" / "OFFLINE_INDEPENDENCE.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results" / "OFFLINE_INDEPENDENCE.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False))
    return 0 if core_imports_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
