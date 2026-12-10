
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from Tracegen_core.pipeline import ingest_many

records = [
    {"record_id": "T1", "text_it": "Il tempo cura le ferite.", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T2", "text_it": "La pace nasce within the heart.", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T3", "text_it": "La pace nasce dentro di noi. \u05e9\u05dc\u05d5\u05dd \u05e2\u05d5\u05dc\u05dd", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T4", "text_it": "La pace nasce dentro di noi. \u0395\u03bb\u03bb\u03b7\u03bd\u03b9\u03ba\u03ac", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T5", "text_it": 12345, "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "PENDING_EDITORIAL_REVIEW", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
]
rows = ingest_many(records)
# canonico: campi stabili ordinati
canon = []
for r in rows:
    canon.append({
        "record_id": r.get("record_id"),
        "gate": r.get("gate"),
        "status_label": r.get("status_label"),
        "productive_corpus": r.get("productive_corpus"),
        "language_status": (r.get("language_check") or {}).get("status"),
        "normalized_hash": r.get("normalized_hash"),
    })
out = json.dumps(canon, ensure_ascii=False, sort_keys=True, indent=2)
Path(sys.argv[2]).write_text(out + "\n", encoding="utf-8")
print(hashlib.sha256(out.encode("utf-8")).hexdigest())
