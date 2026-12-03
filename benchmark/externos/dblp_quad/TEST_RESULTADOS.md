# DBLP-QuAD — Resultados en TEST (2026-12-03 02:53) — PARCIAL

Configuración congelada (CONGELADO.md): nivel L2, glm4:9b, semilla 42, **n = 20 por tipo** × original y paráfrasis (400 entradas por configuración). EX = conjunto exacto; IC95 de Wilson.

Entradas hechas: solo/A 400/400, solo/B 400/400, agente2/A 0/400, agente2/B 0/400

### Global

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| **principal: sin NEGATION ni TP32** | 0.263 [0.220–0.311] (n=354) | 0.206 [0.167–0.251] (n=354) | - | - |
| sin NEGATION, con TP32 | 0.261 [0.218–0.309] (n=360) | 0.203 [0.164–0.247] (n=360) | - | - |
| todo (con NEGATION y TP32) | 0.307 [0.264–0.354] (n=400) | 0.258 [0.217–0.303] (n=400) | - | - |
| NEGATION (aparte) | 0.725 [0.572–0.839] (n=40) | 0.750 [0.598–0.858] (n=40) | - | - |
| TP32 (aparte) | 0.167 [0.030–0.564] (n=6) | 0.000 [0.000–0.390] (n=6) | - | - |
| principal sin las preguntas vistas en la prueba de humo | 0.263 [0.220–0.311] (n=354) | 0.206 [0.167–0.251] (n=354) | - | - |

F1 medio (principal): solo/A 0.292 · solo/B 0.242

**Declaración:** 10 preguntas de test se ejecutaron una vez en la prueba de humo de la Fase 3 (solo/B, L0); no se ajustó nada a partir de ellas. Ids: Q0036, Q0163, Q0458, Q0571, Q0627, Q0707, Q0829, Q1290, Q1364, Q1989. De ellas entran en esta muestra: 1.

### Por tipo de consulta (BOOLEAN sin TP32; NEGATION aparte)

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| BOOLEAN | 0.500 [0.341–0.659] (n=34) | 0.353 [0.215–0.521] (n=34) | - | - |
| COUNT | 0.400 [0.263–0.554] (n=40) | 0.150 [0.071–0.291] (n=40) | - | - |
| DISAMBIGUATION | 0.025 [0.004–0.129] (n=40) | 0.075 [0.026–0.199] (n=40) | - | - |
| DOUBLE_INTENT | 0.100 [0.040–0.231] (n=40) | 0.175 [0.087–0.320] (n=40) | - | - |
| DOUBLE_NEGATION | 0.300 [0.181–0.454] (n=40) | 0.175 [0.087–0.320] (n=40) | - | - |
| MULTI_FACT | 0.225 [0.123–0.375] (n=40) | 0.075 [0.026–0.199] (n=40) | - | - |
| NEGATION (aparte) | 0.725 [0.572–0.839] (n=40) | 0.750 [0.598–0.858] (n=40) | - | - |
| SINGLE_FACT | 0.450 [0.307–0.602] (n=40) | 0.600 [0.446–0.737] (n=40) | - | - |
| SUPERLATIVE+COMPARATIVE | 0.250 [0.142–0.402] (n=40) | 0.150 [0.071–0.291] (n=40) | - | - |
| UNION | 0.150 [0.071–0.291] (n=40) | 0.125 [0.055–0.261] (n=40) | - | - |

### Otras divisiones (principal)

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| temporal | 0.224 [0.145–0.329] (n=76) | 0.171 [0.103–0.271] (n=76) | - | - |
| no temporal | 0.273 [0.224–0.329] (n=278) | 0.216 [0.172–0.268] (n=278) | - | - |
| TC (autor) | 0.167 [0.121–0.225] (n=198) | 0.162 [0.117–0.219] (n=198) | - | - |
| TP (publicación) | 0.385 [0.312–0.463] (n=156) | 0.263 [0.200–0.337] (n=156) | - | - |
| held_out = False | 0.268 [0.221–0.320] (n=306) | 0.216 [0.173–0.265] (n=306) | - | - |
| held_out = True | 0.229 [0.133–0.365] (n=48) | 0.146 [0.072–0.272] (n=48) | - | - |
| original | 0.277 [0.216–0.347] (n=177) | 0.226 [0.171–0.293] (n=177) | - | - |
| parafraseada | 0.249 [0.191–0.317] (n=177) | 0.186 [0.136–0.250] (n=177) | - | - |

