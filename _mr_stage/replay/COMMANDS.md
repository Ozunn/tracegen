# Replay comandi (Windows / repo Tracegen)

Da root repo:

```text
python -m unittest studio.tests.test_library_lock_qa studio.tests.test_rastrello_cascade studio.tests.test_library_curation_fase7 studio.tests.test_corpus_seal_b000 -v
```

Vista Libreria (solo lettura conteggi):

```text
python -c "from studio.services.rastrello_cascade import list_phrases_view as v; a=v('', visibility='active'); h=v('', visibility='hidden'); print(len(a['rows']), len(h['rows']), a.get('active_n'), a.get('hidden_n'))"
```

Integrita' ZIP (dopo consegna): confrontare SHA256 del file ZIP con `Must review/README.md` esterno.
