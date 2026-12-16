# Spike sanificazione PREP.2 — report

Casi: 111 | Morph-it forms: 404710 | wall_s: 0.3707

## Pipeline
- B0: exact_ref=12/85 (0.1412); repairable=0/69 (0.0); CER=0.1542 WER=0.2605; false_abstain_repair=0; s=0.058
- B1: exact_ref=14/85 (0.1647); repairable=0/69 (0.0); CER=0.1529 WER=0.2569; false_abstain_repair=0; s=0.0608
- B2: exact_ref=63/85 (0.7412); repairable=48/69 (0.6957); CER=0.0044 WER=0.0531; false_abstain_repair=0; s=0.0582
- B3: exact_ref=63/85 (0.7412); repairable=48/69 (0.6957); CER=0.0044 WER=0.0531; false_abstain_repair=0; s=0.0706

## Dipendenze spike
- ftfy: {'available': True, 'version': '6.3.1', 'error': None}
- rapidfuzz: {'available': True, 'version': '3.14.7', 'error': None}
- pysbd: {'available': True, 'version': '0.3.4', 'error': None}
- symspellpy: {'available': True, 'version': None, 'error': None}
- lingua: {'available': False, 'version': None, 'error': "No module named 'lingua'"}
- fasttext: {'available': False, 'version': None, 'error': "No module named 'fasttext'"}
- language_tool_python: {'available': False, 'version': None, 'error': "No module named 'language_tool_python'"}
- morphit_sqlite: {'available': True, 'path': 'Esperimenti/r00_u01_k0_lo/p3c/data/morphit_048.sqlite'}
- tesseract: {'available': False, 'note': 'NOT_TESTED_no_scan_batch_in_prep2'}
- ocrd: {'available': False, 'note': 'methodology_only_not_runtime'}
