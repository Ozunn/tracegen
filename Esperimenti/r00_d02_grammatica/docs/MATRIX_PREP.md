# Preparazione matrice multidimensionale (D02 → D04)

D02 espone rappresentazioni linguistiche utili al futuro “salvagente”:

| Campo di stato (candidato) | Fonte D02 |
|----------------------------|-----------|
| Sequenza occorrenze | printed_form / occurrence_id |
| Interpretazioni alternative | Morph-it AMBIGUOUS + alternative_analyses |
| Feature attive | Gen/Num/Pers da morph + vincoli G1 |
| Stato sintattico | albero GF se PASS; altrimenti UNKNOWN |
| Costruzioni compatibili | grammar_id in GRAMMAR_LIBRARY |
| Prefisso | OPEN / CLOSED / DEAD / UNKNOWN (etichette riservate a D04) |

Regole:
- Non materializzare tutte le combinazioni.
- Continuazione grammaticalmente possibile ≠ disponibile nel libro.
- Una o due parole ≠ risultato conforme alla missione.
- Tensore definitivo: **non implementato** in D02.
