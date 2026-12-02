"""Fase 4 — ¿qué fallos del piloto se arreglarían con un cambio mecánico del SQL generado? (evidencia para PILOTO.md)
Variantes: a) AuthorFullName→AuthorName (la columna está siempre NULL en B), b) quitar LIMIT n, c) a+b.
Uso: python contrafactual_piloto.py MODO ESQUEMA [--split valid]"""
import argparse
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from comparador import SqliteResolver, comparar, parse_gold  # noqa: E402
import run_dblp_quad as R  # noqa: E402

VARS = {
    "a_AuthorFullName->AuthorName": lambda s: re.sub(r"AuthorFullName", "AuthorName", s),
    "b_sin_LIMIT": lambda s: re.sub(r"\s+LIMIT\s+\d+\s*$", "", s, flags=re.I),
    "c_a+b": lambda s: re.sub(r"\s+LIMIT\s+\d+\s*$", "", re.sub(r"AuthorFullName", "AuthorName", s), flags=re.I),
}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode"); p.add_argument("schema")
    p.add_argument("--split", default="valid"); p.add_argument("--model", default="glm4:9b")
    a = p.parse_args()
    db = R.db_path(a.schema, "db_2022-08")
    ro = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    res = SqliteResolver(ro, a.schema)
    gold = {q["id"]: q for q in R.load_sample(100, 42, a.split)}
    recs = [r for r in R.cargar_hechas(R.RESULTS / f"{R.tag(a.mode, a.schema, a.model, a.split)}.jsonl").values()
            if not r["ex"] and r["query_type"] != "NEGATION"]
    R.QUERY_TIMEOUT_S = 20
    gan = {k: [] for k in VARS}
    for r in recs:
        for k, f in VARS.items():
            sql = f(r["pred"])
            if sql == r["pred"]:
                continue
            filas, err = R.ejecutar(db, sql, a.schema)
            q = gold[r["id"]]
            if not err and comparar(filas, parse_gold(q["answer"], q["query"]["sparql"]), res, q["query"]["sparql"]).ex:
                gan[k].append(r["id"] + "/" + r["variante"])
    print(f"{a.mode}/{a.schema}: {len(recs)} fallos (sin NEGATION)")
    for k, v in gan.items():
        print(f"  {k}: +{len(v)} aciertos  {v[:8]}")