### Original vs paráfrasis (principal; McNemar exacto)

| configuración | subconjunto | pares | ambas | solo original | solo paráfrasis | ninguna | discordancia | p |
|---|---|---|---|---|---|---|---|---|
| solo/A | todos | 177 | 36 | 13 | 8 | 120 | 0.119 | 0.383 |
| solo/A | literal igual | 143 | 33 | 7 | 4 | 99 | 0.077 | 0.549 |
| solo/A | literal cambiado | 34 | 3 | 6 | 4 | 21 | 0.294 | 0.754 |
| solo/B | todos | 177 | 23 | 17 | 10 | 127 | 0.153 | 0.248 |
| solo/B | literal igual | 138 | 22 | 8 | 6 | 102 | 0.101 | 0.791 |
| solo/B | literal cambiado | 39 | 1 | 9 | 4 | 25 | 0.333 | 0.267 |

### Tiempos y errores

| configuración | media (s) | mediana (s) | p90 (s) | total (h) | SQL con error | cortadas a 60 s | sin respuesta del LLM |
|---|---|---|---|---|---|---|---|
| solo/A | 10.0 | 2.4 | 54 | 1.1 | 82 | 38 | 0 |
| solo/B | 6.7 | 2.8 | 6 | 0.7 | 122 | 22 | 0 |

### Fallos por categoría (reglas de `analizar_piloto.py`; principal)

| categoría | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| formato de valor/literal (0 filas) | 68 | 73 | 0 | 0 |
| JOIN o tabla equivocada / respuesta distinta | 50 | 55 | 0 | 0 |
| temporal/fecha | 55 | 41 | 0 | 0 |
| columna o tabla inventada | 25 | 65 | 0 | 0 |
| bucle/contexto/timeout | 38 | 22 | 0 | 0 |
| agregación | 23 | 11 | 0 | 0 |
| SQL inválido (sintaxis/ambigüedad) | 1 | 10 | 0 | 0 |
| posible comparador estricto | 1 | 3 | 0 | 0 |
| truncado por LIMIT | 0 | 1 | 0 | 0 |

### Ejemplos reales por categoría (hasta 4)

**formato de valor/literal (0 filas)**
- solo/B Q0013/para «Which publications did Loukmen R. author?» → `SELECT DISTINCT A.title, A.year, A.source_title, A.doi FROM "Article" AS A JOIN ArticleAuthor AS AA ON A.SR = AA.SR JOIN AuthorWebpage AS AW ON AA.AuthorID = AW.AuthorID JOIN "Author" AS Au ON AW.AuthorID = Au.AuthorID W` (predicción vacía)
- solo/A Q0259/orig «Which papers did author Pillmann, W. publish and in which year?» → `SELECT p.title, p.year FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN "person_name" AS pn ON pe.pid = pn.pid WHERE pn.name = 'Pillmann W.' AND pn.predicado =` (predicción vacía)
- solo/B Q0712/orig «Find the paper on Multi- that was published by Yong in EURASIP J. Image Video Process..» → `SELECT "Article".title, "Article".year, "journal".journal FROM "Article" JOIN "journal" ON "Article".source_title = "journal".source_title JOIN ArticleAuthor ON "Article".SR = ArticleAuthor.SR JOIN "Author" ON ArticleAut` (predicción vacía)
- solo/B Q0789/orig «Bruce published the publication on Computing systems in which venue?» → `SELECT DISTINCT j.journal FROM Article a JOIN journal j ON a.source_title = j.source_title JOIN ArticleAuthor aa ON a.SR = aa.SR JOIN Author a2 ON aa.AuthorID = a2.AuthorID WHERE a2.AuthorName = 'Bruce' AND a.title LIKE ` (predicción vacía)

