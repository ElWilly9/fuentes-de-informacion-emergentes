# Plan de acción: evaluar la rama SQL del agente con DBLP-QuAD

**Alcance confirmado por will (2026-12-01): solo la rama SQL.** RAG, híbrido, enrutamiento y Capa 5 quedan fuera de alcance (el dataset tampoco los permite).

Origen: sugerencia del profesor (arXiv 2303.13351; dataset en Hugging Face `awalesushil/DBLP-QuAD`; volcado del KG de DBLP en Zenodo, DOI 10.5281/zenodo.7643971). Este documento es un **plan**, no hay nada implementado.

## 1. Qué aporta y qué no (leer antes de invertir tiempo)

**Hechos del paper** (leídos del PDF): 10.000 pares pregunta–SPARQL, partición 7:1:2 (**test = 2.000**, 200 por tipo de consulta), 10 tipos de consulta (Single Fact, Multiple Facts, Boolean, Negation, Double Negation, Double Intent, Union, Count, Superlative/Comparative, Disambiguation), 2.350 preguntas temporales (~20 %), cada ejemplo con pregunta principal + paráfrasis. KG: 2.941.316 personas, 6.010.605 publicaciones, 252.573.199 triples, solo 11 predicados; venue y afiliación son **cadenas**, no entidades. Línea de referencia del paper: T5-base ajustado, F1 0,868 (con entidades ya enlazadas, supervisado).

**Lo que sí valida**: la ruta SQL del agente (Capa 1 + generación/validación/refinamiento) sobre metadatos bibliográficos de **otro dominio y otro corpus**, con 10 tipos de consulta bien definidos, y la sensibilidad a la redacción. Es un complemento natural de Spider/BIRD (ya hechos) porque es del dominio académico.

**Lo que no valida** (decirlo en la tesis, o el jurado lo dirá):
- DBLP-QuAD **no tiene abstracts, citas ni palabras clave** → no prueba RAG, híbrido, Capa 5 (redes/frentes/ARIMA) ni el enrutamiento. Solo la rama SQL.
- Es Text-to-SQL sobre datos sintéticos de plantilla (98 plantillas, preguntas generadas por máquina; el propio paper lo reconoce como limitación). Las plantillas se repiten, así que el desempeño por tipo refleja plantillas, no "lenguaje natural libre".
- La comparación con el T5 del paper **no es equivalente** (supervisado, entidades dadas, métrica sobre SPARQL ejecutado). Citarlo como contexto, no como rival. Antes de poner comparables externos (p. ej. participantes de Scholarly QALD sobre DBLP-QuAD) hay que buscarlos y verificarlos; no los doy por conocidos.

## 2. Decisiones de diseño (con recomendación)

| Tema | Recomendación | Por qué |
|---|---|---|
| Esquema de la BD | **Dos variantes**: (B) mapeada al esquema Robledo (`Article`, `Author`, `ArticleAuthor`, `Affiliation`, `journal`; `ismainarticle=1` en todas) como prueba principal, y (A) esquema nativo de DBLP como control | B prueba "nuestro agente" (Capa 1 incluida); A aísla el efecto del esquema. Misma lógica que Spider/BIRD (`solo` vs `agente2`) |
| Modos a correr | `solo` (zero-shot) y `agente2` (flujo SQL, reglas de dominio solo si existe tabla `article`) | Reutiliza `run_spider.py`/`run_bird.py`; en Spider y BIRD el flujo no siempre mejora al modelo solo, hay que medirlo |
| Métrica principal | Igualdad/F1 por **conjunto** entre las filas que devuelve el SQL ejecutado y el gold; la respuesta en texto es secundaria | La síntesis en español no se compara automáticamente de forma fiable; las filas sí |
| Gold | Ejecutar el SPARQL original en Oxigraph (o Virtuoso como el paper) sobre **la misma versión del dump** | Una versión actual de DBLP da respuestas distintas |
| Tamaño | `solo`: las 2.000 de test ×2 (barato, ~6 s). `agente2`: **500 estratificadas (50/tipo) ×2** | Ver costo (§4). Con 50 por tipo el IC 95 % es ±14 pts por tipo; ±4 pts global |
| Robustez | Par (original, paráfrasis) con McNemar y tasa de discordancia, **estratificada por si el literal cambia entre ambas** | Ver riesgo R5 |

