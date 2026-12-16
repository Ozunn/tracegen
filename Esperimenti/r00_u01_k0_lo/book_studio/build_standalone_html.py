"""HTML autonomo con un bundle piccolo inline (condivisibile GPT/autore)."""
from __future__ import annotations

import json
from pathlib import Path

STUDIO = Path(__file__).resolve().parent


def main() -> int:
    css = (STUDIO / "studio.css").read_text(encoding="utf-8")
    js = (STUDIO / "studio.js").read_text(encoding="utf-8")
    # prefer CURRENT (S00+); fallback storici
    bundles = sorted((STUDIO / "bundles").glob("*.json")) if (STUDIO / "bundles").exists() else []
    prefer = [b for b in bundles if b.name == "CURRENT_BOOK.json"]
    if not prefer:
        prefer = [b for b in bundles if "diverse_mono_8" in b.name]
    if not prefer:
        prefer = [b for b in bundles if "k0_s08" in b.name]
    if not prefer and bundles:
        prefer = [bundles[0]]
    if not prefer:
        print("no bundles")
        return 1
    data = json.loads(prefer[0].read_text(encoding="utf-8"))
    # patch boot to use inline DATA
    js_inline = js.replace(
        "async function boot() {\n    const res = await fetch(\"catalog_index.json\");\n    state.index = await res.json();\n    renderControls();\n    if (state.index.configs.length) await loadBundle(state.index.configs[0].bundle);\n  }",
        "async function boot() {\n    state.index = window.TRACEGEN_INDEX;\n    state.bundle = window.TRACEGEN_BUNDLE;\n    renderControls();\n    renderAll();\n  }",
    ).replace(
        "async function loadBundle(path) {\n    const res = await fetch(path);\n    state.bundle = await res.json();",
        "async function loadBundle(path) {\n    if (path === \"inline\" || (window.TRACEGEN_BUNDLE && !path)) {\n      state.bundle = window.TRACEGEN_BUNDLE;\n    } else if (window.TRACEGEN_BUNDLE && path === \"inline\") {\n      state.bundle = window.TRACEGEN_BUNDLE;\n    } else {\n      try {\n        const res = await fetch(path);\n        state.bundle = await res.json();\n      } catch (e) {\n        state.bundle = window.TRACEGEN_BUNDLE;\n      }\n    }"
    )
    index = {
        "version": "standalone_022",
        "configs": [{
            "id": data.get("id"),
            "title": data.get("title"),
            "profile": data.get("profile"),
            "tags": data.get("tags") or [],
            "bundle": "inline",
            "n_pages": len(data.get("pages") or []),
            "n_occ": sum(len(p.get("occurrences") or []) for p in data.get("pages") or []),
        }],
    }
    html = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>TRACEGEN — BOOK STUDIO (standalone)</title>
<style>
{css}
</style>
</head>
<body>
  <div class="topbar">
    <h1>TRACEGEN — BOOK STUDIO</h1>
    <div class="sub">Versione HTML autonoma · bundle inline · offline</div>
  </div>
  <div class="layout">
    <aside class="panel" id="left">
      <h2>Controlli</h2>
      <label>Libro / configurazione
        <select id="cfg"></select>
      </label>
      <label>Modalita
        <select id="mode"><option value="reader">Lettore</option><option value="lab">Laboratorio</option></select>
      </label>
      <label>Direzione (P1)
        <select id="dir"><option value="1">avanti</option><option value="-1">indietro</option></select>
      </label>
      <p><strong>Profilo:</strong> <span id="profileInfo">—</span></p>
      <p class="warn" id="genInfo">—</p>
      <button type="button" id="reset">Nuova traccia / Reset</button>
      <button type="button" id="export">Esporta traccia</button>
      <button type="button" id="playPath">Apri percorso catalogo (Lab)</button>
      <p class="warn">Standalone: una sola configurazione inline. Per tutte: Avvia_Tracegen_Book_Studio.cmd</p>
    </aside>
    <main class="panel book-stage">
      <div id="bookScale" class="spread" aria-label="Libro a doppia pagina">
        <div class="page left" id="pageL"></div>
        <div class="page right" id="pageR"></div>
      </div>
      <div class="navrow">
        <button class="row" type="button" id="prev">Precedente</button>
        <button class="row" type="button" id="next">Successiva</button>
        <button class="row" type="button" id="rand">Apertura casuale</button>
        <input id="gotoNum" type="number" min="1" style="width:4.5rem" placeholder="pag"/>
        <button class="row" type="button" id="goto">Vai</button>
        <button class="row" type="button" id="zoomOut">Zoom -</button>
        <button class="row" type="button" id="zoomIn">Zoom +</button>
      </div>
      <div id="spreadLabel" class="sub"></div>
    </main>
    <aside class="panel" id="right">
      <h2>Traccia</h2>
      <div class="trace" id="trace">(vuota)</div>
      <div id="flags"></div>
      <div class="lab hidden" id="lab"></div>
    </aside>
  </div>
<script>
window.TRACEGEN_INDEX = {json.dumps(index, ensure_ascii=False)};
window.TRACEGEN_BUNDLE = {json.dumps(data, ensure_ascii=False)};
{js_inline}
</script>
</body>
</html>
"""
    out = STUDIO / "TRACEGEN_BOOK_STUDIO_STANDALONE.html"
    out.write_text(html, encoding="utf-8")
    print(json.dumps({"out": str(out.name), "bytes": out.stat().st_size, "bundle": prefer[0].name}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
