# DBLP-QuAD — Fase 1: notas

## Versión del dump (decisión: **dblp-2022-08-01.nt.gz**)
El paper cita 252.573.199 triples / 6.010.605 publicaciones / 2.941.316 personas, pero ese conteo **no identifica la versión del gold**:

| release | triples | publicaciones | personas | fidelidad (20 plantillas × 30) |
|---|---|---|---|---|
| 2022-01-01 | 248.282.938 | 5.913.990 | 2.894.580 | no probado |
| **2022-03-01** (cuadra con el paper, <0,1 %) | 252.492.173 | 6.008.680 | 2.940.543 | TC01 18/30, TP12 8/30, TC24 11/30, TC71 16/30, TP72 11/30, TC61 9/30; el gold tiene MÁS que el dump (dump demasiado viejo) |
| 2022-09-01 | — | — | — | exactas 22/30, 16, 20, 22, 16, 22 en esas 6; el resto 100 %; todos los desvíos son SQL ⊇ gold (dump demasiado nuevo) |
| **2022-08-01** | — (276,7 M líneas) | 6.230.646 | 3.048.732 | **600/600 exactas (20 plantillas, 30 c/u)** |
| 2022-12-01 | 344.302.015 | 6.420.868 | 3.123.832 | SQL ⊇ gold en 6 plantillas (30–57 %) |

Conclusión: el gold se calculó sobre un dump de ~agosto de 2022 (el conteo del paper corresponde a otra versión). Se interpoló entre 2022-03 y 2022-09 con la fracción de COUNT (mediana 0,97) y se confirmó con 2022-08. No existen los releases 2022-05, 2022-10, 2022-11, 2023-01.
Detalle por plantilla: `FIDELIDAD.md` (2022-08, versión final), `FIDELIDAD_2022-12.md`, `FIDELIDAD_2022-09.md`, `FIDELIDAD_2022-03.md`.

## Bases construidas (data/db_2022-08/, no versionadas)
dblp_raw.db 39 GB (tripletas filtradas, 139,5 M), dblp_A.db 3,9 GB, dblp_B.db 3,9 GB.
- A: publication 6.230.646 · person 3.048.732 · authored_by 19.564.741 · person_webpage 77.362
- B (Robledo): Article 6.230.646 · Author 3.048.732 · ArticleAuthor 19.564.741 · Affiliation 4.211.519 · journal 18.580
Tiempos (2022-08): carga streaming ~11,5 min + índices ~11 min, esquema A ~5 min, B ~4 min; descarga ~9 min.

## Hallazgos del dataset
- **NEGATION**: el SPARQL es `X FILTER NOT EXISTS { X }` (mismo patrón dentro y fuera) → el gold es falso en **1000/1000** (0 % verdaderas). No mide negación real: cualquier sistema que responda "no" acierta el 100 %. DOUBLE_NEGATION: 87 % verdaderas.
- **UNION TP61**: las dos ramas del UNION son idénticas (`{ rec authoredBy ?a } UNION { rec authoredBy ?a }`), pese a que la pregunta menciona dos publicaciones; el gold solo cubre la primera.
- **NOW()**: 530 consultas (5,3 %) usan `YEAR(NOW())`; el gold depende de la fecha de cálculo (agosto de 2022 por el dump).
- Predicados: las 10.000 preguntas usan solo los de DBLP-QuAD (authoredBy, publishedIn, yearOfPublication, primaryAffiliation, numberOfCreators, title, orcid, webpage, wikidata, bibtexType); 0 no soportados por el esquema A.
- En `test` casi ninguna plantilla llega a 20 instancias (95 plantillas, 2000 preguntas); la verificación agrupa train+valid+test.

## Cambios al esquema B (Fase 3)
Se añadieron a B las columnas/tablas que las preguntas necesitan y B no tenía: `Article.number_of_creators`, `Author.Wikidata`, tabla `AuthorWebpage(AuthorID, Webpage)`; `AuthorName` toma el primaryCreatorName (con sufijo de homónimo: `Wei Wang 0001`). Índices por título y nombre en A y B. `AuthorFullName` queda NULL (DBLP no lo distingue). Reconstruido con `build_sqlite.py --db-dir db_2022-08 --etapas b`.
