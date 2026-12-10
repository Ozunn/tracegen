# Riproduzione D01-D
cd Esperimenti/r00_d01_biblioteca
.\venv\Scripts\python.exe cleanup_rejected_d01d.py
.\venv\Scripts\python.exe build_d01d_source_library.py
.\venv\Scripts\python.exe select_dhp_zen_d01d.py
.\venv\Scripts\python.exe spike_select_sample.py
.\venv\Scripts\python.exe spike_translate_d01d.py
.\venv\Scripts\python.exe build_translation_review.py
.\venv\Scripts\python.exe test_d01d_integrity.py
.\venv\Scripts\python.exe run_all.py
.\venv\Scripts\python.exe package_must_review.py
Apri REVIEW_TRANSLATIONS.html
