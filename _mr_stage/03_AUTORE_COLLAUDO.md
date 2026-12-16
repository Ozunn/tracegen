# 03 AUTORE COLLAUDO — Libreria / viste / lock (prova pratica)

Obiettivo: verificare in GUI cio' che il pacchetto dichiara, senza certificare il libro.

## Setup
1. Avvia con `Avvia_Tracegen.vbs`.  
2. Apri stazione **Libreria**.

## Prove attese
1. **Default solo attive**  
   - All'apertura: checkbox «Anche non attive» e «Solo non attive» spente.  
   - Contatore «attive» ~160–170; «non attive» centinaia; «in vista» = attive.  
   - Nessuna frase oscurata (opacity) mescolata di default.

2. **Solo non attive**  
   - Spunta «Solo non attive»: elenco solo frasi nascoste/bloccate.  
   - Apri una con «Forme in blacklist» visibili.

3. **Lock Libreria**  
   - Su una non attiva: lucchetto → diventa attiva nonostante black.  
   - Chip `lock`. Togli lucchetto → torna non attiva (se ancora black).

4. **Lock Alias (catena)**  
   - Da Libreria «link» → Alias; lucchetto Alias; conferma che resta usabile (non sospeso solo perche' black).

5. **Residui (stato attuale)**  
   - Pulsante lente: report residui.  
   - Nota: questo bottone e' **provvisorio**; la direzione e' Revisione funzionale, non un secondo rastrello.

## Cosa NON collaudare come PASS libro
- Bellezza / filosofia automatica.  
- Densita' 100x300.  
- Promozione CURRENT.

## Esito da segnare
- [ ] Viste OK  
- [ ] Lock Libreria OK  
- [ ] Lock Alias OK  
- [ ] Note / anomalie: ________________
