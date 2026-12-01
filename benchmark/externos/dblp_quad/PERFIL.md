# DBLP-QuAD — Perfil (Fase 0)

Generado por `fase0_perfil.py`. Los datos crudos están en `data/` (no versionado).

## Equipo
```json
{
  "disco_libre_GB": 184.7,
  "ram_GB": 63.7,
  "java": null,
  "pyoxigraph": "no disponible (ModuleNotFoundError)",
  "python": "3.14.10"
}
```

## Zenodo 7643971 (solo metadatos, sin descargar)
```json
{
  "titulo": "DBLP-QuAD",
  "fecha": "2023-01-20",
  "doi": "10.5281/zenodo.7643971",
  "archivos": [
    {
      "nombre": "DBLP-QuAD.zip",
      "bytes": 3643734,
      "md5": "md5:a83acacbdf215806e00f1ced0e175e7d"
    }
  ]
}
```

## Archivo `DBLP-QuAD\test\answers.json` — 2000 filas

Columnas: `id`, `answer.head.link`, `answer.head.vars`, `answer.results.distinct`, `answer.results.ordered`, `answer.results.bindings`, `answer.boolean`

- **campo_respuesta**: `"answer.head.link"`
- **respuestas_booleanas**: `600`

Ejemplo (primera fila):
```json
{
 "id": "Q0001",
 "answer.head.link": "[]",
 "answer.head.vars": "['answer']",
 "answer.results.distinct": "False",
 "answer.results.ordered": "True",
 "answer.results.bindings": "[{'answer': {'type': 'uri', 'value': 'https://www.wikidata.org/entity/Q55238282'}}]",
 "answer.boolean": "nan"
}
```

## Archivo `DBLP-QuAD\test\questions.json` — 2000 filas

Columnas: `id`, `query_type`, `template_id`, `entities`, `relations`, `temporal`, `held_out`, `question.string`, `paraphrased_question.string`, `query.sparql`

- **por_tipo**: `{"SINGLE_FACT": 200, "MULTI_FACT": 200, "DOUBLE_INTENT": 200, "BOOLEAN": 200, "NEGATION": 200, "DOUBLE_NEGATION": 200, "UNION": 200, "DISAMBIGUATION": 200, "COUNT": 200, "SUPERLATIVE+COMPARATIVE": 200}`
- **temporales**: `456`
- **campo_respuesta**: `null`
- **campo_sparql**: `"query.sparql"`
- **ask**: `600`
- **select**: `1400`
- **usa_now**: `96`
- **usa_year_now**: `96`
- **con_count**: `291`
- **con_order_limit**: `112`
- **con_filter_not_exists**: `502`
- **con_union**: `200`
- **largo_sparql_medio**: `250.4`
- **predicados**: `{"authoredBy": 1552, "publishedIn": 666, "yearOfPublication": 595, "primaryAffiliation": 127, "numberOfCreators": 90, "title": 81, "xsd:integer": 46, "orcid": 37, "webpage": 25, "bibtexType": 13, "wikidata": 7}`

Ejemplo (primera fila):
```json
{
 "id": "Q0001",
 "query_type": "SINGLE_FACT",
 "template_id": "TC04",
 "entities": "['<https://dblp.org/pid/95/2265>']",
 "relations": "['<https://dblp.org/rdf/schema#wikidata>']",
 "temporal": "False",
 "held_out": "False",
 "question.string": "Show the Wikidata ID of the person Robert Schober.",
 "paraphrased_question.string": "What is the Wikidata identifier of the author Robert S.?",
 "query.sparql": "SELECT DISTINCT ?answer WHERE { <https://dblp.org/pid/95/2265> <https://dblp.org/rdf/schema#wikidata> ?answer }"
}
```

## Archivo `DBLP-QuAD\train\answers.json` — 7000 filas

Columnas: `id`, `answer.head.link`, `answer.head.vars`, `answer.results.distinct`, `answer.results.ordered`, `answer.results.bindings`, `answer.boolean`

- **campo_respuesta**: `"answer.head.link"`
- **respuestas_booleanas**: `2100`

Ejemplo (primera fila):
```json
{
 "id": "Q0001",
 "answer.head.link": "[]",
 "answer.head.vars": "['answer']",
 "answer.results.distinct": "False",
 "answer.results.ordered": "True",
 "answer.results.bindings": "[{'answer': {'type': 'uri', 'value': 'https://dblp.org/rec/journals/frai/HartYHLNMD20'}}, {'answer': {'type': 'uri', 'value': 'https://dblp.org/rec/journals/frai/MuhammadHNFJLD19'}}, {'answer': {'type': 'uri', 'value': 'https://dblp.org/rec/journals/fdata/HartNMLHD19'}}, {'answer': {'type': 'uri', '",
 "answer.boolean": "nan"
}
```