**JOIN o tabla equivocada / respuesta distinta**
- solo/A Q0003/para «Mention the webpage of the researcher Mohammad S..» → `SELECT url FROM person_webpage WHERE pid IN ('78/7533', '06/8812', '58/380', '86/1647', '05/2386') LIMIT 1` ()
- solo/A Q0358/para «Did Ming Yang publish in IEEE International Conference on Intelligence and Security Informatics in the last 3 years?» → `SELECT COUNT(*) > 0 AS published_in_ieee FROM "publication" p JOIN authored_by ab ON p.pid = ab.pub JOIN person_name pn ON ab.person = pn.pid WHERE pn.name = 'Ming Yang' AND p.title LIKE '%IEEE International Conference o` (pred=False gold=True)
- solo/A Q0605/orig «What are the primary affiliations of Giota Stratou and Morency, L.?» → `SELECT p.primary_affiliation FROM person AS p JOIN authored_by AS ab ON p.pid = ab.person WHERE (p.pid IN ('45/9606') OR p.pid IN ('31/739')) AND (p.pid IN ( SELECT pid FROM person_name WHERE name COLLATE NOCASE = 'Giota` ()
- solo/B Q1176/para «In which venues were the other papers published by the authors of 'The Development of a Realistic Simulation Framework with OMNeT++'?» → `SELECT DISTINCT j.journal FROM Article a JOIN ArticleAuthor aa ON a.SR = aa.SR JOIN AuthorWebpage aw ON aa.AuthorID = aw.AuthorID JOIN "Author" au ON aw.AuthorID = au.AuthorID JOIN journal j ON a.source_title = j.source_` (|pred|=1 |gold|=327 ∩=1)

**temporal/fecha**
- solo/A Q0155/orig «Which papers did the author Richard E. Stearns publish in the last 3 years?» → `SELECT p.title, p.published_in, p.year FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid WHERE pe.orcid IN ('s/RichardEdwinStearns') AND p.year > 2019` (predicción vacía)
- solo/A Q0570/para «Has Huanjiong Z. not not published in 2015?» → `SELECT COUNT(*) > 0 AS has_published_not_in_2015 FROM publication p JOIN authored_by ab ON p.pid = ab.pub JOIN person_name pn ON ab.person = pn.pid WHERE pn.name = 'Huanjiong Z.' AND p.year != 2015` (pred=False gold=True)
- solo/B Q1537/para «Was the paper 'Estimation Bounds of Beat Signal in the R-Mode Localization System' not not published in the year 2021?» → `SELECT COUNT(*) > 0 FROM Article WHERE title = 'Estimation Bounds of Beat Signal in the R-Mode Localization System' AND year != 2021` (pred=False gold=True)
- solo/B Q1787/para «In the year 2021 in Biomed. Signal Process. Control., who are the authors that published research papers about Pop singers?» → `SELECT DISTINCT A.AuthorName FROM Article AS Ar JOIN ArticleAuthor AS AA ON Ar.SR = AA.SR JOIN AuthorWebpage AS AW ON AA.AuthorID = AW.AuthorID JOIN "Author" AS A ON AW.AuthorID = A.AuthorID JOIN journal AS J ON Ar.sourc` (predicción vacía)

