# DBLP-QuAD — Resultados en TEST (2026-12-03 02:09) — PARCIAL

Configuración congelada (CONGELADO.md): nivel L2, glm4:9b, semilla 42, **n = 20 por tipo** × original y paráfrasis (400 entradas por configuración). EX = conjunto exacto; IC95 de Wilson.

Entradas hechas: solo/A 400/400, solo/B 2/400, agente2/A 0/400, agente2/B 0/400

### Global

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| **principal: sin NEGATION ni TP32** | 0.263 [0.220–0.311] (n=354) | - | - | - |
| sin NEGATION, con TP32 | 0.261 [0.218–0.309] (n=360) | 0.000 [0.000–0.658] (n=2) | - | - |
| todo (con NEGATION y TP32) | 0.307 [0.264–0.354] (n=400) | 0.000 [0.000–0.658] (n=2) | - | - |
| NEGATION (aparte) | 0.725 [0.572–0.839] (n=40) | - | - | - |
| TP32 (aparte) | 0.167 [0.030–0.564] (n=6) | 0.000 [0.000–0.658] (n=2) | - | - |
| principal sin las preguntas vistas en la prueba de humo | 0.263 [0.220–0.311] (n=354) | - | - | - |

F1 medio (principal): solo/A 0.292

**Declaración:** 10 preguntas de test se ejecutaron una vez en la prueba de humo de la Fase 3 (solo/B, L0); no se ajustó nada a partir de ellas. Ids: Q0036, Q0163, Q0458, Q0571, Q0627, Q0707, Q0829, Q1290, Q1364, Q1989. De ellas entran en esta muestra: 1.

### Por tipo de consulta (BOOLEAN sin TP32; NEGATION aparte)

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| BOOLEAN | 0.500 [0.341–0.659] (n=34) | - | - | - |
| COUNT | 0.400 [0.263–0.554] (n=40) | - | - | - |
| DISAMBIGUATION | 0.025 [0.004–0.129] (n=40) | - | - | - |
| DOUBLE_INTENT | 0.100 [0.040–0.231] (n=40) | - | - | - |
| DOUBLE_NEGATION | 0.300 [0.181–0.454] (n=40) | - | - | - |
| MULTI_FACT | 0.225 [0.123–0.375] (n=40) | - | - | - |
| NEGATION (aparte) | 0.725 [0.572–0.839] (n=40) | - | - | - |
| SINGLE_FACT | 0.450 [0.307–0.602] (n=40) | - | - | - |
| SUPERLATIVE+COMPARATIVE | 0.250 [0.142–0.402] (n=40) | - | - | - |
| UNION | 0.150 [0.071–0.291] (n=40) | - | - | - |

### Otras divisiones (principal)

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| temporal | 0.224 [0.145–0.329] (n=76) | - | - | - |
| no temporal | 0.273 [0.224–0.329] (n=278) | - | - | - |
| TC (autor) | 0.167 [0.121–0.225] (n=198) | - | - | - |
| TP (publicación) | 0.385 [0.312–0.463] (n=156) | - | - | - |
| held_out = False | 0.268 [0.221–0.320] (n=306) | - | - | - |
| held_out = True | 0.229 [0.133–0.365] (n=48) | - | - | - |
| original | 0.277 [0.216–0.347] (n=177) | - | - | - |
| parafraseada | 0.249 [0.191–0.317] (n=177) | - | - | - |

### Original vs paráfrasis (principal; McNemar exacto)

| configuración | subconjunto | pares | ambas | solo original | solo paráfrasis | ninguna | discordancia | p |
|---|---|---|---|---|---|---|---|---|
| solo/A | todos | 177 | 36 | 13 | 8 | 120 | 0.119 | 0.383 |
| solo/A | literal igual | 143 | 33 | 7 | 4 | 99 | 0.077 | 0.549 |
| solo/A | literal cambiado | 34 | 3 | 6 | 4 | 21 | 0.294 | 0.754 |

### Tiempos y errores

| configuración | media (s) | mediana (s) | p90 (s) | total (h) | SQL con error | cortadas a 60 s | sin respuesta del LLM |
|---|---|---|---|---|---|---|---|
| solo/A | 10.0 | 2.4 | 54 | 1.1 | 82 | 38 | 0 |
| solo/B | 1.3 | 1.3 | 1 | 0.0 | 0 | 0 | 0 |

### Fallos por categoría (reglas de `analizar_piloto.py`; principal)

| categoría | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| formato de valor/literal (0 filas) | 68 | 0 | 0 | 0 |
| temporal/fecha | 55 | 0 | 0 | 0 |
| JOIN o tabla equivocada / respuesta distinta | 50 | 0 | 0 | 0 |
| bucle/contexto/timeout | 38 | 0 | 0 | 0 |
| columna o tabla inventada | 25 | 0 | 0 | 0 |
| agregación | 23 | 0 | 0 | 0 |
| SQL inválido (sintaxis/ambigüedad) | 1 | 0 | 0 | 0 |
| posible comparador estricto | 1 | 0 | 0 | 0 |

