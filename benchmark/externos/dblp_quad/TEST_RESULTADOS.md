# DBLP-QuAD — Resultados en TEST (2026-12-03 07:59)

Configuración congelada (CONGELADO.md): nivel L2, glm4:9b, semilla 42, **n = 20 por tipo** × original y paráfrasis (400 entradas por configuración). EX = conjunto exacto; IC95 de Wilson.

Entradas hechas: solo/A 400/400, solo/B 400/400, agente2/A 400/400, agente2/B 400/400

### Global

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| **principal: sin NEGATION ni TP32** | 0.263 [0.220–0.311] (n=354) | 0.206 [0.167–0.251] (n=354) | 0.254 [0.212–0.302] (n=354) | 0.288 [0.243–0.337] (n=354) |
| sin NEGATION, con TP32 | 0.261 [0.218–0.309] (n=360) | 0.203 [0.164–0.247] (n=360) | 0.250 [0.208–0.297] (n=360) | 0.283 [0.239–0.332] (n=360) |
| todo (con NEGATION y TP32) | 0.307 [0.264–0.354] (n=400) | 0.258 [0.217–0.303] (n=400) | 0.282 [0.241–0.329] (n=400) | 0.305 [0.262–0.352] (n=400) |
| NEGATION (aparte) | 0.725 [0.572–0.839] (n=40) | 0.750 [0.598–0.858] (n=40) | 0.575 [0.422–0.715] (n=40) | 0.500 [0.352–0.648] (n=40) |
| TP32 (aparte) | 0.167 [0.030–0.564] (n=6) | 0.000 [0.000–0.390] (n=6) | 0.000 [0.000–0.390] (n=6) | 0.000 [0.000–0.390] (n=6) |
| principal sin las preguntas vistas en la prueba de humo | 0.263 [0.220–0.311] (n=354) | 0.206 [0.167–0.251] (n=354) | 0.254 [0.212–0.302] (n=354) | 0.288 [0.243–0.337] (n=354) |

F1 medio (principal): solo/A 0.292 · solo/B 0.242 · agente2/A 0.307 · agente2/B 0.327

**Declaración:** 10 preguntas de test se ejecutaron una vez en la prueba de humo de la Fase 3 (solo/B, L0); no se ajustó nada a partir de ellas. Ids: Q0036, Q0163, Q0458, Q0571, Q0627, Q0707, Q0829, Q1290, Q1364, Q1989. De ellas entran en esta muestra: 1.

### Por tipo de consulta (BOOLEAN sin TP32; NEGATION aparte)

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| BOOLEAN | 0.500 [0.341–0.659] (n=34) | 0.353 [0.215–0.521] (n=34) | 0.529 [0.367–0.685] (n=34) | 0.529 [0.367–0.685] (n=34) |
| COUNT | 0.400 [0.263–0.554] (n=40) | 0.150 [0.071–0.291] (n=40) | 0.300 [0.181–0.454] (n=40) | 0.450 [0.307–0.602] (n=40) |
| DISAMBIGUATION | 0.025 [0.004–0.129] (n=40) | 0.075 [0.026–0.199] (n=40) | 0.000 [0.000–0.088] (n=40) | 0.125 [0.055–0.261] (n=40) |
| DOUBLE_INTENT | 0.100 [0.040–0.231] (n=40) | 0.175 [0.087–0.320] (n=40) | 0.100 [0.040–0.231] (n=40) | 0.050 [0.014–0.165] (n=40) |
| DOUBLE_NEGATION | 0.300 [0.181–0.454] (n=40) | 0.175 [0.087–0.320] (n=40) | 0.400 [0.263–0.554] (n=40) | 0.350 [0.221–0.505] (n=40) |
| MULTI_FACT | 0.225 [0.123–0.375] (n=40) | 0.075 [0.026–0.199] (n=40) | 0.175 [0.087–0.320] (n=40) | 0.225 [0.123–0.375] (n=40) |
| NEGATION (aparte) | 0.725 [0.572–0.839] (n=40) | 0.750 [0.598–0.858] (n=40) | 0.575 [0.422–0.715] (n=40) | 0.500 [0.352–0.648] (n=40) |
| SINGLE_FACT | 0.450 [0.307–0.602] (n=40) | 0.600 [0.446–0.737] (n=40) | 0.475 [0.329–0.625] (n=40) | 0.400 [0.263–0.554] (n=40) |
| SUPERLATIVE+COMPARATIVE | 0.250 [0.142–0.402] (n=40) | 0.150 [0.071–0.291] (n=40) | 0.150 [0.071–0.291] (n=40) | 0.250 [0.142–0.402] (n=40) |
| UNION | 0.150 [0.071–0.291] (n=40) | 0.125 [0.055–0.261] (n=40) | 0.200 [0.105–0.348] (n=40) | 0.250 [0.142–0.402] (n=40) |

