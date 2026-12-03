# DBLP-QuAD — Piloto Fase 4b: escalera L0 → L1 → L2 → L2R

Partición **valid** (test intacto), glm4:9b, n = 10 preguntas por tipo × 2 variantes = 200 entradas por configuración, semilla 42. EX sin NEGATION sobre 180 entradas; IC95 de Wilson; McNemar exacto sobre entradas idénticas. Tablas regenerables con `python generar_4b_tablas.py`.

| nivel | qué cambia (sin tocar `src/` ni los prompts del agente) |
|---|---|
| **L0** | BD original (piloto de la Fase 4) |
| **L1** | copia con arreglos de datos (`build_l1.py`): sin columnas siempre NULL, título sin punto final, nombres y títulos con `COLLATE NOCASE` |
| **L2** | L1 + pistas de autores (`dblp_hints.py`, solo pregunta + BD, nunca el gold) como `value_hints` en el agente y como comentario SQL en `solo` |
| **L2R** | L1 + la mención del autor se reescribe en la pregunta con el nombre exacto del mejor candidato (sin pistas aparte). No se corrió en agente2/B |

## Conclusiones

1. **La escalera sube en las cuatro configuraciones** (L0 → L2): agente2/B 0,14 → 0,27 (+12,8 pts, p < 0,01); solo/B 0,07 → 0,22 (+15,6, p < 0,01); solo/A 0,15 → 0,23 (+7,8, p = 0,05); agente2/A 0,14 → 0,22 (+7,2, p = 0,04).
2. **Datos (L1)** pesan en B, que tenía columnas NULL: +10,0 pts en solo/B (p < 0,01) y +5,6 en agente2/B (p = 0,04). En A no hay efecto claro (+0,6 en solo, p = 1,0; +4,4 en agente2, p = 0,15).
3. **Pistas de autores (L2 sobre L1)**: +5,6 a +7,2 pts en solo/A (p = 0,02), agente2/B (p = 0,01) y solo/B (p = 0,08); en agente2/A solo +2,8 (p = 0,36).
4. **L2R no supera a L2** (p ≥ 0,60 donde se comparó).
5. **Las pistas se usan poco**: el SQL incluye algún identificador de la pista en el 73 % (solo/A), 43 % (solo/B), 25 % (agente2/B) y 18 % (agente2/A) de las entradas con pista; el EX con pista (0,21–0,26) no mejora respecto a las entradas sin pista. La ganancia de L2 es real en pares, pero queda mucho margen: el modelo sigue prefiriendo su propio filtro por nombre.
6. **El techo sigue bajo** (EX ≤ 0,27): DISAMBIGUATION queda en 0,00 en agente2 (≤ 0,05 en solo). Los fallos que quedan son sobre todo consultas con 0 filas, JOIN o respuesta equivocada, preguntas temporales y, en agente2/B, timeouts.
7. **NEGATION** (aparte, gold siempre falso) baja de ~0,9–1,0 a 0,5–0,9 al subir de nivel: con menos consultas vacías, «vacío = falso» acierta menos. Confirma que no mide capacidad.
8. **Excepciones del arnés/LLM: 0** en todas las corridas.

## Latencia por entrada (media / mediana / p90, s; consultas finales cortadas a 60 s)

| configuración | L0 | L1 | L2 | L2R |
|---|---|---|---|---|
| solo/A | 6,4 / 2,3 / 5 (12) | 5,2 / 2,2 / 5 (6) | 11,1 / 2,5 / 62 (26) | 4,1 / 2,3 / 4 (4) |
| agente2/A | 16,7 / 6,7 / 22 (4) | 21,6 / 6,7 / 21 (8) | 17,5 / 6,5 / 17 (4) | 15,9 / 6,8 / 18 (4) |
| solo/B | 5,6 / 2,2 / 6 (8) | 8,8 / 2,4 / 62 (20) | 6,2 / 2,6 / 6 (10) | 8,7 / 2,5 / 53 (19) |
| agente2/B | 66,3 / 9,8 / 310 (36) | 58,4 / 10,1 / 311 (30) | 37,9 / 7,4 / 127 (19) | — |

## Incidencias (para la reproducibilidad)

- **L1 v1 descartada** (`results/v1_name_norm/`): añadía columnas `name_norm` en minúsculas que el modelo comparaba con nombres con mayúsculas (55–63 % de las consultas en A). Con el literal normalizado el EX de A habría subido entre 5 y 12 pts (`contrafactual_norm.py`). v2 usa `COLLATE NOCASE` sin columnas nuevas.
- **Pistas v1 descartadas** (redacción suave); v2 pide filtrar por identificador.
- **Recall del módulo de pistas** (valid, preguntas TC; el gold solo se usa para medirlo, `evaluar_hints.py`): el pid correcto está entre los candidatos en el 78 % de las menciones.
- Los niveles y la redacción de las pistas se eligieron mirando **valid**; test no se ha usado para ajustar nada.
- agente2/B L1 se interrumpió una vez en 40/200 (la cadena de lanzamiento se perdió) y se reanudó sin repetir entradas.

## Tablas

### Escalera L0 → L1 → L2 (valid, n = 10/tipo × 2 variantes; EX sin NEGATION con IC95 de Wilson, n = 180)

