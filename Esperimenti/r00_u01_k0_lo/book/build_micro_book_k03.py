"""MICRO_BOOK_K0 da tabella stati K0.3 — nessun fallback OPEN inventato."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    table = json.loads((ROOT / "results" / "STATE_TABLE_K0.json").read_text(encoding="utf-8"))
    cert = json.loads((ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").read_text(encoding="utf-8"))
    lang = json.loads((ROOT / "results" / "LANGUAGE_K0.json").read_text(encoding="utf-8"))
    src = json.loads((ROOT / "results" / "SOURCE_K0.json").read_text(encoding="utf-8"))

    index = {",".join(s["seq_ids"]): s for s in table["states"]}
    html = f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>MICRO_BOOK_K0</title>
<style>
body{{margin:0;font-family:"Palatino Linotype",Palatino,serif;background:linear-gradient(155deg,#d7e2dc,#f4efe6 50%,#e8dfd0);color:#1b1914}}
header{{padding:1.1rem 1.5rem;border-bottom:1px solid #b4c0b7}}
h1{{margin:0;font-size:1.5rem}}
.sub{{color:#5c655e;margin-top:.3rem}}
main{{display:grid;grid-template-columns:1.1fr .9fr;gap:1rem;padding:1rem 1.5rem}}
@media(max-width:900px){{main{{grid-template-columns:1fr}}}}
.panel{{background:rgba(255,255,255,.52);border:1px solid #c2cdc4;padding:1rem}}
.page{{background:#fbfaf6;border:1px solid #c5cec5;padding:.7rem;margin:.35rem;display:inline-block;min-width:7rem;vertical-align:top}}
.word{{display:block;width:100%;margin:.2rem 0;padding:.35rem .5rem;border:1px solid #c5cec5;background:#f3f0e8;font:inherit;cursor:pointer}}
.word:disabled{{opacity:.35;cursor:not-allowed}}
.lab{{font-family:Consolas,monospace;font-size:.78rem;background:#1c211d;color:#e7eee7;padding:.7rem;white-space:pre-wrap;max-height:26rem;overflow:auto}}
.badge{{display:inline-block;border:1px solid #98a79b;padding:.1rem .4rem;margin-right:.3rem;font-size:.8rem}}
button,select{{margin:.2rem;padding:.35rem .65rem;font:inherit}}
</style></head><body>
<header>
<h1>MICRO_BOOK K0</h1>
<div class="sub">K0.3 · {cfg.get("concept_id","")} · fonte {cfg.get("source_id","")} · non LOCKED</div>
</header>
<main>
<section class="panel">
<label>Modo <select id="mode"><option value="reader">Lettore</option><option value="lab">Laboratorio</option></select></label>
<span class="badge">cert {cert.get("profile")}</span>
<button type="button" id="reset">Nuova partita</button>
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
const PAGES={json.dumps(cfg["pages"], ensure_ascii=False)};
const STATE_INDEX={json.dumps(index, ensure_ascii=False)};
const CERT={json.dumps({k: cert.get(k) for k in ("config_id","profile","completeness","version")}, ensure_ascii=False)};
const CERT_PROPS={json.dumps(cert.get("properties", {}), ensure_ascii=False)};
const CONCEPT={json.dumps({"id": cfg.get("concept_id"), "source": cfg.get("source_id"), "kind": (src.get("authentic_attempt") or {}).get("kind")}, ensure_ascii=False)};
const L_N={lang.get("n_closed", lang.get("n"))};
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
  const leg=new Set((st.legal_moves||[]).map(m=>m.occ_id));
  for(const p of PAGES){{
    const div=document.createElement("div"); div.className="page"; div.innerHTML=`<strong>${{p.page_id}}</strong>`;
    for(const o of p.occurrences){{
      const b=document.createElement("button"); b.className="word"; b.textContent=o.form;
      b.disabled=used.has(o.occ_id)||!leg.has(o.occ_id);
      b.onclick=()=>{{used.add(o.occ_id); seq.push(o); render();}};
      div.appendChild(b);
    }}
    host.appendChild(div);
  }}
  document.getElementById("trace").textContent=seq.map(s=>s.form).join(" · ")||"(vuota)";
  document.getElementById("status").textContent="Stato: "+st.label+(st.NO_POST_CLOSURE_MOVES?" · NO_POST_CLOSURE_MOVES":"");
  document.getElementById("flags").innerHTML=`<span class="badge">${{st.label}}</span><span class="badge">${{CERT.profile}}</span>`;
  const mode=document.getElementById("mode").value;
  document.getElementById("lab").textContent = mode==="lab"
    ? JSON.stringify({{state:st, concept:CONCEPT, cert:CERT, props:CERT_PROPS, L_closed_n:L_N}},null,2)
    : "(modalita lettore — nessun suggerimento)";
}}
document.getElementById("reset").onclick=()=>{{used=new Set(); seq=[]; render();}};
document.getElementById("mode").onchange=render;
render();
</script>
</body></html>
"""
    (ROOT / "MICRO_BOOK_K0.html").write_text(html, encoding="utf-8")
    print(json.dumps({"states": table["n_states"], "config": cfg["config_id"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
