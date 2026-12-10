# Riproduzione D01-C
cd Esperimenti/r00_d01_biblioteca
.\venv\Scripts\python.exe cleanup_corpus.py
.\venv\Scripts\python.exe build_d01c_candidates.py
.\venv\Scripts\python.exe build_d01c_review.py
.\venv\Scripts\python.exe test_contract.py
.\venv\Scripts\python.exe package_must_review.py
Apri REVIEW_BIBLIOTECHE.html localmente.
