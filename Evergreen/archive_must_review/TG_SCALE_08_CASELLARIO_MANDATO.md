# TRACEGEN — TG-SCALE-08
## Mandato per GPT — primo pack a casellario

Questo file è una consegna sciolta per il supervisore. Non è un pacchetto Must Review e non certifica nulla.
Codice di riferimento già pubblicato: `c5953226d3284f1a83d34c90f0352795199b1f61`.
D01 e D02 restano chiusi. D04 non si apre. Nessun LOCK, nessuna versione ufficiale.

### Perché questo mandato

I pack 001–006 sono frasi intere. Il libro non le può usare così: il lettore apre una porta e combina tre pezzi di quella porta. I pezzi devono essere diversi e, insieme, restare una traccia.

Cursor non riscrive le frasi. Misura. Questo pack va scritto già a casellario.

### Una porta sola

Porta da riempire: `custodire_traccia`, senso `custodire_ricordo`, struttura nome + verbo + oggetto, numero **singolare**.

Situazione della porta: una traccia custodisce, conserva, trattiene, restituisce, risveglia, evoca o riporta un ricordo. Non è il microdominio del giardiniere. Non è un consiglio. Non è una circostanza.

Già verificato, e da non ripetere, è un cubo plurale 3×3×3. I pezzi nuovi devono essere singolari e non devono riusare queste superfici:

- I ricordi contraddittori / Le fotografie di strada / I silenzi volontari
- restituiscono / possono custodire / custodiscono
- le tracce della giornata. / i ricordi di un conflitto. / una domanda complessa.

Chiedere dieci pezzi per colonna. Totale trenta pezzi, un solo lotto: `TRACEGEN_PACK_007`. Non dividere il lotto in origini finte. Cursor lo incrocerà con i pack già letti.

### Tre colonne

Ogni pezzo occupa un solo posto. Non è una frase intera.

Inizio, dieci pezzi. Articolo e nome, accordo di genere e numero, singolare. La testa deve essere una di queste: memoria, ricordo, silenzio, voce, lettera, fotografia, traccia, immagine.
Esempio di forma valida: «Una fotografia sbiadita».
Forma non valida: «Una fotografia sbiadita custodisce un nome.»

Centro, dieci pezzi. Il pezzo comincia dal verbo, singolare, oppure da «può» seguito dal verbo. Il verbo, all'infinito, deve essere uno di questi: custodire, conservare, trattenere, restituire, risvegliare, evocare, riportare.
Esempio di forma valida: «custodisce» oppure «può risvegliare».
Forma non valida: «la memoria custodisce».

Chiusura, dieci pezzi. Articolo e nome, accordo interno, punto finale. La testa deve essere una di queste: ricordo, traccia, voce, nome, istante, scena, silenzio, domanda, immagine.
Esempio di forma valida: «un nome dimenticato.»
Forma non valida: un clitico appeso, come «migliorarlo»; un secondo verbo finito; una frase che ricomincia.

### Diversi, non gemelli

Stessa situazione, immagini diverse. «La memoria», «una voce», «una lettera» e «un silenzio» possono stare nella stessa colonna. «La memoria antica» e «l'antica memoria» sono gemelli: ne entra una sola.

Se due pezzi hanno la stessa testa, la differenza deve essere un'immagine vera, non un sinonimo. Non riempire i dieci posti ripetendo lo stesso nucleo.

Da un principio si ricava al massimo un pezzo, in un posto solo. Se il principio non ci sta senza storcere il senso, ci si astiene. L'astensione si annota, non si camuffa da pezzo.

Non copiare frasi del PDF di riferimento, né frasi intere dei pack precedenti. Il principio si può dire in una riga propria, nel campo `principio`. Quel campo non entra nel libro.

### Fuori da questi trenta

Se un principio chiede una testa nuova dello stesso tipo, per esempio un profumo o una canzone, metterla nell'elenco `proposti`, non nelle colonne. Cursor non la tratterà come già valida.

Non espandere «innaffiare». Non reinviare il consiglio: quel 10×10×10 è già misurato. Non riempire in questo pack la circostanza né l'infinito. I loro buchi, per i pack dopo, sono: dieci soggetti singolari e dieci predicati singolari per la rievocazione; dieci pezzi dello stesso numero per l'infinito.

### File da consegnare

Uno ZIP, `TRACEGEN_PACK_007_CASELLARIO.zip`, con un solo JSON e un leggi mi. Nessun PDF, nessun codice, nessuna certificazione.

Schema `tracegen_casellario_v1`. Campi minimi:

- `pack_id`: `TRACEGEN_PACK_007`
- `status`: `CANDIDATE_NOT_VALIDATED`
- `contract_id`, `sense_id`, `structure`: `N`, `number`: `sg`
- `intent`: `RIFLESSIONE`
- `banks.subject`, `banks.predicate`, `banks.object`: dieci oggetti ciascuna, con `id`, `text`, `principio`
- `proposti`: elenco facoltativo, fuori dalle colonne
- `esempi_di_lettura`: tre combinazioni formate solo con i trenta pezzi, solo per lettura umana, non come pezzi aggiuntivi
- `astensioni`: i principi scartati, in una riga, senza la frase originale

Gli `id` vanno da `P007-S01` a `P007-S10`, `P007-V01` a `P007-V10`, `P007-O01` a `P007-O10`.

Lo ZIP è un candidato. Cursor proverà tutte le mille combinazioni. Entra nel libro solo ciò che il contratto regge insieme. Il resto torna come buco, non come approvazione.

FINE MANDATO TG-SCALE-08 — CASELLARIO — COMPLETO