### Otras divisiones (principal)

| grupo | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| temporal | 0.224 [0.145–0.329] (n=76) | 0.171 [0.103–0.271] (n=76) | 0.211 [0.134–0.315] (n=76) | 0.263 [0.177–0.372] (n=76) |
| no temporal | 0.273 [0.224–0.329] (n=278) | 0.216 [0.172–0.268] (n=278) | 0.266 [0.218–0.321] (n=278) | 0.295 [0.244–0.351] (n=278) |
| TC (autor) | 0.167 [0.121–0.225] (n=198) | 0.162 [0.117–0.219] (n=198) | 0.177 [0.130–0.236] (n=198) | 0.258 [0.202–0.323] (n=198) |
| TP (publicación) | 0.385 [0.312–0.463] (n=156) | 0.263 [0.200–0.337] (n=156) | 0.353 [0.282–0.430] (n=156) | 0.327 [0.258–0.404] (n=156) |
| held_out = False | 0.268 [0.221–0.320] (n=306) | 0.216 [0.173–0.265] (n=306) | 0.248 [0.203–0.300] (n=306) | 0.297 [0.249–0.351] (n=306) |
| held_out = True | 0.229 [0.133–0.365] (n=48) | 0.146 [0.072–0.272] (n=48) | 0.292 [0.182–0.432] (n=48) | 0.229 [0.133–0.365] (n=48) |
| original | 0.277 [0.216–0.347] (n=177) | 0.226 [0.171–0.293] (n=177) | 0.266 [0.206–0.335] (n=177) | 0.277 [0.216–0.347] (n=177) |
| parafraseada | 0.249 [0.191–0.317] (n=177) | 0.186 [0.136–0.250] (n=177) | 0.243 [0.186–0.311] (n=177) | 0.299 [0.237–0.371] (n=177) |

### Original vs paráfrasis (principal; McNemar exacto)

| configuración | subconjunto | pares | ambas | solo original | solo paráfrasis | ninguna | discordancia | p |
|---|---|---|---|---|---|---|---|---|
| solo/A | todos | 177 | 36 | 13 | 8 | 120 | 0.119 | 0.383 |
| solo/A | literal igual | 143 | 33 | 7 | 4 | 99 | 0.077 | 0.549 |
| solo/A | literal cambiado | 34 | 3 | 6 | 4 | 21 | 0.294 | 0.754 |
| solo/B | todos | 177 | 23 | 17 | 10 | 127 | 0.153 | 0.248 |
| solo/B | literal igual | 138 | 22 | 8 | 6 | 102 | 0.101 | 0.791 |
| solo/B | literal cambiado | 39 | 1 | 9 | 4 | 25 | 0.333 | 0.267 |
| agente2/A | todos | 177 | 33 | 14 | 10 | 120 | 0.136 | 0.541 |
| agente2/A | literal igual | 143 | 29 | 9 | 8 | 97 | 0.119 | 1.000 |
| agente2/A | literal cambiado | 34 | 4 | 5 | 2 | 23 | 0.206 | 0.453 |
| agente2/B | todos | 177 | 38 | 11 | 15 | 113 | 0.147 | 0.557 |
| agente2/B | literal igual | 138 | 34 | 6 | 9 | 89 | 0.109 | 0.607 |
| agente2/B | literal cambiado | 39 | 4 | 5 | 6 | 24 | 0.282 | 1.000 |

### Tiempos y errores

| configuración | media (s) | mediana (s) | p90 (s) | total (h) | SQL con error | cortadas a 60 s | sin respuesta del LLM |
|---|---|---|---|---|---|---|---|
| solo/A | 10.0 | 2.4 | 54 | 1.1 | 82 | 38 | 0 |
| solo/B | 6.7 | 2.8 | 6 | 0.7 | 122 | 22 | 0 |
| agente2/A | 13.4 | 6.2 | 14 | 1.5 | 37 | 6 | 0 |
| agente2/B | 32.4 | 8.3 | 61 | 3.6 | 43 | 26 | 0 |

