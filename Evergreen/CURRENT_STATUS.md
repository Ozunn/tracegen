# CURRENT STATUS — 11/12/2026 — post chiarimento densità/metodo

**R00 PARTIAL.** **S02 PARTIAL.**  
**036 REV.A:** chiuso in **PARTIAL STOP-B** (addendum rispettato).  
**Nessun LOCK. Nessuna certificazione. CURRENT protetto. S03 chiusa.**

## Target Evergreen attivo (chiarimento 11/12/2026)
≥100 pagine A5 × **~300 forme distinte/pagina**, vincoli rispettati, PDF fedele.  
Fonte: `PRODUCT_TARGET_BOOK_SCALE.md` v1.1 · `CHIARIMENTO_DENSITA_E_METODO_20261211.md`.  
(~60 = stima prudente GPT storica / prove intermedie, **non** obiettivo corrente.)

## Metodo
Obbligatorio: `METODOLOGIA_FASE_PER_FASE.md` + piano `Piani/05_Schede_Cascata_Libro/`.  
Non greenfield: ricollegare setaccio, schede LMP, cascata, Qualità su Tracegen esistente.

## Classi di esito (036 REV.A — fotografia)
| Classe | Esito |
|--------|--------|
| Abstract LAYOUT 100×60 | **FEASIBLE** (scala intermedia / stima storica) |
| Solver senza DENSITY_MAX | **PASS** |
| Linguistico 32×4 + PDF_VALID | **FEASIBLE** (migliore conforme allora) |
| Linguistico 100×60 (pool/lock di allora) | **INFEASIBLE** (VERB lock ~7) |
| Linguistico 100×300 | **non ancora tentato** sotto rete LMP collegata |
| Ottimalita' | non dimostrata |
| 104×2 | **INVALID_DIAGNOSTIC** |

## Must Review (ultimo ZIP 036)
`Must review/MustReview_036_REVA_Pipeline_20261211_211320_PARTIAL.zip`  
SHA256 `A05CBDDE0CE1ADA40FD5E26B3E065B5AAC394EC2343529BCD4A0530565FF81AB`  
Storico. Il pacchetto ufficiale corrente è quello di TG-SCALE-23, sotto. È una copia di revisione, non il libro attivo.

## 17/12/2026 — TG-SCALE-23 / copia di revisione, il libro attivo non si sposta
D04 è **IN_PROGRESS**, non PASS. D05 non è aperta. Nessun LOCK e nessuna promozione a CURRENT.
Il libro attivo resta TG-SCALE-22: 18591 parole, 258,21 per pagina, minimo 75, forme medie 125,04, 3190407 combinazioni. Impronta rimisurata `4a76a0a8…`, porte T e Z ancora 24960 e 19600. Nota invariata: `Evergreen/NOTA_EDITORIALE_PORTE_T_Z.md`. Il puntatore del programma non è stato spostato.
La copia sta in `Esperimenti/tg_scale_23/job_review/`. In seconda pagina c'è scritto «TG-SCALE-23 — COPIA DI REVISIONE, NON ATTIVA». Non è una versione migliore del libro: è il libro 22 con i difetti documentati messi da parte e 34 centri nuovi provati su tutte le combinazioni.
Sulla copia escono 69 superfici documentate, tra cui le 62 code proposte in quarantena. Le 25 riletture incerte restano, e non sono dichiarate chiare. Il giudice tecnico le fa passare tutte, anche gli 11 esempi negativi: controlla i pezzi uno per uno, non se l'aggiunta continua il pensiero. La grammatica viva non è stata cambiata.
I centri corti, sulla copia, crescono: P da 87 a 133 parole, Q da 75 a 99, C da 97 a 140, F da 92 a 153, M da 95 a 131. Dieci centri del lotto 020 non entrano: il predicato della porta non li regge. Non sono stati riscritti.
La copia ha 18373 parole, 255,18 per pagina, minimo 99, mediana 300, massimo 301. Forme: minimo 48, mediana 126, media 122,97, massimo 172. I percorsi diventano 3139500: ne escono 157757 e ne entrano 106850, senza sommare due volte la stessa perdita. Il consiglio scende al 15,54 per cento dei percorsi perché sono uscite code difettose, non perché sia stato inseguito l'80/20.
TARGET_FORMS_TO_CONFIRM_AUTHOR: ~300 forme distinte a pagina e ~300 parole a pagina sono due misure diverse. Questa consegna non le unisce. Verso 21600 parole, sul libro attivo, ne mancano ancora 3009. Sulla copia ne mancano 3227. Ammesse 0.
PDF della copia: `Esperimenti/tg_scale_23/job_review/Oracolo_TG_SCALE_23_REVISIONE.pdf`
SHA256: `86ccd2f3ee59a8db33408f527c5401d3ea1c200199fd62d4265b80f8fc4cc1a7`
ZIP: `Must review/MustReview_TG_SCALE_23_20261217_171517.zip`
SHA256 ZIP: `a1149c62abac71b4eda5a3347041efab497591471082357b133b905b7b15e7e5`
Il libro attivo resta: `Esperimenti/tg_scale_22/job/Oracolo_TG_SCALE_22.pdf`, SHA256 `3aa5f5618f96e68e69bb808ed26f34a4b0a1dd26164d4978ff40af6e7ec8bedb`.

