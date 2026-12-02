"""Fase 4 — clasificación de fallos del piloto (valid). Uso: python analizar_piloto.py MODO ESQUEMA [--revisar N]
Clasifica con reglas (primera que aplique) y vuelca N fallos al azar con su gold para revisión manual."""
import argparse
import collections
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_dblp_quad import cargar_hechas, load_sample, tag, RESULTS  # noqa: E402


def categoria(r):
    e = (r["error"] or "")
    sql = r["pred"]
    if "interrupted" in e or e.startswith(("ReadTimeout", "ResponseError", "ConnectError")) or "exceed_context" in e:
        return "bucle/contexto/timeout"
    if re.search(r"no such (table|column)", e):
        return "columna o tabla inventada"
    if e:
        return "SQL inválido (sintaxis/ambigüedad)"
    if r["temporal"] and re.search(r"\b(year|NOW|date)\b", sql, re.I):
        return "temporal/fecha"
    m = re.search(r"LIMIT\s+(\d+)", sql, re.I)
    if m and r["n_filas"] >= int(m.group(1)) and r["f1"] > 0:
        return "truncado por LIMIT"
    if r["n_filas"] == 0:
        return "formato de valor/literal (0 filas)"
    if r["query_type"] in ("COUNT", "SUPERLATIVE+COMPARATIVE") and re.search(r"COUNT|AVG|MIN|MAX|SUM", sql, re.I):
        return "agregación"
    if r["f1"] >= 0.9:
        return "posible comparador estricto"
    return "JOIN o tabla equivocada / respuesta distinta"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode")
    p.add_argument("schema")
    p.add_argument("--split", default="valid")
    p.add_argument("--revisar", type=int, default=0)
    p.add_argument("--model", default="glm4:9b")
    a = p.parse_args()
    recs = list(cargar_hechas(RESULTS / f"{tag(a.mode, a.schema, a.model, a.split)}.jsonl").values())
    fall = [r for r in recs if not r["ex"] and r["query_type"] != "NEGATION"]
    cats = collections.defaultdict(list)
    for r in fall:
        cats[categoria(r)].append(r)
    print(f"{a.mode}/{a.schema}: {len(recs)} entradas, {len(fall)} fallos (sin NEGATION)")
    for k, v in sorted(cats.items(), key=lambda kv: -len(kv[1])):
        print(f"  {len(v):4d}  {k}")
    exc = sum(1 for r in recs if r["error"] and not re.search(r"no such|syntax|ambiguous|interrupted|near |incomplete|misuse|unrecognized|wrong number|not an error", r["error"], re.I))
    print("excepciones del arnés/LLM (no SQL):", exc, f"= {100*exc/len(recs):.1f} %")
    if a.revisar:
        gold = {q["id"]: q for q in load_sample(100, 42, a.split)}
        random.seed(1)
        for r in random.sample(fall, min(a.revisar, len(fall))):
            q = gold[r["id"]]
            g = [", ".join(t) for t in __import__("comparador").parse_gold(q["answer"], q["query"]["sparql"]).raw[:4]] \
                if "boolean" not in q["answer"]["answer"] else [str(q["answer"]["answer"]["boolean"])]
            print("\n---", r["id"], r["variante"], r["query_type"], categoria(r), f"F1={r['f1']}")
            print("Q:", r["question"][:200]); print("SQL:", r["pred"][:300]); print("filas:", r["n_filas"], r["filas_muestra"][:3], "| err:", r["error"])
            print("gold:", g, "|", r["detalle"])