## 3. Riesgos reales

- **R1. Tamaño del dump.** 252 M triples: el `.ttl/.nt` descomprimido son decenas de GB y la carga en Oxigraph tarda horas y necesita mucho disco. Mitigación: (a) comprobar espacio/RAM en el equipo de William antes de nada; (b) alternativa de **subgrafo**: tomar de las 2.000 consultas de test las personas/títulos/venues, y filtrar el dump en streaming por clausura a 2 saltos. Ojo: los *Disambiguation* ("autor de apellido X que publicó un paper sobre…") buscan por palabras del título en todo el grafo, y *Union/Count/Superlative* usan todas las publicaciones de la persona → el subgrafo debe incluir todas sus publicaciones, y se debe **validar que el gold del subgrafo = gold del grafo completo** en una muestra. Gate de integridad: tras cargar, los conteos deben coincidir con los del paper (2.941.316 / 6.010.605 / 252.573.199).
- **R2. Gold dependiente de la fecha.** ~23 % son temporales ("en los últimos cinco años…"). Si el SPARQL usa `NOW()`, el gold cambia con el día. Mitigación: congelar la fecha (la de generación del dataset, fines de 2022/inicios de 2023, por verificar en los metadatos) y reescribir `NOW()`; el SQL del agente también debe recibir esa fecha como "hoy" o los temporales fallarán por construcción. Decisión a validar con el profesor: ¿se reporta temporal por separado?
- **R3. Fidelidad de la conversión RDF → SQLite.** No hay que traducir SPARQL→SQL, pero sí garantizar que SQLite contiene lo que el SPARQL usa. Mitigación: tabla de cobertura de los 11 predicados vs columnas; descartar (y reportar el número) preguntas cuyos predicados no queden mapeados; **prueba de fidelidad**: traducir a mano a SQL 1–2 plantillas por tipo (~20) y verificar que dan el gold en ≥20 instancias cada una. Si falla, el error es del conversor, no del agente.
- **R4. Formato de respuesta no coincide.** El gold son URIs (`dblp.org/pid/...`), literales, booleanos y enteros; el agente devuelve nombres/títulos. Mitigación: conservar el `pid` como `AuthorID` en SQLite y mapear URI→nombre; el comparador acepta pid o nombre normalizado. **Homónimos** de DBLP (`Wei Wang 0001`) generan falsos errores si se compara por nombre: comparar por pid cuando la columna lo traiga. **Boolean/Negation/Double Negation** (SPARQL `ASK`): el SQL devolverá filas/conteos, no `true/false` → definir regla explícita (p. ej. no vacío = verdadero, o clasificar el "sí/no" de la respuesta final con regla fija) y documentarla antes de ver resultados. **Count**: comparar entero exacto.
- **R5. La paráfrasis mide dos cosas a la vez.** Según el paper, las dos preguntas muestrean plantilla y también **representaciones alternativas del literal de forma independiente** (nombre "Smith, J. William", venue corto vs largo, afiliación con o sin dirección). Una discordancia puede venir de la frase o del literal. Mitigación: calcular por par si el literal cambió y reportar sensibilidad separada.
- **R6. Venues y afiliaciones.** DBLP guarda ECIR; la pregunta puede decir "European Conference on Information Retrieval". El agente no conoce esa equivalencia salvo que la BD la tenga (el paper usó la lista CORE para generarlas). Es el mismo problema de formato de valores que ya tuvimos (`AGERT C.`, `AIP CONF PROC`). Mitigación: reportarlo como categoría de error propia y correr una ablación con una tabla de alias de venues (a partir de la lista CORE) vs sin ella. Sin esa ablación, el resultado mezclaría "SQL malo" con "falta de conocimiento".
- **R7. Reglas de dominio del prompt.** En Spider el `LIMIT 10` por defecto y los `CAST` de year/cited_by costaron EX (0,593 → 0,667 al restringirlas). En DBLP hay respuestas con >10 elementos (Union, Multiple Facts): un `LIMIT 10` baja el F1 artificialmente. Mitigación: modo `agente2`; perfilar el tamaño de los conjuntos gold; reportar F1 con y sin truncado.
- **R8. Conjuntos con ruido de generación del LLM.** glm4 entra a veces en bucles y Ollama ≥0,31 falla con 400 al pasar de 8.192 tokens. Ya hay resguardos (`OLLAMA_NUM_PREDICT`, presupuesto de contexto); el arnés debe registrar la excepción como fallo y seguir (igual que `run_spider.py`).
- **R9. Pocas muestras por celda.** Con 50/tipo no se distinguen diferencias <~15 pts por tipo. Es una limitación honesta: reportar intervalos (Wilson), no solo porcentajes; tampoco sacar conclusiones por tipo con una sola corrida (la temperatura 0,3 añade ruido).
- **R10. Esquema DBLP sin país ni citas.** Las preguntas de afiliación son de texto (`primaryAffiliation`), no de país; la tabla `Affiliation` del esquema Robledo se llena con ese texto y `Country` queda NULL. Esto ya es un desvío del esquema B; documentarlo.

