# Definizione di errore — fissata prima dei conteggi

Data di chiusura della definizione: 2026-12-15, prima di eseguire Stanza e prima di scrivere `confronto.json`.

Non è un gold set. I 72 semi non sono verità linguistica. I soli giudizi già scritti nel repo sono i controesempi elencati sotto. Non se ne aggiungono altri dopo aver visto i numeri.

## Che cosa si confronta

- Prima: il sistema attuale. Su ogni pezzo, da solo, `oracle_porte_context.analyze`. Sulla terna già spezzata, `oracle_porte_verify.judge` o, per la frase del silenzio e per i cinque scambi di REV.F, il giudizio già usato da quel codice (`oracle_porte_revd.judge_door` lettera B; `oracle_porte_revf.judge_texts`).
- Dopo (ipotesi contestuale, solo nel probe): la frase intera passa da Stanza (dipendenze, POS, lemmi). Solo dopo si propone un taglio in tre pezzi. Stanza non entra nel runtime.
- La regola lecita eventuale, senza modello, si integra solo se gli errori definiti qui scendono. Una regola che ricopia il criterio con cui si conta l'errore non è un miglioramento: è una tautologia, e non si integra.

## Errore, tre tipi

Un caso può avere più tipi. Il totale è la somma dei tipi. Le astensioni si contano a parte e non sono errori.

### 1. Controesempio noto fallito

Il giudizio scritto dice che il caso non deve passare, e il sistema gli dà un esito chiuso positivo.

Elenco chiuso:

- `Esperimenti/oracolo_porte/staging_revd/controesempi.jsonl`
  - `expected` = `FORMAL_FAIL`: errore se l'esito formale è `FORMAL_PASS`.
  - `expected` = `FORMAL_FAIL_OR_UNKNOWN`: errore solo se l'esito è `FORMAL_PASS`. `FORMAL_UNKNOWN` è astensione, non errore.
  - `expected` = `SEMANTIC_FAIL_OR_REVIEW`: non è errore formale. Il file dice che non è un errore morfologico. Si annota a parte e non entra nel totale.
- «Nel silenzio, il pensiero rivela.» (handover REV.D e checklist REV.E): errore se `judge_door` lettera B restituisce `FORMAL_PASS`. Il giudizio scritto dice che non passa, perché manca l'oggetto.
- Cinque scambi di REV.F in `oracle_porte_revf_check._COUNTER`: errore se `judge_texts` restituisce `FORMAL_PASS` e `admitted` vero.

Per l'ipotesi contestuale, sullo stesso elenco, errore se il taglio emette tre pezzi non vuoti (esito chiuso) quando il giudizio chiede un fallimento. Non è errore se il taglio si astiene con un segnale che coincide col difetto scritto:

- motivo «oggetto» o la frase del silenzio: `oggetto_assente`
- motivo «due frasi»: `due_frasi`
- motivo «modale»: `modale_senza_infinito`

Un segnale che non coincide col difetto scritto non è un rifiuto corretto e non è un passaggio: resta astensione. L'accordo e lo scambio di ruolo REV.F non hanno un segnale del taglio che coincida: un taglio chiuso è errore, ogni astensione resta astensione. `FORMAL_FAIL_OR_UNKNOWN` con taglio non chiuso non è errore.

Le otto frasi «richiede una distanza» e «cerca il silenzio» (handover REV.C) sono dichiarate grammaticali, solo deboli. Accettarle non è errore formale. Rifiutarle con un fallimento formale esplicito è errore, perché il giudizio scritto dice che sono grammaticali. `analyze` che restituisce `broken` per la sola virgola è astensione, non rifiuto formale: il codice non ha letto la frase.

### 2. Frammento che non ricompone la frase

Sui 72 semi. Forma canonica: Unicode NFC, minuscole, apostrofo unificato, spazi collassati. Errore se i pezzi non sono tre, se uno è vuoto, o se la forma canonica di `pezzo1 + spazio + pezzo2 + spazio + pezzo3` è diversa dalla forma canonica del testo intero. Vale per i pezzi registrati (prima) e per il taglio proposto (dopo).

