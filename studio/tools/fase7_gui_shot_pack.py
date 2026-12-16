"""Collaudo Fase 7: comandi file + PrintWindow (Editorial Studio)."""
from __future__ import annotations

import ctypes
import json
import time
from ctypes import wintypes
from pathlib import Path

from PIL import Image

from studio.services import fase7_ui_cmd as UIC

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio" / "out" / "screens_fase7_rev3"
LOG = OUT / "GUI_ACTIONS_LOG.json"
SAMPLE = "Una pe7sona nel 2026 ascolta le do nne sapienti."
SAMPLE_CTX = "Talvolta una certezza … [testo interrotto]"

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32


class RECT(ctypes.Structure):
    _fields_ = [
        ("L", ctypes.c_long),
        ("T", ctypes.c_long),
        ("R", ctypes.c_long),
        ("B", ctypes.c_long),
    ]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", ctypes.c_uint32),
        ("biWidth", ctypes.c_int32),
        ("biHeight", ctypes.c_int32),
        ("biPlanes", ctypes.c_uint16),
        ("biBitCount", ctypes.c_uint16),
        ("biCompression", ctypes.c_uint32),
        ("biSizeImage", ctypes.c_uint32),
        ("biXPelsPerMeter", ctypes.c_int32),
        ("biYPelsPerMeter", ctypes.c_int32),
        ("biClrUsed", ctypes.c_uint32),
        ("biClrImportant", ctypes.c_uint32),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", ctypes.c_uint32 * 3)]


def find_tracegen() -> int:
    found: list[tuple[int, int]] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd: int, _lp: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        buf = ctypes.create_unicode_buffer(400)
        user32.GetWindowTextW(hwnd, buf, 400)
        if "Editorial Studio" not in (buf.value or ""):
            return True
        r = RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(r))
        area = max(0, r.R - r.L) * max(0, r.B - r.T)
        if area > 400 * 300:
            found.append((area, int(hwnd)))
        return True

    user32.EnumWindows(cb, 0)
    if not found:
        raise RuntimeError("Tracegen Editorial Studio window not found")
    found.sort(reverse=True)
    return found[0][1]


def force_fg(hwnd: int) -> None:
    fg = user32.GetForegroundWindow()
    tid_fg = user32.GetWindowThreadProcessId(fg, None)
    tid_tg = user32.GetWindowThreadProcessId(hwnd, None)
    user32.AttachThreadInput(tid_fg, tid_tg, True)
    user32.ShowWindow(hwnd, 9)
    user32.BringWindowToTop(hwnd)
    user32.SetForegroundWindow(hwnd)
    user32.AttachThreadInput(tid_fg, tid_tg, False)
    time.sleep(0.25)


def capture(hwnd: int, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    force_fg(hwnd)
    r = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = max(1, r.R - r.L), max(1, r.B - r.T)
    hdc = user32.GetWindowDC(hwnd)
    mem = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mem, bmp)
    user32.PrintWindow(hwnd, mem, 2)
    bi = BITMAPINFO()
    bi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bi.bmiHeader.biWidth = w
    bi.bmiHeader.biHeight = -h
    bi.bmiHeader.biPlanes = 1
    bi.bmiHeader.biBitCount = 32
    buf = (ctypes.c_ubyte * (w * h * 4))()
    gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer("RGBA", (w, h), bytes(buf), "raw", "BGRA", 0, 1)
    path = OUT / f"{name}.png"
    img.convert("RGB").save(path)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(hwnd, hdc)
    return path


def click_client(hwnd: int, cx: int, cy: int) -> None:
    force_fg(hwnd)
    pt = wintypes.POINT(cx, cy)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    user32.SetCursorPos(pt.x, pt.y)
    time.sleep(0.05)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    user32.mouse_event(0x0004, 0, 0, 0, 0)
    time.sleep(0.35)


def client_size(hwnd: int) -> tuple[int, int]:
    r = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    return max(1, r.R - r.L), max(1, r.B - r.T)