## 17/12/2026 — TG-SCALE-22 / il patrimonio storico entra, le colonne corte quasi no
D04 è **IN_PROGRESS**, non PASS. D05 non è aperta. Nessun LOCK e nessuna promozione a CURRENT.
Le porte T e Z non ricevono tessere. Restano 24960 e 19600 percorsi, 1048 parole in sei pagine. Nota invariata: `Evergreen/NOTA_EDITORIALE_PORTE_T_Z.md`.
Il pool dei 6100 è stato ricostruito e giudicato per intero, non solo contato. 15764 superfici uniche, più 290 scarti dei lotti diretti che non erano varianti. 142 superfici erano già stampate. Ne restano eleggibili 4582, in 13967 posizioni. Ne entrano 1302, di cui 1246 storiche e 56 dai lotti già scritti. 6168 parole.
Il libro passa da 12423 a 18591 parole, da 172,54 a 258,21 per pagina. Il minimo passa da 70 a 75: l'unico centro nuovo della porta Q è «aiuta a ritrovare tempo per». La porta P non riceve nessun centro: nel pool non c'è un imperativo che chiuda. Mediana delle 72 pagine 300, massimo 302, media 258,21. Le pagine facili arrivano al buco delle 300 parole; le colonne centrali corte no. Forme: minimo 41, mediana 132, media 125,04, massimo 176. Non sono 300 forme.
Combinazioni 3190407, tutte tipate. Nessuna frase nuova ricostruisce un pensiero dei 6100. Il risolutore si è fermato a FEASIBLE, non OPTIMAL: tre metodi, tre insiemi diversi (1471, 2297, 1302). Sull'insieme scelto, 1059759 controlli fra tessere nuove, zero conflitti. Non è l'ottimo dell'archivio.
Il consiglio scende al 16,21 per cento dei percorsi e resta al 19,63 per cento dei pezzi. Non è stato forzato al 20. La porta G, di riflessione, è cresciuta e ha moltiplicato i percorsi. G di mescolamento sui soli pezzi nuovi: 0,663. Non è la G del contratto Mix.
Verso le 21600 parole ne mancano 3009. Verso 300 forme a pagina manca molto di più. Ammesse 0. Due colonne su 72 arrivano a 80 frammenti. Nessuna arriva a 100.
PDF: `Esperimenti/tg_scale_22/job/Oracolo_TG_SCALE_22.pdf`
SHA256: `3aa5f5618f96e68e69bb808ed26f34a4b0a1dd26164d4978ff40af6e7ec8bedb`
ZIP: `Evergreen/archive_must_review/MustReview_TG_SCALE_22_20261217_144017.zip`
SHA256 ZIP: `cf8131cf74c2cb68504a04fe3e35a0d64b35df4cd4b24a524ad3c0ad4cc735c7`

## 17/12/2026 — TG-SCALE-21 / le porte T e Z restano ferme, D04 resta aperto
D04 è **IN_PROGRESS**, non PASS. D05 non è aperta. Nessun LOCK e nessuna promozione a CURRENT.
Le porte T e Z non ricevono tessere nuove: l'autore vuole valutarle dopo, non cancellarle adesso. Le loro pagine restano com'erano, 1048 parole in sei pagine. Nota: `Evergreen/NOTA_EDITORIALE_PORTE_T_Z.md`.
Le 684495 combinazioni di prima restano, con lo stesso senso. Se ne aggiungono 125414, tutte tipate. In tutto 809909. T resta a 24960, Z a 19600.
Sono entrate 125 tessere su 162, 679 parole. 34 non chiudono nel senso della porta. 3 sono varianti di una riga già stampata e restano fuori. Il centro proposto per la porta Q, «una tregua per», non entra: quel nome non è una reggenza già dimostrata, e la grammatica non è stata allargata. Il centro di Q resta a 70 parole, ancora la pagina più corta.
I 6100 pensieri sono stati contati: 6093 hanno un taglio in tre pezzi che ricompone la frase. Mille dichiarano una struttura e sono stati provati su un solo incrocio: 152 cadono su una sola porta, 562 su più di una, 286 su nessuna. Gli altri 5100 non dichiarano una struttura e non sono stati assegnati, perché sarebbe forzare il senso. Nessun pezzo storico è entrato in questa anteprima. I tagli alternativi, 2158, non sono stati giudicati per intero.
Il libro di prova passa da 11744 a 12423 parole, da 163,11 a 172,54 per pagina. Minimo 70, mediana 176, media 172,54, massimo 270 parole. Forme: minimo 40, mediana 93,5, media 90,32, massimo 126. Nessuna delle 72 pagine è diminuita. Sulle 66 pagine non congelate ci sono 11375 parole, minimo ancora 70.
Le 21600 parole, circa 300 a pagina, no: ne mancano 9177. Il consiglio è il 20,51 per cento dei pezzi e il 20,87 per cento delle combinazioni. L'approvazione definitiva resta a zero.
Tre modi di scegliere hanno tenuto le stesse 125 tessere. Il risolutore ha detto OPTIMAL su questo lotto, non sull'archivio dei 6100.
Vivo invariato. I PDF delle prove 14, 15, 16, 17, 18, 19 e 20 restano sul disco.
PDF: `Esperimenti/tg_scale_21/job/Oracolo_TG_SCALE_21.pdf`
SHA256: `215aa464acaf1a42cf4c056b4e2cf81b783fcdd29b37fdaa54b2317470ae4e79`
ZIP: `Evergreen/archive_must_review/MustReview_TG_SCALE_21_20261217_121339.zip`
SHA256 ZIP: `f5ce745c8e1aa045201d29c138b2d5d3b3cdfa12c7eaf50f3aeaf177b85a2ab4`

