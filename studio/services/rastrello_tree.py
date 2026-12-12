"""Albero filtri rastrello + ricerca / lettere per GUI."""
from __future__ import annotations

from typing import Any


def filter_row(f: dict[str, Any], enabled: set[str]) -> dict[str, Any]:
    fid = str(f.get("filter_id") or "")
    impl = bool(f.get("implemented"))
    path = list(f.get("tree_path") or ["Altri"])
    label = str(f.get("label_it") or fid)
    letter = str(f.get("letter") or (label[:1].upper() if label else "?"))
    return {
        "filter_id": fid,
        "label_it": label,
        "tree_path": path,
        "group": " / ".join(path[:-1]) if len(path) > 1 else path[0],
        "leaf_label": path[-1] if path else label,
        "letter": letter.upper(),
        "manifesto_ref": f.get("manifesto_ref"),
        "effect": f.get("effect"),
        "implemented": impl,
        "enabled": bool(impl and fid in enabled),
        "checkable": impl,
        "blocked_reason_it": f.get("blocked_reason_it") or "",
        "tool": f.get("tool"),
        "default_enabled": bool(f.get("default_enabled")),
    }


def build_tree(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Albero annidato: nodi folder + foglie filtro."""
    root: dict[str, Any] = {"id": "root", "label_it": "Rastrello", "children": {}}

    def ensure(folder: dict[str, Any], name: str) -> dict[str, Any]:
        kids = folder["children"]
        if name not in kids:
            kids[name] = {
                "id": "g:" + name,
                "label_it": name,
                "is_group": True,
                "children": {},
                "leaves": [],
            }
        return kids[name]

    for row in rows:
        path = list(row.get("tree_path") or ["Altri"])
        node = root
        for part in path[:-1]:
            node = ensure(node, str(part))
        leaf = dict(row)
        leaf["is_group"] = False
        # ultima etichetta path come titolo breve se utile
        node.setdefault("leaves", []).append(leaf)

    def freeze(folder: dict[str, Any]) -> dict[str, Any]:
        children = []
        for name in sorted(folder.get("children") or {}.keys()):
            children.append(freeze(folder["children"][name]))
        leaves = list(folder.get("leaves") or [])
        leaves.sort(key=lambda r: str(r.get("label_it") or "").casefold())
        return {
            "id": folder.get("id"),
            "label_it": folder.get("label_it"),
            "is_group": True,
            "children": children,
            "leaves": leaves,
            "n_leaves": len(leaves)
            + sum(int(c.get("n_leaves") or 0) for c in children),
        }

    out = []
    for name in sorted((root.get("children") or {}).keys()):
        out.append(freeze(root["children"][name]))
    return out


def flatten_tree(nodes: list[dict[str, Any]], depth: int = 0) -> list[dict[str, Any]]:
    """Lista piatta indentata (no QML ricorsivo): group + leaf."""
    out: list[dict[str, Any]] = []
    for n in nodes:
        gid = str(n.get("id") or ("g:" + str(n.get("label_it") or depth)))
        out.append(
            {
                "row_kind": "group",
                "depth": depth,
                "id": gid,
                "label_it": n.get("label_it"),
                "n_leaves": n.get("n_leaves"),
                "filter_id": "",
                "checkable": False,
                "enabled": False,
            }
        )
        for leaf in n.get("leaves") or []:
            row = dict(leaf)
            row["row_kind"] = "leaf"
            row["depth"] = depth + 1
            row["id"] = str(leaf.get("filter_id") or "")
            out.append(row)
        out.extend(flatten_tree(n.get("children") or [], depth + 1))
    return out


def letters_available(rows: list[dict[str, Any]]) -> list[str]:
    letters = sorted(
        {
            str(r.get("letter") or "?").upper()[:1]
            for r in rows
            if r.get("letter")
        }
    )
    return [x for x in letters if x and x != "?"]


def suggest(rows: list[dict[str, Any]], query: str, *, limit: int = 8) -> list[dict[str, Any]]:
    q = (query or "").casefold().strip()
    if not q:
        return []
    scored: list[tuple[int, dict[str, Any]]] = []
    for r in rows:
        label = str(r.get("label_it") or "").casefold()
        path = " ".join(str(x) for x in (r.get("tree_path") or [])).casefold()
        fid = str(r.get("filter_id") or "").casefold()
        if q in label or q in path or q in fid:
            score = 0 if label.startswith(q) else (1 if q in label else 2)
            scored.append((score, r))
    scored.sort(key=lambda t: (t[0], str(t[1].get("label_it") or "").casefold()))
    return [r for _, r in scored[:limit]]


def visible_ids(
    rows: list[dict[str, Any]],
    *,
    query: str = "",
    letter: str = "",
) -> list[str]:
    q = (query or "").casefold().strip()
    let = (letter or "").upper().strip()[:1]
    out = []
    for r in rows:
        if let and str(r.get("letter") or "").upper()[:1] != let:
            continue
        if q:
            label = str(r.get("label_it") or "").casefold()
            path = " ".join(str(x) for x in (r.get("tree_path") or [])).casefold()
            if q not in label and q not in path and q not in str(r.get("filter_id") or "").casefold():
                continue
        out.append(str(r.get("filter_id") or ""))
    return out
