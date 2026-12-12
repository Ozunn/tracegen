"""Cura Libreria: svuota frasi vecchie e ricostruisce corpus ammissibile."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from studio.services import phrase_library as PL
from studio.services import phrase_screening as PS
from studio.services import source_catalog as SC
from studio.services.project_store import load_project, save_project

ROOT = Path(__file__).resolve().parents[2]
CURATED = ROOT / "studio" / "data" / "sources" / "curated"
_JSONL_LIB = (
    ROOT
    / "Esperimenti"
    / "r00_d01_biblioteca"
    / "Biblioteca"
    / "ITALIAN_LIBRARY"
    / "ITALIAN_LIBRARY.jsonl"
)
_CASTELLANI = (
    ROOT
    / "Esperimenti"
    / "r00_d01_biblioteca"
    / "Biblioteca"
    / "ITALIAN_LIBRARY"
    / "raw"
    / "castellani_ia_djvu.txt"
)
_LEONARDO_SEED = CURATED / "_leonardo_seed.txt"
_WS = re.compile(r"\s+")
_SOFT = re.compile(r"[¬\-]\s*\n\s*")
_OCR_JUNK = re.compile(
    r"(?i)(introduzione|julien|legge|traduz|copyright|http|www\.|"
    r"suttacentral|bilara|buddha disse|\d+\.\d+)"
)
_TITLE = re.compile(r"^[A-ZÀÈÉÌÒÙ\s'\.\,\;\:\!\?\-]{8,60}$")
_VERSE_LEAD = re.compile(r"^(?:[i\*»>]|\d+)[\s.\-]+(.+)$")
_SKIP_TITLE = re.compile(
    r"(?i)introduzione|parte\b|tao t[eèé]|indice|prefazione|nota |capitolo\b"
)
_BULLET = re.compile(r"^[\-\*•]\s+")
_PASSPORT = "PHRASE_PASSPORT"


def _clean(text: str) -> str:
    t = (text or "").replace("\u00a0", " ")
    t = _WS.sub(" ", t).strip()
    t = t.replace("¬", "")
    return t


def clear_productive_library() -> dict[str, Any]:
    """Svuota frasi, alias e token Spezza; non tocca vocabolario/blacklist."""
    proj = load_project()
    n_ph = len(proj.get("phrases") or [])
    n_al = len(proj.get("aliases") or {})
    n_tok = len(proj.get("tokens") or [])
    proj["phrases"] = []
    proj["aliases"] = {}
    proj["tokens"] = []
    reg = list(proj.get("exclusion_registry") or [])
    kept: list[dict[str, Any]] = []
    removed_pass = 0
    for r in reg:
        if (
            r.get("object_type") == "frase"
            and (r.get("reason_code") or "") == _PASSPORT
        ):
            removed_pass += 1
            continue
        kept.append(r)
    proj["exclusion_registry"] = kept
    mix = dict(proj.get("mix") or {})
    mix["locks"] = {}
    proj["mix"] = mix
    pipe = dict(proj.get("pipeline") or {})
    pipe["P1"] = "empty"
    pipe["P2"] = "empty"
    pipe["P3"] = "empty"
    pipe["P4"] = "empty"
    proj["pipeline"] = pipe
    proj["updated"] = time.time()
    save_project(proj)
    return {
        "ok": True,
        "removed_phrases": n_ph,
        "removed_aliases": n_al,
        "removed_tokens": n_tok,
        "removed_passports": removed_pass,
        "kept_vocab": True,
        "kept_blacklist": True,
    }


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(rows)


def extract_tagore() -> dict[str, Any]:
    """Tagore Uccelli migranti da ITALIAN_LIBRARY (solo author Tagore)."""
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    if not _JSONL_LIB.is_file():
        return {"ok": False, "reason": "jsonl_missing", "n": 0}
    for ln in _JSONL_LIB.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        o = json.loads(ln)
        if o.get("author") != "Rabindranath Tagore":
            continue
        text = _clean(str(o.get("text_it") or ""))
        if not text or _OCR_JUNK.search(text):
            continue
        key = text.casefold()
        if key in seen:
            continue
        scr = PS.screen_text(text)
        if not scr.get("ok_mechanical"):
            continue
        seen.add(key)
        rows.append(
            {
                "text": text,
                "author": "Rabindranath Tagore",
                "theme": "esistenziale",
                "rights": "ADMISSIBLE",
                "license": "PD-IT-UE-translator-1918",
                "rights_verified": True,
                "translator_verified": True,
                "provenance": "Tagore Uccelli migranti Taglialatela 1918",
                "source_url": "https://archive.org",
                "collection_id": "tagore_uccelli_migranti",
            }
        )
    path = CURATED / "tagore_uccelli_migranti.jsonl"
    n = _write_jsonl(path, rows)
    return {"ok": True, "n": n, "path": str(path)}


def extract_laozi_castellani() -> dict[str, Any]:
    """Capitoli poetici Tao Te Ching da OCR Castellani (no introduzione)."""
    if not _CASTELLANI.is_file():
        return {"ok": False, "reason": "castellani_missing", "n": 0}
    raw = _CASTELLANI.read_text(encoding="utf-8", errors="replace")
    text = _SOFT.sub("", raw)
    lines = [ln.rstrip() for ln in text.splitlines()]
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if (
            _TITLE.match(s)
            and not _SKIP_TITLE.search(s)
            and any(c.isalpha() for c in s)
        ):
            buf: list[str] = []
            j = i + 1
            while j < len(lines) and j < i + 48:
                t = lines[j].strip()
                if not t:
                    j += 1
                    continue
                if _TITLE.match(t) and not _VERSE_LEAD.match(t):
                    break
                m = _VERSE_LEAD.match(t)
                if m:
                    frag = _clean(m.group(1))
                    if (
                        3 <= len(frag.split()) <= 18
                        and not _OCR_JUNK.search(frag)
                        and not re.search(r"\d{2,}", frag)
                    ):
                        buf.append(frag)
                    j += 1
                    continue
                if len(t.split()) > 22:
                    break
                j += 1
            for frag in buf:
                key = frag.casefold()
                if key in seen:
                    continue
                scr = PS.screen_text(frag)
                if not scr.get("ok_mechanical"):
                    continue
                seen.add(key)
                rows.append(
                    {
                        "text": frag,
                        "author": "Laozi",
                        "theme": "contemplativo",
                        "rights": "ADMISSIBLE",
                        "license": "PD-IT-UE-translator-1927",
                        "rights_verified": True,
                        "translator_verified": True,
                        "provenance": "Laozi Regola celeste Castellani (capitoli)",
                        "source_url": "https://archive.org",
                        "collection_id": "laozi_castellani_capitoli",
                        "chapter_title": s,
                    }
                )
            i = j
            continue
        i += 1
    path = CURATED / "laozi_castellani_capitoli.jsonl"
    n = _write_jsonl(path, rows)
    return {"ok": True, "n": n, "path": str(path)}


def extract_leonardo() -> dict[str, Any]:
    """Aforismi Leonardo da dump Wikisource (PD)."""
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    if not _LEONARDO_SEED.is_file():
        return {"ok": False, "reason": "leonardo_source_missing", "n": 0}
    raw = _LEONARDO_SEED.read_text(encoding="utf-8", errors="replace")
    for ln in raw.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("Leonardo"):
            continue
        if _BULLET.match(s):
            s = _BULLET.sub("", s)
        s = _clean(s)
        if len(s.split()) < 5 or len(s.split()) > 36:
            continue
        if _OCR_JUNK.search(s):
            continue
        if s.startswith("http") or "Wikisource" in s:
            continue
        key = s.casefold()
        if key in seen:
            continue
        scr = PS.screen_text(s)
        if not scr.get("ok_mechanical"):
            continue
        seen.add(key)
        rows.append(
            {
                "text": s,
                "author": "Leonardo da Vinci",
                "theme": "psicologia_vita",
                "rights": "ADMISSIBLE",
                "license": "PD-IT-UE-author-1519",
                "rights_verified": True,
                "translator_verified": True,
                "provenance": "Wikisource Aforismi novelle e profezie",
                "source_url": (
                    "https://it.wikisource.org/wiki/"
                    "Aforismi,_novelle_e_profezie"
                ),
                "collection_id": "leonardo_aforismi",
            }
        )
    path = CURATED / "leonardo_aforismi.jsonl"
    n = _write_jsonl(path, rows)
    return {"ok": True, "n": n, "path": str(path)}


def write_oracolo_riflessioni() -> dict[str, Any]:
    """Corpus author_owned: vita, rapporti, psiche, decisioni (tono Oracolo)."""
    texts = [
        "Chi ascolta senza difendersi impara ciò che già sapeva e non voleva vedere.",
        "Ogni scelta lascia una traccia: non solo nel mondo, ma nella persona che diventi.",
        "Il silenzio tra due persone può essere cura o distanza: dipende da chi lo abita.",
        "Non cercare certezza assoluta prima di agire; cerca onestà sufficiente per muoverti.",
        "La paura protegge, ma se resta sola decide al posto tuo.",
        "Perdonare non cancella il passato: cambia il peso con cui lo porti.",
        "Chi corre dietro all'approvazione perde la voce con cui potrebbe meritarla.",
        "La solitudine scelta nutre; la solitudine subita consuma.",
        "Un rapporto vive di presenza, non di promesse ripetute.",
        "Capire se stessi è un lavoro lento: ogni scorciatoia è un travestimento.",
        "La verità detta senza cura può ferire quanto una bugia detta con garbo.",
        "Non tutto ciò che senti è un ordine: a volte è solo un'eco antica.",
        "Decidere è accettare di perdere qualcosa: anche non decidere è una perdita.",
        "L'amore che controlla non è amore: è paura travestita da cura.",
        "Crescere significa lasciare versioni di te che un tempo ti sembravano necessarie.",
        "Il dolore chiede ascolto; se lo giudichi, si nasconde e torna più forte.",
        "Chi giudica troppo presto non ha spazio per cambiare idea.",
        "La libertà interiore nasce quando smetti di negoziare la tua dignità.",
        "Un pensiero ripetuto non è più vero: è solo più familiare.",
        "La compassione senza confini diventa sacrificio; i confini senza compassione diventano muro.",
        "Ricorda: puoi cambiare direzione senza disprezzare la strada già fatta.",
        "Nella notte della mente, una domanda onesta vale più di cento risposte facili.",
        "Chi non confronta le proprie ombre le proietta sugli altri.",
        "Il coraggio non è assenza di dubbio: è avanzare con il dubbio al fianco.",
        "Ogni fine contiene un inizio, ma solo se sai chiudere senza vendetta.",
        "La gratitudine non nega la ferita: le dà un posto senza lasciarle il trono.",
        "Se ascolti solo ciò che conferma, la realtà ti parlerà sempre meno.",
        "L'intimità nasce dove puoi essere imperfetto senza perdere rispetto.",
        "Il tempo non guarisce da solo: guarisce ciò che hai avuto il coraggio di attraversare.",
        "Non sei le tue emozioni: sei la capacità di abitarle senza esserne prigioniero.",
        "La saggezza comincia quando smetti di vincere conversazioni e inizi a capire vite.",
        "Un'abitudine diventa destino se non la interroghi.",
        "La tenerezza è forza che non ha bisogno di dimostrarsi.",
        "Chi cerca solo sicurezza non trova pace: trova un recinto.",
        "Lascia che il dubbio ti renda umile, non immobile.",
        "Il significato della vita non si riceve: si costruisce nelle scelte quotidiane.",
        "Quando taci per paura, il non detto cresce e chiede più spazio.",
        "La fiducia si guadagna nei piccoli atti ripetuti, non nei grandi giuramenti.",
        "Osserva i tuoi impulsi: lì si nasconde ciò che ancora non hai nominato.",
        "Essere presenti a se stessi è il primo atto di rispetto verso gli altri.",
    ]
    rows = []
    for t in texts:
        rows.append(
            {
                "text": t,
                "author": "Oracolo Tracegen",
                "theme": "riflessione_vita",
                "rights": "author_owned",
                "license": "author_owned",
                "rights_verified": True,
                "provenance": "Corpus riflessivo Oracolo (vita/rapporti/psiche)",
                "source_url": "",
                "collection_id": "oracolo_riflessioni",
            }
        )
    path = CURATED / "oracolo_riflessioni.jsonl"
    n = _write_jsonl(path, rows)
    return {"ok": True, "n": n, "path": str(path)}


def rebuild_curated_files() -> dict[str, Any]:
    parts = {
        "tagore": extract_tagore(),
        "laozi": extract_laozi_castellani(),
        "leonardo": extract_leonardo(),
        "oracolo": write_oracolo_riflessioni(),
    }
    total = sum(int(v.get("n") or 0) for v in parts.values())
    return {"ok": True, "parts": parts, "total_units": total}


def ingest_curated(*, clear_first: bool = True) -> dict[str, Any]:
    """Svuota (opzionale), ricostruisce file curati, importa dal catalogo."""
    cleared = clear_productive_library() if clear_first else {"ok": True, "skipped": True}
    built = rebuild_curated_files()
    imported = SC.import_all_validated()
    screened = PS.screen_all_phrases(persist=True)
    proj = load_project()
    return {
        "ok": True,
        "cleared": cleared,
        "built": built,
        "imported": imported,
        "screened": {
            "n": screened.get("n"),
            "counts": screened.get("counts"),
            "rights_counts": screened.get("rights_counts"),
        },
        "total_phrases": len(proj.get("phrases") or []),
        "total_aliases": len(proj.get("aliases") or {}),
        "note_gibran": (
            "Gibran IT PD non acquisito: tono rapporti/esistenza "
            "coperto da oracolo_riflessioni (author_owned), non testo Gibran."
        ),
    }
