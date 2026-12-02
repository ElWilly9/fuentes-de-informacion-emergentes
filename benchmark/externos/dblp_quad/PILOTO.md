# DBLP-QuAD — Piloto de la rama SQL (Fase 4)

Piloto en la partición **valid** (test queda intacto para la corrida final). 10 preguntas por tipo de consulta × 10 tipos × 2 variantes (original y parafraseada) = 200 entradas por configuración, semilla 42, glm4:9b por Ollama, BD del dump **dblp-2022-08-01** (el que reproduce el gold: 600/600 con el SQL de fidelidad), fecha «hoy» = 2022-08-01. Esquema B = tipo Robledo (Article, Author, ArticleAuthor, Affiliation, AuthorWebpage, journal); esquema A = nativo DBLP (publication, person, authored_by, person_name, person_webpage). `agente2` = flujo SQL del agente (generate → execute → refine → synthesize → reflect) con el esquema completo en el SchemaContext; las reglas de dominio bibliométricas solo entran si hay tabla `article` (esquema B). **No se tocó `src/` ni los prompts del agente.** Reproducir: `python run_dblp_quad.py --mode {solo|agente2} --schema {A|B} --split valid --n 10` y `python generar_piloto_tablas.py`.

**Criterio de terminado**: pipeline de extremo a extremo funcionando y excepciones < 2 % → **cumplido** (0 excepciones del arnés/LLM en 800 entradas; los errores de ejecución SQL y las consultas cortadas por el tope de 60 s son fallos del modelo, no excepciones del arnés).

NEGATION se reporta aparte: su SPARQL es `X FILTER NOT EXISTS { X }` (gold falso en 1000/1000); responder «no» siempre da ~100 %, por eso se excluye del promedio recomendado.

## 1. Resultados

### Resultados globales (partición valid, glm4:9b, n = 10 por tipo × 2 variantes)

| configuración | entradas | EX sin NEGATION [IC95] | F1 sin NEGATION | EX con NEGATION | EX solo NEGATION | lat. media / mediana / p90 (s) | tiempo total | excepciones (no SQL) | SQL con error de ejecución | consultas cortadas a 60 s |
|---|---|---|---|---|---|---|---|---|---|---|
| solo/B | 200 | 0.07 [0.04–0.11] | 0.08 | 0.16 | 1.00 | 5.6 / 2.2 / 6 | 0.3 h | 0 (0.0 %) | 81 (40 %) | 8 (4 %) |
| agente2/B | 200 | 0.14 [0.10–0.20] | 0.17 | 0.20 | 0.70 | 66.3 / 9.8 / 310 | 3.7 h | 0 (0.0 %) | 48 (24 %) | 36 (18 %) |
| solo/A | 200 | 0.15 [0.11–0.21] | 0.16 | 0.23 | 0.95 | 6.4 / 2.3 / 5 | 0.4 h | 0 (0.0 %) | 51 (26 %) | 12 (6 %) |
| agente2/A | 200 | 0.14 [0.10–0.20] | 0.15 | 0.23 | 0.95 | 16.7 / 6.7 / 22 | 0.9 h | 0 (0.0 %) | 27 (14 %) | 4 (2 %) |

### EX por tipo de consulta (NEGATION aparte)

| tipo | solo/B | agente2/B | solo/A | agente2/A |
|---|---|---|---|---|
| BOOLEAN | 0.40 [0.22–0.61] | 0.30 [0.15–0.52] | 0.40 [0.22–0.61] | 0.40 [0.22–0.61] |
| COUNT | 0.00 [0.00–0.16] | 0.30 [0.15–0.52] | 0.30 [0.15–0.52] | 0.10 [0.03–0.30] |
| DISAMBIGUATION | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] | 0.00 [0.00–0.16] |
| DOUBLE_INTENT | 0.00 [0.00–0.16] | 0.10 [0.03–0.30] | 0.00 [0.00–0.16] | 0.05 [0.01–0.24] |
| DOUBLE_NEGATION | 0.20 [0.08–0.42] | 0.20 [0.08–0.42] | 0.35 [0.18–0.57] | 0.35 [0.18–0.57] |
| MULTI_FACT | 0.00 [0.00–0.16] | 0.10 [0.03–0.30] | 0.00 [0.00–0.16] | 0.05 [0.01–0.24] |
| NEGATION (aparte) | 1.00 [0.84–1.00] | 0.70 [0.48–0.85] | 0.95 [0.76–0.99] | 0.95 [0.76–0.99] |
| SINGLE_FACT | 0.00 [0.00–0.16] | 0.10 [0.03–0.30] | 0.20 [0.08–0.42] | 0.15 [0.05–0.36] |
| SUPERLATIVE+COMPARATIVE | 0.00 [0.00–0.16] | 0.05 [0.01–0.24] | 0.05 [0.01–0.24] | 0.10 [0.03–0.30] |
| UNION | 0.00 [0.00–0.16] | 0.15 [0.05–0.36] | 0.05 [0.01–0.24] | 0.10 [0.03–0.30] |