**columna o tabla inventada**
- solo/A Q0029/orig «Mention the ORCID of the researcher Turcanu, Ion.» → `SELECT orcid FROM person WHERE pid = (SELECT pid FROM authored_by WHERE person IN ('170/2615')) AND predicado = 'name'` (OperationalError: no such column: predicado)
- solo/B Q0519/orig «Has Donald P. Visco Jr. not not published in 2003?» → `SELECT COUNT(*) > 0 FROM ArticleAuthor JOIN Author ON ArticleAuthor.AuthorID = Author.AuthorID WHERE Author.AuthorName = 'Donald P. Visco Jr.' AND year != 2003` (OperationalError: no such column: year)
- solo/B Q0929/para «In which venue did Serge P. Hoogendoorn publish the most publications and how many?» → `SELECT j.journal, COUNT(a.AuthorID) AS num_publications FROM Article a JOIN AuthorWebpage aw ON a.SR = aw.Webpage JOIN "Author" au ON aw.AuthorID = au.AuthorID JOIN journal j ON a.source_title = j.source_title WHERE au.A` (OperationalError: no such column: a.AuthorID)
- solo/A Q1563/orig «Did the authors of the publication 'Application of Ultrasonic Array Method for the Inspection of TC18 Addictive Manufacturing Titanium Alloy» → `SELECT DISTINCT p.pid FROM authored_by a JOIN "publication" pub ON a.pub = pub.pid JOIN person_name pn ON a.pid = pn.pid WHERE pub.title = 'Application of Ultrasonic Array Method for the Inspection of TC18 Addictive Manu` (OperationalError: no such column: p.pid)

**bucle/contexto/timeout**
- solo/A Q0013/orig «Which publications did Loukmen Regainia write?» → `SELECT p.title, p.year, p.published_in, p.doi FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid WHERE pe.orcid IN ('199/9664')` (OperationalError: interrupted)
- solo/A Q0259/para «Mention the papers published by Pillmann, W. and in which year.» → `SELECT p.title, p.year FROM "publication" AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid WHERE pe.orcid IN ('44/1055') OR pe.wikidata IN ('44/1055')` (OperationalError: interrupted)
- solo/B Q0721/para «Which publication on Biquaternion canonical was published by the author Ge in Signal Process.?» → `SELECT DISTINCT A.title FROM Article A JOIN ArticleAuthor AA ON A.SR = AA.SR JOIN "Author" Au ON AA.AuthorID = Au.AuthorID JOIN journal J ON A.source_title = J.journal WHERE J.source_title LIKE '%Biquaternion canonical%'` (OperationalError: interrupted)
- solo/B Q1830/orig «What is the count of different affiliations of the authors of 'An Effective Principal Curves Extraction Algorithm for Complex Distribution D» → `SELECT COUNT(DISTINCT Affiliation.Affiliation) FROM ArticleAuthor JOIN "Article" ON ArticleAuthor.SR = "Article".SR JOIN AuthorWebpage ON ArticleAuthor.AuthorID = AuthorWebpage.AuthorID JOIN "Affiliation" ON AuthorWebpag` (OperationalError: interrupted)

**agregación**
- solo/A Q0802/orig «In IEEE Syst. J., how many publications has Ahmed Shaharyar Khwaja published?» → `SELECT COUNT(*) FROM "publication" WHERE title = 'IEEE Syst. J.' AND pid IN (SELECT pub FROM authored_by WHERE person = '92/9955')` (pred=0 gold=2)
- solo/B Q0872/orig «Report the count of papers that Seki, Y. has published in CoRR.» → `SELECT COUNT(*) FROM "Article" WHERE title LIKE '%Seki, Y.%' AND source_title = 'CoRR'` (pred=0 gold=8)
- solo/A Q1884/orig «How many papers did the authors of 'Resource allocation algorithm considering a priority of service classes for WiMedia UWB system' publish » → `SELECT COUNT(DISTINCT p.pid) FROM publication AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person_name AS pn ON ab.person = pn.pid WHERE pn.name = 'Resource allocation algorithm considering a priority of service cl` (pred=0 gold=16)
- solo/A Q1917/para «What is the primary affiliation of most of the authors of the paper 'ELM based multiple kernel k-means with diversity-induced regularization» → `SELECT p.primary_affiliation FROM person p JOIN authored_by ab ON p.pid = ab.person JOIN "publication" pub ON ab.pub = pub.pid WHERE pub.title = 'ELM based multiple kernel k-means with diversity-induced regularization' G` ()

