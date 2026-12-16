"""Lancia le tre misure. Non importa Stanza nel processo del runtime."""
from __future__ import annotations

import ctypes
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PY = ROOT / ".venv_tracegen" / "Scripts" / "python.exe"
ST = HERE / ".venv" / "Scripts" / "python.exe"


def ram_pct() -> int:
    class Mem(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    stat = Mem()
    stat.dwLength = ctypes.sizeof(Mem)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
    return int(stat.dwMemoryLoad)


def _run(python: Path, script: str) -> None:
    load = ram_pct()
    print(f"ram_prima {script} {load}")
    if load >= 85:
        print("BLOCKED risorse")
        raise SystemExit(2)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "2"
    env["MKL_NUM_THREADS"] = "2"
    subprocess.check_call([str(python), "-X", "utf8", str(HERE / script)], cwd=ROOT, env=env)
    print(f"ram_dopo {script} {ram_pct()}")


def main() -> None:
    if not ST.is_file():
        print("Manca l'ambiente isolato Esperimenti/stanza_probe/.venv")
        raise SystemExit(2)
    _run(PY, "misura_prima.py")
    _run(ST, "misura_stanza.py")
    _run(PY, "confronta.py")


if __name__ == "__main__":
    main()
