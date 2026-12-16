import sqlite3
from pathlib import Path

p = Path(__file__).resolve().parents[3] / "Esperimenti/r00_u01_k0_lo/p3c/data/morphit_048.sqlite"
c = sqlite3.connect(str(p))
print("tables", c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
for t in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
    name = t[0]
    cols = c.execute(f"PRAGMA table_info({name})").fetchall()
    print(name, cols[:12])
    try:
        n = c.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(" count", n)
        print(" sample", c.execute(f"SELECT * FROM {name} LIMIT 2").fetchall())
    except Exception as exc:
        print(" err", exc)
