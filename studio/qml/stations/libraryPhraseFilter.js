.pragma library

function packQa(src) {
    var map = {}
    var blob = "|"
    var n = 0
    var i
    var rows = src || []
    for (i = 0; i < rows.length; i++) {
        var id = rows[i].id || ""
        if (!id)
            continue
        map[id] = rows[i].flags || []
        blob += id + "|"
        n++
    }
    return { map: map, blob: blob, n: n }
}

function isQa(blob, pid) {
    return !!(pid && blob && blob.indexOf("|" + pid + "|") >= 0)
}

function flagsFor(map, blob, pid) {
    if (map && map[pid] && map[pid].length)
        return map[pid]
    if (isQa(blob, pid))
        return ["residuo"]
    return []
}

function takeRows(rs, blob, map, onlyQa) {
    var copy = []
    var qaHit = 0
    var i
    var rows = rs || []
    for (i = 0; i < rows.length; i++) {
        var src = rows[i]
        var pid = src.id || ""
        var flagged = isQa(blob, pid)
        if (flagged)
            qaHit++
        if (onlyQa && !flagged)
            continue
        copy.push({
            id: pid,
            n: src.n || (i + 1),
            text: src.text || "",
            source: src.source || "",
            provenance: src.provenance || src.source || "",
            source_path: src.source_path || "",
            source_url: src.source_url || "",
            rights: src.rights || "",
            black_hits: src.black_hits || [],
            has_passport: !!src.has_passport || !!src.has_library_lock,
            cascade_hidden: !!src.cascade_hidden,
            phrase_blacklisted: !!src.phrase_blacklisted,
            screen_status: src.screen_status || "",
            screen_ok: !!src.screen_ok,
            preview_state: src.preview_state || "",
            exclusion_plain: src.exclusion_plain || "",
            fragment_conflict: src.fragment_conflict || "",
            staging_visible: !!src.staging_visible,
            diagnostic_preview: !!src.diagnostic_preview,
            human_approved: !!src.human_approved,
            qa_flags: flagsFor(map, blob, pid)
        })
    }
    return { rows: copy, qaHit: qaHit }
}

function viewNote(mode, onlyQa, listed, activeN, hiddenN, qaN, qaHit) {
    var vista = "solo ammesse"
    if (mode === "hidden")
        vista = "solo non attive"
    else if (mode === "all")
        vista = "anche non attive"
    var note = "Vista: " + vista + (onlyQa ? ", solo residui" : "")
            + ". In elenco: " + listed
            + ". Libreria: " + activeN + " ammesse, " + hiddenN + " non attive."
    if (qaN)
        note += " Residui: " + qaN + ", di cui " + qaHit + " in questa vista."
    return note
}
