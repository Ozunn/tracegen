"""Independent audit of the printed REV.E door A, not a linguistic certifier.
Usage: python -X utf8 audit_reve.py MUST_REVIEW.zip ORIGINAL_REVC.zip
Requires PyMuPDF. Does not modify inputs or Tracegen.
"""
import collections
import hashlib
import itertools
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import fitz


def normalized(text):
    return ' '.join(unicodedata.normalize('NFC', text).replace('’', "'").split()).casefold()


def bank(page):
    # The first two text lines of these particular PDF pages are running titles.
    raw = ' '.join(page.get_text().splitlines()[2:])
    pieces = re.split(r'(?<!\S)(\d+)\s+', raw)
    rows = [(int(pieces[i]), pieces[i+1].strip()) for i in range(1, len(pieces), 2)]
    assert len(rows) == len(dict(rows)) == 100
    return dict(rows)


def audit(review_path, source_path):
    with zipfile.ZipFile(review_path) as z:
        manifest = json.loads(z.read('manifest.json'))
        assert z.testzip() is None
        assert all(hashlib.sha256(z.read(r['path'])).hexdigest().upper() == r['sha256'] and len(z.read(r['path'])) == r['bytes'] for r in manifest['files'])
        doc = fitz.open(stream=z.read('replay/Oracolo_Porte_REVE_A5.pdf'), filetype='pdf')
        pages = json.loads(z.read('replay/revd_page_manifest.json'))
    with zipfile.ZipFile(source_path) as z:
        rows = [json.loads(line) for line in z.read('frammenti.jsonl').splitlines()]
    source = collections.defaultdict(set)
    for r in rows:
        assert hashlib.sha256(r['text'].encode('utf-8')).hexdigest() == r['sha256']
        source[normalized(r['text'])].add(r['symbol'])
    banks = [bank(doc[i]) for i in [28, 29, 30]]
    # Exact printed strings, with single spaces between fragments.
    unique = len({' '.join(p) for p in itertools.product(*(b.values() for b in banks))})
    report = {'review_sha256': hashlib.sha256(Path(review_path).read_bytes()).hexdigest(),
              'source_sha256': hashlib.sha256(Path(source_path).read_bytes()).hexdigest(),
              'manifest_verified': len(manifest['files']), 'source_rows': len(rows),
              'pdf_pages': len(doc), 'text_pages': sum(r['kind']=='text' for r in pages),
              'empty_pages': sum(r['kind']=='empty' for r in pages),
              'printed_paths': 100**3, 'distinct_printed_texts': unique, 'domains': [], 'counterexamples': []}
    for i, (role, b) in enumerate(zip(['square','triangle','circle'], banks)):
        wrong = [{'number':n,'text':t,'source_roles':sorted(source[normalized(t)])} for n,t in b.items() if source[normalized(t)] and role not in source[normalized(t)]]
        report['domains'].append({'page':29+i, 'role':role, 'size':len(b), 'max_number':max(b),
            'words_whitespace':sum(len(t.split()) for t in b.values()),
            'distinct_forms_whitespace':len({w.strip('.,;:?!').casefold() for t in b.values() for w in t.split()}),
            'original_only_other_role':len(wrong), 'role_mismatch_records':wrong,
            'duplicate_texts':[{'text':t,'numbers':[n for n,s in b.items() if s==t]} for t,c in collections.Counter(b.values()).items() if c>1]})
    for ids in [(1,101,1),(1,108,1),(108,101,265),(1,1,265),(1,216,1)]:
        report['counterexamples'].append({'coordinates':ids,'parts':[b[n] for b,n in zip(banks,ids)],'text':' '.join(b[n] for b,n in zip(banks,ids)), 'expected':'NOT_FORMAL_PASS', 'label_source':'GPT inspection of printed text; not a full grammar oracle'})
    return report


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(json.dumps(audit(*sys.argv[1:]), ensure_ascii=False, indent=2))
