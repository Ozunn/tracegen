# SOLVER BENCHMARKS — Prompt 027

Spike locale (venv `.venv_tracegen`), nessun cloud, nessun costo.

Dipendenze fissate: `requirements-solvers-027.txt`.

## Matrice metodi

| Metodo | Problema | Software | Licenza | Windows | Costo | Benchmark Tracegen | Limiti | Decisione |
|---|---|---|---|---|---|---|---|---|
| Verificatore Python | M4 / cex su predicato opaco | codice lab | proprietario progetto | si | 0 | fixture 027 | enum cresce | **KEEP source of truth** |
| CP-SAT | vincoli su m, tagli CEGIS | OR-Tools 9.14 | Apache-2.0 | si | 0 | wrapper + predicato Python | closed_expand non nativo | **USE per m / cuts** |
| Z3 | algebra tagli / SAT logico | z3-solver 4.15 | MIT | si | 0 | ausilio enum | predicato opaco | **OPTIONAL** |
| NetworkX clique | bound necessario P3 | networkx 3.6 | BSD | si | 0 | 024/025 | non sufficiente M4 libro | **KEEP** |
| MDD/automa ridotto | compressione L | puro Python 027 | progetto | si | 0 | parita vs predicato | alfabeti piccoli | **USE compressione** |
| CEGIS inventario | sintesi m con cex→cut | lab 027 | progetto | si | 0 | >=2 cicli reali | dominio dichiarato | **KEEP operativo** |
| SyGuS / REGULAR / PyCSP3 | sintesi guidata da sintassi | esterni | varie | varia | 0 | non installati in massa | overhead | **DEFER** finche CP-SAT+Python bastano |
| BDD | simbolico booleano | non installato | — | — | 0 | n/a | encoding predicato | **WATCH** |

Fonti primarie consultate (documentazione ufficiale / DOI nel Prompt 027):
CP-SAT Google OR-Tools; Z3 Guide; CEGIS Solar-Lezama; SyGuS; REGULAR (CP); XCSP3; PyCSP3; NetworkX clique; MDD literature.

## Risultati misurati

Vedi `Esperimenti/r00_u01_k0_lo/results/SOLVER_BENCH_027.json`.

Decisione: non sostituire il predicato Python con un solver esterno finche non c'e encoding nativo vantaggioso; usare CP-SAT/Z3 per vincoli di molteplicita e CEGIS.
