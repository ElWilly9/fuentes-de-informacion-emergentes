# DBLP-QuAD — Configuración congelada (propuesta, pendiente de aprobación)

**Estado: propuesta. La corrida de test NO se ha lanzado.**

## Configuración

| elemento | valor |
|---|---|
| datos | dump `dblp-2022-08-01`, copia L1 (`data/db_2022-08_L1/`: `dblp_A.db`, `dblp_B.db`, `hints.db`) |
| esquemas | **A** (nativo DBLP) y **B** (tipo Robledo) |
| nivel | **L2** = L1 + pistas de autores (`dblp_hints.py`) |
| modos | `solo` y `agente2` (4 configuraciones) |
| modelo | `glm4:9b` (Ollama), temperatura 0 en `solo`; `OLLAMA_NUM_PREDICT` = 2048 (por defecto); sin `NO_THINK` |
| fecha «hoy» | 2022-08-01, solo en preguntas con texto temporal |
| tope por consulta | 60 s (parche del arnés, sin tocar `src/`) |
| muestreo | partición **test**, `--n 30` por tipo (300 preguntas × original y paráfrasis = 600 entradas por configuración), semilla 42 |
| métricas | EX y F1 por conjunto (`comparador.py`), IC95 de Wilson; **NEGATION aparte**; promedio publicado con y sin NEGATION |

Por qué L2 y no L2R: en valid no se distinguen (p ≥ 0,60) y L2 no modifica la pregunta. L2R no se corrió en agente2/B.

Qué esperar (valid, EX sin NEGATION, n = 180): solo/A 0,23 · agente2/A 0,22 · solo/B 0,22 · agente2/B 0,27. Los intervalos se solapan: no se puede ordenar las cuatro con seguridad.

## Antes de lanzar (decisiones)

1. **¿Reportar la escalera también en test?** Con solo L2, el aporte de cada arreglo se reporta desde valid. Para reportarlo en test habría que correr además L0 y L1 (comandos opcionales abajo).
2. **TP32** (BOOLEAN con `dc:bibtexType`, gold falso por un predicado que no existe en el dump) sigue dentro del promedio: ¿se excluye o se reporta aparte? Hoy el reporte no la separa.
3. Se probaron 10 preguntas de test una vez en la prueba de humo de la Fase 3 (solo/B, L0). No se ajustó nada a partir de ellas, pero conviene declararlo.

## Tiempo estimado (latencias medias medidas en valid, nivel L2)

| configuración | s/entrada | n = 20 (400) | **n = 30 (600)** | n = 50 (1000) |
|---|---|---|---|---|
| solo/A | 11,1 | 1,2 h | **1,9 h** | 3,1 h |
| solo/B | 6,2 | 0,7 h | **1,0 h** | 1,7 h |
| agente2/A | 17,5 | 1,9 h | **2,9 h** | 4,9 h |
| agente2/B | 37,9 | 4,2 h | **6,3 h** | 10,5 h |
| **total** | | 8,1 h | **12,1 h** | 20,2 h |

n sugerido: **30**. Con 540 entradas sin NEGATION por configuración y EX ≈ 0,25, el IC95 es de unos ±3,7 puntos (las dos variantes de una pregunta no son independientes, así que el real es algo más ancho).

## Comandos de test (PowerShell, no lanzados)

Las bases (`data/`, no versionadas) están en el worktree donde se construyeron; hay que correr desde ahí. No borrar ese worktree.

```powershell
cd "C:\Users\PAE ML SQL RAG\Documents\limpio\fuentes-de-informacion-emergentes\.claude\worktrees\focused-cohen-99d95c"
```

```powershell
$py = "C:\Users\PAE ML SQL RAG\Documents\limpio\fuentes-de-informacion-emergentes\.venv\Scripts\python.exe"
```

Comprobar huellas (deben coincidir con la tabla de abajo):

```powershell
& $py benchmark\externos\dblp_quad\congelar.py --bases
```

Corrida (Ollama encendido; reanudable: si se corta, repetir el mismo comando):

```powershell
& $py -u benchmark\externos\dblp_quad\run_dblp_quad.py --mode solo --schema A --nivel L2 --split test --n 30
```

```powershell
& $py -u benchmark\externos\dblp_quad\run_dblp_quad.py --mode solo --schema B --nivel L2 --split test --n 30
```

```powershell
& $py -u benchmark\externos\dblp_quad\run_dblp_quad.py --mode agente2 --schema A --nivel L2 --split test --n 30
```

```powershell
& $py -u benchmark\externos\dblp_quad\run_dblp_quad.py --mode agente2 --schema B --nivel L2 --split test --n 30
```

Reporte de cada configuración (se genera solo al terminar; para rehacerlo, añadir `--report`):

```powershell
& $py benchmark\externos\dblp_quad\run_dblp_quad.py --report --mode agente2 --schema B --nivel L2 --split test --n 30
```

Resultados: `benchmark\externos\dblp_quad\results\<modo>_<esquema>_glm4-9b_test_L2.jsonl` y `reporte_*.md`.

Opcional, para la escalera en test: los mismos comandos con `--nivel L0` y `--nivel L1`. Antes de `--mode solo --schema B --nivel L0`, mover `results\solo_B_glm4-9b_test.jsonl` (prueba de humo antigua) a otra carpeta para que no se reutilice. L0 de agente2/B es la más lenta (66 s/entrada, ≈ 11 h con n = 30).

## Huellas

Hash de los archivos con los prompts y el arnés (fines de línea normalizados), del modelo y de las bases. Los prompts del agente están en los archivos de `src/layer2_agent/`; los de `solo` en `run_dblp_quad.py`; la redacción de las pistas en `dblp_hints.py`.

| archivo | sha256 (16 primeros) |
|---|---|
| `src/layer2_agent/sql_generator.py` | `3b6c2e20a75e980b` |
| `src/layer2_agent/refiner.py` | `003b0f27acac1a9b` |
| `src/layer2_agent/answer_synthesizer.py` | `2a877a60da6fcfe6` |
| `src/layer2_agent/sql_validator.py` | `b95c2df12a347ca6` |
| `src/layer2_agent/graph.py` | `411bda46cc7b48f4` |
| `benchmark/externos/spider/run_spider.py` | `b37ac5697727e578` |
| `benchmark/externos/dblp_quad/run_dblp_quad.py` | `bd68ac1fa6044713` |
| `benchmark/externos/dblp_quad/dblp_hints.py` | `f26f3d495bcc0bf7` |
| `benchmark/externos/dblp_quad/comparador.py` | `13374e38ba2ec9b2` |
| `benchmark/externos/dblp_quad/build_sqlite.py` | `77fd5c72489ea5b7` |
| `benchmark/externos/dblp_quad/build_l1.py` | `5226784e74e232ea` |
| modelo `glm4:9b` (digest Ollama) | `5b699761eca535dc` |
| `data/db_2022-08_L1/dblp_A.db` | `06ca195c0a8b5f87` |
| `data/db_2022-08_L1/dblp_B.db` | `9a22dfa0dc295e77` |
| `data/db_2022-08_L1/hints.db` | `f07a3225fae28c1a` |

Commit del código al congelar: el que contiene este archivo en `claude/project-thread-rqxh45`.
