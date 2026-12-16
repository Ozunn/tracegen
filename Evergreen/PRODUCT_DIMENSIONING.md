# PRODUCT DIMENSIONING — aggiornato 11/12/2026

Target primario: **≥100 pagine** lessicali attive (indicativo fino a ~200).

Formato lavoro pipeline: A5 KDP **148 × 210 mm** (il 100×150 mm resta nota storica sperimentale 028).

## Densità
- **Attiva (prodotto):** ~**300** forme distinte / pagina  
  (`PRODUCT_TARGET_BOOK_SCALE.md` v1.1; `CHIARIMENTO_DENSITA_E_METODO_20261211.md`).
- Occorrenze a P=100, d=300: ~**30 000**.
- Scale di studio ammesse: 40 / 60 / 80 / 120 / 200 / … come **prove intermedie**;  
  ~60 = stima prudente GPT embrionale, **non** tetto.

Tipografia: da collaudare a densità alta (font, righe, margini KDP);  
`QFontMetricsF` / `layout_verifier` obbligatori prima di dichiarare PDF_VALID.

Vincoli: zero pagine duplicate; zero doppioni interni di pagina; massimizzare varietà;
non poche parole ripetute migliaia di volte senza cap esplicito.