### Tiempo medio por tipo (s)

| tipo | solo/B | agente2/B | solo/A | agente2/A |
|---|---|---|---|---|
| BOOLEAN | 1.9 | 39.8 | 5.2 | 7.3 |
| COUNT | 2.6 | 27.5 | 2.1 | 6.8 |
| DISAMBIGUATION | 12.5 | 99.0 | 18.9 | 75.4 |
| DOUBLE_INTENT | 3.7 | 106.8 | 6.9 | 17.7 |
| DOUBLE_NEGATION | 6.1 | 85.1 | 9.0 | 16.1 |
| MULTI_FACT | 9.7 | 54.7 | 3.4 | 9.5 |
| NEGATION | 5.9 | 67.5 | 3.2 | 15.6 |
| SINGLE_FACT | 1.6 | 37.1 | 4.7 | 5.3 |
| SUPERLATIVE+COMPARATIVE | 6.6 | 31.7 | 2.8 | 7.2 |
| UNION | 5.2 | 113.3 | 8.1 | 6.5 |

### Otras divisiones (EX sin NEGATION)

| grupo | solo/B | agente2/B | solo/A | agente2/A |
|---|---|---|---|---|
| temporal (campo del dataset) | 0.00 [0.00–0.08] | 0.12 [0.05–0.25] | 0.05 [0.01–0.16] | 0.05 [0.01–0.16] |
| no temporal | 0.09 [0.05–0.15] | 0.15 [0.10–0.22] | 0.18 [0.13–0.25] | 0.17 [0.12–0.25] |
| TC (autor) | 0.04 [0.02–0.09] | 0.11 [0.06–0.18] | 0.16 [0.10–0.25] | 0.15 [0.10–0.24] |
| TP (publicación) | 0.11 [0.05–0.19] | 0.20 [0.12–0.30] | 0.13 [0.07–0.23] | 0.13 [0.07–0.23] |
| held_out = False | 0.03 [0.01–0.08] | 0.12 [0.08–0.19] | 0.09 [0.05–0.16] | 0.09 [0.05–0.15] |
| held_out = True | 0.15 [0.08–0.28] | 0.19 [0.11–0.32] | 0.29 [0.18–0.42] | 0.29 [0.18–0.42] |
| original | 0.08 [0.04–0.15] | 0.14 [0.09–0.23] | 0.14 [0.09–0.23] | 0.13 [0.08–0.22] |
| parafraseada | 0.06 [0.02–0.12] | 0.14 [0.09–0.23] | 0.16 [0.09–0.24] | 0.16 [0.09–0.24] |

### Robustez a la paráfrasis (sin NEGATION; pares con ambas variantes)

| configuración | pares | ambas | solo original | solo paráfrasis | ninguna | discordancia | McNemar p |
|---|---|---|---|---|---|---|---|
| solo/B | 90 | 5 | 2 | 0 | 83 | 0.02 | 0.50 |
| agente2/B | 90 | 9 | 4 | 4 | 73 | 0.09 | 1.00 |
| solo/A | 90 | 9 | 4 | 5 | 72 | 0.10 | 1.00 |
| agente2/A | 90 | 7 | 5 | 7 | 71 | 0.13 | 0.77 |

### Clasificación automática de fallos (reglas de `analizar_piloto.py`; primera regla que aplica)

| categoría | solo/B | agente2/B | solo/A | agente2/A |
|---|---|---|---|---|
| formato de valor/literal (0 filas) | 45 | 43 | 48 | 68 |
| columna o tabla inventada | 57 | 8 | 34 | 16 |
| temporal/fecha | 28 | 26 | 25 | 30 |
| JOIN o tabla equivocada / respuesta distinta | 18 | 29 | 19 | 22 |
| bucle/contexto/timeout | 6 | 27 | 12 | 4 |
| agregación | 9 | 13 | 13 | 12 |
| SQL inválido (sintaxis/ambigüedad) | 5 | 4 | 2 | 2 |
| truncado por LIMIT | 0 | 4 | 0 | 0 |
| (fallos sin NEGATION) | 168 | 154 | 153 | 154 |


