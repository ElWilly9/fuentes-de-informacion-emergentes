# DBLP-QuAD — Piloto Fase 4b (PARCIAL: escalera L0 → L1 → L2 → L2R)

**Estado: parcial.** Terminados: los 6 `solo` y agente2/A en L1/L2/L2R. En curso: agente2/B L1 (≈40/200; L2R de B no se lanza porque L2R no supera a L2 en A de forma significativa). Las tablas se regeneran con `python generar_4b_tablas.py` (datos de results/*_valid*.jsonl, partición valid, glm4:9b, n = 10/tipo × 2 variantes, EX sin NEGATION n = 180).

Niveles: **L0** BD original (piloto de la Fase 4); **L1** copia con arreglos de datos (sin columnas siempre NULL, título sin punto final, nombres y títulos con COLLATE NOCASE; `build_l1.py`); **L2** L1 + pistas de autores como `value_hints` (`dblp_hints.py`, solo pregunta + BD); **L2R** L1 + la mención del autor se reescribe en la pregunta con el nombre exacto del mejor candidato.

Notas metodológicas: (1) L1 v1 añadía columnas `name_norm` en minúsculas y el modelo las usaba con el nombre con mayúsculas (56–63 % de las consultas en A, 0 filas); se descartó (`results/v1_name_norm/`, `contrafactual_norm.py`: con el literal normalizado el EX de A habría subido hasta +12 pts). (2) Las pistas v1 («posibles formas…») eran ignoradas (el modelo usaba el identificador en ~15 %); v2 las redacta imperativas. (3) Recall del módulo de pistas en valid (preguntas TC, el gold solo se usa para medirlo): el pid correcto está entre los candidatos en el 78 % de las menciones.

### Escalera L0 → L1 → L2 (valid, n = 10/tipo × 2 variantes; EX sin NEGATION con IC95 de Wilson, n = 180)

| configuración | L0 (BD original) | L1 (+ datos) | L2 (L1 + pistas de autores) | L2R (L1 + mención reescrita) | lat. media L0 / L1 / L2 / L2R (s) | entradas L0 / L1 / L2 / L2R |
|---|---|---|---|---|---|---|
| solo/A | 0.15 [0.11–0.21] | 0.16 [0.11–0.22] | 0.23 [0.17–0.29] | 0.23 [0.17–0.29] | 6.4 / 5.2 / 11.1 / 4.1 | 200 / 200 / 200 / 200 |
| agente2/A | 0.14 [0.10–0.20] | 0.19 [0.14–0.25] | 0.22 [0.16–0.28] | 0.24 [0.18–0.31] | 16.7 / 21.6 / 17.5 / 15.9 | 200 / 200 / 200 / 200 |
| solo/B | 0.07 [0.04–0.11] | 0.17 [0.12–0.23] | 0.22 [0.17–0.29] | 0.22 [0.17–0.29] | 5.6 / 8.8 / 6.2 / 8.7 | 200 / 200 / 200 / 200 |
| agente2/B | 0.14 [0.10–0.20] | 0.38 [0.24–0.53] | - | - | 66.3 / 11.5 / - / - | 200 / 40 / 0 / 0 |

### Aporte de cada arreglo (pares de entradas idénticas; sin NEGATION)

| configuración | comparación | n | ganadas | perdidas | ΔEX (puntos) | McNemar p |
|---|---|---|---|---|---|---|
| solo/A | L0 → L1 | 180 | 16 | 15 | +0.6 | 1.00 |
| solo/A | L1 → L2 | 180 | 21 | 8 | +7.2 | 0.02 |
| solo/A | L1 → L2R | 180 | 15 | 2 | +7.2 | 0.00 |
| solo/A | L2 → L2R | 180 | 13 | 13 | +0.0 | 1.00 |
| solo/A | L0 → L2 | 180 | 29 | 15 | +7.8 | 0.05 |
| solo/A | L0 → L2R | 180 | 29 | 15 | +7.8 | 0.05 |
| agente2/A | L0 → L1 | 180 | 16 | 8 | +4.4 | 0.15 |
| agente2/A | L1 → L2 | 180 | 12 | 7 | +2.8 | 0.36 |
| agente2/A | L1 → L2R | 180 | 16 | 7 | +5.0 | 0.09 |
| agente2/A | L2 → L2R | 180 | 18 | 14 | +2.2 | 0.60 |
| agente2/A | L0 → L2 | 180 | 24 | 11 | +7.2 | 0.04 |
| agente2/A | L0 → L2R | 180 | 27 | 10 | +9.4 | 0.01 |
| solo/B | L0 → L1 | 180 | 26 | 8 | +10.0 | 0.00 |
| solo/B | L1 → L2 | 180 | 18 | 8 | +5.6 | 0.08 |
| solo/B | L1 → L2R | 180 | 14 | 4 | +5.6 | 0.03 |
| solo/B | L2 → L2R | 180 | 12 | 12 | +0.0 | 1.00 |
| solo/B | L0 → L2 | 180 | 35 | 7 | +15.6 | 0.00 |
| solo/B | L0 → L2R | 180 | 37 | 9 | +15.6 | 0.00 |
| agente2/B | L0 → L1 | 40 | 3 | 0 | +7.5 | 0.25 |

### EX por tipo (sin diferenciar configuraciones: solo L0 / L1 / L2 por columna; NEGATION aparte)

**solo/A**

| tipo | L0 | L1 | L2 | L2R |
|---|---|---|---|---|
| BOOLEAN | 0.40 [0.22–0.61] | 0.15 [0.05–0.36] | 0.30 [0.15–0.52] | 0.35 [0.18–0.57] |
| COUNT | 0.30 [0.15–0.52] | 0.20 [0.08–0.42] | 0.35 [0.18–0.57] | 0.30 [0.15–0.52] |
| DISAMBIGUATION | 0.00 [0.00–0.16] | 0.05 [0.01–0.24] | 0.05 [0.01–0.24] | 0.05 [0.01–0.24] |
| DOUBLE_INTENT | 0.00 [0.00–0.16] | 0.15 [0.05–0.36] | 0.10 [0.03–0.30] | 0.15 [0.05–0.36] |
| DOUBLE_NEGATION | 0.35 [0.18–0.57] | 0.40 [0.22–0.61] | 0.45 [0.26–0.66] | 0.55 [0.34–0.74] |
| MULTI_FACT | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.15 [0.05–0.36] | 0.05 [0.01–0.24] |
| NEGATION (aparte) | 0.95 [0.76–0.99] | 0.85 [0.64–0.95] | 0.90 [0.70–0.97] | 0.85 [0.64–0.95] |
| SINGLE_FACT | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] | 0.10 [0.03–0.30] | 0.25 [0.11–0.47] |
| SUPERLATIVE+COMPARATIVE | 0.05 [0.01–0.24] | 0.15 [0.05–0.36] | 0.40 [0.22–0.61] | 0.20 [0.08–0.42] |
| UNION | 0.05 [0.01–0.24] | 0.10 [0.03–0.30] | 0.15 [0.05–0.36] | 0.15 [0.05–0.36] |

**agente2/A**

| tipo | L0 | L1 | L2 | L2R |
|---|---|---|---|---|
| BOOLEAN | 0.40 [0.22–0.61] | 0.20 [0.08–0.42] | 0.30 [0.15–0.52] | 0.40 [0.22–0.61] |
| COUNT | 0.10 [0.03–0.30] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] |
| DISAMBIGUATION | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] |
| DOUBLE_INTENT | 0.05 [0.01–0.24] | 0.15 [0.05–0.36] | 0.15 [0.05–0.36] | 0.20 [0.08–0.42] |
| DOUBLE_NEGATION | 0.35 [0.18–0.57] | 0.25 [0.11–0.47] | 0.50 [0.30–0.70] | 0.40 [0.22–0.61] |
| MULTI_FACT | 0.05 [0.01–0.24] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] |
| NEGATION (aparte) | 0.95 [0.76–0.99] | 0.50 [0.30–0.70] | 0.60 [0.39–0.78] | 0.75 [0.53–0.89] |
| SINGLE_FACT | 0.15 [0.05–0.36] | 0.40 [0.22–0.61] | 0.25 [0.11–0.47] | 0.40 [0.22–0.61] |
| SUPERLATIVE+COMPARATIVE | 0.10 [0.03–0.30] | 0.10 [0.03–0.30] | 0.10 [0.03–0.30] | 0.10 [0.03–0.30] |
| UNION | 0.10 [0.03–0.30] | 0.20 [0.08–0.42] | 0.25 [0.11–0.47] | 0.25 [0.11–0.47] |

**solo/B**

| tipo | L0 | L1 | L2 | L2R |
|---|---|---|---|---|
| BOOLEAN | 0.40 [0.22–0.61] | 0.15 [0.05–0.36] | 0.45 [0.26–0.66] | 0.30 [0.15–0.52] |
| COUNT | 0.00 [0.00–0.16] | 0.20 [0.08–0.42] | 0.15 [0.05–0.36] | 0.20 [0.08–0.42] |
| DISAMBIGUATION | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] |
| DOUBLE_INTENT | 0.00 [0.00–0.16] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] |
| DOUBLE_NEGATION | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] | 0.35 [0.18–0.57] | 0.45 [0.26–0.66] |
| MULTI_FACT | 0.00 [0.00–0.16] | 0.10 [0.03–0.30] | 0.15 [0.05–0.36] | 0.10 [0.03–0.30] |
| NEGATION (aparte) | 1.00 [0.84–1.00] | 0.75 [0.53–0.89] | 0.90 [0.70–0.97] | 0.80 [0.58–0.92] |
| SINGLE_FACT | 0.00 [0.00–0.16] | 0.25 [0.11–0.47] | 0.40 [0.22–0.61] | 0.35 [0.18–0.57] |
| SUPERLATIVE+COMPARATIVE | 0.00 [0.00–0.16] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] |
| UNION | 0.00 [0.00–0.16] | 0.20 [0.08–0.42] | 0.10 [0.03–0.30] | 0.20 [0.08–0.42] |

**agente2/B**

| tipo | L0 | L1 | L2 | L2R |
|---|---|---|---|---|
| BOOLEAN | 0.30 [0.15–0.52] | 0.30 [0.15–0.52] | - | - |
| COUNT | 0.30 [0.15–0.52] | 0.45 [0.26–0.66] | - | - |
| DISAMBIGUATION | 0.00 [0.00–0.16] | - | - | - |
| DOUBLE_INTENT | 0.10 [0.03–0.30] | - | - | - |
| DOUBLE_NEGATION | 0.20 [0.08–0.42] | - | - | - |
| MULTI_FACT | 0.10 [0.03–0.30] | - | - | - |
| NEGATION (aparte) | 0.70 [0.48–0.85] | - | - | - |
| SINGLE_FACT | 0.10 [0.03–0.30] | - | - | - |
| SUPERLATIVE+COMPARATIVE | 0.05 [0.01–0.24] | - | - | - |
| UNION | 0.15 [0.05–0.36] | - | - | - |

### Uso de las pistas (nivel L2, sin NEGATION)

| configuración | entradas con pista | EX con pista | EX sin pista | el SQL usa algún identificador de la pista | EX cuando lo usa |
|---|---|---|---|---|---|
| solo/A | 107 | 0.21 [0.14–0.29] | 0.26 [0.17–0.37] | 78 (73 %) | 0.22 [0.14–0.32] |
| agente2/A | 107 | 0.21 [0.15–0.30] | 0.22 [0.14–0.33] | 19 (18 %) | 0.21 [0.09–0.43] |
| solo/B | 107 | 0.21 [0.15–0.30] | 0.23 [0.15–0.34] | 46 (43 %) | 0.26 [0.16–0.40] |

### Fallos restantes por categoría (reglas de `analizar_piloto.py`; sin NEGATION)

| categoría | solo/A/L0 | solo/A/L1 | solo/A/L2 | solo/A/L2R | agente2/A/L0 | agente2/A/L1 | agente2/A/L2 | agente2/A/L2R | solo/B/L0 | solo/B/L1 | solo/B/L2 | solo/B/L2R | agente2/B/L0 | agente2/B/L1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| formato de valor/literal (0 filas) | 48 | 42 | 28 | 37 | 68 | 47 | 50 | 41 | 45 | 39 | 43 | 32 | 43 | 0 |
| JOIN o tabla equivocada / respuesta distinta | 19 | 41 | 34 | 36 | 22 | 36 | 33 | 31 | 18 | 35 | 26 | 30 | 29 | 14 |
| columna o tabla inventada | 34 | 21 | 18 | 23 | 16 | 15 | 13 | 15 | 57 | 32 | 28 | 33 | 8 | 1 |
| temporal/fecha | 25 | 23 | 22 | 20 | 30 | 20 | 23 | 22 | 28 | 19 | 19 | 17 | 26 | 0 |
| agregación | 13 | 15 | 11 | 13 | 12 | 15 | 17 | 17 | 9 | 4 | 9 | 5 | 13 | 8 |
| bucle/contexto/timeout | 12 | 5 | 25 | 3 | 4 | 7 | 3 | 2 | 6 | 17 | 7 | 16 | 27 | 0 |
| SQL inválido (sintaxis/ambigüedad) | 2 | 4 | 1 | 3 | 2 | 5 | 2 | 5 | 5 | 3 | 5 | 4 | 4 | 2 |
| posible comparador estricto | 0 | 0 | 0 | 3 | 0 | 1 | 0 | 4 | 0 | 0 | 2 | 2 | 0 | 0 |
| truncado por LIMIT | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 4 | 0 |
| (fallos) | 153 | 152 | 139 | 139 | 154 | 146 | 141 | 137 | 168 | 150 | 140 | 140 | 154 | 25 |
