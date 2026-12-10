# Morph-it! — riproducibilità offline (D02)

## Risorsa

| Campo | Valore |
|-------|--------|
| Nome | Morph-it! |
| Versione esatta usata | `048` (file `morph-it_048.txt`) |
| Formato | lemma \| forma \| etichette morfologiche (tab-separated nelle release Zanchetta/Baroni) |
| Licenza | Creative Commons Attribution-ShareAlike 2.0 (verificare sul sito ufficiale al download) |
| Ruolo in Tracegen | Analisi morfologica offline; **non** giudice letterario |

## URL di acquisizione

- Progetto / pagina storica: https://docs.sslmit.unibo.it/doku.php?id=corpora:morph-it
- Mirror / package spesso citato: repository UniBO / pacchetti morfologici italiani collegati a Morph-it!

Se l'URL ufficiale cambia, aggiornare questo file e `DEPENDENCIES.md` senza alterare l'hash atteso.

## Percorso previsto (portable)

```
Esperimenti/r00_lingua/.cache/current_version/morph-it_048.txt
```

Symlink o copia anche in:

```
Esperimenti/r00_d01_biblioteca/vendor/morph_it/morph-it_048.txt
```

## Hash

Calcolare dopo il download:

```powershell
Get-FileHash -Algorithm SHA256 "Esperimenti\r00_lingua\.cache\current_version\morph-it_048.txt"
```

Registrare l'hash in `results/MORPHIT_HASH.json` (script `tools/hash_morphit.py`).

**Non dichiarare PASS di laboratorio se Morph-it! manca e tutti i record finiscono in QUARANTINE_RUNTIME.**

## Comando di installazione (manuale, offline dopo download)

```powershell
New-Item -ItemType Directory -Force -Path "Esperimenti\r00_lingua\.cache\current_version" | Out-Null
Copy-Item -Path ".\morph-it_048.txt" -Destination "Esperimenti\r00_lingua\.cache\current_version\morph-it_048.txt"
```

Verifica presenza:

```powershell
python -c "from pathlib import Path; p=Path(r'Esperimenti/r00_lingua/.cache/current_version/morph-it_048.txt'); print(p.exists(), p.stat().st_size if p.exists() else 0)"
```

## Fixture ridotta redistribuibile

Per CI / supervisore senza il lessico completo:

```
Esperimenti/r00_d02_grammatica/fixtures/morph_it_mini.txt
```

Contiene solo le forme necessarie ai test D02 (cura, tempo, ferite, sogni, ...).  
**Non** sostituisce Morph-it! per il laboratorio completo: se si usa solo la fixture, lo stato deve essere `PARTIAL_RUNTIME` / `FIXTURE_ONLY`, non `PASS` globale.

## Due processi indipendenti (riproducibilità)

Eseguire due interpreter Python distinti sul medesimo input canonico e confrontare **output completi**, non anteprime:

```powershell
python tools/dual_run_compare.py
```

Criterio: identità byte-a-byte degli artefatti canonici + controllo semantico delle etichette (non solo hash).