## 17/12/2026 — TG-SCALE-20 / consentire regge «di», D04 resta aperto
D04 è **IN_PROGRESS**, non PASS. D05 non è aperta. Nessun LOCK e nessuna promozione a CURRENT.
Il lotto 016 ritirato non è in archivio e non è stato recuperato. I 6100 pensieri interi non sono stati spezzati. Le 546223 combinazioni di prima restano, con lo stesso senso. Se ne aggiungono 138272, tutte tipate. In tutto 684495.
«Consentire» ora regge «di» e l'infinito, e non regge più «a» né «per» da solo. Le 546223 combinazioni sono state rimisurate prima di aggiungere qualcosa: l'impronta non è cambiata. Non sono stati aggiunti altri verbi né altri nomi.
Sono entrate 155 tessere su 241, 826 parole. 83 non chiudono nel senso della porta. 3 chiudevano, ma ripetono una riga già stampata, e restano fuori. Nessuna frase nuova coincide con i 6100 pensieri né con una frase già stampata.
Il libro di prova passa da 10918 a 11744 parole, da 151,64 a 163,11 per pagina. Minimo 70, mediana 168, media 163,11, massimo 270 parole. Forme: minimo 40, mediana 90, media 86,94, massimo 126. Nessuna delle 72 pagine di testo è diminuita. Il centro della porta Q passa da 62 a 70 parole ed è ancora il più corto. P da 67 a 72, M da 68 a 84, H da 85 a 100.
Le 21600 parole, circa 300 a pagina, no: ne mancano 9856. Il consiglio è il 20,40 per cento dei pezzi e il 20,03 per cento delle combinazioni. L'approvazione definitiva resta a zero.
Tre modi di scegliere hanno tenuto le stesse 155 tessere. Il risolutore ha detto OPTIMAL sul lotto nuovo, non sull'intero archivio storico. Quella casella di D04 resta aperta.
Vivo invariato. I PDF delle prove 14, 15, 16, 17, 18 e 19 restano sul disco.
PDF: `Esperimenti/tg_scale_20/job/Oracolo_TG_SCALE_20.pdf`
SHA256: `42506ee4dfe409eb38b6f9945dc5d72cd418c340efb629522e455c9b0c30b7e9`
ZIP: `Evergreen/archive_must_review/MustReview_TG_SCALE_20_20261217_113813.zip`
SHA256 ZIP: `452c4bbc83012931d7fe3efaa070242592cbcf228bf6b6cee0813401244d13b7`

## 17/12/2026 — TG-SCALE-19 / il lotto rivisto entra, D04 resta aperto
D04 è **IN_PROGRESS**, non PASS. D05 non è aperta. Nessun LOCK e nessuna promozione a CURRENT.
Il primo lotto 016 non è mai stato importato: non è in archivio e non è nel libro. Vale solo la revisione R2. Le 366856 combinazioni di prima restano, con lo stesso senso. Se ne aggiungono 179367, tutte tipate. In tutto 546223.
Sono entrate 277 tessere su 391, 1395 parole. 114 restano fuori: 53 non si agganciano al senso della porta, 22 non chiudono come pezzo, 13 hanno il predicato aperto, 7 un'espansione sospesa, 6 una lettura incerta, 5 un infinito non chiuso, 4 cadono in un senso già pubblicato, 3 una circostanza non chiusa, 1 un accordo sbagliato. Nessuna frase nuova coincide con i 6100 pensieri storici né con una frase già stampata.
Il libro di prova passa da 9523 a 10918 parole, da 132,26 a 151,64 per pagina. Minimo 62, mediana 150, media 151,64, massimo 270 parole. Forme: minimo 38, mediana 81,5, media 82,56, massimo 126. Nessuna delle 72 pagine di testo è diminuita. Il centro della porta P passa da 37 a 67 parole. Quello della porta H da 56 a 85. Il centro della porta Q resta a 62 ed è ora la pagina più corta.
Le 21600 parole, circa 300 a pagina, no: ne mancano 10682. Il consiglio è il 21,74 per cento dei pezzi e il 23,95 per cento delle combinazioni. Non è venti. L’approvazione definitiva resta a zero.
Tre modi di scegliere hanno tenuto le stesse 277 tessere. Il risolutore ha detto OPTIMAL. Non è l’ottimo letterario: è l’insieme intero dei pezzi che rispettano i vincoli, perché nessuno di quei pezzi andava oltre il buco verso le 300 parole.
Vivo invariato. I PDF delle prove 14, 15, 16, 17 e 18 restano sul disco.
PDF: `Esperimenti/tg_scale_19/job/Oracolo_TG_SCALE_19.pdf`
SHA256: `af2a2b1023b25628bf5ce9c0ddc94b610915a69c8828d1cc8ac1623efe93d603`
ZIP: `Evergreen/archive_must_review/MustReview_TG_SCALE_19_20261217_040625.zip`
SHA256 ZIP: `826b778ad924c83376ac62bfaf8427292b6f0e3a5f63cbd7d567f121ac73f00d`