### Fallos por categoría (reglas de `analizar_piloto.py`; principal)

| categoría | solo/A | solo/B | agente2/A | agente2/B |
|---|---|---|---|---|
| formato de valor/literal (0 filas) | 68 | 73 | 104 | 57 |
| JOIN o tabla equivocada / respuesta distinta | 50 | 55 | 56 | 70 |
| temporal/fecha | 55 | 41 | 51 | 44 |
| columna o tabla inventada | 25 | 65 | 11 | 11 |
| bucle/contexto/timeout | 38 | 22 | 5 | 25 |
| agregación | 23 | 11 | 26 | 20 |
| truncado por LIMIT | 0 | 1 | 0 | 21 |
| SQL inválido (sintaxis/ambigüedad) | 1 | 10 | 6 | 4 |
| posible comparador estricto | 1 | 3 | 5 | 0 |

### Ejemplos reales por categoría (hasta 4)

**formato de valor/literal (0 filas)**
- agente2/A Q0003/orig «What is the webpage of the person Mohammad Soleymani?» → `SELECT pwp.url FROM person_name AS pn JOIN person AS p ON pn.pid = p.pid JOIN person_webpage AS pwp ON p.pid = pwp.pid WHERE pn.name = 'Mohammad Soleymani' AND p.orcid IN ('86/1647', 's/MohammadSoleymani', 's/MohammadSol` (predicción vacía)
- agente2/B Q0259/para «Mention the papers published by Pillmann, W. and in which year.» → `SELECT A.title, CAST(A.year AS INTEGER) as year FROM corpus_articles A JOIN ArticleAuthor AA ON A.SR = AA.SR JOIN Author AU ON AA.AuthorID = AU.AuthorID WHERE AU.AuthorName = 'Pillmann W.' ORDER BY year DESC LIMIT 10` (predicción vacía)
- solo/A Q0721/orig «Which research paper on Biquaternion canonical was published by Ge in Signal Process.?» → `SELECT p.title FROM publication AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name = 'Ge' AND p.published_in = 'Signal Process.' ` (predicción vacía)
- solo/B Q0797/para «Which author published the paper on Stage dea and has the name Huang?» → `SELECT a.AuthorName FROM "Article" ar JOIN ArticleAuthor aa ON ar.SR = aa.SR JOIN "Author" a ON aa.AuthorID = a.AuthorID WHERE ar.title = 'Stage dea' AND a.AuthorName = 'Huang'` (predicción vacía)