## 4. Costo estimado (cómputo local con glm4:9b)

Referencias propias: `solo` ≈ 6 s/pregunta (Spider/BIRD); flujo del agente ≈ 46–93 s/pregunta (BIRD 46 s; plantillas 54–93 s).

| Corrida | Preguntas | Tiempo aprox. |
|---|---|---|
| `solo`, test completo ×2 | 4.000 | ~7 h |
| `agente2`, 500 ×2 | 1.000 | ~13–26 h |
| `agente2`, 1.000 ×2 (lo que sugiere el profesor) | 2.000 | ~26–52 h |
| Piloto (100 preguntas, ambos modos) | 200 | ~3–5 h |

No hay costo en dólares si todo es Ollama local. Si se usa un modelo en la nube, estimar con tokens medidos en el piloto. Mejora posible: para la métrica de filas no hace falta la síntesis ni la reflexión; correr una variante "solo flujo SQL hasta ejecutar" bajaría el tiempo por pregunta bastante (a medir en el piloto), y dejar el agente completo para una submuestra.

## 5. Fases (secuenciales, cada una con entregable y criterio de terminado)

**Fase 0 — Reconocimiento y decisiones (0,5 día)**
- Hacer: descargar el dataset de HF y el registro Zenodo; perfilar campos (tipo de consulta, temporal, `entities`, predicados, flag `template`), tamaños de conjuntos gold, qué literales cambian entre original y paráfrasis; confirmar **qué versión de dump** usa el dataset y si el HF incluye respuestas ya calculadas; revisar disco/RAM/Java del equipo de William; comprobar si `pyoxigraph` instala en su Python 3.14 o usar el binario.
- Entregable: `benchmark/externos/dblp_quad/PERFIL.md`.
- Terminado cuando: están decididos alcance (n, subgrafo vs dump completo), regla para temporales y regla para Boolean, y se las mostramos al profesor en una línea.

**Fase 1 — Grafo y respuestas de referencia (1,5–2 días + horas de carga)**
- Hacer: cargar dump (o subgrafo) en Oxigraph; congelar fecha; ejecutar el SPARQL de las 2.000 preguntas de test; guardar gold normalizado (conjunto de pids/literales, booleano o entero) en JSONL.
- Entregable: `gold_test.jsonl` + script `build_gold.py`.
- Terminado cuando: conteos del grafo = los del paper (o subgrafo validado contra el completo en ≥100 consultas), y toda consulta ejecuta sin error; se cuenta cuántas devuelven vacío (deberían ser ~0 por construcción del paper).

**Fase 2 — SQLite en los dos esquemas (1,5 días)**
- Hacer: conversión RDF→SQLite variante B (esquema Robledo) y A (nativo) con `pid` como clave de autor; tabla de alias de venues (opcional, para la ablación R6); tabla de cobertura de predicados.
- Entregable: `build_sqlite.py`, `dblp_B.db`, `dblp_A.db`, `COBERTURA.md`.
- Terminado cuando: pasa la **prueba de fidelidad** de R3 (plantillas traducidas a mano reproducen el gold) y se reporta el % de preguntas no representables.