## 17/12/2026 — TG-SCALE-18 / i centri poveri crescono, D04 resta aperto
D04 è **IN_PROGRESS**, non PASS. D05 non è aperta. Nessun LOCK e nessuna promozione a CURRENT.
Il lotto 015 porta solo centri nuovi per porte già aperte. Le 255050 combinazioni di prima restano, con lo stesso senso. Se ne aggiungono altre, tutte tipate. In tutto 366856.
Sono entrati 123 centri, 765 parole. 71 restano fuori: 57 non si chiudono, 10 cadono in un senso già pubblicato, 4 non hanno una lettura sicura. Il libro di prova passa da 8758 a 9523 parole, da 121,64 a 132,26 per pagina. Minimo 37, mediana 129, media 132,26, massimo 270 parole. Forme: minimo 30, mediana 77, media 75,44, massimo 126. Nessuna delle 72 pagine di testo è diminuita.
La soglia di sfida di 9500 è superata. Le 21600, circa 300 a pagina, no: ne mancano 12077. Il centro più corto ora è la porta P, a 37 parole. Non ho cambiato la sua struttura, perché farlo toglierebbe percorsi già stampati.
Il consiglio è il 24,21 per cento dei pezzi e il 29,55 per cento delle combinazioni. Non è venti. L’approvazione definitiva resta a zero.
Vivo invariato. I PDF delle prove 14, 15, 16 e 17 restano sul disco.
PDF: `Esperimenti/tg_scale_18/job/Oracolo_TG_SCALE_18.pdf`
SHA256: `591ab45e21c75c1dddf3303d1aba65e9d75c099fae73679f8fcca73b9996d1bc`
ZIP: `Evergreen/archive_must_review/MustReview_TG_SCALE_18_20261217_030451.zip`
SHA256 ZIP: `92acd2d1ff14379684463b8a85ca5e43122d2c00ae492cbff443ffc3277706ee`

## 17/12/2026 — TG-SCALE-17 / D04 aperto, anteprima più piena
D04 è **IN_PROGRESS**, non PASS. D05–D07 non sono aperte. Nessun LOCK e nessuna promozione a CURRENT.
Il lotto 014 aggiunge pezzi a porte già esistenti. Non apre situazioni nuove e non riscrive i testi. Le 161677 combinazioni di prima restano, con lo stesso senso. Se ne aggiungono 93373, tutte tipate. In tutto 255050.
Sono entrati 355 pezzi nuovi, 2141 parole. 112 pezzi del lotto restano fuori: 68 cadono in un senso già pubblicato, gli altri non si chiudono. Il libro di prova passa da 6617 a 8758 parole, da 91,9 a 121,64 per pagina. Minimo 3, mediana 77, media 68,72, massimo 126 forme. Nessuna delle 72 pagine di testo è diminuita. La più povera resta a 3 parole: è il centro di una porta che aveva tre verbi e il lotto non ne portava di nuovi.
Il consiglio, contato sui pezzi e non sulle combinazioni, è il 24,61 per cento. Contato sulle combinazioni è il 32,72 per cento. Non è venti e non è ottanta.
Tre modi di scegliere (il vecchio taglio, una riparazione, il risolutore esatto) hanno tenuto gli stessi 355 pezzi. Il risolutore ha detto OPTIMAL. Non è l’ottimo letterario: è l’insieme più grande che rispetta i vincoli.
Vivo invariato. I PDF delle prove 14, 15 e 16 restano sul disco.
PDF: `Esperimenti/tg_scale_17/job/Oracolo_TG_SCALE_17.pdf`
SHA256: `3531fde9aa907320d96c0b7e925d91d5256b4e3032a0f50832a89f527eb4ba13`
ZIP: `Must review/MustReview_TG_SCALE_17_20261217_021957.zip`
SHA256 ZIP: `56546c458ef17f93df5f6fd75b7f2a16fb3f654f92c3fb7ce507b97aa3e9ee0a`

## 17/12/2026 — TG-SCALE-16 / le ventiquattro situazioni, anteprima parziale
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
Il lotto 013 è archiviato e non è stato riscritto. Il contratto ufficiale diventa `tg-scale-16-1`. I sensi nuovi stanno in file separati. Le 81703 combinazioni già stampate restano tipate e con lo stesso senso.
Sono entrate le nove porte R–Z. Nessuna usa tutti i pezzi arrivati: ogni porta è un rettangolo, e il resto è tipato per intero. La porta T non è entrata col primo taglio automatico, che mangiava i predicati e lasciava 104 incroci già coperti da un senso più vecchio. Il rettangolo più grande che resta pieno toglie 13 soggetti e tiene i predicati: 26×16×19.
Due strutture nuove: una con soggetto, predicazione già completa ed espansione; una con circostanza, comando già completo ed espansione. Il centro delle porte nuove sta fra 5,56 e 7,77 parole. Non è la colonna da due parole e mezzo di prima, e non è la pagina da 300.
Anteprima: 24 porte su 24, 6617 parole, 91,9 per pagina di testo, media forme 57,12, mediana 65,5, minimo 3, massimo 119, 1315 frammenti. Ammesse 0. Combinazioni tipate 161677. Il consiglio è 21829, cioè il 13,5 per cento: non è venti e non è ottanta. Due spezzoni nuovi («a distanza di una stagione.», «anche senza una ricompensa.») compaiono dentro pensieri storici. Nessuna frase intera dei 6100 è stata ricopiata.
Vivo invariato. I PDF di SCALE-14 e SCALE-15 restano sul disco.
PDF: `Esperimenti/tg_scale_16/job/Oracolo_TG_SCALE_16.pdf`
SHA256: `54e0d9f91d783f44c42e428a69ccd9542be290026d70938b48e6afa19de14eb3`
ZIP: `Must review/MustReview_TG_SCALE_16_20261217_014516.zip`
SHA256 ZIP: `69c700ab6ae509c50b3f344fcc7ab29cef1e385c4026c674dfaf1d8d87b0dba0`

