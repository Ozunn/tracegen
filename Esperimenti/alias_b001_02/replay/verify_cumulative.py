import json,hashlib,pathlib
from alias_staging_guard_reference import source_errors,read_index,canon
p=pathlib.Path(__file__).resolve().parents[1]
r=p/'incoming_cumulative'
rows=[json.loads(s) for s in (r/'alias_output.jsonl').read_text(encoding='utf-8').splitlines()]
decisions=[json.loads(s) for s in (r/'source_decisions.jsonl').read_text(encoding='utf-8').splitlines()]
frozen=read_index(r/'source_index.json','1bc5e11063a8ea9de2d03533cab03bf089f3f8f07e48e5a09a9249a5c62019eb')
assert not source_errors(rows,decisions,frozen)
assert len(rows)==164 and len({canon(r['text']) for r in rows})==164
assert all(' '.join(r['parts'])==r['text'] and hashlib.sha256(r['text'].encode()).hexdigest()==r['text_sha256'] for r in rows)
assert all(r['human_approved'] is False for r in rows)
print('PASS: 164 candidates; 928 source records; exact provenance, hashes, cuts; 0 human-approved.')