## Archivo `DBLP-QuAD\train\questions.json` — 7000 filas

Columnas: `id`, `query_type`, `template_id`, `entities`, `relations`, `temporal`, `held_out`, `question.string`, `paraphrased_question.string`, `query.sparql`

- **por_tipo**: `{"SINGLE_FACT": 700, "MULTI_FACT": 700, "DOUBLE_INTENT": 700, "BOOLEAN": 700, "NEGATION": 700, "DOUBLE_NEGATION": 700, "UNION": 700, "DISAMBIGUATION": 700, "COUNT": 700, "SUPERLATIVE+COMPARATIVE": 700}`
- **temporales**: `1663`
- **campo_respuesta**: `null`
- **campo_sparql**: `"query.sparql"`
- **ask**: `2100`
- **select**: `4900`
- **usa_now**: `391`
- **usa_year_now**: `391`
- **con_count**: `1033`
- **con_order_limit**: `333`
- **con_filter_not_exists**: `1926`
- **con_union**: `700`
- **largo_sparql_medio**: `249.1`
- **predicados**: `{"authoredBy": 5609, "publishedIn": 2327, "yearOfPublication": 2139, "primaryAffiliation": 511, "title": 341, "numberOfCreators": 231, "xsd:integer": 227, "webpage": 68, "wikidata": 37}`

Ejemplo (primera fila):
```json
{
 "id": "Q0001",
 "query_type": "SINGLE_FACT",
 "template_id": "TC01",
 "entities": "['<https://dblp.org/pid/211/3355>']",
 "relations": "['<https://dblp.org/rdf/schema#authoredBy>']",
 "temporal": "False",
 "held_out": "False",
 "question.string": "What are the papers written by the person Wazir Muhammad?",
 "paraphrased_question.string": "Which papers did the author Wazir Muhammad write?",
 "query.sparql": "SELECT DISTINCT ?answer WHERE { ?answer <https://dblp.org/rdf/schema#authoredBy> <https://dblp.org/pid/211/3355> }"
}
```

## Archivo `DBLP-QuAD\valid\answers.json` — 1000 filas

Columnas: `id`, `answer.head.link`, `answer.head.vars`, `answer.results.distinct`, `answer.results.ordered`, `answer.results.bindings`, `answer.boolean`

- **campo_respuesta**: `"answer.head.link"`
- **respuestas_booleanas**: `300`

Ejemplo (primera fila):
```json
{
 "id": "Q0001",
 "answer.head.link": "[]",
 "answer.head.vars": "['answer']",
 "answer.results.distinct": "False",
 "answer.results.ordered": "True",
 "answer.results.bindings": "[{'answer': {'type': 'literal', 'value': 'Google'}}]",
 "answer.boolean": "nan"
}
```

## Archivo `DBLP-QuAD\valid\questions.json` — 1000 filas

Columnas: `id`, `query_type`, `template_id`, `entities`, `relations`, `temporal`, `held_out`, `question.string`, `paraphrased_question.string`, `query.sparql`

- **por_tipo**: `{"SINGLE_FACT": 100, "MULTI_FACT": 100, "DOUBLE_INTENT": 100, "BOOLEAN": 100, "NEGATION": 100, "DOUBLE_NEGATION": 100, "UNION": 100, "DISAMBIGUATION": 100, "COUNT": 100, "SUPERLATIVE+COMPARATIVE": 100}`
- **temporales**: `231`
- **campo_respuesta**: `null`
- **campo_sparql**: `"query.sparql"`
- **ask**: `300`
- **select**: `700`
- **usa_now**: `43`
- **usa_year_now**: `43`
- **con_count**: `151`
- **con_order_limit**: `59`
- **con_filter_not_exists**: `259`
- **con_union**: `100`
- **largo_sparql_medio**: `249.9`
- **predicados**: `{"authoredBy": 787, "publishedIn": 320, "yearOfPublication": 290, "primaryAffiliation": 81, "title": 40, "numberOfCreators": 34, "orcid": 21, "xsd:integer": 20, "webpage": 7, "bibtexType": 5, "wikidata": 3}`

Ejemplo (primera fila):
```json
{
 "id": "Q0001",
 "query_type": "SINGLE_FACT",
 "template_id": "TC02",
 "entities": "['<https://dblp.org/pid/50/671-33>']",
 "relations": "['<https://dblp.org/rdf/schema#primaryAffiliation>']",
 "temporal": "False",
 "held_out": "False",
 "question.string": "What is the primary affiliation of Zhang, Yu?",
 "paraphrased_question.string": "The author Yu Zhang is primarily affiliated to which institution?",
 "query.sparql": "SELECT DISTINCT ?answer WHERE { <https://dblp.org/pid/50/671-33> <https://dblp.org/rdf/schema#primaryAffiliation> ?answer }"
}
```
