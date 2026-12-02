"""
run_dblp_quad.py — Text-to-SQL sobre DBLP-QuAD (solo rama SQL), calcado de spider/run_spider.py y bird/run_bird.py
==================================================================================================================
DBLP-QuAD (Banerjee et al., 2023): 10.000 preguntas en inglés (original + paráfrasis) sobre el grafo DBLP, con SPARQL y
respuesta gold. Aquí el grafo está cargado en SQLite (dump dblp-2022-08-01, el que reproduce el gold; ver FASE1_RESULTADOS.md):
  --schema B  esquema tipo Robledo (Article, Author, ArticleAuthor, Affiliation, AuthorWebpage, journal)   [por defecto]
  --schema A  esquema nativo DBLP (publication, person, authored_by, person_name, person_webpage)

Modos (como en Spider/BIRD):
  - `solo`:    prompt zero-shot en inglés (CREATE TABLE + pregunta → SQL), un intento.
  - `agente2`: el flujo SQL del agente de src/layer2_agent (generate → execute → refine → synthesize → reflect) con el
               esquema completo en el SchemaContext (sin Capa 1). Las reglas de dominio bibliométricas solo se añaden
               si hay tabla `article` (esquema B).
La fecha de "hoy" se fija en 2022-08-01 (la del dump del que sale el gold) y se inyecta en la pregunta SOLO si su texto es temporal.
Cada pregunta del muestreo se corre como DOS entradas: original y parafraseada.

    python benchmark/externos/dblp_quad/run_dblp_quad.py --mode solo --n 10          # 10 por tipo (×10 tipos ×2 variantes)
    python benchmark/externos/dblp_quad/run_dblp_quad.py --mode agente2 --schema A --n 10
    python benchmark/externos/dblp_quad/run_dblp_quad.py --report --mode solo --schema B --n 10
Reanudable: cada entrada se guarda con append+flush+fsync en results/<modo>_<esquema>_<modelo>_<partición>.jsonl (la clave es
id de pregunta + variante); al reiniciar se saltan las ya hechas. Una excepción cuenta como fallo y no detiene la corrida.
Las preguntas NEGATION (gold falso en 1000/1000) se reportan aparte y se excluyen del promedio global (se publican ambos).
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import random
import re
import sqlite3
import sys
import time
import types
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from comparador import SqliteResolver, comparar, norm_text, parse_gold  # noqa: E402

DATA = HERE / "data"
DATASET = DATA / "hf" / "DBLP-QuAD"
RESULTS = HERE / "results"
OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
NUM_PREDICT = int(os.getenv("OLLAMA_NUM_PREDICT", "2048"))   # el mismo tope que usa el agente
QUERY_TIMEOUT_S = 60
HOY = "2022-08-01"          # fecha de cálculo del gold (dump dblp-2022-08-01): se inyecta en el prompt

if os.getenv("NO_THINK") == "1":   # modelos que razonan (qwen3) sin razonamiento, como en Spider/BIRD
    from langchain_ollama import ChatOllama as _ChatOllama
    _ChatOllama.model_fields["reasoning"].default = False
    _ChatOllama.model_rebuild(force=True)

SOLO_SYSTEM = ("You are an expert in SQLite. Write a single SQLite query that answers the question. "
               "Reply with the SQL only, without explanation or markdown.")
SOLO_USER = "{schema}\n\n{fecha}{pistas}-- Question: {question}\n-- SQL:"
PISTAS_SOLO = "-- Hints (exact author names found in the database for the names mentioned in the question):\n{lineas}\n"
FECHA_SOLO = "-- Today's date is {hoy}. For 'last N years' use year > {anio} - N.\n"
FECHA_AGENTE = "\n(Fecha de hoy: {hoy}. Para 'últimos N años' usa year > {anio} - N.)"
# La fecha solo se inyecta si el TEXTO de la pregunta es temporal ("in the last 5 years"...). La regex separa exactamente las
# preguntas con NOW() (43/43 en valid, 96/96 en test, 0 falsos positivos) y no usa el gold. Inyectarla siempre hacía que el
# modelo añadiera filtros de año a preguntas que no los pedían (piloto v1, results/v1_fecha_siempre).
TEMPORAL = re.compile(r"\b(last|past|recent|recently|latest|previous)\b[^?.]*\b(year|years|decade|months?)\b|\b(in|within) the (last|past)\b", re.I)

FKS = {
    "B": ["ArticleAuthor.SR -> Article.SR", "ArticleAuthor.AuthorID -> Author.AuthorID",
          "Affiliation.SR -> Article.SR", "Affiliation.AuthorID -> Author.AuthorID",
          "AuthorWebpage.AuthorID -> Author.AuthorID", "Article.source_title -> journal.source_title"],
    "A": ["authored_by.pub -> publication.pid", "authored_by.person -> person.pid",
          "person_name.pid -> person.pid", "person_webpage.pid -> person.pid"],
}
TABLAS = {"B": ["Article", "Author", "AuthorWebpage", "ArticleAuthor", "Affiliation", "journal"],
          "A": ["publication", "person", "authored_by", "person_name", "person_webpage"]}


# ── datos ────────────────────────────────────────────────────────────────────

def db_path(schema: str, db_dir: str) -> str:
    return str(DATA / db_dir / f"dblp_{schema}.db")


def load_sample(n: int, seed: int, split: str = "test") -> list[dict]:
    qs = json.loads((DATASET / split / "questions.json").read_text(encoding="utf-8"))["questions"]
    ans = {a["id"]: a for a in json.loads((DATASET / split / "answers.json").read_text(encoding="utf-8"))["answers"]}
    por_tipo = collections.defaultdict(list)
    for q in sorted(qs, key=lambda x: x["id"]):
        por_tipo[q["query_type"]].append(q)
    rng = random.Random(seed)
    out = []
    for t in sorted(por_tipo):
        for q in rng.sample(por_tipo[t], min(n, len(por_tipo[t]))):
            q["answer"] = ans[q["id"]]
            out.append(q)
    return out


def create_statements(conn) -> str:
    rows = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL").fetchall()
    return "\n\n".join(r[0].strip() + ";" for r in rows)


def pseudo_tables(schema: str, conn) -> dict:
    """Esquema completo en el formato (tables.json de Spider) que espera run_spider.schema_context."""
    tabs = TABLAS[schema]
    cols, fks = [(-1, "*")], []
    for i, t in enumerate(tabs):
        cols += [(i, r[1]) for r in conn.execute(f'PRAGMA table_info("{t}")')]
    def idx(t, c):
        return next(k for k, (ti, cn) in enumerate(cols) if ti >= 0 and tabs[ti].lower() == t.lower() and cn.lower() == c.lower())
    for fk in FKS[schema]:
        a, b = [x.strip() for x in fk.split("->")]
        fks.append((idx(*a.split(".")), idx(*b.split("."))))
    return {"db_id": "dblp", "table_names_original": tabs, "column_names_original": cols, "foreign_keys": fks}


def one_line(sql: str) -> str:
    return re.sub(r"\s+", " ", sql or "").strip().rstrip(";").strip() or "SELECT"


# ── ejecución con tiempo máximo ──────────────────────────────────────────────

def ejecutar(db: str, sql: str, schema: str):
    """(filas, error). Lectura, con tope de QUERY_TIMEOUT_S. Crea las vistas de alcance del agente si hay tabla Article."""
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    deadline = time.time() + QUERY_TIMEOUT_S
    conn.set_progress_handler(lambda: int(time.time() > deadline), 20000)
    try:
        if schema == "B":
            from src.layer2_agent.sql_validator import SCOPE_VIEWS
            for name, body in SCOPE_VIEWS.items():
                conn.execute(f"CREATE TEMP VIEW IF NOT EXISTS {name} AS {body}")
        cur = conn.execute(sql)
        return [tuple(r) for r in cur.fetchmany(200000)], None
    except Exception as e:  # noqa: BLE001
        return [], f"{type(e).__name__}: {str(e)[:200]}"
    finally:
        conn.close()


def parchear_agente(db: str):
    """El agente ejecuta sin tiempo máximo: aquí se le pone el mismo (60 s) sin tocar src/."""
    from src.layer2_agent import sql_validator
    real = sqlite3

    def connect(*a, **k):
        c = real.connect(*a, **k)
        deadline = [time.time() + QUERY_TIMEOUT_S]
        c.set_progress_handler(lambda: int(time.time() > deadline[0]), 20000)
        return c
    shim = types.SimpleNamespace(**{k: getattr(real, k) for k in dir(real) if not k.startswith("__")})
    shim.connect = connect
    sql_validator.sqlite3 = shim


# ── predicción ───────────────────────────────────────────────────────────────

NL = chr(10)


def predict_solo(question: str, conn, llm, pistas=None) -> dict:
    from src.layer2_agent.sql_generator import extract_sql_from_response
    anio = HOY[:4]
    fecha = FECHA_SOLO.format(hoy=HOY, anio=anio) if TEMPORAL.search(question) else ""
    response = llm.invoke([
        {"role": "system", "content": SOLO_SYSTEM},
        {"role": "user", "content": SOLO_USER.format(schema=create_statements(conn), question=question, fecha=fecha,
                                                     pistas=PISTAS_SOLO.format(lineas=NL.join("-- " + p for p in pistas)) if pistas else "")},
    ]).content
    return {"pred": one_line(extract_sql_from_response(response)), "llm_calls": 1}


def predict_agente(question: str, db: str, tabla: dict, pistas=None) -> dict:
    sys.path.insert(0, str(HERE.parent / "spider"))
    import run_spider
    if not hasattr(run_spider, "_schema_context_orig"):
        run_spider._schema_context_orig = run_spider.schema_context

    def con_pistas(q, t):   # el agente lee SchemaContext.value_hints (como con author_hints en el corpus de Robledo)
        ctx = run_spider._schema_context_orig(q, t)
        ctx.value_hints = list(pistas or [])
        return ctx
    run_spider.schema_context = con_pistas
    run_spider.db_path = lambda _id: db      # los tipos de columna se leen de esta BD
    return run_spider.predict_agente({"question": question + (FECHA_AGENTE.format(hoy=HOY, anio=HOY[:4]) if TEMPORAL.search(question) else ""), "db_id": "dblp"}, tabla)


# ── literal cambiado entre original y paráfrasis ─────────────────────────────

def literal_cambiado(q: dict, resolver) -> bool:
    """¿Alguna entidad (nombre de persona, título, venue) aparece en una versión de la pregunta y no en la otra?"""
    sp = q["query"]["sparql"]
    grupos = []
    for kind, ident in re.findall(r"<https://dblp\.org/(pid|rec)/([^>]+)>", sp):
        grupos.append({norm_text(a) for a in resolver.aliases(kind, ident)})
    for lit in re.findall(r"'((?:[^'\\]|\\.)*)'", sp):
        grupos.append({norm_text(lit)})
    a, b = norm_text(q["question"]["string"]), norm_text(q["paraphrased_question"]["string"])
    pres = lambda txt: [any(x and x in txt for x in g) for g in grupos]
    return pres(a) != pres(b)


# ── corrida ──────────────────────────────────────────────────────────────────

def tag(mode, schema, model, split="test", nivel="L0"):
    """L0 = BD original, sin pistas (nombre de archivo sin sufijo, como en el piloto de la Fase 4)."""
    return f"{mode}_{schema}_{model.replace(':', '-')}_{split}" + ("" if nivel == "L0" else f"_{nivel}")


def cargar_hechas(path: Path) -> dict:
    done = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                done[(r["id"], r["variante"])] = r
            except json.JSONDecodeError:   # línea a medias por un apagón: se repite esa entrada
                pass
    return done


def run(a) -> None:
    from langchain_ollama import ChatOllama
    a.db_dir = a.db_dir or ("db_2022-08" if a.nivel == "L0" else "db_2022-08_L1")
    db = db_path(a.schema, a.db_dir)
    hints = None
    if a.nivel in ("L2", "L2R"):
        from dblp_hints import Hints
        hints = Hints(a.schema, DATA / a.db_dir)
    ro = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    resolver = SqliteResolver(ro, a.schema)
    sample = load_sample(a.n, a.seed, a.split)
    RESULTS.mkdir(exist_ok=True)
    out_path = RESULTS / f"{tag(a.mode, a.schema, a.model, a.split, a.nivel)}.jsonl"
    done = cargar_hechas(out_path)
    variantes = a.variantes.split(",")
    llm = ChatOllama(base_url=OLLAMA_URL, model=a.model, temperature=0.0, num_predict=NUM_PREDICT)
    tabla = pseudo_tables(a.schema, ro) if a.mode == "agente2" else None
    if a.mode == "agente2":
        parchear_agente(db)
    total = len(sample) * len(variantes)
    ok_acum = 0
    for q in sample:
        cambio = literal_cambiado(q, resolver)
        for var in variantes:
            if (q["id"], var) in done:
                continue
            texto = q["question"]["string"] if var == "orig" else q["paraphrased_question"]["string"]
            t0 = time.time()
            reescrita = None
            pistas = hints.pistas(texto, "en" if a.mode == "solo" else "es") if hints and a.nivel == "L2" else None
            texto_modelo = texto
            if a.nivel == "L2R":   # L2R = L1 + la mención del autor se sustituye por su nombre exacto en la BD (sin pistas aparte)
                texto_modelo, reescrita = hints.reescribir(texto)
            try:
                out = (predict_solo(texto_modelo, ro, llm, pistas) if a.mode == "solo" else predict_agente(texto_modelo, db, tabla, pistas))
            except Exception as e:  # noqa: BLE001 — p. ej. prompt > num_ctx: es un fallo, no detiene la corrida
                out = {"pred": "SELECT", "error": f"{type(e).__name__}: {str(e)[:300]}", "llm_calls": None}
            gen_s = time.time() - t0
            filas, err_exec = ejecutar(db, out["pred"], a.schema)
            res = comparar(filas, parse_gold(q["answer"], q["query"]["sparql"]), resolver, q["query"]["sparql"])
            rec = {"id": q["id"], "variante": var, "query_type": q["query_type"], "template_id": q["template_id"],
                   "temporal": str(q["temporal"]).lower() == "true", "held_out": str(q["held_out"]).lower() == "true",
                   "literal_cambiado": cambio, "question": texto, "pred": out["pred"], "n_filas": len(filas),
                   "filas_muestra": [list(map(str, f)) for f in filas[:5]], "ex": int(res.ex), "f1": round(res.f1, 4),
                   "detalle": res.detalle, "error": out.get("error") or err_exec, "llm_calls": out.get("llm_calls"),
                   "latency_s": round(time.time() - t0, 2), "gen_s": round(gen_s, 2),
                   "mode": a.mode, "schema": a.schema, "model": a.model, "hoy": HOY, "nivel": a.nivel, "pistas": pistas or [], "reescrita": reescrita or []}
            done[(q["id"], var)] = rec
            with out_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                os.fsync(f.fileno())
            ok_acum = sum(r["ex"] for r in done.values())
            print(f"[{len(done)}/{total}] {q['id']}/{var} {q['query_type']} EX {rec['ex']} F1 {rec['f1']} "
                  f"(acum. {ok_acum / len(done):.3f}) {rec['latency_s']}s | {out['pred'][:80]}", flush=True)
    report(a)


# ── reporte ──────────────────────────────────────────────────────────────────

def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def mcnemar_p(b: int, c: int) -> float:
    """Prueba exacta (binomial, dos colas) sobre los discordantes."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def fila(nombre, recs):
    if not recs:
        return f"| {nombre} | 0 | - | - | - |"
    k = sum(r["ex"] for r in recs)
    lo, hi = wilson(k, len(recs))
    f1 = sum(r["f1"] for r in recs) / len(recs)
    return f"| {nombre} | {len(recs)} | {k / len(recs):.3f} [{lo:.3f}, {hi:.3f}] | {f1:.3f} | {sum(r['latency_s'] for r in recs) / len(recs):.1f} |"