Lectura rápida: el EX sin NEGATION es bajo en las cuatro configuraciones (7–15 %, IC95 anchos con n = 180). En el esquema B el flujo del agente duplica a `solo` (0,07 → 0,14) pero cuesta ~12× más tiempo; en el esquema A el agente **no mejora** a `solo` (0,15 → 0,14) y es 2,6× más lento. Entre A y B, A rinde igual o mejor y es mucho más rápido (agente2/A 0,9 h vs agente2/B 3,7 h): las consultas cortadas a 60 s pasan del 18 % (B) al 2 % (A). Las diferencias entre configuraciones están dentro de los IC salvo `solo/B` frente al resto; no concluir ordenamientos con n = 180.

## 2. Taxonomía de fallos (revisión manual de 40 fallos de agente2/B + conteos automáticos)

Revisé a mano 40 fallos de `agente2/B` (muestra aleatoria, semilla 1, sin NEGATION) y asigné una causa principal a cada uno. Los conteos automáticos de la sección 1 usan reglas más gruesas; los de aquí son juicio manual.

| causa principal (manual, n = 40) | n | cómo se ve |
|---|---|---|
| Variante del nombre del autor (inversión «Apellido, Nombre», iniciales, nombre parcial) que no coincide con `Author.AuthorName` | 10 | `AuthorName LIKE '%Chen, H.%'` → 0 filas; `'S. Lauesen'` (en la BD «Søren Lauesen») |
| Consulta que no termina en 60 s (LIKE `'%…%'` sobre 3 M autores/6 M artículos + varios JOIN, repetida en refine/reflect) | 10 | `interrupted` tras 4–6 intentos; entradas de 130–340 s |
| Entidad en la columna equivocada (nombre de autor buscado en `title`, título buscado en `AuthorName`) | 4 | `title LIKE '%Catalin Citro%'` |
| Columna siempre NULL en B usada por el modelo (`Author.AuthorFullName`, `Affiliation.Country`) | 4 | `SELECT A.AuthorFullName …` → `None` |
| JOIN/filtro innecesario o columna equivocada (JOIN a `Affiliation` que descarta filas, `document_type` comparado con un venue) | 5 | 0 filas |
| `LIMIT` (por defecto 10 en las reglas bibliométricas) / empates cortados por `LIMIT 1` | 3 | 10 de 40 filas; gold con 3 años empatados |
| Título con punto final (DBLP guarda `Título.`; la pregunta no lo trae) y se usa `=` | 1 | `title = 'X'` → 0 filas |
| Agregación mal formada (`AVG(COUNT(..))`) | 1 | `misuse of aggregate function` |
| Tabla inventada | 1 | `JOIN AuthorName AN` |
| **Gold defectuoso del dataset** (no es culpa del modelo) | 1 | ver sección 4 |
| Comparador demasiado estricto | 0 | no encontré ninguna respuesta correcta marcada como incorrecta |

Ejemplos reales (ids de valid; `orig`/`para` = variante):

- **Variante de nombre**: Q0049/para «Which papers did the author S. Lauesen write?» → `WHERE AU.AuthorName = 'S. Lauesen'` → 0 filas (en B el nombre es «Søren Lauesen»). Q0186/orig «Did Chen, H. publish the paper 'Verifying the Proximity and Size Hypothesis…'?» → `AuthorName LIKE '%Chen, H%'` → COUNT 0 → falso; gold verdadero. Q0477/orig «Ragni, Marco published the most publications in which venue?» → `AuthorName = 'Ragni, Marco'` → 0 filas (la BD guarda «Marco Ragni»). Q0376/orig «Yalamanchili published the paper on Transaction fusion in which venue?» → apellido solo.
- **Timeout**: Q0101/orig y /para «papers published by James Harley and in which year» → `AuthorName LIKE '%James Harley%'` sobre `Author`+`ArticleAuthor`+`corpus_articles` → `interrupted` (310–340 s en total con refine/reflect). Q0088/para «papers by Ernst Siepmann in the last 5 years». Q0878 «authors that published about Machine modules in Int. J. Comput. Aided Eng. Technol. in 2011».
- **Entidad en columna equivocada**: Q0294/orig «Hasn't Catalin Citro not published in 2012?» → `title LIKE '%Catalin Citro%'`. Q0920/orig «Count the papers published by the authors of 'Ret-GAN…'» → `AuthorName LIKE '%Ret-GAN: Retinal Image…%'` (confunde título con autor) → 0, gold 160.
- **Columna NULL**: Q0509/para «'Cultivating Interaction Ubiquity at Work' was authored by which authors?» → `SELECT A.AuthorFullName …` → `None` (gold: pid 79/611). Q0986/orig «Where are most of the authors of 'b-coloring of tight graphs' from?» → usa `Country` (NULL) en lugar de `Affiliation`.
- **JOIN/filtro innecesario**: Q0854/orig «In Internet Res. in the year 2020, who are the authors that published about User interactions?» → `AR.document_type LIKE '%Internet Res%'` (venue contra tipo de documento). Q0605/para «List the authors of … and the other papers they published» → devuelve un COUNT por autor en vez de la lista de papers. Q0332/orig → `JOIN Affiliation … AND AF.sr = A.sr` descarta artículos sin afiliación → 0 filas.
- **LIMIT/empates**: Q0047/orig «Which papers did the author George Pangalos write?» → `LIMIT 10` de 40 (F1 0,40). Q0498/orig «In which year did Huasen Wu publish the least publications?» → `ORDER BY … LIMIT 1` devuelve 2018; el gold lista 3 años empatados (2019, 2018, 2021).
- **Título con punto final**: Q0532/orig «When was 'Analysis of Gene Expression Data by the Logic Minimization Approach' published?» → `title = '…Approach'` → 0 filas porque en DBLP el título termina en «.».
- **Agregación**: Q0430/orig «average number of papers published by H. Sekigawa per year» → `AVG(COUNT(DISTINCT article.SR))` → `misuse of aggregate function`.