| configuración | L0 (BD original) | L1 (+ datos) | L2 (L1 + pistas de autores) | L2R (L1 + mención reescrita) | lat. media L0 / L1 / L2 / L2R (s) | entradas L0 / L1 / L2 / L2R |
|---|---|---|---|---|---|---|
| solo/A | 0.15 [0.11–0.21] | 0.16 [0.11–0.22] | 0.23 [0.17–0.29] | 0.23 [0.17–0.29] | 6.4 / 5.2 / 11.1 / 4.1 | 200 / 200 / 200 / 200 |
| agente2/A | 0.14 [0.10–0.20] | 0.19 [0.14–0.25] | 0.22 [0.16–0.28] | 0.24 [0.18–0.31] | 16.7 / 21.6 / 17.5 / 15.9 | 200 / 200 / 200 / 200 |
| solo/B | 0.07 [0.04–0.11] | 0.17 [0.12–0.23] | 0.22 [0.17–0.29] | 0.22 [0.17–0.29] | 5.6 / 8.8 / 6.2 / 8.7 | 200 / 200 / 200 / 200 |
| agente2/B | 0.14 [0.10–0.20] | 0.20 [0.15–0.26] | 0.27 [0.21–0.34] | - | 66.3 / 58.4 / 37.9 / - | 200 / 200 / 200 / 0 |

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
| agente2/B | L0 → L1 | 180 | 15 | 5 | +5.6 | 0.04 |
| agente2/B | L1 → L2 | 180 | 17 | 4 | +7.2 | 0.01 |
| agente2/B | L0 → L2 | 180 | 29 | 6 | +12.8 | 0.00 |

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
| BOOLEAN | 0.30 [0.15–0.52] | 0.30 [0.15–0.52] | 0.40 [0.22–0.61] | - |
| COUNT | 0.30 [0.15–0.52] | 0.45 [0.26–0.66] | 0.55 [0.34–0.74] | - |
| DISAMBIGUATION | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | - |
| DOUBLE_INTENT | 0.10 [0.03–0.30] | 0.25 [0.11–0.47] | 0.30 [0.15–0.52] | - |
| DOUBLE_NEGATION | 0.20 [0.08–0.42] | 0.30 [0.15–0.52] | 0.45 [0.26–0.66] | - |
| MULTI_FACT | 0.10 [0.03–0.30] | 0.10 [0.03–0.30] | 0.15 [0.05–0.36] | - |
| NEGATION (aparte) | 0.70 [0.48–0.85] | 0.40 [0.22–0.61] | 0.50 [0.30–0.70] | - |
| SINGLE_FACT | 0.10 [0.03–0.30] | 0.10 [0.03–0.30] | 0.15 [0.05–0.36] | - |
| SUPERLATIVE+COMPARATIVE | 0.05 [0.01–0.24] | 0.15 [0.05–0.36] | 0.35 [0.18–0.57] | - |
| UNION | 0.15 [0.05–0.36] | 0.15 [0.05–0.36] | 0.10 [0.03–0.30] | - |

### Uso de las pistas (nivel L2, sin NEGATION)

| configuración | entradas con pista | EX con pista | EX sin pista | el SQL usa algún identificador de la pista | EX cuando lo usa |
|---|---|---|---|---|---|
| solo/A | 107 | 0.21 [0.14–0.29] | 0.26 [0.17–0.37] | 78 (73 %) | 0.22 [0.14–0.32] |
| agente2/A | 107 | 0.21 [0.15–0.30] | 0.22 [0.14–0.33] | 19 (18 %) | 0.21 [0.09–0.43] |
| solo/B | 107 | 0.21 [0.15–0.30] | 0.23 [0.15–0.34] | 46 (43 %) | 0.26 [0.16–0.40] |
| agente2/B | 107 | 0.26 [0.19–0.35] | 0.29 [0.20–0.40] | 27 (25 %) | 0.26 [0.13–0.45] |

### Fallos restantes por categoría (reglas de `analizar_piloto.py`; sin NEGATION)

| categoría | solo/A/L0 | solo/A/L1 | solo/A/L2 | solo/A/L2R | agente2/A/L0 | agente2/A/L1 | agente2/A/L2 | agente2/A/L2R | solo/B/L0 | solo/B/L1 | solo/B/L2 | solo/B/L2R | agente2/B/L0 | agente2/B/L1 | agente2/B/L2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| formato de valor/literal (0 filas) | 48 | 42 | 28 | 37 | 68 | 47 | 50 | 41 | 45 | 39 | 43 | 32 | 43 | 38 | 33 |
| JOIN o tabla equivocada / respuesta distinta | 19 | 41 | 34 | 36 | 22 | 36 | 33 | 31 | 18 | 35 | 26 | 30 | 29 | 32 | 35 |
| temporal/fecha | 25 | 23 | 22 | 20 | 30 | 20 | 23 | 22 | 28 | 19 | 19 | 17 | 26 | 22 | 19 |
| columna o tabla inventada | 34 | 21 | 18 | 23 | 16 | 15 | 13 | 15 | 57 | 32 | 28 | 33 | 8 | 6 | 4 |
| bucle/contexto/timeout | 12 | 5 | 25 | 3 | 4 | 7 | 3 | 2 | 6 | 17 | 7 | 16 | 27 | 28 | 18 |
| agregación | 13 | 15 | 11 | 13 | 12 | 15 | 17 | 17 | 9 | 4 | 9 | 5 | 13 | 9 | 7 |
| SQL inválido (sintaxis/ambigüedad) | 2 | 4 | 1 | 3 | 2 | 5 | 2 | 5 | 5 | 3 | 5 | 4 | 4 | 5 | 5 |
| truncado por LIMIT | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 4 | 4 | 10 |
| posible comparador estricto | 0 | 0 | 0 | 3 | 0 | 1 | 0 | 4 | 0 | 0 | 2 | 2 | 0 | 0 | 0 |
| (fallos) | 153 | 152 | 139 | 139 | 154 | 146 | 141 | 137 | 168 | 150 | 140 | 140 | 154 | 144 | 131 |
