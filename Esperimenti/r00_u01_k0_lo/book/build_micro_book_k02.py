"""MICRO_BOOK_K0 da tabella stati verificata — niente CAT duplicato in JS."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    table = json.loads((ROOT / "results" / "STATE_TABLE_K0.json").read_text(encoding="utf-8"))
    cert = json.loads((ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").read_text(encoding="utf-8"))
    lang = json.loads((ROOT / "results" / "LANGUAGE_K0.json").read_text(encoding="utf-8"))

    # index states by seq_ids string
    index = {}
    for s in table["states"]:
        index[",".join(s["seq_ids"])] = {
            "label": s["label"],
            "closed_pred": s["closed_pred"],
            "legal_moves": s["legal_moves"],
            "forms": s["forms"],
        }

    pages = json.dumps(cfg["pages"], ensure_ascii=False)
    state_index = json.dumps(index, ensure_ascii=False)
    cert_js = json.dumps({
        "config_id": cert.get("config_id"),
        "profile": cert.get("profile"),
        "B": cert.get("properties", {}).get("B"),
        "M4": cert.get("properties", {}).get("M4"),
        "M4_status": cert.get("properties", {}).get("M4_status"),
        "completeness": cert.get("completeness"),
        "version": cert.get("version"),
    }, ensure_ascii=False)
    inventory = json.dumps(lang.get("inventory", {}), ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>MICRO_BOOK_K0</title>
<style>
body{{margin:0;font-family:"Palatino Linotype",Palatino,serif;background:linear-gradient(160deg,#dfe8e2,#f3f0e8 55%,#ebe4d6);color:#1c1914}}
header{{padding:1.1rem 1.5rem;border-bottom:1px solid #b7c2b8}}
h1{{margin:0;font-size:1.55rem;letter-spacing:.02em}}
.sub{{color:#5f675f;font-size:.92rem;margin-top:.25rem}}
main{{display:grid;grid-template-columns:1.15fr .85fr;gap:1rem;padding:1rem 1.5rem}}
@media(max-width:900px){{main{{grid-template-columns:1fr}}}}
.panel{{background:rgba(255,255,255,.5);border:1px solid #c5d0c6;padding:1rem}}
.page{{background:#fbfaf6;border:1px solid #c2ccc3;padding:.7rem;margin:.35rem;min-width:7.5rem;display:inline-block;vertical-align:top}}
.word{{display:block;width:100%;margin:.22rem 0;padding:.35rem .5rem;border:1px solid #c5cec5;background:#f4f1ea;font:inherit;cursor:pointer}}
.word:disabled{{opacity:.34;cursor:not-allowed}}
.lab{{font-family:Consolas,monospace;font-size:.78rem;background:#1c211d;color:#e8efe8;padding:.7rem;white-space:pre-wrap;max-height:26rem;overflow:auto}}
button,select{{margin:.2rem;padding:.35rem .65rem;font:inherit}}
.badge{{display:inline-block;border:1px solid #9aa89c;padding:.1rem .4rem;margin-right:.3rem;font-size:.8rem}}
</style></head><body>
<header>
<h1>MICRO_BOOK K0</h1>
<div class="sub">K0.2 — tabella stati dal motore. Non LOCKED. Config: {cfg["config_id"]}</div>
</header>
<main>
<section class="panel">
<label>Modo <select id="mode"><option value="reader">Lettore</option><option value="lab">Laboratorio</option></select></label>
<span class="badge">Profilo certificato: {cert.get("profile")}</span>
<button type="button" id="reset">Nuova partita</button>
<button type="button" id="export">Esporta</button>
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
const PAGES={pages};
const STATE_INDEX={state_index};
const CERT={cert_js};
const INVENTORY={inventory};
let used=new Set(); let seq=[];
function allOcc(){{const a=[]; for(const p of PAGES) for(const o of p.occurrences) a.push({{...o,page:p.page_id}}); return a;}}
function rem(){{return allOcc().filter(o=>!used.has(o.occ_id));}}
function keyOf(ids){{return ids.join(",");}}
function lookup(){{
  const k=keyOf(seq.map(s=>s.occ_id));
  return STATE_INDEX[k] || {{label:"OPEN",legal_moves:rem().map(o=>({{occ_id:o.occ_id,form:o.form}})),forms:seq.map(s=>s.form)}};
}}
function render(){{
  const st=lookup();
  const host=document.getElementById("pages"); host.innerHTML="";
  const leg=new Set((st.legal_moves||[]).map(m=>m.occ_id));
  for(const p of PAGES){{
    const div=document.createElement("div"); div.className="page"; div.innerHTML=`<strong>${{p.page_id}}</strong>`;
    for(const o of p.occurrences){{
      const b=document.createElement("button"); b.className="word"; b.textContent=o.form;
      const closed=st.label==="CLOSED";
      b.disabled=used.has(o.occ_id)||closed||!leg.has(o.occ_id);
      b.onclick=()=>{{used.add(o.occ_id); seq.push(o); render();}};
      div.appendChild(b);
    }}
    host.appendChild(div);
  }}
  const forms=seq.map(s=>s.form);
  document.getElementById("trace").textContent=forms.join(" · ")||"(vuota)";
  document.getElementById("status").textContent="Stato: "+st.label;
  document.getElementById("flags").innerHTML=`<span class="badge">${{st.label}}</span><span class="badge">cert ${{CERT.profile}}</span>`;
  const mode=document.getElementById("mode").value;
  document.getElementById("lab").textContent = mode==="lab"
    ? JSON.stringify({{forms,state:st,inventory:INVENTORY,cert:CERT}},null,2)
    : "(modalita lettore — nessun suggerimento)";
}}
document.getElementById("reset").onclick=()=>{{used=new Set(); seq=[]; render();}};
document.getElementById("mode").onchange=render;
document.getElementById("export").onclick=()=>{{
  const blob=new Blob([JSON.stringify({{seq,state:lookup(),cert:CERT}},null,2)],{{type:"application/json"}});
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob); a.download="trace_k0.json"; a.click();
}};
render();
</script>
</body></html>
"""
    out = ROOT / "MICRO_BOOK_K0.html"
    out.write_text(html, encoding="utf-8")
    print(json.dumps({"wrote": str(out), "states": table["n_states"], "cert_profile": cert.get("profile")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