### Evidencia cuantitativa de las dos causas dominantes

1. **Nombres de autor** (valid, 978 menciones de persona en original+paráfrasis, comparando el texto de la pregunta con la BD): solo el **42 %** contiene el nombre exacto de `Author.AuthorName` de B; el 4 % coincide solo sin el sufijo de homónimo («Yu Zhang» vs «Yu Zhang 0033»); el 10 % usa «Apellido, Nombre»; el **44 %** usa iniciales/abreviaturas/forma parcial («Wei L.», «Raman P. Singh» para «Raman Preet Singh»). Es decir, **el 58 % de las preguntas con persona exige resolución de entidades** que ningún SQL literal puede hacer. Esto explica que los aciertos se concentren en preguntas sin persona (TP) y en NEGATION.
2. **Consultas lentas**: en agente2/B el 18 % de las entradas termina con una consulta cortada a 60 s y la latencia p90 es de 310 s (mediana 9,8 s): el prompt del agente (regla 8, `LIKE` con `%`) induce `LIKE '%…%'` sin índice sobre millones de filas, y el bucle refine/reflect repite la consulta lenta.

### Pruebas contrafactuales (sobre los SQL ya generados, `contrafactual_piloto.py`)

Cambios mecánicos aplicados al SQL fallido y reejecutado: `AuthorFullName → AuthorName`: **+0** aciertos (agente2/B y solo/B); quitar el `LIMIT`: **+3** en agente2/B (Q0047/orig, Q0990/orig, Q0990/para) y +0 en solo/B. Los arreglos mecánicos de columnas/LIMIT casi no mueven el EX; la brecha es resolución de entidades y rendimiento.

## 3. Propuestas (para que William apruebe antes de congelar; **no se aplicó ninguna**)

