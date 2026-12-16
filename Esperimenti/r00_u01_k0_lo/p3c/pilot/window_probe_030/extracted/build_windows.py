"""Generate both research layouts from the frozen 76-sentence corpus and core."""
import itertools
import json
import random
from pathlib import Path
from verify_windows import V, successors, verify

ROOT = Path(__file__).resolve().parent


def compact():
    rng = random.Random(301)
    core = sorted(json.loads((ROOT / 'CORE.json').read_text(encoding='utf-8')))
    assert len(core) == 233 and all(set(core) & s for s in successors.values())
    rng.shuffle(core)
    extra = sorted(V - set(core))
    rng.shuffle(extra)
    groups = [core[i::4] for i in range(4)]
    pages, used, cursor = [], set(), 0
    for p in range(100):
        g = groups[p % 4]
        n = 60 - len(g)
        preferred = tuple(sorted(extra[(cursor + j) % len(extra)] for j in range(n)))
        cursor += n
        for e in itertools.chain([preferred], itertools.combinations(sorted(extra), n)):
            candidate = frozenset(g) | frozenset(e)
            if candidate not in used:
                break
        else:
            raise RuntimeError('No unique page')
        used.add(candidate)
        page = sorted(candidate)
        rng.shuffle(page)
        pages.append(page)
    return pages


def balanced():
    rng = random.Random(301)
    words = sorted(V)
    rng.shuffle(words)
    pages = []
    for i in range(100):
        page = [words[(i * 60 + j) % len(words)] for j in range(60)]
        rng.shuffle(page)
        pages.append(page)
    return pages


if __name__ == '__main__':
    report = {}
    for name, file, width, builder in [('compact', 'PAGES.json', 4, compact), ('balanced', 'PAGES_BALANCED.json', 5, balanced)]:
        pages = builder()
        report[name] = verify(pages, width)
        (ROOT / file).write_text(json.dumps(pages, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (ROOT / 'VERIFICATION.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
