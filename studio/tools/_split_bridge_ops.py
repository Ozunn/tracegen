from pathlib import Path

ops = Path("studio/bridge_ops.py")
t = ops.read_text(encoding="utf-8")
start = t.index("\ndef validate_choice_payload")
end = t.index("\ndef pipeline_op")
block = t[start:end]
Path("studio/bridge_book_ops.py").write_text(
    '"""Helper Mix/book per bridge (limite 399 righe)."""\n'
    "from __future__ import annotations\n\n"
    "import json\n"
    "from typing import Any\n"
    + block,
    encoding="utf-8",
)
repl = (
    "\n\nfrom studio.bridge_book_ops import (\n"
    "    current_mix_payload,\n"
    "    last_quality_report,\n"
    "    validate_choice_payload,\n"
    ")\n\n"
)
ops.write_text(t[:start] + repl + t[end:], encoding="utf-8")
print("ops", sum(1 for _ in ops.open(encoding="utf-8")))
print("book", sum(1 for _ in open("studio/bridge_book_ops.py", encoding="utf-8")))