## 17/12/2026 — TG-SCALE-15-R2 / otto situazioni, anteprima parziale
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
Il lotto 012-R2 è archiviato e non è stato riscritto. Il contratto ufficiale diventa `tg-scale-15-1`. I sensi nuovi stanno in file separati, uno per porta stampata. Le porte A–G restano 11872 combinazioni tipate su 11872. Nessuna di quelle frasi ha cambiato senso.
Sono entrate otto porte: H consiglio sulle decisioni, J attenzione alle cose vicine, K immaginazione, L ciò che cambia col tempo, M una persona non è un'etichetta, N il peso di una scelta, P i confini personali, Q il tempo restituito a sé. J, K e M usano tutti i pezzi che chiudevano. H, L, N, P e Q sono rettangoli: sette pezzi incompatibili sono rimasti fuori e il resto è tipato per intero. In tutto 81703 combinazioni. Non sono 81703 frasi stampate.
Anteprima: 15 porte, 3082 parole, 42,81 per pagina di testo, media forme 26,89, mediana 6, minimo 0, massimo 100, 747 frammenti. Ammesse 0. Nove porte restano vuote. La colonna centrale delle porte nuove ha in media 2,46 parole: non dimostra le 300 parole a pagina. Il consiglio è 5095 combinazioni su 81703, cioè il 6,24 per cento.
«Una risposta ostile» passa ancora. Non è un'approvazione. Una predicazione fatta dal solo verbo, senza complemento, non entra nel senso nuovo. Una circostanza tronca non entra. Nessun pensiero intero dei 6100 è stato ricopiato. Quarantasei pezzi delle porte nuove ripetono un frammento già presente nella raccolta storica: non sono frasi intere copiate.
Vivo invariato. Il PDF di SCALE-14 resta sul disco.
PDF: `Esperimenti/tg_scale_15/job/Oracolo_TG_SCALE_15.pdf`
SHA256: `69d1f688ba365e8027864705535abea6c567babdeba357d477a9a74d64a94aec`
ZIP: `Must review/MustReview_TG_SCALE_15_R2_20261217_003526.zip`
SHA256 ZIP: `f4c13c98a58c3c272ee53256636d6f9ca304b470c7afa24e9b07d1aa39d3f0cd`

## 16/12/2026 — TG-SCALE-14 / la porta dei legami entra
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
Il contratto diventa `tg-scale-14-1`. I contratti precedenti restano. È stata cambiata una sola chiusura del lotto 011: «una maggiore empatia.» diventa «una maggiore sensibilità.». «Sensibilità» era già nel dizionario, come nome femminile. «Empatia» non c'è ancora e non è stata aggiunta.
Le porte A–F restano quelle della prova precedente: 8272 combinazioni tipate su 8272. La porta G è 30×4×30: 3600 su 3600. Le 3480 di prima restano buone e le 120 della chiusura nuova diventano buone. In tutto 11872 combinazioni, tutte tipate.
I quattro verbi non sono quattro idee. «Può» dice che è possibile, non che il bene è sicuro. «Una risposta ostile» passa ancora: il programma non vede l'aggettivo che contraddice il senso. Non è un'approvazione. Restano in revisione, e non sono approvati, il saluto con la riconciliazione, la visita con l'autonomia e la correzione con la serenità.
Anteprima: 7 porte, 705 parole, 9,79 per pagina di testo, media forme 6,42, 218 frammenti. Minimo 0, mediana 0, massimo 62. Ammesse 0. Diciassette porte restano vuote. Sulla porta del consiglio restano 1000 combinazioni, sulle altre 10872: è l'8,42 per cento, non il venti. I quattro centri restano pochi rispetto a trecento parole a pagina. Le 3600 combinazioni non sono 3600 frasi stampate.
Vivo invariato. Il PDF di SCALE-13 resta sul disco.
PDF: `Esperimenti/tg_scale_14/job/Oracolo_TG_SCALE_14.pdf`
SHA256: `3c8f98ca7ed14554c501ed89eb99f42f4c420daf6c8cac33574477dd9eefc028`
ZIP: `Must review/MustReview_TG_SCALE_14_20261216_232423.zip`
SHA256 ZIP: `e875a79c5ef147a811d0db0a0dd11d33cdf93a2eb739bd4797d3c2b6b8f0da46`

