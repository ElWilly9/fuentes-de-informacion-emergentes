# DBLP-QuAD test — glm4:9b vs qwen2.5-coder:7b (2026-12-03 18:18)

Misma configuración congelada (L2, n = 20/tipo, semilla 42, mismos prompts y datos); solo cambia el modelo. Principal: sin NEGATION ni TP32, sobre las entradas que tienen ambos modelos.

| configuración | n | EX glm4:9b | EX qwen2.5-coder:7b | F1 glm4:9b | F1 qwen2.5-coder:7b | solo acierta glm4:9b | solo acierta qwen2.5-coder:7b | McNemar p |
|---|---|---|---|---|---|---|---|---|
| solo/A | 354 | 0.263 [0.220–0.311] | 0.359 [0.311–0.410] | 0.292 | 0.426 | 14 | 48 | 0.0000 |
| solo/B | 354 | 0.206 [0.167–0.251] | 0.376 [0.327–0.427] | 0.242 | 0.456 | 11 | 71 | 0.0000 |
| agente2/A | 354 | 0.254 [0.212–0.302] | 0.356 [0.308–0.407] | 0.307 | 0.437 | 24 | 60 | 0.0001 |
| agente2/B | 0 | - | - | - | - | - | - | - |

## EX por tipo (NEGATION aparte)

| tipo | solo/A glm4 | solo/A qwen | solo/B glm4 | solo/B qwen | agente2/A glm4 | agente2/A qwen | agente2/B glm4 | agente2/B qwen |
|---|---|---|---|---|---|---|---|---|
| BOOLEAN | 0.500 | 0.647 | 0.353 | 0.559 | 0.529 | 0.706 | - | - |
| COUNT | 0.400 | 0.500 | 0.150 | 0.500 | 0.300 | 0.475 | - | - |
| DISAMBIGUATION | 0.025 | 0.025 | 0.075 | 0.050 | 0.000 | 0.000 | - | - |
| DOUBLE_INTENT | 0.100 | 0.125 | 0.175 | 0.175 | 0.100 | 0.125 | - | - |
| DOUBLE_NEGATION | 0.300 | 0.550 | 0.175 | 0.425 | 0.400 | 0.550 | - | - |
| MULTI_FACT | 0.225 | 0.250 | 0.075 | 0.325 | 0.175 | 0.275 | - | - |
| NEGATION (aparte) | 0.725 | 0.525 | 0.750 | 0.775 | 0.575 | 0.475 | - | - |
| SINGLE_FACT | 0.450 | 0.675 | 0.600 | 0.750 | 0.475 | 0.650 | - | - |
| SUPERLATIVE+COMPARATIVE | 0.250 | 0.250 | 0.150 | 0.325 | 0.150 | 0.325 | - | - |
| UNION | 0.150 | 0.250 | 0.125 | 0.300 | 0.200 | 0.150 | - | - |

## Tiempos y errores (todas las entradas hechas)

| configuración | modelo | entradas | media (s) | mediana (s) | total (h) | SQL con error | cortadas a 60 s | sin respuesta del LLM |
|---|---|---|---|---|---|---|---|---|
| solo/A | glm4:9b | 400 | 10.0 | 2.4 | 1.1 | 82 | 38 | 0 |
| solo/A | qwen2.5-coder:7b | 400 | 2.5 | 2.0 | 0.3 | 17 | 1 | 0 |
| solo/B | glm4:9b | 400 | 6.7 | 2.8 | 0.7 | 122 | 22 | 0 |
| solo/B | qwen2.5-coder:7b | 400 | 2.8 | 2.1 | 0.3 | 28 | 2 | 0 |
| agente2/A | glm4:9b | 400 | 13.4 | 6.2 | 1.5 | 37 | 6 | 0 |
| agente2/A | qwen2.5-coder:7b | 400 | 12.4 | 6.7 | 1.4 | 38 | 5 | 0 |
| agente2/B | glm4:9b | 400 | 32.4 | 8.3 | 3.6 | 43 | 26 | 0 |

## Fallos por categoría (principal, entradas comunes)

| categoría | solo/A glm4 | solo/A qwen | solo/B glm4 | solo/B qwen | agente2/A glm4 | agente2/A qwen | agente2/B glm4 | agente2/B qwen |
|---|---|---|---|---|---|---|---|---|
| formato de valor/literal (0 filas) | 68 | 79 | 73 | 53 | 104 | 49 | 0 | 0 |
| JOIN o tabla equivocada / respuesta distinta | 50 | 58 | 55 | 69 | 56 | 68 | 0 | 0 |
| temporal/fecha | 55 | 52 | 41 | 51 | 51 | 48 | 0 | 0 |
| columna o tabla inventada | 25 | 13 | 65 | 18 | 11 | 30 | 0 | 0 |
| agregación | 23 | 18 | 11 | 16 | 26 | 21 | 0 | 0 |
| bucle/contexto/timeout | 38 | 1 | 22 | 2 | 5 | 3 | 0 | 0 |
| posible comparador estricto | 1 | 6 | 3 | 7 | 5 | 7 | 0 | 0 |
| SQL inválido (sintaxis/ambigüedad) | 1 | 0 | 10 | 3 | 6 | 2 | 0 | 0 |
| truncado por LIMIT | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 0 |