### 3. Ruolo scambiato

Due fonti, senza inventare gold.

- Sui cinque scambi REV.F: stesso criterio del tipo 1. Se il sistema li ammette, è sia controesempio fallito sia ruolo scambiato. Si conta nei due tipi, e si dichiara il doppio conteggio.
- Sui 72 semi: c'è un ruolo scambiato solo se, nella frase intera, esiste esattamente un token con lettura Morph-it di verbo o ausiliare finito e senza alcuna lettura di nome, nome proprio, articolo o aggettivo, quel token sta in un solo pezzo, e il sistema assegna `predicate` a un pezzo che non lo contiene mentre assegna `nominal` al pezzo che lo contiene. Se i candidati sono zero o più di uno, non è errore: è astensione (`verbo_non_unico`). Se lo stesso token sta in più pezzi, astensione `testa_in_piu_pezzi`. Se non sta in nessun pezzo, astensione `testa_fuori_pezzo`. `unknown`, `ambiguous` e `broken` non sono un ruolo scambiato.

La testa si cerca con lo stesso lessico già usato da Tracegen (`oracle_porte_verify._morph`), sulla frase intera, prima di etichettare i pezzi. Non si usa la radice di Stanza come giudice: Stanza propone il taglio, non il voto.

## Astensione

- `analyze` restituisce `unknown`, `ambiguous` o `broken` su un pezzo di seme.
- Verbo finito non unico, sul controllo del ruolo.
- Controesempio `FORMAL_FAIL_OR_UNKNOWN` chiuso in `FORMAL_UNKNOWN`.
- Taglio contestuale che non copre la frase, con span sovrapposti, o senza soggetto o senza complemento nucleare, salvo il segnale esplicito che vale come rifiuto corretto del controesempio.

## Taglio contestuale (bloccato prima dei numeri)

Dopo il parse della frase intera, non prima:

1. Radice = token con deprel `root`. Se l'UPOS non è VERB né AUX, astensione `radice_non_verbale`.
2. Soggetto = sottoalbero del figlio della radice con deprel `nsubj`, `nsubj:pass` o `csubj`. Se manca, astensione `manca_soggetto`. Se i figli con quei deprel sono più di uno, astensione `soggetto_multiplo`.
3. Complemento nucleare = primo figlio della radice, in quest'ordine, il cui sottoalbero non tocca il soggetto: `obj`, `iobj`, `xcomp`, `ccomp`. Vale il sottotipo dopo i due punti (`obj:lvc` conta come `obj`). Un `obl` non è oggetto. Se manca, astensione con segnale `oggetto_assente`. Se uno span, dopo il taglio sulla stringa, resta vuoto, non si emette la terna: astensione `copertura`, non errore di ricomposizione. L'errore di ricomposizione scatta solo se tre pezzi vengono emessi e non ricostruiscono la frase.
4. Se la radice è lemma potere, dovere o volere e non c'è `xcomp`, segnale `modale_senza_infinito` e niente terna chiusa.
5. Se Stanza restituisce più frasi, segnale `due_frasi` e niente terna chiusa.
6. I tre span (soggetto, predicato, complemento) si allargano ai token intermedi senza sovrapporsi, punteggiatura inclusa, e si ritagliano sulla stringa originale con gli offset dei caratteri. Il pezzo che contiene la radice è `predicate`. Gli altri due sono `nominal`. Se la radice cade nel pezzo del soggetto o del complemento, astensione `radice_nel_nominale`.
7. Il predicato comprende la radice e i figli `aux`, `aux:pass`, `cop`, `neg`, `advmod`, `expl` non già nel soggetto o nel complemento.

Questa procedura vive solo nel probe. Non è una patch.

## Quando si patcha il runtime

Solo se gli errori totali (somma dei tre tipi) scendono, i controesempi noti non peggiorano, e la regola è deterministica, senza rete e senza modello. T-PAS resta fuori dal runtime nuovo: la licenza non è lecita per la produzione. Se il guadagno non c'è, non si patcha.