## 16/12/2026 — TG-SCALE-13 / porta dei legami, non stampata
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
Il contratto resta `tg-scale-12-1`. La proposta del lotto 011 non è entrata: una chiusura su trenta non si chiude.
Prima, la porta D stampata non era un rettangolo pieno. Tre frasi giravano a vuoto perché «ricordi» stava all'inizio e alla fine. Toglierle dalla stampa, da sole, avrebbe lasciato due buchi. Ho tolto solo la chiusura «i ricordi di un conflitto.». Le altre due chiusure restano, nello stesso ordine. Le porte A, B, C, E e F non sono cambiate. Il PDF di SCALE-12 resta sul disco.
Rimisura: 8278 combinazioni tipate prima, di cui quelle tre già rifiutate. Dopo la correzione: 8272 tipate su 8272. Le sei combinazioni buone che usavano quella chiusura non ci sono più. Non le ho recuperate allargando la regola.
La porta G, 30×4×30, fa 3480 tipate su 3600. Le 120 che mancano usano tutte «una maggiore empatia.». «Empatia» non è nel dizionario locale. Il programma legge «maggiore» come nome e la frase resta aperta. Non ho aggiunto la parola per far tornare il conto. I quattro verbi non sono quattro idee. Il modale dice che è possibile, non che il bene è sicuro.
Due frasi diverse, con le stesse classi, passano: un saluto gentile può favorire la fiducia comune; una risposta chiara può sostenere un dialogo sereno. «Possono», «sincero» con «una risposta», un centro con parole di troppo, «un chilometro», «evaporare» e «un insulto» non passano. «Una risposta ostile» passa lo stesso: il motore non distingue un aggettivo che contraddice il senso. Non è un'approvazione.
Dubbi, e non sono approvati: un saluto che favorirebbe una riconciliazione, una visita che rafforzerebbe l'autonomia, una correzione che favorirebbe la serenità.
Anteprima corretta, senza la porta nuova: 6 porte, 517 parole, 7,18 per pagina di testo, media forme 4,78, 154 frammenti. Minimo 0, mediana 0, massimo 62. Ammesse 0. Diciotto porte restano vuote. I 64 pezzi non stampati contano 188 parole: non sono nel PDF. Anche sommati, si resterebbe intorno a dieci parole a pagina, non a trecento. I quattro centri sono pochi. Le 3600 combinazioni non sono parole stampate.
Sulla porta del consiglio restano 1000 combinazioni. Sulle altre cinque, 7272. Non è la proporzione ottanta e venti.
Vivo invariato. «un'» davanti a un nome femminile ora si legge «una». Un aggettivo messo prima del nome, come «maggiore», non ruba più la testa se il nome dopo c'è nel dizionario.
PDF: `Esperimenti/tg_scale_13/job/Oracolo_TG_SCALE_13.pdf`
SHA256: `0681793128147ab75d115869b2df5ba050c4d4036e0fc2bed3baf22708410b9f`
ZIP: `Must review/MustReview_TG_SCALE_13_20261216_222536.zip`
SHA256 ZIP: `9d8bef0aea06ef21cc2c8fd6f93c7ff6a7e04466615c8aea661a3acf0e58703b`

## 16/12/2026 — TG-SCALE-12 / sesta porta, imparare da una circostanza
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
È una situazione nuova, non un altro allargamento della memoria. Il contratto è `tg-scale-12-1`. I contratti precedenti restano. Le porte A–E restano. Il PDF di SCALE-11 resta sul disco.
Prima della misura, il plurale e l'aggettivo sbagliato passavano. Ora no. «un'abitudine» si legge come articolo più nome. Una parola che è insieme nome e verbo, come «aiuto», in quel posto si legge come nome.
La porta F è 20×8×20: 3200 combinazioni tipate su 3200. Un solo lotto, il 010. Non è un miscuglio di origini. «Un chilometro» e «un muro» non passano. «Riconoscere» da solo non basta.
Tre frasi vecchie della porta D erano già un giro a vuoto sulla parola «ricordo». Restano rifiutate. Non sono una regressione: le altre 5078 combinazioni delle porte A–E restano tipate.
Anteprima: 6 porte, 522 parole, 7,25 per pagina di testo, media forme 4,85, 155 frammenti. Rispetto a SCALE-11: 48 frammenti in più e 167 parole in più. Le 3200 combinazioni non sono 3200 frasi stampate. Ammesse 0. Diciotto porte restano vuote.
Restano dubbi, e non sono approvati: il peso, il punto, il margine e la strada. Il nome che sta dentro una preposizione non è ancora un controllo a parte. Vivo invariato.
PDF: `Esperimenti/tg_scale_12/job/Oracolo_TG_SCALE_12.pdf`
SHA256: `6d9aa0f1011c9bb775b16964e3256dffea658ee4f39c560273739c1d18c977d1`
ZIP: `Must review/MustReview_TG_SCALE_12_20261216_214500.zip`
SHA256 ZIP: `a0559b95a71e503d2a92809908a8e364c35ba8d4b1490c9bdd285f1ce59a8e4c`

## 16/12/2026 — TG-SCALE-11 / porta E allargata, 20×10×20
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
Il contratto resta `tg-scale-10-1`. Non sono stati aggiunti lemmi. Due buchi di grammatica, misurati prima della correzione, sono stati chiusi perché il dizionario li conosceva già: «abbandonata» ha una lettura di aggettivo, «senza» è una preposizione.
Quattromila combinazioni, tutte tipate, in quattro blocchi da mille. Le porte A–D non sono cambiate. La porta E è stata sostituita. Il PDF di SCALE-10 resta sul disco.
I pezzi vecchi non sono del lotto 009: una parte viene dal 007, una parte dal 008. I venti pezzi nuovi sono del 009. Le tremila combinazioni nuove mescolano i lotti. «Un gesto di cura» era già un pezzo storico, non una frase intera ricopiata.
Anteprima: 5 porte, 355 parole, 4,93 per pagina di testo, media forme 3,25, 107 frammenti. Rispetto alle stesse 72 pagine: +20 frammenti e +77 parole. Le 4000 combinazioni non sono 4000 frasi stampate. Ammesse 0. Non è il libro: la pagina è ancora lontana da 300 parole. Diciannove porte restano vuote.
Due accostamenti restano dubbi e non sono approvati: il profumo del caffè con un nome di battesimo, e una canzone di protesta con una scena di festa. Vivo invariato.
PDF: `Esperimenti/tg_scale_11/job/Oracolo_TG_SCALE_11.pdf`
SHA256: `ccdbc6ab078133e5c851c7457f5e8b9331082e59003e3fef34a64b85fd39fee2`
ZIP: `Must review/MustReview_TG_SCALE_11_20261216_205000.zip`
SHA256 ZIP: `c41b0726648f7238daa7f20074d6ce6e61c0c9628b949aa51a064def6458413b`

