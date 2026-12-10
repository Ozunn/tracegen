# Benchmark e collaudo riproducibile

Ambiente target: Windows, CPU-first; GPU locale disponibile da rilevare (non presumere modello o RAM). Budget VRAM prudenziale ≤85% se l'autore mantiene tale vincolo; misurare anche RAM e picchi. Offline dopo download, venv/cache in repo. Versioni, lockfile, OS, CPU/GPU, seed, commit, hash input e output, warmup, n ripetizioni, tempo mediano/p95, RSS/VRAM, failure count. Limite di tempo e risorse esplicito, non appiattire risultati su PASS.

## Fixture permanenti
F0 3 pagine × 2 forme: enumerazione manuale inclusi reverse e wrap; F1 baseline A e B incluse nel seed; F2 errori intenzionali (accordo, clitico, verbo incompleto, pagina vuota, duplicato, stop illegale, inizio centrale, inversione, punteggiatura); F3 vocabolario italiano gold per lemma e senso; F4 aforismi gold e controesempi semantici; F5 caso grande sintetico (N,W e classi variabili) per prova scalabilità senza enumerare; F6 layout reale, parole lunghe/accents, pari/dispari, ultima riga, confronto PDF; F7 held-out libro piccolo e test di navigazione; F8 biblioteca/diritti, concetti esprimibili e non esprimibili; F9 casi deterministici hard/soft e falsificazione; F10 portable e GUI su Windows, dataset grande, annulla/riprendi. I test umani di usabilità non giudicano le frasi.

## Metodi
- Unit test per ogni regola; property test (Hypothesis) per percorsi, reverse, cardinalità, uniformità e invarianti; mutation test negativo; confronto due verificatori su fixture exhaustive. Test indipendente deve poter falsificare una grammatica permissiva.
- Benchmark morfologia, valenza, GF, controllo linguistico simbolico e metriche di stile deterministiche su fixture congelate; metriche per classe e direzione; nessun giudice IA. Testare generalizzazione su held-out, mai ottimizzare sulla stessa misura finale.
- Solutori: benchmark scalabilità sui grid N/W e densità di controesempi; status exact/unknown, best bound e gap; nessun claim di ottimalità se timeout.
- Review: latenza, throughput, hard recall sulle fixture, false accept/reject, UNKNOWN, copertura, indicatori soft, perdita dati e ripetibilità. Testare round-trip audit, invalidazione certificati e ripristino. Nessuna approvazione frase per frase.
- Stampa: round-trip PDF, confronto hash parole, font, rendering, prova fisica e uso senza assistenza.

## Gate trasversali
Ogni fase ha rapporto con baseline vs candidato, evidenze machine-readable e in parole semplici. Non usare solo screenshot o output generati dal modello. Ogni bug diventa test permanente. Una modifica a regole/lessico/layout richiede invalidazione dei certificati dipendenti, non ripetizione indiscriminata di tutto. Nessuna release con UNKNOWN sui vincoli hard dichiarati. Una prova parziale è un risultato legittimo e può richiedere ridiscussione del contratto con autore.

## Report semplice obbligatorio
Ogni fase: 1) dove siamo; 2) cosa volevamo; 3) cosa è stato provato davvero e con quali limiti; 4) cosa significa per il libro e quanto manca; 5) problemi spiegati con esempio concreto; 6) soluzioni confrontate e raccomandazione motivata; 7) decisione richiesta, se necessaria. Non presentare numeri privi di denominatore o metriche come certezze estetiche. UI: verificare avvio offline da ZIP estratto, percorsi con spazi/accenti, nessuna dipendenza globale, reattività su tabelle grandi, stop/resume e export identico a CLI.
