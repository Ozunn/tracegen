function symbolRows(report) {
    var rows = []
    var lv = report.levels || []
    for (var i = 0; i < lv.length; i++) {
        var fam = lv[i]
        rows.push({
            family_id: fam.family_id || "",
            path: (fam.path || []).join(" ") || "—",
            coverage: fam.coverage || "?",
            pass_machine: fam.pass_machine || 0,
            fail: fam.fail || 0
        })
    }
    return rows
}

function diagnosisText(report, guardian) {
    var c = report.coda || {}
    var pf = c.path_compose || {}
    return JSON.stringify({
        snapshot: report.snapshot_id || "?",
        quality_gate: !!report.quality_gate,
        book_machine_valid: !!report.book_machine_valid,
        coda_ok: !!report.coda_ok,
        coda_issues: report.coda_issues || [],
        blacklist_leak: (c.blacklist || {}).leak_n,
        path: { checked: pf.checked, fail_n: pf.fail_n, samples: pf.fail_samples || [] },
        product_density: report.product_density || {},
        density_ladder: c.density_ladder || {},
        soft_frequency_alerts: (c.soft_frequency || {}).alerts_n,
        surface_policy_alerts: (c.surface_policy || {}).alerts_n,
        station_links: c.station_links || {},
        guardian: guardian.status || null,
        guardian_issues: guardian.issues || [],
        certified: false
    }, null, 2)
}

function codaSummary(report) {
    var c = report.coda || {}
    var dens = report.product_density || {}
    var pf = c.path_compose || {}
    return "coda " + (report.coda_ok ? "OK" : "FAIL")
           + " · leak " + ((c.blacklist || {}).leak_n === undefined ? "?" : (c.blacklist || {}).leak_n)
           + " · path " + (pf.fail_n === undefined ? "?" : pf.fail_n) + "/" + (pf.checked === undefined ? "?" : pf.checked)
           + " · max/set " + (dens.max_distinct_per_thought_set === undefined ? "?" : dens.max_distinct_per_thought_set)
           + "/" + (dens.product_density_target || 300)
           + " · gate " + (report.quality_gate ? "si" : "no")
}