### Ejemplos reales por categoría (hasta 4)

**formato de valor/literal (0 filas)**
- solo/A Q0040/orig «Which publications did W\u00E1ng, Y. N. write?» → `SELECT p.title, p.year, p.published_in, p.doi FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name = 'Wang, Y. N` (predicción vacía)
- solo/A Q0259/orig «Which papers did author Pillmann, W. publish and in which year?» → `SELECT p.title, p.year FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN "person_name" AS pn ON pe.pid = pn.pid WHERE pn.name = 'Pillmann W.' AND pn.predicado =` (predicción vacía)
- solo/A Q0724/para «Bryan published the paper on Accounting profession in which venue?» → `SELECT DISTINCT p.published_in FROM publication AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name = 'Bryan' AND p.title LIKE '%A` (predicción vacía)
- solo/A Q0789/para «D. published the paper on Computing systems in which venue?» → `SELECT DISTINCT published_in FROM publication WHERE title LIKE '%Computing systems%' AND bibtex_type = 'article'` (predicción vacía)

**temporal/fecha**
- solo/A Q0155/orig «Which papers did the author Richard E. Stearns publish in the last 3 years?» → `SELECT p.title, p.published_in, p.year FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid WHERE pe.orcid IN ('s/RichardEdwinStearns') AND p.year > 2019` (predicción vacía)
- solo/A Q0570/para «Has Huanjiong Z. not not published in 2015?» → `SELECT COUNT(*) > 0 AS has_published_not_in_2015 FROM publication p JOIN authored_by ab ON p.pid = ab.pub JOIN person_name pn ON ab.person = pn.pid WHERE pn.name = 'Huanjiong Z.' AND p.year != 2015` (pred=False gold=True)
- solo/A Q1519/para «Was 'Induction generator using AC/DC/AC PWM converters and its application to the wind-energy systems' not not published in 2013?» → `SELECT COUNT(*) > 0 FROM publication WHERE title = 'Induction generator using AC/DC/AC PWM converters and its application to the wind-energy systems' AND year != 2013` (pred=False gold=True)
- solo/A Q1755/orig «In 2015 in Inf. Res., what are the titles of the papers on Project management?» → `SELECT p.title FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid WHERE p.year = 2015 AND p.published_in = 'Inf. Res.' AND pe.orcid IN ('13/4106') AND p.bibtex_type L` (predicción vacía)

