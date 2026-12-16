# Capacita e BAD_H (PROMPT 020)

## BAD_H (P3, L binario, N>=H)
Una sequenza di H forme e BAD_H se nessun prefisso e CLOSED.
Sia b=count_vector(BAD_H), m=quantita libro.
Se b<=m componente per componente, BAD_H e realizzabile ⇒ viola garanzia entro H.
Condizione necessaria (e sufficiente nel dominio binario completo P3 N>=H):
per ogni BAD_H esiste i con m[i]<b[i].

## Probe 019
Con regole frozen (IMP+ADV tipi distinti, len<=4), N=5: 0 SAT su 2002 multinsiemi (UNSAT_PROVEN_IN_DOMAIN per quello spazio).

## Due famiglie disgiunte
Premesse: A∩B=∅, ogni chiusura richiede A e B, no multifunzione.
Allora B>=max(|A|,|B|)+1 >= ceil(N/2)+1.