| # | propuesta | evidencia | dónde | riesgo |
|---|---|---|---|---|
| P1 | **Resolución de entidades de autor antes del SQL**: un índice de variantes de nombre (nombre completo, sin sufijo, «Apellido, Nombre», iniciales, `creatorName`/firma de las publicaciones) que devuelva los `AuthorID` candidatos como pista de valor (`AuthorID IN (...)`), como ya hace `schema_linker.author_hints` para el corpus de Robledo | 58 % de las menciones de persona no coinciden con `AuthorName`; 10/40 fallos revisados | Capa 1 / arnés (`value_hints` en el SchemaContext) | Aleja el arnés del «esquema completo, sin Capa 1» usado en Spider/BIRD; hay que reportar ambas variantes (con y sin linking) |
| P2 | **Quitar del esquema B las columnas siempre NULL** (`Author.AuthorFullName`, `Affiliation.Country`, `Article.cited_by`) o poblarlas | `AuthorFullName` en 46 de 154 fallos de agente2/B (1 de 26 aciertos) | `build_sqlite.py` (datos), no el agente | Bajo; es decisión de esquema |
| P3 | **Índices que hagan viable `LIKE`/igualdad por nombre y título** o, mejor, columnas normalizadas (`name_norm`, `title_norm` en minúsculas y sin punto final) | 18 % de entradas cortadas a 60 s; títulos con «.» final en el 97,6 % (muestra de 2 M) | `build_sqlite.py` | Bajo; cambia B/A, hay que re-verificar fidelidad |
| P4 | **Reglas de dominio propias de DBLP** en lugar de `BIBLIO_RULES`: sin `LIMIT 10` por defecto, sin `LIKE '%…%'`, sin `CAST(cited_by)` | `LIMIT` en 111 de 154 fallos de agente2/B; Q0047/Q0498 | `sql_generator.py` (prompt) | Cambia el agente: hay que decidirlo; en Spider ya se hizo algo equivalente (agente2) |
| P5 | **Tope de tiempo del agente** (20–30 s) en `execute_sql` y en los reintentos | entradas de 130–340 s; el 18 % de las finales se cortan igual | `sql_validator.execute_sql` | Hoy el arnés lo parcha desde fuera con 60 s; subirlo/bajarlo cambia la tasa de fallos y el tiempo total |
| P6 | **Reglas de evaluación**: (a) dejar NEGATION fuera del promedio (acordado); (b) excluir las 35 preguntas de TP32 (gold falso por usar `dc:bibtexType`, ver 4); (c) para superlativos con empates, comparar el conjunto de empatados (ya lo hace el comparador) y reportar también «acierta al menos uno» | sección 4 | `comparador.py` / reporte | Nulo; solo reporte |

Orden sugerido por impacto/costo: P2 y P3 (datos, sin tocar el agente) → P1 (la de mayor efecto esperado) → P4/P5 (agente).

## 4. Hallazgos sobre el dataset (documentados)

- **NEGATION**: gold falso en 1000/1000 (el SPARQL niega su propio patrón). Se reporta aparte.
- **UNION TP61**: ramas idénticas en el SPARQL.
- **BOOLEAN TP32** («Is the paper 'X' categorised as bibtex type Article?»): las 35 preguntas de valid+test usan el predicado `http://purl.org/dc/terms/bibtexType`, que **no existe en el dump** (el dump usa `dblp:bibtexType`), así que el gold es **falso en 35/35** aunque el artículo sí sea `Article` (ejemplo: Q0682 de valid, «Device to device communication: A survey», que en DBLP es `Article`). Un sistema que responde bien («sí») queda marcado como fallo.
- **Empates en superlativos**: el gold lista todos los empatados (`GROUP_CONCAT`), pero la pregunta pide «el» año/venue; con `LIMIT 1` es imposible acertar.
- **Nombres**: las preguntas mezclan formas de nombre (completo, invertido, iniciales) y las paráfrasis cambian la forma; 23 de 90 pares de valid cambian el literal entre original y paráfrasis.
- **Temporales**: 530 preguntas usan `YEAR(NOW())`; se fijó «hoy» = 2022-08-01 (dump del que sale el gold) y solo se inyecta en el prompt si el texto es temporal (regex que separa exactamente las 43/43 de valid y 96/96 de test).

## 5. Incidente del piloto (v1 descartada)

La primera versión del piloto inyectaba la fecha «hoy» en **todas** las preguntas y el modelo añadía filtros de año a preguntas que no los pedían (p. ej. «Count the papers published by the authors of …» terminaba con `year > 2022 - …`). Se detuvo agente2/B en 119/200, se corrigió el arnés (fecha solo si el texto es temporal) y se rehicieron todas las corridas. Los resultados v1 están archivados en `results/v1_fecha_siempre/` (no versionados): solo/B EX 0,083 (con fecha en todas) vs 0,067 (corregida).

## 6. Tiempo estimado de la corrida principal (test, n = 30 por tipo → 300 preguntas × 2 variantes = 600 entradas por configuración)

| configuración | latencia media del piloto | 600 entradas | nota |
|---|---|---|---|
| solo/B | 5,6 s | ≈ 0,9 h | |
| agente2/B | 66,3 s | ≈ 11,0 h | domina el total; el p90 es de 310 s |
| solo/A | 6,4 s | ≈ 1,1 h | |
| agente2/A | 16,7 s | ≈ 2,8 h | |
| **total las 4** | | **≈ 15,8 h** | secuencial, una sola GPU/Ollama; reanudable |

Las corridas de agente2 son las que dominan el tiempo; el 18 % de las entradas de agente2/B consume la mayor parte (varias consultas de 60 s por entrada). Si se acepta P5 o P3, el tiempo cae mucho; hay que decidir antes de congelar. Si se prefiere n = 10 por tipo en test (200 entradas), dividir por 3.