**JOIN o tabla equivocada / respuesta distinta**
- solo/A Q0003/para «Mention the webpage of the researcher Mohammad S..» → `SELECT url FROM person_webpage WHERE pid IN ('78/7533', '06/8812', '58/380', '86/1647', '05/2386') LIMIT 1` ()
- solo/A Q0360/orig «Did the author Ping L. publish in J. Electronic Imaging in the last three years?» → `SELECT COUNT(*) > 0 AS published_in_J_Electronic_Imaging FROM "publication" p JOIN authored_by ab ON p.pid = ab.pub JOIN person_name pn ON ab.person = pn.pid AND pn.predicado = 'author' WHERE pn.name COLLATE NOCASE = 'Pi` (pred=False gold=True)
- solo/A Q0615/para «List all the papers that Peter A. Flach published in CoRR and SICE.» → `SELECT p.title, p.year, p.published_in FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name = 'Peter A. Flach' A` (|pred|=25 |gold|=25 ∩=21)
- solo/A Q1164/para «What are the ORCIDs of the authors of the paper 'Pixel-Value-Ordering Based Reversible Data Hiding with Adaptive Texture Classification and » → `SELECT DISTINCT p.orcid FROM person p JOIN authored_by ab ON p.pid = ab.person JOIN publication pub ON ab.pub = pub.pid WHERE pub.title = 'Pixel-Value-Ordering Based Reversible Data Hiding with Adaptive Texture Classific` (|pred|=3 |gold|=2 ∩=2)

**bucle/contexto/timeout**
- solo/A Q0013/orig «Which publications did Loukmen Regainia write?» → `SELECT p.title, p.year, p.published_in, p.doi FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid WHERE pe.orcid IN ('199/9664')` (OperationalError: interrupted)
- solo/A Q0115/orig «Which papers did the authors Yin, Jianqin and Zeng, X. co-write?» → `SELECT p.title, p.year, p.published_in, p.doi FROM "publication" AS p JOIN authored_by AS ab1 ON p.pid = ab1.pub JOIN person AS y ON ab1.person = y.pid AND y.primary_affiliation LIKE '%Yin%' JOIN authored_by AS ab2 ON p.` (OperationalError: interrupted)
- solo/A Q0569/para «Didn't M. S. Ismail and F. R. Al-Solamy not co-author a paper?» → `SELECT COUNT(*) FROM "publication" p JOIN authored_by ab ON p.pid = ab.pub JOIN person per ON ab.person = per.pid WHERE (per.primary_affiliation LIKE '%M. S. Ismail%' OR per.orcid LIKE '%M. S. Ismail%' OR per.wikidata LI` (OperationalError: interrupted)
- solo/A Q0662/orig «Kieran Conboy and Power, Ken published which papers?» → `SELECT p.title, p.year, p.published_in, p.doi FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS per ON ab.person = per.pid WHERE (per.primary_affiliation LIKE '%Kieran Conboy%' OR per.orcid ` (OperationalError: interrupted)

**columna o tabla inventada**
- solo/A Q0029/orig «Mention the ORCID of the researcher Turcanu, Ion.» → `SELECT orcid FROM person WHERE pid = (SELECT pid FROM authored_by WHERE person IN ('170/2615')) AND predicado = 'name'` (OperationalError: no such column: predicado)
- solo/A Q0327/orig «Did Leedham, Graham and Wang, Lingyu co-author the paper 'A Thermal Hand Vein Pattern Verification System'?» → `SELECT COUNT(DISTINCT pid) = 2 FROM authored_by WHERE person IN ('l/GrahamLeedham', 'w/LingyuWang') AND pub IN ( SELECT pid FROM publication WHERE title COLLATE NOCASE = 'A Thermal Hand Vein Pattern Verification System' ` (OperationalError: no such column: pid)
- solo/A Q1281/orig «Find the authors of 'Plural quantifiers: a modal interpretation' and the other papers they published.» → `SELECT DISTINCT p.pid, p.name FROM person_name AS pn JOIN person AS p ON pn.pid = p.pid JOIN authored_by AS ab ON p.pid = ab.pub JOIN publication AS pub ON ab.pub = pub.pid WHERE pub.title COLLATE NOCASE = 'Plural quanti` (OperationalError: no such column: p.name)
- solo/A Q1738/orig «In Theor. Comput. Sci. in the year 2020, who are the authors that published research papers about Clos networks?» → `SELECT DISTINCT a.person FROM authored_by AS ab JOIN "publication" AS p ON ab.pub = p.pid JOIN person_webpage AS pw ON ab.person = pw.pid JOIN person_name AS pn ON ab.person = pn.pid WHERE p.published_in = 'Theor. Comput` (OperationalError: no such column: a.person)

**agregación**
- solo/A Q0802/orig «In IEEE Syst. J., how many publications has Ahmed Shaharyar Khwaja published?» → `SELECT COUNT(*) FROM "publication" WHERE title = 'IEEE Syst. J.' AND pid IN (SELECT pub FROM authored_by WHERE person = '92/9955')` (pred=0 gold=2)
- solo/A Q0857/orig «How many papers did Kirk, D. Samuel and Marc Roper write together?» → `SELECT COUNT(DISTINCT p.pid) FROM publication AS p JOIN authored_by AS ab1 ON p.pid = ab1.pub JOIN person AS pr1 ON ab1.person = pr1.pid JOIN person_name AS pn1 ON pr1.pid = pn1.pid AND pn1.predicado = 'name' JOIN author` (pred=0 gold=5)
- solo/A Q1844/orig «How many publications did the authors of the publication 'Automatic Learning for Semantic Collocation' publish?» → `SELECT COUNT(DISTINCT p.pid) AS total_publications FROM publication p JOIN authored_by ab ON p.pid = ab.pub WHERE p.title = 'Automatic Learning for Semantic Collocation'` (pred=1 gold=663)
- solo/A Q1895/para «How many papers did the authors of 'Morphogenesis of active shells' publish?» → `SELECT COUNT(DISTINCT p.pid) AS total_papers FROM publication p JOIN authored_by ab ON p.pid = ab.pub JOIN person_name pn ON ab.person = pn.pid WHERE pn.name COLLATE NOCASE = 'Morphogenesis of active shells'` (pred=0 gold=8)

**SQL inválido (sintaxis/ambigüedad)**
- solo/A Q0327/para «Was the paper 'A Thermal Hand Vein Pattern Verification System' co-authored by Graham Leedham and Wang, Lingyu?» → `SELECT COUNT(DISTINCT pid) = 2 AND p1.person IN ('l/GrahamLeedham') AND p2.person IN ('w/LingyuWang', '197/1435', 'w/LingyuWang2', 'w/LingyuWang3') FROM authored_by AS ab JOIN "publication" AS pub ON ab.pub = pub.pid JOI` (OperationalError: ambiguous column name: pid)

**posible comparador estricto**
- solo/A Q0117/orig «Mention the venues in which G. Leduc published.» → `SELECT DISTINCT published_in FROM "publication" JOIN authored_by ON "publication".pid = authored_by.pub WHERE authored_by.person IN ('61/1225', '36/9772', '196/2746') GROUP BY published_in` (|pred|=47 |gold|=44 ∩=44)

