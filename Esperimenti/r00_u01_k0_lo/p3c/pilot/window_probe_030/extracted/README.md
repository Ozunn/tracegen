# Tracegen – prova GPT Gate 030, finestre contigue (NON APPROVATA)

Prova matematica, non nuovo contratto di prodotto. Fonte: THOUGHTS_EDITORIAL_029.jsonl del MustReview_R00_20261210_2102_K0.zip, SHA256 e6d57913135a89020ed491f9245782393fcee14db66ffa7bceb5338022d4f848.

CATALOG.json contiene 76 testi candidati del Gate 029 (3–8 forme, senza ripetizioni interne o punteggiatura mediana). Nessuna nuova frase, nessuna approvazione editoriale o verifica semantica. Il lettore sceglie un inizio compatibile, non una parola qualsiasi; se la pagina aperta non contiene una continuazione, può sfogliare. Tutte le mosse fuori catalogo restano non certificate. Ogni finestra contigua di quattro pagine nel layout PAGES.json copre ogni prefisso aperto; ogni finestra di cinque nel layout PAGES_BALANCED.json copre l'intero vocabolario. Non si presume un anello fra ultima e prima pagina. Le pagine sono diverse come insiemi, ma possono essere simili; il layout compatto ripete quattro nuclei. Non è l'impaginazione finale.

`python build_windows.py` rigenera le configurazioni e VERIFICATION.json.
`python verify_windows.py` verifica indipendentemente i dati salvati (solo libreria standard).
`python solve_core.py` calcola la copertura minima 233 ignorando il requisito all-start (richiede NumPy/SciPy).

Non integrare come P3C rigoroso; non adottare la variante senza decisione autoriale.