**JOIN o tabla equivocada / respuesta distinta**
- agente2/B Q0003/para «Mention the webpage of the researcher Mohammad S..» → `SELECT DISTINCT a.Webpage FROM AuthorWebpage a JOIN Author au ON a.AuthorID = au.AuthorID WHERE au.AuthorName LIKE 'Mohammad S.%' OR au.AuthorName IN ('78/7533', '06/8812', '58/380', '86/1647', '05/2386') ORDER BY a.Webp` ()
- solo/B Q0336/orig «Did Riemenschneider, R. A. publish the paper 'Provably dependable software architectures' in the last 7 years?» → `SELECT COUNT(*) > 0 FROM "Article" a JOIN ArticleAuthor aa ON a.SR = aa.SR JOIN "Author" au ON aa.AuthorID = au.AuthorID WHERE au.AuthorName = 'Riemenschneider R.' AND a.title = 'Provably dependable software architecture` (pred=False gold=True)
- agente2/A Q0601/para «In INFOCOM Workshops and Eur. J. Oper. Res., what papers did Wei Z. publish?» → `SELECT p.title, p.year, p.published_in FROM publication AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name IN ('Wei Zhang', 'Wei ` (|pred|=20 |gold|=7 ∩=7)
- solo/A Q1164/para «What are the ORCIDs of the authors of the paper 'Pixel-Value-Ordering Based Reversible Data Hiding with Adaptive Texture Classification and » → `SELECT DISTINCT p.orcid FROM person p JOIN authored_by ab ON p.pid = ab.person JOIN publication pub ON ab.pub = pub.pid WHERE pub.title = 'Pixel-Value-Ordering Based Reversible Data Hiding with Adaptive Texture Classific` (|pred|=3 |gold|=2 ∩=2)

**temporal/fecha**
- agente2/A Q0155/orig «Which papers did the author Richard E. Stearns publish in the last 3 years?» → `SELECT p.title FROM publication AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name = 'Richard E. Stearns' AND p.year > 2022 - 3` (predicción vacía)
- agente2/A Q0570/para «Has Huanjiong Z. not not published in 2015?» → `SELECT COUNT(*) FROM publication p JOIN authored_by ab ON p.pid = ab.pub JOIN person_name pn ON ab.person = pn.pid WHERE pn.name = 'Huanjiong Z.' AND p.year != 2015` (pred=False gold=True)
- solo/A Q1537/orig «Wasn't 'Estimation Bounds of Beat Signal in the R-Mode Localization System' not published in the year 2021?» → `SELECT COUNT(*) FROM publication WHERE title = 'Estimation Bounds of Beat Signal in the R-Mode Localization System' AND year != 2021` (pred=False gold=True)
- solo/B Q1755/para «In Inf. Res. in the year 2015, what are the titles of the research papers on Project management?» → `SELECT title FROM "Article" WHERE source_title = 'Inf. Res.' AND year = 2015 AND document_type = 'Research Paper' AND number_of_creators > 0 AND ismainarticle = 1 AND EXISTS ( SELECT 1 FROM ArticleAuthor JOIN Author ON A` (predicción vacía)

**columna o tabla inventada**
- solo/A Q0029/orig «Mention the ORCID of the researcher Turcanu, Ion.» → `SELECT orcid FROM person WHERE pid = (SELECT pid FROM authored_by WHERE person IN ('170/2615')) AND predicado = 'name'` (OperationalError: no such column: predicado)
- solo/B Q0519/para «Has the author D. P. Visco Jr. not not published in 2003?» → `SELECT COUNT(*) > 0 AS has_published_in_2003 FROM Article WHERE AuthorID IN ( SELECT AuthorID FROM Author WHERE AuthorName = 'D. P. Visco' ) AND year = 2003` (OperationalError: no such column: AuthorID)
- agente2/A Q0977/para «Report the venue in which Zadeh, H. S. published the most papers.» → `SELECT published_in FROM publication JOIN authored_by ON authored_by.pub = publication.pid JOIN person ON authored_by.person = person.pid JOIN person_name ON person_pid = pid WHERE predicado IN ('s/HamidSoltanianZadeh', ` (OperationalError: no such column: person_pid)
- solo/A Q1563/orig «Did the authors of the publication 'Application of Ultrasonic Array Method for the Inspection of TC18 Addictive Manufacturing Titanium Alloy» → `SELECT DISTINCT p.pid FROM authored_by a JOIN "publication" pub ON a.pub = pub.pid JOIN person_name pn ON a.pid = pn.pid WHERE pub.title = 'Application of Ultrasonic Array Method for the Inspection of TC18 Addictive Manu` (OperationalError: no such column: p.pid)

**bucle/contexto/timeout**
- agente2/B Q0013/para «Which publications did Loukmen R. author?» → `SELECT A.title, A.year, J.journal FROM corpus_articles A JOIN ArticleAuthor AA ON A.SR = AA.SR JOIN Author AU ON AA.AuthorID = AU.AuthorID JOIN Journal J ON A.source_title = J.source_title WHERE AU.AuthorName = 'Loukmen ` (OperationalError: interrupted)
- solo/A Q0595/orig «Was a paper not not co-authored by Yan, JuanQi and Dianliang W.?» → `SELECT COUNT(*) FROM "publication" p WHERE NOT EXISTS ( SELECT 1 FROM authored_by ab JOIN person ON ab.person = person.pid WHERE p.pid = ab.pub AND (person.orcid IN ('81/6916') OR person.orcid IN ('05/5620')) ) AND p.tit` (OperationalError: interrupted)
- solo/A Q1184/orig «List the other publications published by the authors of 'An Extended Buffered Memory Model With Full Reorderings'.» → `SELECT DISTINCT p2.title, p2.year, p2.published_in, p2.doi FROM "publication" AS p1 JOIN authored_by AS ab ON p1.pid = ab.pub JOIN person AS per ON ab.person = per.pid JOIN "publication" AS p2 ON per.pid = p2.pid AND p2.` (OperationalError: interrupted)
- solo/B Q1830/para «Count the different affiliations of the authors of 'An Effective Principal Curves Extraction Algorithm for Complex Distribution Dataset'.» → `SELECT COUNT(DISTINCT Affiliation.Affiliation) FROM ArticleAuthor JOIN "Article" ON ArticleAuthor.SR = "Article".SR JOIN AuthorWebpage ON ArticleAuthor.AuthorID = AuthorWebpage.AuthorID JOIN "Affiliation" ON AuthorWebpag` (OperationalError: interrupted)

**agregación**
- agente2/A Q0802/para «Report the count of papers that Ahmed Shaharyar Khwaja has published in IEEE Syst. J..» → `SELECT COUNT(*) FROM publication JOIN authored_by ON authored_by.pub = publication.pid JOIN person ON authored_by.person = person.pid JOIN person_name ON person.pid = person_name.pid WHERE person_name.name = 'Ahmed Shaha` (pred=4 gold=2)
- agente2/B Q0872/orig «Report the count of papers that Seki, Y. has published in CoRR.» → `SELECT COUNT(*) FROM corpus_articles AS article WHERE article.sr IN (SELECT article.sr FROM corpus_articles AS article JOIN ArticleAuthor ON Article.SR = ArticleAuthor.SR JOIN Author ON ArticleAuthor.AuthorID = Author.Au` (pred=0 gold=8)
- agente2/B Q1844/orig «How many publications did the authors of the publication 'Automatic Learning for Semantic Collocation' publish?» → `SELECT COUNT(DISTINCT AA1.SR) FROM ArticleAuthor AA1 JOIN corpus_articles A ON AA1.SR = A.SR WHERE A.title LIKE 'Automatic Learning for Semantic Collocation%' AND AA1.AuthorID IN ( SELECT AuthorID FROM ArticleAuthor JOIN` (pred=1 gold=663)
- solo/B Q1895/orig «Count the papers published by the authors of 'Morphogenesis of active shells'.» → `SELECT COUNT(DISTINCT a.SR) AS paper_count FROM Article a JOIN ArticleAuthor aa ON a.SR = aa.SR JOIN Author a2 ON aa.AuthorID = a2.AuthorID WHERE a.title = 'Morphogenesis of active shells'` (pred=1 gold=8)

**truncado por LIMIT**
- agente2/B Q0017/orig «Which papers did the author Stefan Schreiber write?» → `SELECT DISTINCT A.title, A.year, A.doi FROM corpus_articles A JOIN ArticleAuthor AA ON A.SR = AA.SR JOIN Author AU ON AA.AuthorID = AU.AuthorID WHERE AU.AuthorName = 'Stefan Schreiber' LIMIT 10` (|pred|=10 |gold|=11 ∩=10)
- agente2/B Q0250/para «Which papers did author Feng Zhang publish and in which year?» → `SELECT Article.title, CAST(Article.year AS INTEGER) AS year FROM corpus_articles AS article JOIN ArticleAuthor ON Article.SR = ArticleAuthor.SR JOIN Author ON ArticleAuthor.AuthorID = Author.AuthorID WHERE Author.AuthorN` (|pred|=8 |gold|=434 ∩=6)
- agente2/B Q0615/orig «What publications did the author Peter A. Flach publish in CoRR and SICE?» → `SELECT A.title, A.year, J.journal FROM corpus_articles A JOIN ArticleAuthor AA ON A.SR = AA.SR JOIN Author AU ON AA.AuthorID = AU.AuthorID JOIN Affiliation AF ON AU.AuthorID = AF.AuthorID AND AF.sr = A.sr JOIN journal J ` (|pred|=10 |gold|=25 ∩=9)
- agente2/B Q0679/orig «What are all the papers that Susanne S. and Diane E. Strode published?» → `SELECT DISTINCT A.title, A.year, A.doi FROM corpus_articles A JOIN ArticleAuthor AA ON A.SR = AA.SR JOIN Author AU ON AA.AuthorID = AU.AuthorID WHERE AU.AuthorName IN ('Susanne S. Strode', 'Diane E. Strode') ORDER BY A.y` (|pred|=10 |gold|=93 ∩=10)

**SQL inválido (sintaxis/ambigüedad)**
- solo/B Q0157/orig «With which other authors has the author Jinlong Cai written papers?» → `SELECT DISTINCT A.AuthorName FROM "Author" A JOIN ArticleAuthor AA ON A.AuthorID = AA.AuthorID JOIN "Article" AR ON AA.SR = AR.SR WHERE AR.title IN ( SELECT title FROM "Article" WHERE AuthorID = '131/9951' ) AND A.Author` (OperationalError: ambiguous column name: AuthorID)
- solo/B Q0598/para «Didn't \u00C7ataly\u00FCrek, \. V. and Cevdet A. not co-author a paper?» → `SELECT COUNT(DISTINCT SR) FROM ArticleAuthor JOIN "Article" ON ArticleAuthor.SR = "Article".SR JOIN AuthorWebpage ON ArticleAuthor.AuthorID = AuthorWebpage.AuthorID WHERE (AuthorName COLLATE NOCASE = 'Catalyurek, . V.' O` (OperationalError: ambiguous column name: SR)
- solo/B Q0888/para «What is the average number of publications published by Yuxiang Zhang per year?» → `SELECT AVG(COUNT(DISTINCT "Article".SR) / (EXTRACT(YEAR FROM MAX("Article".year)) - EXTRACT(YEAR FROM MIN("Article".year)))) FROM "Article" JOIN ArticleAuthor ON "Article".SR = ArticleAuthor.SR JOIN "Author" ON ArticleAu` (OperationalError: near "FROM": syntax error)
- agente2/A Q1217/orig «Find the authors of 'You Cannot Sense My PINs: A Side-Channel Attack Deterrent Solution Based on Haptic Feedback on Touch-Enabled Devices' a» → `SELECT DISTINCT a.name AS author, p.url AS venue FROM person_name a JOIN person ON a.pid = person.pid JOIN authored_by ab ON person.pid = ab.person JOIN publication ON ab.pub = publication.pid LEFT JOIN (SELECT pid FROM ` (OperationalError: near "LEFT": syntax error)

**posible comparador estricto**
- agente2/A Q0117/orig «Mention the venues in which G. Leduc published.» → `SELECT DISTINCT p.published_in FROM publication AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name IN ('Guy Leduc', 'Geraldine Le` (|pred|=47 |gold|=44 ∩=44)
- solo/A Q0117/orig «Mention the venues in which G. Leduc published.» → `SELECT DISTINCT published_in FROM "publication" JOIN authored_by ON "publication".pid = authored_by.pub WHERE authored_by.person IN ('61/1225', '36/9772', '196/2746') GROUP BY published_in` (|pred|=47 |gold|=44 ∩=44)
- solo/B Q0642/orig «Susumu Goto and Yuki Moriya published which papers in Nucleic Acids Res.?» → `SELECT "Article".title, "Article".year, "Article".source_title, "Article".document_type, "Article".doi FROM "Article" JOIN ArticleAuthor ON "Article".SR = ArticleAuthor.SR JOIN "Author" ON ArticleAuthor.AuthorID = "Autho` (|pred|=23 |gold|=24 ∩=22)
- agente2/A Q0679/para «Susanne Strahringer and Diane E. Strode published which papers?» → `SELECT p.title FROM publication AS p JOIN authored_by AS ab ON p.pid = ab.pub JOIN person AS pe ON ab.person = pe.pid JOIN person_name AS pn ON pe.pid = pn.pid WHERE pn.name IN ('Susanne Strahringer', 'Diane E. Strode')` (|pred|=90 |gold|=93 ∩=89)


### Comparación entre configuraciones (mismas 354 entradas; McNemar exacto, añadido tras la corrida)

| A vs B | solo acierta la primera | solo acierta la segunda | p |
|---|---|---|---|
| solo/A vs agente2/A | 26 | 23 | 0.7754 |
| solo/B vs agente2/B | 24 | 53 | 0.0013 |
| solo/A vs solo/B | 43 | 23 | 0.0187 |
| agente2/A vs agente2/B | 29 | 41 | 0.1882 |
| solo/A vs agente2/B | 28 | 37 | 0.3211 |

Nota: las dos variantes de una pregunta no son independientes y se hicieron varias comparaciones sin corrección; los p son orientativos.

### Condiciones de la corrida

Aprobada por el dueño en el hilo del proyecto (n = 20, 4 configuraciones, L2). Lanzada en secuencia desde el worktree de las bases, sin cambios en `src/`, prompts ni parámetros; las huellas de código, modelo y bases (`congelar.py --bases`) son idénticas antes y después. Ninguna entrada quedó sin respuesta del LLM y no hubo que repetir ninguna.