**Fase 3 — Arnés de evaluación (1,5 días)**
- Hacer: `run_dblp_quad.py` calcado de `run_spider.py` (modos `solo`, `agente2`; reanudable por JSONL; excepciones como fallo; tiempos por pregunta, que es regla del proyecto), comparador por conjunto (exacto + F1) con reglas para Boolean/Count/homónimos, salida por tipo de consulta, temporal, tipo de entidad y nivel de generalización (I.I.D/compositional/zero-shot, si el campo está en el dataset).
- Entregable: script + tests unitarios del comparador (casos de borde: orden, duplicados, URIs vs nombres, `Wei Wang 0001`).
- Terminado cuando: el comparador da 100 % al alimentarlo con el SQL "dorado" de la prueba de fidelidad (si no, el comparador está mal) y 0 % con respuestas vacías.

**Fase 4 — Piloto y taxonomía de errores (1 día + 3–5 h de máquina)**
- Hacer: 100 preguntas (10/tipo) en ambos modos y ambos esquemas; revisar a mano ~40 fallos; fijar la taxonomía (valor/formato de literal, JOIN, agregación, truncado por `LIMIT`, temporal, columna inventada, bucle/contexto).
- Entregable: `PILOTO.md` con la taxonomía y el tiempo real por pregunta.
- Terminado cuando: se ve que el pipeline completo corre de extremo a extremo y la tasa de excepciones es <2 %. **Congelar** prompts, modelo y parámetros: no tocar el agente después de ver los resultados de test (en Spider hubo una versión "agente2" ajustada tras ver Spider dev; aquí hay que declarar qué se ajustó y con qué partición — usar `valid` para cualquier ajuste y `test` solo para reportar).

**Fase 5 — Corrida principal (1 día de trabajo; 13–26 h de máquina)**
- Hacer: `solo` en 2.000 ×2; `agente2` en 500 estratificadas ×2 (semilla 42, como en el resto del proyecto) sobre esquema B; esquema A en `solo` y en una submuestra de `agente2`.
- Entregable: JSONL de resultados + tiempos.
- Terminado cuando: ≥98 % de las filas tienen resultado o excepción registrada, y se puede reanudar sin duplicar.

**Fase 6 — Análisis (1,5 días)**
- Hacer: EX/F1 por tipo con IC de Wilson; `solo` vs `agente2`; robustez (aciertos en ambas, solo original, solo paráfrasis, ninguna; McNemar; separado por cambio de literal); ablaciones: con/sin Capa 1 (el paper arXiv:2606.29733 citado en CLAUDE.md dice que el schema linking por embeddings no ayuda) y con/sin alias de venues; latencia.
- Entregable: `RESULTADOS.md` en `benchmark/externos/dblp_quad/` + figura/tabla para la tesis.
- Terminado cuando: cada cifra de la tesis sale de un JSON reproducible (las cifras de Qwen de `../bibliometric-rag` no lo tienen y no se citan).

**Fase 7 — Escritura e integración (1 día)**
- Hacer: sección de evaluación externa (con las limitaciones de §1), actualizar `CLAUDE.md`, sumar a `benchmark/externos/NOTAS_PAPER_vu2026.md` lo que sirva para la comparación con Vu et al.
- Terminado cuando: el profesor revisa el borrador y aprueba el alcance declarado.

## 6. Esfuerzo total

~8–10 días de trabajo de una persona (≈2 semanas calendario) más 25–45 h de máquina. Lo más incierto es la Fase 1 (carga del dump y disco) y la Fase 2 (fidelidad); si la carga completa no es viable, el subgrafo con validación añade ~1 día.

## 7. Mejoras sobre la propuesta del profesor

1. **No tomar 500–1.000 al azar para el agente completo**: el tiempo se multiplica; usar `solo` con las 2.000 y el agente con 500 estratificadas, y ampliar solo si el piloto muestra latencias bajas.
2. **Comparar solo vs agente**, no solo medir el agente. En Spider/BIRD el flujo no siempre mejora al modelo; aquí también puede pasar y es un resultado.
3. **Reportar por nivel de generalización** (I.I.D 81 % / compositional 15 % / zero-shot 4 % en test); como no hay entrenamiento, es solo descriptivo, pero evita que el promedio oculte plantillas difíciles.
4. **Fuera de alcance (descartado)**: baseline de SPARQL directo sobre Oxigraph, RAG/híbrido/Capa 5 con este dataset. Para eso siguen valiendo el benchmark de agrovoltaicos y el de plantillas.
5. **Pregunta para el profesor**: confirmar que una evaluación solo de la rama SQL cubre su sugerencia.
