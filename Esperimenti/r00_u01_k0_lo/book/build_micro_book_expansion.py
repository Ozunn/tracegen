"""MICRO_BOOK_EXPANSION_PROBE.html dal miglior candidato N=4 verificato."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import closed_imp, interpret  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.state_table_k04 import build_table  # noqa: E402


def main() -> int:
    cfg_path = ROOT / "expansion" / "config_best_n4.json"
    if not cfg_path.exists():
        print("missing config_best_n4.json — run expansion/search_n4.py first")
        return 1
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    occ = [o for p in cfg["pages"] for o in p["occurrences"]]
    gated = editorial_gate(closed_imp, 3)
    table = build_table(occ, gated, min_len=3)
    index = {}
    for st in table["states"]:
        key = ",".join(st["seq_ids"])
        index[key] = st
    from mcheck.three_valued import TRUE
    for st in table["states"]:
        forms = st["forms"]
        first = None
        for k in range(1, len(forms) + 1):
            if gated(forms[:k]) == TRUE:
                first = k
                break
        st["first_closure_at"] = first
        st["current_valid_closure"] = gated(forms) == TRUE
        st["interpretation"] = interpret(forms) if gated(forms) == TRUE else None

    html = f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>MICRO_BOOK_EXPANSION_PROBE</title>
<style>
body{{margin:0;font-family:"Palatino Linotype",Palatino,serif;background:linear-gradient(155deg,#dce6e0,#f3efe8 55%,#e5ddd0);color:#1b1914}}
header{{padding:1.1rem 1.5rem;border-bottom:1px solid #b4c0b7}}
h1{{margin:0;font-size:1.45rem}}
.sub{{color:#5c655e;margin-top:.3rem}}
main{{display:grid;grid-template-columns:1.1fr .9fr;gap:1rem;padding:1rem 1.5rem}}
@media(max-width:900px){{main{{grid-template-columns:1fr}}}}
.panel{{background:rgba(255,255,255,.52);border:1px solid #c2cdc4;padding:1rem}}
.page{{background:#fbfaf6;border:1px solid #c5cec5;padding:.7rem;margin:.35rem;display:inline-block;min-width:7rem;vertical-align:top}}
.word{{display:block;width:100%;margin:.2rem 0;padding:.35rem .5rem;border:1px solid #c5cec5;background:#f3f0e8;font:inherit;cursor:pointer}}
.word:disabled{{opacity:.35;cursor:not-allowed}}
.lab{{font-family:Consolas,monospace;font-size:.78rem;background:#1c211d;color:#e7eee7;padding:.7rem;white-space:pre-wrap;max-height:28rem;overflow:auto}}
.badge{{display:inline-block;border:1px solid #98a79b;padding:.1rem .4rem;margin-right:.3rem;font-size:.8rem}}
button,select{{margin:.2rem;padding:.35rem .65rem;font:inherit}}
</style></head><body>
<header>
<h1>MICRO_BOOK EXPANSION PROBE</h1>
<div class="sub">K0 expansion · {cfg['config_id']} · NON certificato come nucleo K0 · NON LOCKED</div>
</header>
<main>
<section class="panel">
<label>Modo <select id="mode"><option value="reader">Lettore</option><option value="lab">Laboratorio</option></select></label>
<span class="badge">P3</span>
<button type="button" id="reset">Reset</button>
<button type="button" id="export">Esporta traccia</button>
<p id="status">Stato: —</p>
<div id="pages"></div>
</section>
<section class="panel">
<h2>Traccia</h2>
<div id="trace" style="font-size:1.2rem;min-height:2rem"></div>
<p id="flags"></p>
<div class="lab" id="lab"></div>
</section>
</main>
<script>
const PAGES={json.dumps(cfg['pages'], ensure_ascii=False)};
const STATE_INDEX={json.dumps(index, ensure_ascii=False)};
const META={json.dumps({'config': cfg, 'table_counts': table['counts'], 'claim': 'EXPANSION_MODEL_PASS'}, ensure_ascii=False)};
let used=new Set(); let seq=[];
function keyOf(ids){{return ids.join(",");}}
function lookup(){{
  const k=keyOf(seq.map(s=>s.occ_id));
  if(!(k in STATE_INDEX)) return {{label:"UNKNOWN", legal_moves:[], forms:seq.map(s=>s.form), missing_state:true}};
  return STATE_INDEX[k];
}}
function render(){{
  const st=lookup();
  const host=document.getElementById("pages"); host.innerHTML="";
  const remaining=[...PAGES.flatMap(p=>p.occurrences)].filter(o=>!used.has(o.occ_id));
  for(const p of PAGES){{
    const div=document.createElement("div"); div.className="page"; div.innerHTML=`<strong>${{p.page_id}}</strong>`;
    for(const o of p.occurrences){{
      const b=document.createElement("button"); b.className="word"; b.textContent=o.form;
      // P3: qualsiasi occorrenza residua e' legale; dopo CLOSED si puo continuare
      b.disabled=used.has(o.occ_id);
      b.onclick=()=>{{used.add(o.occ_id); seq.push(o); render();}};
      div.appendChild(b);
    }}
    host.appendChild(div);
  }}
  document.getElementById("trace").textContent=seq.map(s=>s.form).join(" · ")||"(vuota)";
  const curClosed=!!st.current_valid_closure;
  document.getElementById("status").textContent="Stato: "+st.label+" · chiusura_attuale="+curClosed+" · prima_chiusura_at="+(st.first_closure_at??"—");
  document.getElementById("flags").innerHTML=`<span class="badge">${{st.label}}</span><span class="badge">residue=${{remaining.length}}</span>`;
  const mode=document.getElementById("mode").value;
  document.getElementById("lab").textContent = mode==="lab"
    ? JSON.stringify({{state:st, meta:META, remaining}},null,2)
    : "(modalita lettore — nessun suggerimento)";
}}
document.getElementById("reset").onclick=()=>{{used=new Set(); seq=[]; render();}};
document.getElementById("export").onclick=()=>{{
  const blob=new Blob([JSON.stringify({{trace:seq, state:lookup()}},null,2)],{{type:"application/json"}});
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob); a.download="trace_expansion.json"; a.click();
}};
document.getElementById("mode").onchange=render;
render();
</script>
</body></html>
"""
    out = ROOT / "MICRO_BOOK_EXPANSION_PROBE.html"
    out.write_text(html, encoding="utf-8")
    (ROOT / "results" / "STATE_TABLE_EXPANSION.json").write_text(
        json.dumps({"counts": table["counts"], "n_states": table["n_states"], "config": cfg}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"html": out.name, "counts": table["counts"], "forms": [o["form"] for o in occ]}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
