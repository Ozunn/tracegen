# REAL_USE_TEST_PROTOCOL — U01

## A. Verifica esaustiva
```powershell
cd Esperimenti/r00_u01_microuniverso
python run_u01.py
python certificate/CERTIFICATE_VERIFIER.py
```

## B. Test avversariali (micro-libro)
1. Aprire `MICRO_BOOK_U01.html` nel browser (senza rete).
2. Modo Lettore, profilo P3.
3. Scegliere prima un verbo (`dura` / `cambia` / …) poi articoli a caso.
4. Osservare se la traccia resta non chiusa (DEAD a occorrenze esaurite).
5. Esportare la traccia JSON.

## C. Simulazioni
Usare seed documentati nei risultati CEGIS; non sostituiscono l’esaustivo.

## Manuale autore/GPT
- Provare a ricostruire: `il cielo dura`, `la mente ascolta nel silenzio`.
- In Laboratorio leggere OPEN/CLOSED/DEAD.
- Non interpretare P0 come vittoria del libro.
