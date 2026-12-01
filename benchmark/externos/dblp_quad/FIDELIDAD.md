# DBLP-QuAD — Fidelidad del esquema A (Fase 1)

SQL escrito a mano por plantilla vs `answers.json`. Hasta 30 instancias por plantilla (train+valid+test, semilla 42).

| tipo | plantilla | n | de test | exactas | % | superconjunto (SQL ⊇ gold) | errores SQL |
|---|---|---|---|---|---|---|---|
| SINGLE_FACT | TC01 | 30 | 5 | 30 | 100 | 0 | 0 |
| SINGLE_FACT | TP02 | 30 | 3 | 30 | 100 | 0 | 0 |
| MULTI_FACT | TC12 | 30 | 4 | 30 | 100 | 0 | 0 |
| MULTI_FACT | TP12 | 30 | 5 | 30 | 100 | 0 | 0 |
| DOUBLE_INTENT | TC24 | 30 | 2 | 30 | 100 | 0 | 0 |
| DOUBLE_INTENT | TP22 | 30 | 6 | 30 | 100 | 0 | 0 |
| BOOLEAN | TC32 | 30 | 6 | 30 | 100 | 0 | 0 |
| BOOLEAN | TP36 | 30 | 4 | 30 | 100 | 0 | 0 |
| NEGATION | TC42 | 30 | 23 | 30 | 100 | 0 | 0 |
| NEGATION | TP43 | 30 | 4 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TC52 | 30 | 22 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TP53 | 30 | 6 | 30 | 100 | 0 | 0 |
| COUNT | TC71 | 30 | 3 | 30 | 100 | 0 | 0 |
| COUNT | TP72 | 30 | 19 | 30 | 100 | 0 | 0 |
| SUPERLATIVE+COMPARATIVE | TC85 | 30 | 4 | 30 | 100 | 0 | 0 |
| SUPERLATIVE+COMPARATIVE | TP86 | 30 | 8 | 30 | 100 | 0 | 0 |
| UNION | TC61 | 30 | 6 | 30 | 100 | 0 | 0 |
| UNION | TP62 | 30 | 6 | 30 | 100 | 0 | 0 |
| DISAMBIGUATION | TC92 | 30 | 4 | 30 | 100 | 0 | 0 |
| DISAMBIGUATION | TP91 | 30 | 7 | 30 | 100 | 0 | 0 |

## Representabilidad (10.000 preguntas, esquema A)

- train: total 7000, con predicado no soportado 0, con NOW() 391, con FILTER NOT EXISTS 700
- valid: total 1000, con predicado no soportado 0, con NOW() 43, con FILTER NOT EXISTS 100
- test: total 2000, con predicado no soportado 0, con NOW() 96, con FILTER NOT EXISTS 200

Gold booleano por tipo (porcentaje de `true`; todas las particiones):

- BOOLEAN: 657/1000 verdaderas (66 %)
- DOUBLE_NEGATION: 868/1000 verdaderas (87 %)
- NEGATION: 0/1000 verdaderas (0 %)

## Discrepancias (hasta 5 por plantilla)
