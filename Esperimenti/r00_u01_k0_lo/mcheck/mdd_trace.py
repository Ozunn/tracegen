"""MDD leggero (puro Python): linguaggio delle chiusure come diagramma a vincoli."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable


class ClosureMDD:
    """
    MDD di sequenze ammesse: livelli = posizione; archi = forma scelta;
    terminale raggiungibile solo se closed_fn(prefix)==TRUE (min_len).
    Ispirato a MDD 'constraints first' (IJCAI) senza LLM.
    """

    def __init__(self, forms: list[str], closed_fn: Callable[[list[str]], str], min_len: int = 3, true_val: str = "TRUE"):
        self.forms = sorted(forms)
        self.closed_fn = closed_fn
        self.min_len = min_len
        self.true_val = true_val
        # transitions: (layer, state_id) -> list[(form, next_state_id, accepting)]
        self.nodes: dict[tuple[int, str], dict] = {}
        self._build()

    def _sid(self, seq: tuple[str, ...]) -> str:
        return "|".join(seq) if seq else "@"

    def _build(self) -> None:
        # BFS per prefissi non morti fino a max_len = len(forms) (P3 free order bound)
        max_len = min(8, len(self.forms))
        root = (0, "@")
        self.nodes[root] = {"seq": (), "out": []}
        frontier = [()]
        seen = {()}
        while frontier:
            seq = frontier.pop()
            layer = len(seq)
            if layer >= max_len:
                continue
            used = set(seq)
            for f in self.forms:
                if f in used:
                    continue
                nxt = seq + (f,)
                if nxt in seen:
                    # arco comunque
                    pass
                else:
                    seen.add(nxt)
                accepting = len(nxt) >= self.min_len and self.closed_fn(list(nxt)) == self.true_val
                # potatura: se len>=min e non closed e nessun futuro? teniamo OPEN per estensione
                self.nodes.setdefault((layer, self._sid(seq)), {"seq": seq, "out": []})
                self.nodes[(layer, self._sid(seq))]["out"].append({
                    "form": f,
                    "next": self._sid(nxt),
                    "next_layer": layer + 1,
                    "accepting": accepting,
                })
                self.nodes.setdefault((layer + 1, self._sid(nxt)), {"seq": nxt, "out": []})
                if not accepting and layer + 1 < max_len and nxt not in frontier:
                    frontier.append(nxt)

    def accepting_sequences(self, limit: int = 5000) -> list[tuple[str, ...]]:
        out: list[tuple[str, ...]] = []
        # DFS da root
        def dfs(layer: int, sid: str) -> None:
            if len(out) >= limit:
                return
            node = self.nodes.get((layer, sid))
            if not node:
                return
            for arc in node["out"]:
                nxt_seq = node["seq"] + (arc["form"],)
                if arc["accepting"]:
                    out.append(nxt_seq)
                    if len(out) >= limit:
                        return
                dfs(arc["next_layer"], arc["next"])
        dfs(0, "@")
        return out

    def stats(self) -> dict:
        acc = 0
        arcs = 0
        for n in self.nodes.values():
            for a in n["out"]:
                arcs += 1
                if a["accepting"]:
                    acc += 1
        return {"nodes": len(self.nodes), "arcs": arcs, "accepting_arcs": acc, "forms": len(self.forms)}