## 16/12/2026 — TG-SCALE-10 / porta E piena nel suo perimetro
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
In una copia, non nel pack originale, «Un volto intravisto» è diventato «Un volto intraveduto». Le altre 29 frasi sono uguali. Il contratto è `tg-scale-10-1`: i tre verbi misurati prima ci sono entrati solo dopo il cubo pieno.
Mille combinazioni, tutte tipate. Le porte A–D non sono cambiate. La porta E è stata sostituita nell'anteprima. Il PDF precedente resta sul disco.
Anteprima: 5 porte, 278 parole, 3,86 per pagina di testo, media forme 2,88. Ammesse 0. Non è il libro: la pagina è ancora lontana da 300 parole. I dieci verbi sono dieci lemmi, non dieci idee diverse.
«intravisto» è una forma italiana attestata e manca nel dizionario locale. Non è stata aggiunta. Vivo invariato.
PDF: `Esperimenti/tg_scale_10/job/Oracolo_TG_SCALE_10.pdf`
SHA256: `b3c5024b653243b9c9aec5a16237bd9900aba238467fa3342d95a4f9da113125`

## 16/12/2026 — TG-SCALE-09 / pack 008, PARZIALE
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
I tre verbi nuovi reggono i controlli indipendenti, ma restano una proposta: `tg-scale-09-candidate`. Non sono nel contratto ufficiale.
Il cubo non è pieno. Manca una sola frase: «Un volto intravisto». Quella parola non è nel dizionario; il participio presente è «intraveduto». Per questo 100 combinazioni non si chiudono. Le altre 900, con la proposta, sono tipate. Sul contratto di prima, senza i tre verbi, 630 su 700.
La porta stampata non è stata toccata. L'anteprima resta il PDF di SCALE-08. Ammesse 0. Vivo invariato. Nessun pensiero intero dei 6100 è stato ricopiato.
PDF invariato: `Esperimenti/tg_scale_08/job/Oracolo_TG_SCALE_08.pdf`
SHA256: `4662116e36fd643d2366b3e51524ef7c248e3db26b0bb2fb7988b2959c545835`

## 16/12/2026 — TG-SCALE-08 / casellario, PARZIALE
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D01 e D02 non sono stati riaperti. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
Il pack 007 è stato misurato per intero: 1000 combinazioni, 960 con senso tipato, 40 rifiuti perché la stessa testa sta all'inizio e alla fine. Tre verbi con «può» ripetono un verbo già presente e non contano come centri nuovi. Il rettangolo che resta, 10×7×7, ha 490 prove e sono tutte tipate.
L'anteprima tiene le quattro porte di prima e aggiunge questa: 5 porte, 259 parole, 3,60 per pagina di testo, media forme 2,64. Ammesse 0. Non è il libro.
La classe «portatore di traccia» è la versione tg-scale-08-1. I due pezzi proposti, profumo e canzone, passano da soli e non sono stati messi nella porta per far tornare i conti. PACK 007 non è importato. Vivo invariato.
PDF: `Esperimenti/tg_scale_08/job/Oracolo_TG_SCALE_08.pdf`
SHA256: `4662116e36fd643d2366b3e51524ef7c248e3db26b0bb2fb7988b2959c545835`
ZIP: `Must review/MustReview_TG_SCALE_08_20261216_195500.zip`
SHA256 ZIP: `dd08b9e5ed9be82ebd4840555d9fe9f3330ffc349d47d981e733a33efd0ba3e7`

## 16/12/2026 — TG-SCALE-07 / D03 PASS del perimetro
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D01 e D02 non sono stati riaperti. D04 non è aperto. Nessun LOCK e nessuna promozione a CURRENT.
Il senso tipato arriva solo da un contratto dichiarativo. Quattro famiglie hanno un cubo 3×3×3 verificato per intero, con pezzi di lotti diversi. Il consiglio ha anche un cubo 10×10×10, 1000 combinazioni, tutte passate.
L'anteprima stampa solo questi domini: 4 porte, 197 parole, 2,74 per pagina di testo, media forme 2,04. Ammesse 0. Non è il libro: la pagina è ancora quasi vuota rispetto alle 300 parole.
PACK 006 archiviato e non importato. Il corpus cumulativo dei sei pack resta fuori da Git. Vivo invariato.
PDF: `Esperimenti/tg_scale_07/job/Oracolo_TG_SCALE_07.pdf`
SHA256: `01200e91d006f9f307f02bdc75805499889f03831856560562f266a81fcdcc3c`
ZIP: `Must review/MustReview_TG_SCALE_07_20261216_184500.zip`
SHA256 ZIP: `b537c8a34dee7971f11f150069e645d56135a974ae5974c4b16f9492ef87a8b8`

