/* TRACEGEN Book Studio — carica solo bundle compilati */
(function () {
  const state = {
    index: null,
    bundle: null,
    spread: 0,
    used: new Set(),
    seq: [],
    dir: 1,
    started: false,
    mode: "reader",
    zoom: 1,
  };

  const $ = (id) => document.getElementById(id);

  const SYM_ORDER = ["square", "triangle", "rhombus", "circle"];
  const SYM_GLYPH = { square: "□", triangle: "△", rhombus: "◇", circle: "○" };

  function isSymbolic() {
    const p = state.bundle?.profile || "";
    const tags = state.bundle?.tags || [];
    return p === "SYMBOLIC_PATH" || tags.includes("symbolic");
  }

  function expectedSymbol() {
    if (state.seq.length >= SYM_ORDER.length) return null;
    return SYM_ORDER[state.seq.length];
  }

  function statusOfTrace() {
    const surface = state.seq.map((x) => x.form).join(" ");
    if (!state.bundle) return "NOT_EVALUATED";
    if (!surface) return "NOT_EVALUATED";
    if ((state.bundle.closed_surfaces || []).includes(surface)) return "CLOSED";
    if (isSymbolic()) {
      const pref = (state.bundle.closed_surfaces || []).some((s) => s.startsWith(surface + " "));
      if (pref && state.seq.length < 4) return "OPEN";
      const allow = selectableIds();
      if (allow.size === 0 && state.seq.length < 4) return "DEAD";
      return state.seq.length < 4 ? "OPEN" : "UNKNOWN";
    }
    const pref = (state.bundle.closed_surfaces || []).some((s) => s.startsWith(surface + " ") || s === surface);
    if (pref) return "OPEN";
    const allow = selectableIds();
    if (allow.size === 0) return "DEAD";
    return "UNKNOWN";
  }

  function selectableIds() {
    if (!state.bundle) return new Set();
    const all = state.bundle.pages.flatMap((p) => p.occurrences.map((o) => o.occ_id));
    const unused = all.filter((id) => !state.used.has(id));
    const profile = state.bundle.profile || "";
    if (isSymbolic()) {
      const exp = expectedSymbol();
      if (!exp) return new Set();
      const ids = [];
      state.bundle.pages.forEach((p) => {
        if (p.symbol !== exp) return;
        (p.occurrences || []).forEach((o) => {
          if (!state.used.has(o.occ_id)) ids.push(o.occ_id);
        });
      });
      return new Set(ids);
    }
    if (profile.startsWith("P3") || profile === "P3") return new Set(unused);
    if (profile.includes("P1")) {
      if (!state.started) return new Set(unused);
      const n = state.bundle.pages.length;
      const cur = state.seq.length ? pageIndexOf(state.seq[state.seq.length - 1].page_id) : 0;
      const nxt = (cur + state.dir + n) % n;
      const ids = state.bundle.pages[nxt].occurrences.map((o) => o.occ_id).filter((id) => !state.used.has(id));
      return new Set(ids);
    }
    return new Set(unused);
  }

  function pageIndexOf(pid) {
    return state.bundle.pages.findIndex((p) => p.page_id === pid);
  }

  function renderControls() {
    const sel = $("cfg");
    if (sel.options.length === 0 && state.index) {
      state.index.configs.forEach((c, i) => {
        const o = document.createElement("option");
        o.value = c.bundle;
        o.textContent = c.title + " (" + c.n_pages + "p)";
        sel.appendChild(o);
        if (i === 0) sel.value = c.bundle;
      });
    }
    $("profileInfo").textContent = state.bundle ? state.bundle.profile : "—";
    $("genInfo").textContent = state.bundle
      ? JSON.stringify(state.bundle.manifest?.metrics || state.bundle.verification || {}, null, 0).slice(0, 220)
      : "—";
  }

  function renderSpread() {
    if (!state.bundle) return;
    const pages = state.bundle.pages;
    if (state.spread < 0) state.spread = 0;
    const left = state.spread * 2;
    const right = left + 1;
    const allow = selectableIds();
    const mk = (idx, side) => {
      const el = $(side);
      if (idx < 0 || idx >= pages.length) {
        el.innerHTML = '<p class="block">(vuota)</p><div class="pnum"></div>';
        return;
      }
      const p = pages[idx];
      const words = p.occurrences.map((o) => {
        const dis = state.used.has(o.occ_id) || !allow.has(o.occ_id);
        const cls = state.used.has(o.occ_id) ? "w used" : "w";
        return `<button type="button" class="${cls}" data-oid="${o.occ_id}" ${dis ? "disabled" : ""}>${o.form}</button>`;
      }).join(" ");
      let head = "";
      if (isSymbolic() && p.symbol) {
        const mini = (p.sequence_miniature || SYM_ORDER).map((s) => SYM_GLYPH[s] || s).join(" ");
        head = `<div class="sym-mini">${mini}</div><div class="sym-main">${SYM_GLYPH[p.symbol] || p.symbol}</div>`;
      }
      el.innerHTML = `${head}<p class="block">${words}</p><div class="pnum">${idx + 1}</div>`;
      el.querySelectorAll("button.w").forEach((btn) => {
        btn.onclick = () => choose(btn.getAttribute("data-oid"));
      });
    };
    mk(left, "pageL");
    mk(right, "pageR");
    $("spreadLabel").textContent = "Pagine " + (left + 1) + "–" + Math.min(right + 1, pages.length) + " / " + pages.length;
    $("bookScale").style.transform = "scale(" + state.zoom + ")";
  }

  function choose(oid) {
    const o = state.bundle.pages.flatMap((p) => p.occurrences).find((x) => x.occ_id === oid);
    if (!o || state.used.has(oid)) return;
    if ((state.bundle.profile || "").includes("P1")) {
      if (!state.started) {
        state.started = true;
        state.dir = parseInt($("dir").value, 10) || 1;
        $("dir").disabled = true;
      }
    }
    state.used.add(oid);
    if (!o.page_id) {
      const host = state.bundle.pages.find((p) => p.occurrences.some((x) => x.occ_id === oid));
      if (host) o = Object.assign({}, o, { page_id: host.page_id });
    }
    state.seq.push(o);
    // visual jump to page containing word
    const idx = pageIndexOf(o.page_id);
    if (idx >= 0) state.spread = Math.floor(idx / 2);
    renderAll();
  }

  function renderTrace() {
    const st = statusOfTrace();
    $("trace").textContent = state.seq.map((x) => x.form).join(" · ") || "(vuota)";
    const exp = expectedSymbol();
    const nextLab = isSymbolic() ? (exp ? ("prossimo: " + (SYM_GLYPH[exp] || exp)) : "completo") : "";
    $("flags").innerHTML =
      '<span class="badge">' + st + '</span><span class="badge">' + (state.bundle?.profile || "") + "</span>" +
      (nextLab ? '<span class="badge">' + nextLab + "</span>" : "");
    const lab = $("lab");
    if (state.mode === "reader") {
      lab.classList.add("hidden");
    } else {
      lab.classList.remove("hidden");
      const hit = (state.bundle.thoughts || []).find((t) => t.surface === state.seq.map((x) => x.form).join(" "));
      lab.textContent = JSON.stringify({
        status: st,
        path: state.seq,
        next_symbol: exp,
        interpretation: hit?.interpretation || null,
        evidence_path: hit?.evidence_path || null,
        limits: state.bundle.limits,
        verification: state.bundle.verification,
        family_id: state.bundle.family_id,
      }, null, 2);
    }
  }

  function renderAll() {
    renderControls();
    renderSpread();
    renderTrace();
  }

  async function loadBundle(path) {
    const res = await fetch(path);
    state.bundle = await res.json();
    state.spread = 0;
    state.used = new Set();
    state.seq = [];
    state.started = false;
    $("dir").disabled = false;
    renderAll();
  }

  async function boot() {
    const res = await fetch("catalog_index.json");
    state.index = await res.json();
    renderControls();
    if (state.index.configs.length) await loadBundle(state.index.configs[0].bundle);
  }

  $("cfg").onchange = () => loadBundle($("cfg").value);
  $("mode").onchange = () => { state.mode = $("mode").value; renderAll(); };
  $("dir").onchange = () => {
    if (state.started) {
      alert("In P1 la direzione non si cambia a traccia iniziata. Usa Reset.");
      $("dir").value = String(state.dir);
      return;
    }
    state.dir = parseInt($("dir").value, 10);
  };
  $("prev").onclick = () => { state.spread = Math.max(0, state.spread - 1); renderSpread(); };
  $("next").onclick = () => {
    const max = Math.floor((state.bundle.pages.length - 1) / 2);
    state.spread = Math.min(max, state.spread + 1);
    renderSpread();
  };
  $("rand").onclick = () => {
    const max = Math.floor((state.bundle.pages.length - 1) / 2);
    state.spread = Math.floor(Math.random() * (max + 1));
    renderSpread();
  };
  $("goto").onclick = () => {
    const n = parseInt($("gotoNum").value, 10);
    if (!n || n < 1 || n > state.bundle.pages.length) return;
    state.spread = Math.floor((n - 1) / 2);
    renderSpread();
  };
  $("reset").onclick = () => {
    state.used = new Set();
    state.seq = [];
    state.started = false;
    $("dir").disabled = false;
    renderAll();
  };
  $("export").onclick = () => {
    const blob = new Blob([JSON.stringify({ seq: state.seq, status: statusOfTrace(), config: state.bundle.id }, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "trace_book_studio.json";
    a.click();
  };
  $("zoomIn").onclick = () => { state.zoom = Math.min(1.4, state.zoom + 0.1); renderSpread(); };
  $("zoomOut").onclick = () => { state.zoom = Math.max(0.7, state.zoom - 0.1); renderSpread(); };
  $("playPath").onclick = () => {
    const t = (state.bundle.thoughts || []).find((x) => x.evidence_path && x.evidence_path.length);
    if (!t) { alert("Nessun evidence_path nel bundle"); return; }
    state.used = new Set();
    state.seq = [];
    state.started = false;
    t.evidence_path.forEach((step) => {
      state.used.add(step.occ_id);
      state.seq.push(step);
    });
    state.mode = "lab";
    $("mode").value = "lab";
    const idx = pageIndexOf(state.seq[0].page_id);
    state.spread = Math.floor(Math.max(0, idx) / 2);
    renderAll();
  };

  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") $("prev").click();
    if (e.key === "ArrowRight") $("next").click();
    if (e.key === "Home") { state.spread = 0; renderSpread(); }
    if (e.key === "End" && state.bundle) {
      state.spread = Math.floor((state.bundle.pages.length - 1) / 2);
      renderSpread();
    }
  });

  boot();
})();