def tabla(titulo, grupos):
    L = [f"### {titulo}", "", "| grupo | n | EX [IC95 Wilson] | F1 | lat. (s) |", "|---|---|---|---|---|"]
    L += [fila(n, r) for n, r in grupos]
    return L + [""]


def robustez(recs, titulo):
    por = collections.defaultdict(dict)
    for r in recs:
        por[r["id"]][r["variante"]] = r
    pares = [(d["orig"], d["para"]) for d in por.values() if "orig" in d and "para" in d]
    if not pares:
        return []
    def cuenta(ps):
        ambas = sum(o["ex"] and p["ex"] for o, p in ps)
        solo_o = sum(o["ex"] and not p["ex"] for o, p in ps)
        solo_p = sum(p["ex"] and not o["ex"] for o, p in ps)
        ninguna = sum(not o["ex"] and not p["ex"] for o, p in ps)
        return ambas, solo_o, solo_p, ninguna
    L = [f"### Robustez a la paráfrasis — {titulo}", "",
         "| subconjunto | n pares | ambas | solo original | solo paráfrasis | ninguna | discordancia | McNemar p |", "|---|---|---|---|---|---|---|---|"]
    for nombre, ps in (("todas", pares),
                       ("literal igual", [(o, p) for o, p in pares if not o["literal_cambiado"]]),
                       ("literal cambiado", [(o, p) for o, p in pares if o["literal_cambiado"]])):
        if not ps:
            L.append(f"| {nombre} | 0 | - | - | - | - | - | - |")
            continue
        am, so, sp, ni = cuenta(ps)
        L.append(f"| {nombre} | {len(ps)} | {am} | {so} | {sp} | {ni} | {(so + sp) / len(ps):.3f} | {mcnemar_p(so, sp):.3f} |")
    return L + [""]


