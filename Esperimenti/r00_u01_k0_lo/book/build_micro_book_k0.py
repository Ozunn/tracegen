"""MICRO_BOOK_K0.html dalla config verificata."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    ver = json.loads((ROOT / "results" / "EXACT_VERIFICATION.json").read_text(encoding="utf-8"))
    pages = json.dumps(cfg["pages"], ensure_ascii=False)
    seqs = json.dumps(cfg.get("all_physical_sequences", []), ensure_ascii=False)
    cert = json.dumps({"config_id": cfg["config_id"], "B": cfg.get("B"), "M4": ver.get("verifier", {}).get("M4"), "status": "CERTIFICATE_PROPOSED"}, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>MICRO_BOOK_K0</title>
<style>
body{{margin:0;font-family:Georgia,serif;background:linear-gradient(165deg,#e8e0d2,#f6f1e8);color:#1a1510}}
header{{padding:1rem 1.4rem;border-bottom:1px solid #cfc3b0}}
h1{{margin:0;font-size:1.5rem}}
.sub{{color:#6e655a;font-size:.9rem}}
main{{display:grid;grid-template-columns:1.2fr .8fr;gap:1rem;padding:1rem 1.4rem}}
@media(max-width:900px){{main{{grid-template-columns:1fr}}}}
.panel{{background:rgba(255,255,255,.55);border:1px solid #d2c6b4;padding:1rem}}
.page{{background:#fffaf2;border:1px solid #cbbba6;padding:.7rem;margin:.4rem;min-width:8rem;display:inline-block;vertical-align:top}}
.word{{display:block;width:100%;margin:.25rem 0;padding:.35rem .5rem;border:1px solid #cfc3b2;background:#f8f3ea;font:inherit;cursor:pointer}}
.word:disabled{{opacity:.35;cursor:not-allowed}}
.lab{{font-family:Consolas,monospace;font-size:.8rem;background:#1e1a16;color:#f0e6d8;padding:.7rem;white-space:pre-wrap;max-height:24rem;overflow:auto}}
button,select{{margin:.2rem;padding:.35rem .65rem;font:inherit}}
.badge{{display:inline-block;border:1px solid #b9a790;padding:.1rem .4rem;margin-right:.3rem;font-size:.8rem}}
</style></head><body>
<header><h1>MICRO_BOOK K0</h1>
<div class="sub">Nucleo sperimentale — non LOCKED. Config: {cfg["config_id"]}</div></header>
<main>
<section class="panel">
<label>Modo <select id="mode"><option value="reader">Lettore</option><option value="lab">Laboratorio</option></select></label>
<label>Profilo <select id="profile"><option>P3</option><option>P0</option></select></label>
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
const SEQUENCES={seqs};
const CERT={cert};
const CAT={{tutto:"INDEF",cambia:"V1",nasce:"V1",dura:"V1",oggi:"ADV"}};
function closed(forms){{
  if(forms.length!==3) return false;
  const cats=forms.map(f=>CAT[f]);
  if(cats.some(x=>!x)) return false;
  return [...cats].sort().join()==="ADV,INDEF,V1";
}}
let used=new Set(); let seq=[];
function allOcc(){{const a=[]; for(const p of PAGES) for(const o of p.occurrences) a.push({{...o,page:p.page_id}}); return a;}}
function rem(){{return allOcc().filter(o=>!used.has(o.occ_id));}}
function legal(){{
  const profile=document.getElementById("profile").value;
  const r=rem();
  if(profile==="P3") return r;
  // P0 guidato: occ_id minimo
  if(!r.length) return [];
  const m=r.slice().sort((a,b)=>a.occ_id.localeCompare(b.occ_id))[0];
  return [m];
}}
function render(){{
  const host=document.getElementById("pages"); host.innerHTML="";
  const leg=new Set(legal().map(o=>o.occ_id));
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
  const forms=seq.map(s=>s.form);
  document.getElementById("trace").textContent=forms.join(" · ")||"(vuota)";
  let label="OPEN";
  if(closed(forms)) label="CLOSED";
  else if(forms.length && rem().length===0) label="DEAD";
  else if(!forms.length) label="OPEN";
  document.getElementById("status").textContent="Stato: "+label;
  document.getElementById("flags").innerHTML=`<span class="badge">${{label}}</span><span class="badge">${{document.getElementById("profile").value}}</span>`;
  const mode=document.getElementById("mode").value;
  document.getElementById("lab").textContent = mode==="lab"
    ? JSON.stringify({{forms,label,objects:forms.map(f=>({{form:f,cat:CAT[f]}})),remaining:rem().map(x=>x.form),sequences:SEQUENCES,cert:CERT}},null,2)
    : "(modalità lettore)";
}}
document.getElementById("reset").onclick=()=>{{used=new Set(); seq=[]; render();}};
document.getElementById("export").onclick=()=>{{
  const blob=new Blob([JSON.stringify({{seq,profile:document.getElementById("profile").value}},null,2)],{{type:"application/json"}});
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob); a.download="trace_k0.json"; a.click();
}};
document.getElementById("mode").onchange=render;
document.getElementById("profile").onchange=()=>{{used=new Set(); seq=[]; render();}};
render();
</script></body></html>"""
    out = ROOT / "MICRO_BOOK_K0.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, out.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