## 16/12/2026 — TG-SCALE-06 / D03 PARZIALE
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D01 e D02 non sono stati riaperti. D04 non è aperto. D03 non è un PASS.
I 38 testimoni rispettano la proprietà richiesta. Due frasi primarie sono insieme formali e tipate: non formano un cubo di senso.
L'anteprima è una prova formale, 100 pagine, 11 porte, 1589 parole, 22,07 per pagina di testo, media forme 15,38. Ammesse 0. Non è un progresso di senso e non è il libro.
I cubi 3×3×3 di circostanza, imperativo e infinito esistono dentro un solo lotto.
PACK 005 archiviato e non importato. Vivo invariato. Nessun LOCK.
Commit del codice: `2e5f4b9120ff9afc9fcf97b1ce9abb4ccdfa46c2`
ZIP: `Must review/MustReview_TG_SCALE_06_20261216_164010.zip`
SHA256: `ed9f56f66beb27c8b9b2519631c723e9f2ceff317f5a2bc8c1c3d3b71d96d997`

## 16/12/2026 — TG-SCALE-05 / D03
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D01 non è stato riaperto. D04 non è aperto. D03 non è un PASS.
Un pezzo entra solo se è un costituente chiuso. L'accordo controlla anche la persona. Uno schema verbale con una parola fissa assente, per esempio «andare dentro», non vale come oggetto libero.
PDF diagnostico, 100 pagine, 9 porte, 1307 parole, 18,15 parole per pagina di testo, media forme 12,39. Percorsi giudicati 43100, tutti con forma PASS. Ammesse 0. Non è il libro.
Il diagnostico precedente (15 porte, 2147 parole) resta sul disco come prova di quantità. L'anteprima Libro ora mostra questo file.
PACK 004 archiviato e non importato. Vivo invariato. Nessun LOCK.
Commit del codice: `91c648e4bcd8369ff28b720d5adc84274c2ce390`
ZIP: `Must review/MustReview_TG_SCALE_05_20261216_152528.zip`
SHA256: `717ebfa306e89cf3f9f9ae9b4b8463f9a6a8b9fdc8c1083bbc7a28555ba46c8f`

## 16/12/2026 — TG-SCALE-04 / D02
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. D01 non è stato riaperto. D03 non è aperto.
Tre pack letti dallo stesso ingresso, solo su una copia. I tagli esatti di tre pezzi sono generati e ricompongono il testo.
PDF diagnostico, 100 pagine, 15 porte, 2147 parole, 29,82 parole per pagina di testo, media forme 21,25. Ammesse 0. Non è il libro.
Il risultato precedente (4 porte, 1370 parole) resta conservato. Questo ne stampa di più.
Vivo invariato. Nessun LOCK.
Commit: `7c6cb214c5985c6f03b9543b4abe9cb641ca369e`
ZIP: `Must review/MustReview_TG_SCALE_04_20261216_134007.zip`
SHA256: `d1c70d99db0227a025d5f78b0bc0f1feb1ba817402fe2cc9ebf4bb23e362af75`

## 16/12/2026 — TG-SCALE-03 / D01
Sottopiano: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`. Non è una roadmap R00–R10 nuova.
La pagina tiene 100 frammenti corti e il dominio reale 50×50×44. PDF diagnostico, 100 pagine, 4 porte, 1370 parole, 19,03 parole per pagina di testo, media forme 11,89. Ammesse 0. Non è il libro.
ZIP: `Must review/MustReview_TG_SCALE_03_20261216_130812.zip`
SHA256: `feac0c8a641c2c4ad6359a3cf2183b284067402c5ac2bf82090009cbab4881c4`
Commit: `d19076b33cd909719ae7e67deab071dc11cbeb3f`
Il risultato precedente (6 porte, 905 parole) resta conservato. Questo ne stampa di più, su meno porte, perché ogni porta è più piena.
PACK 002 verificato e non importato. Vivo invariato. Nessun LOCK.

## 16/12/2026 — TG-SCALE-02
Pack 001 letto e tenuto in una copia. Nessun LOCK, CURRENT non promosso.
PDF diagnostico, 100 pagine, 6 porte, 905 parole, 12,57 parole per pagina di testo. Media delle forme dentro ogni pagina: 9,24. Ammesse 0. Non è il libro.
ZIP: `Must review/MustReview_TG_SCALE_02_20261216_122908.zip`
SHA256: `877e805180f5605b6ad29cf27adde37a3a456acbff356f01134b9b32b976a14e`

## 16/12/2026 — TG-SCALE-01
Riallineamento operativo, non una fase R00–R10 nuova. Nessun LOCK, CURRENT non promosso.
PDF diagnostico nuovo, 100 pagine, 3 porte di lavoro, ammesse 0. Circa 1,15 parole per pagina di testo. Il riferimento ricalcolato ha media 71,61 forme distinte per pagina di testo e 19.000.000 percorsi. Non è il libro.
ZIP: `Must review/MustReview_TG_SCALE_01_20261216_115533.zip`
SHA256: `598d9a0b55f8b9be6edef055494a4acfa5a0d3b890b464ddfe131e7825ecdfa2`

## Prossimo (rigoroso)
Traccia: `Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md`  
(**fase 0–2 porte FATTO**; **fase 1 cascata codice+test FATTO**; collaudo GUI autore in sospeso).  
Contratto: `RASTRELLO_CASCADE_CONTRACT.md`.  
**Fase 3:** dopo tuo collaudo GUI cascata (checklist punto 10). Nessun LOCK.
