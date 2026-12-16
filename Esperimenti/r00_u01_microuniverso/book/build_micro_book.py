"""Genera MICRO_BOOK_U01.html dai dati reali della configurazione."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(config: dict, verify_summary: dict) -> str:
    pages_json = json.dumps(config["pages"], ensure_ascii=False)
    targets_json = json.dumps(config.get("target_surfaces", []), ensure_ascii=False)
    cert = json.dumps(verify_summary, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>MICRO_BOOK_U01</title>
<style>
:root {{ --ink:#1c1814; --paper:#f3efe6; --accent:#6a3b2a; --muted:#7a7268; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:"Palatino Linotype",Palatino,serif; background:linear-gradient(160deg,#ebe4d7,#f7f2ea 45%,#e7dfd2); color:var(--ink); }}
header {{ padding:1.2rem 1.5rem; border-bottom:1px solid #d2c8b8; }}
h1 {{ margin:0; font-size:1.6rem; letter-spacing:.04em; }}
.sub {{ color:var(--muted); font-size:.95rem; margin-top:.35rem; }}
main {{ display:grid; grid-template-columns:1.2fr .8fr; gap:1rem; padding:1rem 1.5rem 2rem; }}
@media (max-width:900px) {{ main {{ grid-template-columns:1fr; }} }}
.panel {{ background:rgba(255,255,255,.55); border:1px solid #d7cebf; padding:1rem; }}
.pages {{ display:flex; flex-wrap:wrap; gap:.75rem; }}
.page {{ min-width:9rem; flex:1; background:#fffaf2; border:1px solid #cbbba6; padding:.8rem; min-height:8rem; }}
.page h3 {{ margin:.1rem 0 .6rem; font-size:.95rem; color:var(--accent); }}
.word {{ display:block; width:100%; text-align:left; margin:.25rem 0; padding:.35rem .5rem; border:1px solid #cfc3b2; background:#f8f3ea; cursor:pointer; font:inherit; }}
.word:disabled {{ opacity:.35; cursor:not-allowed; }}
.word:hover:not(:disabled) {{ background:#efe6d8; }}
.trace {{ font-size:1.15rem; min-height:2.5rem; }}
.badge {{ display:inline-block; padding:.15rem .45rem; border:1px solid #b9a790; margin-right:.3rem; font-size:.8rem; }}
.lab {{ font-family:Consolas,monospace; font-size:.82rem; white-space:pre-wrap; background:#1e1a16; color:#f0e6d8; padding:.75rem; max-height:22rem; overflow:auto; }}
.controls button, .controls select {{ margin:.2rem .35rem .2rem 0; padding:.4rem .7rem; font:inherit; background:var(--accent); color:#fff; border:0; cursor:pointer; }}
.controls select {{ background:#fff; color:var(--ink); border:1px solid #b9a790; }}
.warn {{ color:#7a2e1d; font-size:.9rem; }}
</style>
</head>
<body>
<header>
  <h1>MICRO_BOOK U01</h1>
  <div class="sub">Laboratorio sperimentale — non certificato LOCK. Nessuna IA runtime.</div>
</header>
<main>
  <section class="panel">
    <div class="controls">
      <label>Modo
        <select id="mode"><option value="reader">Lettore</option><option value="lab">Laboratorio</option></select>
      </label>
      <label>Profilo
        <select id="profile"><option>P3</option><option>P0</option><option>P1</option><option>P2</option></select>
      </label>
      <button type="button" id="reset">Nuova partita</button>
      <button type="button" id="export">Esporta traccia</button>
    </div>
    <p class="warn" id="statusLine">Stato: —</p>
    <div class="pages" id="pages"></div>
  </section>
  <section class="panel">
    <h2>Traccia</h2>
    <div class="trace" id="trace"></div>
    <p id="flags"></p>
    <h2>Laboratorio</h2>
    <div class="lab" id="lab">Avvia una scelta…</div>
  </section>
</main>
<script>
const PAGES = {pages_json};
const TARGETS = {targets_json};
const CERT = {cert};
const L_PATTERNS = {{
  // verificatore client mirror minimale (stesse regole G1 U01 essenziali)
}};
const NOUNS = {{tempo:"M",silenzio:"M",dubbio:"M",pensiero:"M",cielo:"M",mondo:"M",sguardo:"M",memoria:"F",mente:"F",quiete:"F",paura:"F",terra:"F",strada:"F",distanza:"F",ferita:"F"}};
const V1 = new Set(["cambia","nasce","dura","ascolta"]);
const V2 = new Set(["cura","lascia","trova","nasconde","diventa","ascolta","cambia"]);
const DET = new Set(["il","lo","la","ogni"]);
const ADJ = {{fragile:"MF",grande:"MF",nuovo:"M",nuova:"F"}};
function needsLo(n){{return /^(z|gn|ps|pn|x)/.test(n)||(/^s[^aeiouàèéìòù]/.test(n));}}
function detOk(d,n){{const g=NOUNS[n]; if(!g) return false; if(d==="ogni") return true; if(d==="la") return g==="F"; if(g!=="M") return false; if(d==="lo") return needsLo(n); if(d==="il") return !needsLo(n); return false;}}
function adjOk(n,a){{const g=NOUNS[n], ag=ADJ[a]; if(!g||!ag) return false; return ag==="MF"||ag===g;}}
function verify(forms){{
  const t=forms.map(x=>x.toLowerCase()); const n=t.length; if(n<3) return {{status:"OPEN", reason:"min_len"}};
  const known=new Set([...DET,...Object.keys(NOUNS),...V1,...V2,...Object.keys(ADJ),"è","nel","senza","non"]);
  if(t.some(x=>!known.has(x))) return {{status:"DEADish", reason:"ood"}};
  function ok(){{return {{status:"CLOSED"}};}}
  if(n===3 && DET.has(t[0]) && NOUNS[t[1]] && V1.has(t[2]) && detOk(t[0],t[1])) return ok();
  if(n===5 && DET.has(t[0]) && NOUNS[t[1]] && V2.has(t[2]) && DET.has(t[3]) && NOUNS[t[4]] && detOk(t[0],t[1]) && detOk(t[3],t[4])) return ok();
  if(n===4 && DET.has(t[0]) && NOUNS[t[1]] && t[2]==="è" && ADJ[t[3]] && detOk(t[0],t[1]) && adjOk(t[1],t[3])) return ok();
  if(n===4 && t[0]==="non" && DET.has(t[1]) && NOUNS[t[2]] && V1.has(t[3]) && detOk(t[1],t[2])) return ok();
  if(n===6 && t[0]==="non" && DET.has(t[1]) && NOUNS[t[2]] && V2.has(t[3]) && DET.has(t[4]) && NOUNS[t[5]] && detOk(t[1],t[2]) && detOk(t[4],t[5])) return ok();
  if(n===5 && DET.has(t[0]) && NOUNS[t[1]] && V1.has(t[2]) && t[3]==="nel" && NOUNS[t[4]] && detOk(t[0],t[1]) && NOUNS[t[4]]==="M") return ok();
  if(n===5 && DET.has(t[0]) && NOUNS[t[1]] && V2.has(t[2]) && t[3]==="senza" && NOUNS[t[4]] && detOk(t[0],t[1])) return ok();
  return {{status:"OPEN", reason:"no_parse_yet"}};
}}
let used=new Set(); let seq=[]; let curPage=null; let direction=null;
function allOcc(){{const a=[]; for(const p of PAGES) for(const o of p.occurrences) a.push({{...o, page:p.page_id}}); return a;}}
function remaining(){{return allOcc().filter(o=>!used.has(o.occ_id));}}
function legalOcc(){{
  const profile=document.getElementById("profile").value;
  const rem=remaining();
  if(profile==="P3"||profile==="P0"||curPage===null) return rem;
  const order=PAGES.map(p=>p.page_id); const idx=order.indexOf(curPage);
  if(profile==="P1"){{ const d=direction||1; const nxt=order[(idx+d+order.length)%order.length]; return rem.filter(o=>o.page===nxt); }}
  if(profile==="P2"){{ const out=[]; for(const d of [-1,1]){{ const nxt=order[(idx+d+order.length)%order.length]; out.push(...rem.filter(o=>o.page===nxt)); }} return out; }}
  return rem;
}}
function render(){{
  const host=document.getElementById("pages"); host.innerHTML="";
  const legal=new Set(legalOcc().map(o=>o.occ_id));
  for(const p of PAGES){{
    const div=document.createElement("div"); div.className="page";
    div.innerHTML=`<h3>${{p.page_id}}</h3>`;
    for(const o of p.occurrences){{
      const b=document.createElement("button"); b.className="word"; b.textContent=o.form; b.disabled=used.has(o.occ_id)||!legal.has(o.occ_id);
      // modo lettore: non bloccare DEAD — se non legale per profilo, resta disabled; se legale, sempre cliccabile anche se porta a DEAD
      b.onclick=()=>choose(o,p.page_id);
      div.appendChild(b);
    }}
    host.appendChild(div);
  }}
  const forms=seq.map(s=>s.form);
  document.getElementById("trace").textContent=forms.join(" · ")||"(vuota)";
  const v=verify(forms);
  let label=v.status;
  if(forms.length>=3 && v.status!=="CLOSED" && remaining().length===0) label="DEAD";
  else if(v.status==="CLOSED") label="CLOSED";
  else if(forms.length && remaining().length) label="OPEN?";
  document.getElementById("statusLine").textContent="Stato traccia: "+label+" | usate "+used.size+"/"+allOcc().length;
  document.getElementById("flags").innerHTML=`<span class="badge">${{label}}</span><span class="badge">profilo ${{document.getElementById("profile").value}}</span>`;
  const mode=document.getElementById("mode").value;
  const lab=document.getElementById("lab");
  if(mode==="lab"){{
    lab.textContent=JSON.stringify({{forms, label, verify:v, remaining:remaining().map(x=>x.form), targets:TARGETS, cert_summary:CERT}}, null, 2);
  }} else {{
    lab.textContent="(modalità lettore: diagnostica nascosta)";
  }}
}}
function choose(o, page){{
  const profile=document.getElementById("profile").value;
  if(curPage!==null && profile==="P1" && direction===null) direction=1;
  if(curPage!==null && profile==="P1"){{
    const order=PAGES.map(p=>p.page_id); const idx=order.indexOf(curPage);
    const expect=order[(idx+(direction||1)+order.length)%order.length];
    if(page!==expect) return;
  }}
  used.add(o.occ_id); seq.push(o); curPage=page;
  if(profile==="P1" && direction===null) direction=1;
  render();
}}
document.getElementById("reset").onclick=()=>{{used=new Set(); seq=[]; curPage=null; direction=null; render();}};
document.getElementById("export").onclick=()=>{{
  const blob=new Blob([JSON.stringify({{seq, profile:document.getElementById("profile").value}},null,2)],{{type:"application/json"}});
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob); a.download="trace_u01.json"; a.click();
}};
document.getElementById("mode").onchange=render;
document.getElementById("profile").onchange=()=>{{used=new Set(); seq=[]; curPage=null; direction=null; render();}};
render();
</script>
</body>
</html>
"""


def main() -> int:
    # Libro interattivo: pack lettore (riformulazioni). Math certificata resta su config_candidate.
    reader = ROOT / "book" / "config_reader.json"
    cand = ROOT / "book" / "config_candidate.json"
    cfg = json.loads(reader.read_text(encoding="utf-8")) if reader.exists() else json.loads(cand.read_text(encoding="utf-8"))
    summary_path = ROOT / "results" / "VERIFY_SUMMARY.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {"status": "UNKNOWN"}
    summary = {
        **summary,
        "html_config_id": cfg.get("config_id"),
        "math_config_id": json.loads(cand.read_text(encoding="utf-8")).get("config_id") if cand.exists() else None,
        "lock": False,
    }
    html = build(cfg, summary)
    out = ROOT / "MICRO_BOOK_U01.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, "bytes", out.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