def run_cmd(hwnd: int, cmd: str, timeout_s: float = 12.0, **extra) -> dict:
    UIC.queue_cmd(cmd, **extra)
    # Misura full-library puo' richiedere piu' di 10s.
    to = 90.0 if cmd == "misura" else timeout_s
    ack = UIC.wait_ack(timeout_s=to)
    time.sleep(0.45)
    force_fg(hwnd)
    return ack


def main() -> int:
    hwnd = find_tracegen()
    force_fg(hwnd)
    log: list[dict] = []

    def shot(name: str, note: str) -> None:
        p = capture(hwnd, name)
        log.append({"shot": name, "note": note, "path": str(p), "bytes": p.stat().st_size})
        print("SHOT", name, p.stat().st_size)

    # Libreria: solo stati raggiungibili dai controlli reali (no set_panel cosmetico).
    run_cmd(hwnd, "goto_station", station=1)
    time.sleep(0.8)
    shot("05_LIBRERIA_SANIFICATA", "Libreria attiva (stato reale)")

    # 01 — stato import/sorgenti con dati reali del progetto (non fixture inventate)
    from studio.services.project_store import load_project as _lp

    live0 = _lp()
    src_hint = ""
    for row in live0.get("phrases") or []:
        if isinstance(row, dict) and (row.get("source") or row.get("batch")):
            src_hint = str(row.get("source") or row.get("batch") or "")
            break
    if not src_hint:
        src_hint = "batch B000 / sorgenti validate in Libreria"
    run_cmd(
        hwnd,
        "show_panel",
        raw="Sorgente attiva (live): " + src_hint,
        proposed="Usa la striscia sorgenti sopra per caricare file validati.",
        action="IMPORT_FONTE",
        status="Zona import: dati reali progetto, nessun demo_*",
    )
    time.sleep(0.6)
    shot("01_IMPORTAZIONE_FONTE", "status import con sorgente live")

    # 04 — testo grezzo nel campo reale
    run_cmd(hwnd, "fill_raw", text=SAMPLE)
    time.sleep(0.5)
    shot("04_RICOSTRUZIONE_CONTESTO", "campo originale grezzo")

    ack = run_cmd(hwnd, "analizza", text=SAMPLE, id="gui1")
    print("ACK analizza", ack.get("action"), (ack.get("proposed_text") or "")[:60])
    time.sleep(0.6)
    shot("02_SANIFICAZIONE_PRIMA_DOPO", "dopo analizza SAMPLE")

    ack3 = run_cmd(hwnd, "analizza", text=SAMPLE_CTX, id="gui_ctx")
    print("ACK analizza_ctx", ack3.get("action"), (ack3.get("proposed_text") or "")[:60])
    time.sleep(0.6)
    shot("03_CORREZIONE_INCERTA", "NEEDS_CONTEXT reale")

    ack = run_cmd(hwnd, "analizza", text=SAMPLE, id="gui1")
    ack = run_cmd(
        hwnd,
        "session_apply",
        text=SAMPLE,
        proposed=str(ack.get("proposed_text") or SAMPLE),
    )
    print("ACK apply", ack.get("ok"), ack.get("session_id"))
    time.sleep(0.5)
    shot("11_APPLICAZIONE_E_RIPRISTINO", "dopo apply staging")
    sid = str(ack.get("session_id") or "")
    if sid:
        run_cmd(hwnd, "session_revert", session_id=sid)

    # Misura intera libreria (limit=0)
    ack = run_cmd(hwnd, "misura", limit=0, label="gui")
    print(
        "ACK misura",
        ack.get("by_proposal"),
        "n=",
        ack.get("n"),
        "lib=",
        ack.get("project_phrase_n"),
        "demo=",
        ack.get("demo_fixtures"),
    )
    time.sleep(1.2)
    shot("07_REVISIONE_PANORAMICA", "misura intera libreria")
    samples = ack.get("samples") if isinstance(ack.get("samples"), dict) else {}
    if samples.get("RECUPERA"):
        run_cmd(
            hwnd,
            "preview_proposal",
            proposal="RECUPERA",
            text=str(samples.get("RECUPERA")),
            reason="da sessione misura",
        )
        time.sleep(0.7)
        shot("08_PROPOSTA_RECUPERO", "campione reale RECUPERA")
    elif samples.get("CORREGGI"):
        # Corpus curato puo' non avere RECUPERA: mostriamo CORREGGI reale (no demo).
        run_cmd(
            hwnd,
            "preview_proposal",
            proposal="CORREGGI",
            text=str(samples.get("CORREGGI")),
            reason="RECUPERA assente; campione CORREGGI da misura full",
        )
        time.sleep(0.7)
        shot("08_PROPOSTA_RECUPERO", "CORREGGI reale (RECUPERA assente in corpus)")
    else:
        run_cmd(
            hwnd,
            "show_panel",
            raw="Misura full: nessun RECUPERA/CORREGGI nel campione",
            proposed=str(ack.get("by_proposal") or {}),
            action="RECUPERA_ASSENTE",
            status="Stato onesto: corpus senza proposte di recupero",
        )
        time.sleep(0.6)
        shot("08_PROPOSTA_RECUPERO", "stato onesto assenza RECUPERA")
    if samples.get("SOSPENDI"):
        run_cmd(
            hwnd,
            "preview_proposal",
            proposal="SOSPENDI",
            text=str(samples.get("SOSPENDI")),
            reason="da sessione misura",
        )
        time.sleep(0.7)
        shot("09_PROPOSTA_SOSPENSIONE", "campione reale SOSPENDI")
    elif samples.get("VERIFICA_CONTESTO"):
        run_cmd(
            hwnd,
            "preview_proposal",
            proposal="VERIFICA_CONTESTO",
            text=str(samples.get("VERIFICA_CONTESTO")),
            reason="pertinenza da misura",
        )
        time.sleep(0.7)
        shot("09_PROPOSTA_SOSPENSIONE", "VERIFICA_CONTESTO al posto di SOSPENDI assente")
    else:
        shot("09_PROPOSTA_SOSPENSIONE", "nessun SOSPENDI in corpus (stato misura)")

    ack = run_cmd(hwnd, "import_p000")
    print("ACK import", ack.get("n_accepted"), ack.get("ok"), ack.get("path"))
    time.sleep(0.7)
    shot("12_IMPORTAZIONE_PILASTRI", "dopo import P000 (status reale)")
    # 14: dettaglio report patrimonio (dati reali dall'ack import)
    rep = ack.get("report") if isinstance(ack.get("report"), dict) else {}
    run_cmd(
        hwnd,
        "show_panel",
        raw="Report pilastri staging: " + str(ack.get("path") or ""),
        proposed=json.dumps(rep, ensure_ascii=False)[:500]
        if rep
        else "n_accepted=" + str(ack.get("n_accepted")),
        action="REPORT_P000",
        status="Report patrimonio da import (staging)",
    )
    time.sleep(0.7)
    shot("14_REPORT_PATRIMONIO", "report P000 in pannello")

    from studio.services.project_store import load_project

    live = load_project()
    phrases = live.get("phrases") or []
    lock_id = ""
    for row in phrases:
        if not isinstance(row, dict):
            continue
        scr = row.get("screen") if isinstance(row.get("screen"), dict) else {}
        if row.get("id") and scr.get("ok_mechanical"):
            lock_id = str(row["id"])
            break
    if not lock_id and phrases and isinstance(phrases[0], dict):
        lock_id = str(phrases[0].get("id") or "")
    if lock_id:
        print("LOCK", lock_id)
        run_cmd(hwnd, "grant_lock", phrase_id=lock_id)
        time.sleep(0.5)
        run_cmd(hwnd, "goto_station", station=1)
        time.sleep(0.8)
    shot("10_LOCK_PROTETTO", "dopo grant_lock")

    run_cmd(hwnd, "goto_station", station=0, phrase_id="__tab:rastrello")
    time.sleep(1.4)
    shot("06_RASTRELLO", "tab Rastrello attiva")
    run_cmd(hwnd, "goto_station", station=2)
    time.sleep(1.0)
    shot("13_ALIAS_ORIGINAL_READY", "stazione Alias")
    run_cmd(hwnd, "goto_station", station=1)
    time.sleep(0.3)

    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print("LOG", LOG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