def report(a) -> None:
    path = RESULTS / f"{tag(a.mode, a.schema, a.model, a.split, a.nivel)}.jsonl"
    recs = list(cargar_hechas(path).values())
    if not recs:
        print("sin resultados en", path)
        return
    sin_neg = [r for r in recs if r["query_type"] != "NEGATION"]
    neg = [r for r in recs if r["query_type"] == "NEGATION"]
    L = [f"# DBLP-QuAD — {a.mode} / esquema {a.schema} / nivel {a.nivel} / {a.model} ({datetime.now():%Y-%m-%d %H:%M})", "",
         f"Entradas: {len(recs)} (original + paráfrasis) · fecha 'hoy' = {HOY} · errores: {sum(bool(r['error']) for r in recs)} · "
         f"tiempo total {sum(r['latency_s'] for r in recs) / 60:.0f} min", ""]
    L += tabla("Global", [("TODAS", recs), ("SIN NEGATION (promedio recomendado)", sin_neg), ("NEGATION (aparte, gold falso en 1000/1000)", neg)])
    tipos = sorted({r["query_type"] for r in recs})
    L += tabla("Por tipo de consulta", [(t, [r for r in recs if r["query_type"] == t]) for t in tipos])
    L += tabla("Temporal / no temporal (sin NEGATION)", [("temporal", [r for r in sin_neg if r["temporal"]]),
                                                         ("no temporal", [r for r in sin_neg if not r["temporal"]])])
    L += tabla("Tipo de entidad (sin NEGATION): TC = centrada en autor, TP = centrada en publicación",
               [("TC", [r for r in sin_neg if r["template_id"].startswith("TC")]), ("TP", [r for r in sin_neg if r["template_id"].startswith("TP")])])
    L += tabla("Nivel (campo held_out): False = plantillas vistas en entrenamiento (I.I.D.), True = plantillas retenidas (zero-shot)",
               [("held_out=False", [r for r in sin_neg if not r["held_out"]]), ("held_out=True", [r for r in sin_neg if r["held_out"]])])
    L += tabla("Variante", [("original", [r for r in sin_neg if r["variante"] == "orig"]), ("parafraseada", [r for r in sin_neg if r["variante"] == "para"])])
    L += robustez(sin_neg, "sin NEGATION")
    text = "\n".join(L)
    (RESULTS / f"reporte_{tag(a.mode, a.schema, a.model, a.split, a.nivel)}.md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("solo", "agente2"), default="solo")
    p.add_argument("--schema", choices=("A", "B"), default="B")
    p.add_argument("--n", type=int, default=10, help="preguntas por tipo de consulta (10 tipos)")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--split", default="test")
    p.add_argument("--variantes", default="orig,para")
    p.add_argument("--db-dir", default=None, help="por defecto db_2022-08 (L0) o db_2022-08_L1 (L1/L2)")
    p.add_argument("--nivel", choices=("L0", "L1", "L2", "L2R"), default="L0",
                   help="L0 = BD original; L1 = + arreglos de datos (build_l1.py); L2 = L1 + pistas de autores (dblp_hints.py)")
    p.add_argument("--model", default=os.getenv("OLLAMA_MODEL", "glm4:9b"))
    p.add_argument("--report", action="store_true")
    a = p.parse_args()
    report(a) if a.report else run(a)