**SQL inválido (sintaxis/ambigüedad)**
- solo/B Q0157/orig «With which other authors has the author Jinlong Cai written papers?» → `SELECT DISTINCT A.AuthorName FROM "Author" A JOIN ArticleAuthor AA ON A.AuthorID = AA.AuthorID JOIN "Article" AR ON AA.SR = AR.SR WHERE AR.title IN ( SELECT title FROM "Article" WHERE AuthorID = '131/9951' ) AND A.Author` (OperationalError: ambiguous column name: AuthorID)
- solo/A Q0327/para «Was the paper 'A Thermal Hand Vein Pattern Verification System' co-authored by Graham Leedham and Wang, Lingyu?» → `SELECT COUNT(DISTINCT pid) = 2 AND p1.person IN ('l/GrahamLeedham') AND p2.person IN ('w/LingyuWang', '197/1435', 'w/LingyuWang2', 'w/LingyuWang3') FROM authored_by AS ab JOIN "publication" AS pub ON ab.pub = pub.pid JOI` (OperationalError: ambiguous column name: pid)
- solo/B Q0807/orig «How many papers has Hashimoto, Hiroshi published?» → `SELECT COUNT(DISTINCT SR) FROM ArticleAuthor JOIN "Article" ON Article.SR = ArticleAuthor.SR JOIN Author ON ArticleAuthor.AuthorID = Author.AuthorID WHERE Author.AuthorName = 'Hiroshi Hashimoto' AND Author.AuthorID IN ('` (OperationalError: ambiguous column name: SR)
- solo/B Q0888/para «What is the average number of publications published by Yuxiang Zhang per year?» → `SELECT AVG(COUNT(DISTINCT "Article".SR) / (EXTRACT(YEAR FROM MAX("Article".year)) - EXTRACT(YEAR FROM MIN("Article".year)))) FROM "Article" JOIN ArticleAuthor ON "Article".SR = ArticleAuthor.SR JOIN "Author" ON ArticleAu` (OperationalError: near "FROM": syntax error)

**posible comparador estricto**
- solo/A Q0117/orig «Mention the venues in which G. Leduc published.» → `SELECT DISTINCT published_in FROM "publication" JOIN authored_by ON "publication".pid = authored_by.pub WHERE authored_by.person IN ('61/1225', '36/9772', '196/2746') GROUP BY published_in` (|pred|=47 |gold|=44 ∩=44)
- solo/B Q0642/orig «Susumu Goto and Yuki Moriya published which papers in Nucleic Acids Res.?» → `SELECT "Article".title, "Article".year, "Article".source_title, "Article".document_type, "Article".doi FROM "Article" JOIN ArticleAuthor ON "Article".SR = ArticleAuthor.SR JOIN "Author" ON ArticleAuthor.AuthorID = "Autho` (|pred|=23 |gold|=24 ∩=22)
- solo/B Q0679/para «Susanne Strahringer and Diane E. Strode published which papers?» → `SELECT A.title, A.year, A.source_title, A.doi FROM "Article" AS A JOIN ArticleAuthor AS AA ON A.SR = AA.SR JOIN "Author" AS Au ON AA.AuthorID = Au.AuthorID WHERE (Au.AuthorName = 'Susanne Strahringer' AND Au.AuthorID = '` (|pred|=90 |gold|=93 ∩=89)
- solo/B Q1259/para «Who are the authors of 'Positioning-based framework for secondary spectrum usage' and what are the venues of the other papers they published» → `SELECT DISTINCT A.AuthorName, J.journal FROM "Article" AS Art JOIN ArticleAuthor AS AA ON Art.SR = AA.SR JOIN "Author" AS A ON AA.AuthorID = A.AuthorID JOIN journal AS J ON Art.source_title = J.source_title WHERE Art.tit` (|pred|=210 |gold|=209 ∩=209)

**truncado por LIMIT**
- solo/B Q1965/para «What is the primary affiliation of most of the authors of the paper 'Incentive mechanism design for delayed WiFi offloading'?» → `SELECT Affiliation.Affiliation FROM Affiliation JOIN ArticleAuthor ON Affiliation.SR = ArticleAuthor.SR JOIN "Article" ON ArticleAuthor.SR = "Article".SR WHERE LOWER("Article".title) = 'incentive mechanism design for del` (|pred|=4 |gold|=7 ∩=4)

