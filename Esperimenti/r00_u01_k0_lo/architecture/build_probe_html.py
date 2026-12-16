"""BOOK_ARCHITECTURE_PROBE.html generato dai dati verificati P1 100/200."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_book(n: int) -> dict:
    d = ROOT / "architecture" / f"book_p1_{n}"
    pages = []
    for line in (d / "pages.jsonl").read_text(encoding="utf-8").splitlines():
        pages.append(json.loads(line))
    occs = []
    for line in (d / "occurrences.jsonl").read_text(encoding="utf-8").splitlines():
        occs.append(json.loads(line))
    by_page = {p["page_id"]: [] for p in pages}
    for o in occs:
        by_page[o["page_id"]].append(o)
    for p in pages:
        p["occurrences"] = by_page[p["page_id"]]
    ver = json.loads((d / "verification.json").read_text(encoding="utf-8"))
    return {"pages": pages, "verification": ver, "n": n}


def main() -> int:
    b100 = load_book(100)
    b200 = load_book(200)
    thoughts = []
    for line in (ROOT / "architecture" / "book_p1_100" / "reachable_thoughts.jsonl").read_text(encoding="utf-8").splitlines():
        thoughts.append(json.loads(line))
    payload = {
        "books": {"100": b100, "200": b200},
        "thoughts": thoughts,
        "profile": "P1_RING_FIXED_EXPERIMENTAL",
        "warnings": [
            "NON e il contratto prodotto P3",
            "modello linguistico 019 parziale",
            "nessuna approvazione editoriale",
            "orizzonte verifica = 4 scelte, non N!",
        ],
    }
    html = f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>BOOK_ARCHITECTURE_PROBE</title>
<style>
body{{margin:0;font-family:Georgia,serif;background:linear-gradient(160deg,#d9e3dc,#f3efe6);color:#1a1915}}
header{{padding:1rem 1.4rem;border-bottom:1px solid #b7c2b9}}
.warn{{background:#2b332d;color:#e8eee8;padding:.6rem 1.4rem;font-family:Consolas,monospace;font-size:.82rem}}
main{{display:grid;grid-template-columns:1.1fr .9fr;gap:1rem;padding:1rem 1.4rem}}
@media(max-width:900px){{main{{grid-template-columns:1fr}}}}
.panel{{background:rgba(255,255,255,.55);border:1px solid #c4cec5;padding:.9rem}}
.page{{display:inline-block;vertical-align:top;min-width:5.5rem;margin:.25rem;padding:.45rem;border:1px solid #c5cec5;background:#fbfaf6}}
.word{{display:block;width:100%;margin:.15rem 0;padding:.25rem .4rem;border:1px solid #c5cec5;background:#f2efe8;font:inherit;cursor:pointer}}
.word:disabled{{opacity:.35;cursor:not-allowed}}
.lab{{font-family:Consolas,monospace;font-size:.75rem;background:#1c211d;color:#e7eee7;padding:.6rem;max-height:22rem;overflow:auto;white-space:pre-wrap}}
</style></head><body>
<div class="warn">PROTOTIPO SPERIMENTALE P1 · NON LIBRO PRODOTTO · NON P3 · NON EDITORIALE</div>
<header>
<h1>BOOK ARCHITECTURE PROBE</h1>
<p>Anello periodico A-B-C-D · profilo P1_RING_FIXED_EXPERIMENTAL</p>
</header>
<main>
<section class="panel">
<label>Pagine <select id="npages"><option value="100">100</option><option value="200">200</option></select></label>
<label>Direzione <select id="dir"><option value="1">avanti</option><option value="-1">indietro</option></select></label>
<button id="reset" type="button">Reset</button>
<p id="status">Stato: —</p>
<div id="pages" style="max-height:28rem;overflow:auto"></div>
</section>
<section class="panel">
<h2>Traccia</h2>
<div id="trace" style="min-height:2rem;font-size:1.15rem"></div>
<div class="lab" id="lab"></div>
<h3>Catalogo prime chiusure (100p)</h3>
<div class="lab" id="cat"></div>
</section>
</main>
<script>
const DATA={json.dumps(payload, ensure_ascii=False)};
let used=new Set(); let seq=[]; let page=null; let dir=1; let started=false;
function book(){{return DATA.books[document.getElementById('npages').value];}}
function render(){{
  const b=book(); dir=parseInt(document.getElementById('dir').value,10);
  const host=document.getElementById('pages'); host.innerHTML='';
  const n=b.pages.length;
  const allowed=new Set();
  if(!started){{ b.pages.forEach(p=>p.occurrences.forEach(o=>allowed.add(o.occ_id))); }}
  else {{
    const nxt=(page+dir+n)%n;
    b.pages[nxt].occurrences.forEach(o=>{{ if(!used.has(o.occ_id)) allowed.add(o.occ_id); }});
  }}
  b.pages.forEach((p,idx)=>{{
    const div=document.createElement('div'); div.className='page';
    div.innerHTML=`<strong>${{p.page_id}}</strong><div>${{p.family}}</div>`;
    p.occurrences.forEach(o=>{{
      const btn=document.createElement('button'); btn.className='word'; btn.textContent=o.form;
      btn.disabled=used.has(o.occ_id)||!allowed.has(o.occ_id);
      btn.onclick=()=>{{
        if(!started){{ started=true; page=idx; }}
        else {{ page=(page+dir+n)%n; }}
        used.add(o.occ_id); seq.push(o); render();
      }};
      div.appendChild(btn);
    }});
    host.appendChild(div);
  }});
  document.getElementById('trace').textContent=seq.map(s=>s.form).join(' · ')||'(vuota)';
  document.getElementById('status').textContent='page='+(page??'—')+' · used='+used.size+' · profile=P1';
  document.getElementById('lab').textContent=JSON.stringify({{warnings:DATA.warnings, verification:b.verification, trace:seq}},null,2);
  document.getElementById('cat').textContent=DATA.thoughts.slice(0,40).map(t=>t.surface+' | '+t.interpretation).join('\\n');
}}
document.getElementById('reset').onclick=()=>{{used=new Set(); seq=[]; page=null; started=false; render();}};
document.getElementById('npages').onchange=()=>{{used=new Set(); seq=[]; page=null; started=false; render();}};
document.getElementById('dir').onchange=()=>{{ if(started){{ /* direzione fissata dopo start in P1 strict: reset */ used=new Set(); seq=[]; page=null; started=false; }} render();}};
render();
</script></body></html>"""
    out = ROOT / "BOOK_ARCHITECTURE_PROBE.html"
    out.write_text(html, encoding="utf-8")
    (ROOT / "docs" / "REVIEW_BOOK_ARCHITECTURE.md").write_text(
        "# REVIEW_BOOK_ARCHITECTURE\n\n"
        "## Riproduzione GPT P1\n"
        "- 100p: 250 occ, 4800 percorsi@4, 3600@3 + 1200@4, B=4, 136 superfici, 68 core\n"
        "- 200p: 500 occ, 9600 percorsi@4, stesso invariante\n\n"
        "## Attenzione\n"
        "P1 sperimentale ≠ contratto P3. Modello 019 parziale. Editoriale PENDING.\n"
        "Pagine monofamiglia: non ancora 'apparentemente miste'.\n",
        encoding="utf-8",
    )
    print(json.dumps({"html": out.name, "thoughts": len(thoughts)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
