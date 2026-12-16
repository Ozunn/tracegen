"""D4 direct lookup: no key joining, addition, or hidden compatibility rules."""
import csv
import itertools
import json
import random
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def norm(s):
    return ' '.join(unicodedata.normalize('NFC', s).casefold().replace('’', "'").split())


def build(spec):
    rows, choices = [], []
    for i, bank in enumerate(spec['banks']):
        items = ([(x, 'RIFLESSIONE') for x in bank['reflection']] +
                 [(x, 'CONSIGLIO') for x in bank['advice']]) if i == 0 else [(x, None) for x in bank['items']]
        if not items or len({norm(x) for x, _ in items}) != len(items):
            raise ValueError('empty bank or duplicate text')
        ids = []
        for text, kind in items:
            if not text.strip():
                raise ValueError('empty text')
            num = len(rows) + 1
            rows.append(dict(id=num, bank=i+1, text=text, type=kind))
            ids.append(num)
        random.Random(spec['seed'] + i).shuffle(ids)
        choices.append(ids)
    if len(choices) != 3:
        raise ValueError('exactly three choice banks')
    validate(rows, choices)
    return rows, choices


def validate(rows, choices):
    ids = [r['id'] for r in rows]
    if ids != list(range(1, len(ids)+1)):
        raise ValueError('dictionary must be unique, consecutive, sorted')
    if len(choices) != 3 or any(not v for v in choices):
        raise ValueError('three nonempty choice lists required')
    lookup = {r['id']: r for r in rows}
    for i, group in enumerate(choices, 1):
        expected = {r['id'] for r in rows if r['bank'] == i}
        if len(group) != len(set(group)) or set(group) != expected:
            raise ValueError('choice page mismatch')
    if set(itertools.chain.from_iterable(choices)) != set(ids):
        raise ValueError('unreachable entry')
    if any(not r['text'].strip() for r in rows):
        raise ValueError('empty fragment')
    if any(lookup[k]['type'] not in ('RIFLESSIONE','CONSIGLIO') for k in choices[0]):
        raise ValueError('missing editorial intent')
    return lookup


def decode(numbers, lookup, choices):
    if len(numbers) != 3 or any(n not in g for n, g in zip(numbers, choices)):
        raise ValueError('one number from each choice bank, in order')
    return ' '.join(lookup[n]['text'] for n in numbers)


def main():
    spec = json.loads((ROOT/'banks.json').read_text(encoding='utf-8'))
    rows, choices = build(spec)
    lookup = validate(rows, choices)
    seen, counts = set(), Counter()
    with (ROOT/'combinazioni_15000.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['numero_1','numero_2','numero_3','tipo_proposto','testo','stato_editoriale'])
        for triple in itertools.product(*choices):
            text = decode(triple, lookup, choices)
            if norm(text) in seen:
                raise ValueError('duplicate complete formulation')
            seen.add(norm(text))
            kind = lookup[triple[0]]['type']
            counts[kind] += 1
            writer.writerow([*triple, kind, text, 'AI_PROPOSED'])
    expected = len(choices[0])*len(choices[1])*len(choices[2])
    assert len(seen) == expected == 15000
    assert counts == {'RIFLESSIONE':12000, 'CONSIGLIO':3000}
    data = {'schema':spec['schema'], 'rows':rows, 'choices':choices}
    (ROOT/'dictionary.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    report = {'domains':list(map(len,choices)), 'fragments':len(rows),
              'printed_words_without_numbers':sum(len(r['text'].split()) for r in rows),
              'distinct_complete_formulations':len(seen), 'unreachable_ids':0,
              'editorial_intent_counts':dict(counts), 'semantic_approval':'NOT_TESTED',
              'grammar_contract':'reflection colon + infinitive + adjunct / direct invitation + infinitive + adjunct',
              'universal_human_approval':False}
    (ROOT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))

if __name__ == '__main__':
    main()
