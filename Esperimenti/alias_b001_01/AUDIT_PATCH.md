# Audit indipendente — patch B001.01

15 dicembre 2026. Verdetto: **CONFERMATO**

Questo audit non ha scritto la patch. Il libro non è finito.
Non c'è certificazione. Non ho generato un PDF e non ho premuto Mescola.
I 122 testi restano in attesa, fuori dal libro.

## 1. Prova sui 122 veri

Rifatto il controllo dello studio, su una copia temporanea.
Il progetto vivo non è stato riscritto.

- Ingressi nel mucchio di parole: 0
- Scartati perché in attesa (STAGING_ONLY): 122
- Scartati per stato non ammesso (NON_ELIGIBLE_STATE): 2
- Proposte che ricompongono il testo: 122
- Contratto verificato: 0
- Da revisionare: 122
- Testi invariati: 122
- Impronta del progetto vivo uguale prima e dopo: sì

I due scarti «stato non ammesso» sono frasi finte del controllo,
«candidato» e «CANDIDATO», con il lucchetto acceso.
Non sono due dei 122. Il controllo è terminato con l'esito atteso.

Tre frasi scritte a mano, lette di nuovo una per una:

- «Tu custodisce la memoria.» Accordo sbagliato. Il verbo è riconosciuto. La frase non entra.
- «Il silenzio custodisce il.» Articolo in fondo. Il verbo è riconosciuto. La frase non entra.
- «Noi custodiamo la chiave.» Esito incerto. Non è un errore di accordo e non è un articolo in fondo. Il contratto intero non è provato. Il verbo è riconosciuto. La frase non entra.

In tutti e tre i casi il passaggio in produzione è falso.
Il riconoscimento del verbo resta un indizio, non un contratto.

Nella copia di prova il mucchio tiene solo le 3 parole della bozza storica di esempio.
Dopo una scheda «approvato» con lucchetto, su uno dei 122 veri, le parole restano 3.

## 2. Prove del plico

Dalla cartella della patch, senza scaricare nulla:

- controllo del plico: 13 prove, esito atteso
- controllo del metro: 2 prove, esito atteso

Sono prove in memoria, sulla copia fornita.
L'impronta del progetto vivo è rimasta la stessa anche dopo.

## 3. File identici e indice

I byte del programma e quelli della copia fornita coincidono.

- Controllo di attesa: stessa impronta, 4764 byte.
- Controllo del metro: stessa impronta, 2493 byte.
- Indice delle fonti: `1bc5e11063a8ea9de2d03533cab03bf089f3f8f07e48e5a09a9249a5c62019eb`. È l'impronta attesa.

## 4. Ordine del veto

Ho letto il costruttore del mucchio. L'ordine è questo.

1. Si guarda la frase salvata, insieme alla scheda.
2. Se la frase è in attesa, viene saltata.
3. Solo dopo si chiede se la scheda sarebbe eleggibile.
4. Il sì del lucchetto sta in quel secondo passo. Se il primo passo ha già escluso la frase, il lucchetto non viene consultato.

Una scheda «approvato» con il lucchetto, da sola, può risultare eleggibile.
L'ho verificato. L'esclusione vera è il controllo sulla frase salvata.
Su un genitore dei 122 quel controllo risponde «solo in attesa».

Nel progetto vivo i 122 non hanno una scheda Alias.
Restano fuori lo stesso: il marchio è sulla frase.
Hanno tutti il lotto, lo stato «candidato», l'anteprima «candidato» e il divieto productive.
Il mucchio salvato, quello che Mix leggerebbe, ha 1979 pezzi di altre frasi e 0 di questi 122.
Mix non rifà il veto da solo: usa il mucchio già scritto.
Oggi quel mucchio non contiene questo lotto. Non ho premuto Mescola.

## 5. Bozze storiche

L'eccezione vale solo per una bozza vecchia, stato «bozza» o «draft»,
senza lotto e senza divieto di produzione.

Ho provato i casi che devono restare fuori:

- bozza con il lotto: bloccata
- bozza con productive falso: bloccata
- bozza con il permesso di produzione negato: bloccata

L'eccezione non li fa entrare.
I 122 hanno il lotto e productive falso, quindi non passano da questa scorciatoia.
Gli ingressi misurati restano 0.

Limite documentato: una bozza storica già ammessa, senza marchio di attesa, resta ammessa.
Serve a non cacciare il lavoro vecchio. I 122 non sono in quel caso.

## 6. Schermate salvate

Tema scuro in entrambe.

Libreria, filtro `alias_b001_01`: «122 in vista», «0 ammesse»,
«In elenco: 122», «Libreria: 0 ammesse».
La frase aperta dice «in attesa, fuori dal libro». Le righe sono «candidato».

La riga piccola dice anche «Vista: solo ammesse».
I numeri accanto dicono che le ammesse sono 0 e che l'elenco filtrato è 122.
In alto, «Semi in elenco: 72» è il conteggio dei semi già noti, non il lotto.

Spezza, stesso filtro: «Frasi spezzate (122)», «Parole libro A-Z (0)»,
«Nessuna parola.», in basso «0 forme · 122 frasi».
I tagli visibili portano «Taglio da revisionare» e «contratto non provato».
La proposta ricompone il testo. Quel pannello non mette parole nel libro.

Ho letto le immagini già salvate. Non ho aperto io la finestra.

## 7. Lunghezza dei file

Il tetto è 399 righe. Nessuno dei sei file lo supera.

- SplitPage.qml: 357. È il più vicino al tetto, con 42 righe di margine.
- alias_b001_staging.py: 342. È il secondo, con 57 righe di margine.
- split_service.py: 272
- project_store.py: 161
- identity_pool.py: 119
- alias_b001_lot_note.py: 68

## 8. Cosa questo audit non prova

- Il senso delle frasi. Non ho giudicato se siano belle o giuste.
- Il libro. Non è composto e non è finito.
- Una certificazione. Non c'è.
- La finestra aperta dall'autore. Le due immagini contengono i segni richiesti. Non ho assistito all'apertura.
- L'annullamento del lotto. Il checkpoint dice che non è stato eseguito. Non l'ho eseguito. Resta da dimostrare che un annullo, dopo le modifiche di oggi, non rimetta in piedi una fotografia vecchia.

## In parole semplici

Ho ricontrollato il filtro. I 122 testi restano fuori dal mucchio delle parole, anche con una scheda approvata e il lucchetto acceso. Le schermate salvate dicono la stessa cosa: 122 in vista, zero ammesse, zero parole di questo lotto nel libro, taglio ancora da rivedere. Il verbo riconosciuto non è un contratto. Il libro non è pronto.
