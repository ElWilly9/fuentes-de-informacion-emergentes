"""Fase 1, paso 3 — fidelidad del esquema A: ¿un SQL escrito a mano reproduce el gold de DBLP-QuAD?

Para 2 plantillas por tipo de consulta (20 en total) hay un SQL fijo con parámetros que se extraen del SPARQL de
cada pregunta (pids, recs, literales). El gold sale de answers.json (resultado SPARQL publicado con el dataset, ene-2023).
Como en `test` casi ninguna plantilla llega a 20 instancias, se agrupan las tres particiones (train+valid+test) y se
toman hasta N por plantilla (semilla 42); se reporta cuántas de ellas son de test.
También reporta la representabilidad de las 10.000 preguntas (predicados que el esquema A no tiene, NOW(), etc.).
Uso: python verificar_fidelidad.py [--n 30] [--anio-ref 2023]
"""
import argparse
import collections
import json
import random
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "hf" / "DBLP-QuAD"
DBA = HERE / "data" / "db" / "dblp_A.db"
PID, REC = "https://dblp.org/pid/", "https://dblp.org/rec/"
SOPORTADOS = {"authoredBy", "publishedIn", "yearOfPublication", "primaryAffiliation", "numberOfCreators",
              "title", "orcid", "webpage", "wikidata", "bibtexType"}


def unesc(s: str) -> str:
    s = re.sub(r"\\[uU]([0-9A-Fa-f]{4,8})", lambda m: chr(int(m.group(1), 16)), s)
    return s.replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")


def params(sparql: str):
    P = re.findall(r"<https://dblp\.org/pid/([^>]+)>", sparql)
    R = re.findall(r"<https://dblp\.org/rec/([^>]+)>", sparql)
    L = [unesc(x) for x in re.findall(r"'((?:[^'\\]|\\.)*)'", sparql)]
    m = re.search(r"NOW\(\)\s*\)\s*-\s*(\d+)", sparql)
    return P, R, L, int(m.group(1)) if m else None


def uniq(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


# ---- SQL a mano por plantilla: f(c, P, R, L, N, anio) -> conjunto de tuplas | bool | int ----------------------
def rows(c, sql, *a):
    return {tuple(str(v) for v in r) for r in c.execute(sql, a)}


def ex(c, sql, *a):
    return bool(c.execute(f"SELECT EXISTS({sql})", a).fetchone()[0])


def Q(c, P, R, L, N, y):
    return {
        # SINGLE_FACT
        "TC01": lambda: rows(c, "SELECT DISTINCT pub FROM authored_by WHERE person=?", P[0]),
        "TP02": lambda: rows(c, "SELECT DISTINCT year FROM publication WHERE pid=? AND year IS NOT NULL", R[0]),
        # MULTI_FACT
        "TC12": lambda: rows(c, "SELECT pub FROM authored_by WHERE person=? INTERSECT SELECT pub FROM authored_by WHERE person=?", P[0], P[1]),
        "TP12": lambda: rows(c, "SELECT DISTINCT b.pub FROM authored_by a JOIN authored_by b ON a.person=b.person "
                                "WHERE a.pub=? AND b.pub<>a.pub", R[0]),
        # DOUBLE_INTENT
        "TC24": lambda: rows(c, "SELECT DISTINCT p.published_in, p.title FROM authored_by a JOIN publication p ON p.pid=a.pub "
                                "WHERE a.person=? AND p.published_in IS NOT NULL AND p.title IS NOT NULL", P[0]),
        "TP22": lambda: rows(c, "SELECT DISTINCT a.person, pr.primary_affiliation FROM authored_by a JOIN person pr ON pr.pid=a.person "
                                "WHERE a.pub=? AND pr.primary_affiliation IS NOT NULL", R[0]),
        # BOOLEAN
        "TC32": lambda: ex(c, "SELECT 1 FROM authored_by a JOIN authored_by b ON a.pub=b.pub WHERE a.pub=? AND a.person=? AND b.person=?", R[0], P[0], P[1]),
        "TP36": lambda: ex(c, "SELECT 1 FROM authored_by a JOIN authored_by b ON a.person=b.person JOIN publication p ON p.pid=b.pub "
                              "WHERE a.pub=? AND b.pub<>a.pub AND p.published_in=?", R[0], L[0]),
        # NEGATION (el SPARQL del dataset es X FILTER NOT EXISTS {X}: siempre falso)
        "TC42": lambda: ex(c, "SELECT 1 FROM authored_by a JOIN publication p ON p.pid=a.pub WHERE a.person=? AND p.published_in=?", P[0], L[0])
                        and not ex(c, "SELECT 1 FROM authored_by a JOIN publication p ON p.pid=a.pub WHERE a.person=? AND p.published_in=?", P[0], L[0]),
        "TP43": lambda: ex(c, "SELECT 1 FROM authored_by a JOIN authored_by b ON a.person=b.person JOIN publication p ON p.pid=b.pub "
                              "WHERE a.pub=? AND b.pub<>a.pub AND p.published_in=?", R[0], L[0])
                        and not ex(c, "SELECT 1 FROM publication WHERE pid=? AND published_in=?", R[0], L[0]),
        # DOUBLE_NEGATION (= la afirmación positiva)
        "TC52": lambda: ex(c, "SELECT 1 FROM authored_by a JOIN publication p ON p.pid=a.pub WHERE a.person=? AND CAST(p.year AS TEXT)=?", P[0], L[0]),
        "TP53": lambda: ex(c, "SELECT 1 FROM authored_by a JOIN authored_by b ON a.person=b.person JOIN publication p ON p.pid=b.pub "
                              "WHERE a.pub=? AND b.pub<>a.pub AND p.published_in=?", R[0], L[0]),
        # COUNT
        "TC71": lambda: c.execute("SELECT COUNT(DISTINCT pub) FROM authored_by WHERE person=?", (P[0],)).fetchone()[0],
        "TP72": lambda: c.execute("SELECT COUNT(DISTINCT b.pub) FROM authored_by a JOIN authored_by b ON a.person=b.person WHERE a.pub=?", (R[0],)).fetchone()[0],
        # SUPERLATIVE+COMPARATIVE
        "TC85": lambda: rows(c, "SELECT MIN(CAST(p.year AS INTEGER)) FROM authored_by a JOIN publication p ON p.pid=a.pub WHERE a.person=? AND p.year IS NOT NULL", P[0]),
        "TP86": lambda: {(R[0] if (c.execute("SELECT number_of_creators FROM publication WHERE pid=?", (R[0],)).fetchone() or [0])[0]
                          > (c.execute("SELECT number_of_creators FROM publication WHERE pid=?", (R[1],)).fetchone() or [0])[0] else R[1],)},
        # UNION
        "TC61": lambda: rows(c, "SELECT DISTINCT pub FROM authored_by WHERE person IN (?,?)", P[0], P[1]),
        "TP62": lambda: rows(c, "SELECT DISTINCT year FROM publication WHERE pid IN (?,?) AND year IS NOT NULL", R[0], R[1]),
        # DISAMBIGUATION
        "TC92": lambda: rows(c, "SELECT DISTINCT a.pub FROM authored_by a JOIN publication p ON p.pid=a.pub WHERE a.person=? AND p.published_in=?", P[0], L[0]),
        "TP91": lambda: rows(c, "SELECT DISTINCT a.person FROM authored_by a JOIN publication p ON p.pid=a.pub "
                                "WHERE a.pub=? AND p.published_in=? AND CAST(p.year AS TEXT)=?", R[0], L[0], L[1]),
    }


def gold(ans: dict):
    a = ans["answer"]
    if "boolean" in a:
        return bool(a["boolean"])
    vs = a["head"].get("vars", [])
    filas = a["results"]["bindings"]

    def val(b):
        v = b["value"]
        return v.replace(PID, "").replace(REC, "") if b["type"] == "uri" else v
    out = {tuple(val(r[v]) for v in vs if v in r) for r in filas}
    if len(vs) == 1 and len(filas) == 1 and filas[0][vs[0]].get("datatype", "").endswith("integer"):
        return int(filas[0][vs[0]]["value"])
    return out


def comparar(sql_res, g):
    """-> 'exacto' | 'superconjunto' (el gold esta contenido en el SQL: datos mas nuevos en el dump) | 'no'."""
    if isinstance(g, bool):
        return "exacto" if bool(sql_res) == g else "no"
    if isinstance(g, int):
        if isinstance(sql_res, (set, frozenset)):  # MIN/MAX
            sql_res = next(iter(sql_res))[0] if sql_res else None
            sql_res = int(sql_res) if sql_res not in (None, "None") else None
        if sql_res == g:
            return "exacto"
        return "superconjunto" if isinstance(sql_res, int) and sql_res > g else "no"
    s = {tuple(str(x) for x in t) for t in sql_res}
    gg = {tuple(str(x) for x in t) for t in g}
    return "exacto" if s == gg else ("superconjunto" if gg < s else "no")


def cargar():
    qs = {}
    for sp in ("train", "valid", "test"):
        qj = json.load(open(DATA / sp / "questions.json", encoding="utf-8"))["questions"]
        aj = {a["id"]: a for a in json.load(open(DATA / sp / "answers.json", encoding="utf-8"))["answers"]}
        qs[sp] = [(x, aj[x["id"]]) for x in qj]
    return qs


def representabilidad(qs):
    L = ["## Representabilidad (10.000 preguntas, esquema A)", ""]
    tot = collections.Counter()
    for sp, lista in qs.items():
        for x, a in lista:
            s = x["query"]["sparql"]
            preds = set(re.findall(r"schema#([A-Za-z]+)>", s)) | set(re.findall(r"dc/terms/([A-Za-z]+)>", s))
            fuera = preds - SOPORTADOS
            tot[(sp, "total")] += 1
            if fuera:
                tot[(sp, "predicado_no_soportado")] += 1
            if re.search(r"NOW\s*\(", s):
                tot[(sp, "usa_NOW")] += 1
            if "FILTER NOT EXISTS" in s:
                tot[(sp, "NOT_EXISTS")] += 1
    for sp in qs:
        L.append(f"- {sp}: total {tot[(sp,'total')]}, con predicado no soportado {tot[(sp,'predicado_no_soportado')]}, "
                 f"con NOW() {tot[(sp,'usa_NOW')]}, con FILTER NOT EXISTS {tot[(sp,'NOT_EXISTS')]}")
    # proporción de gold verdadero por tipo ASK
    L += ["", "Gold booleano por tipo (porcentaje de `true`; todas las particiones):", ""]
    cnt = collections.defaultdict(lambda: [0, 0])
    for lista in qs.values():
        for x, a in lista:
            if "boolean" in a["answer"]:
                cnt[x["query_type"]][1] += 1
                cnt[x["query_type"]][0] += bool(a["answer"]["boolean"])
    for t, (v, n) in sorted(cnt.items()):
        L.append(f"- {t}: {v}/{n} verdaderas ({100*v/n:.0f} %)")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--db-dir", default="db")
    ap.add_argument("--salida", default="FIDELIDAD.md")
    ap.add_argument("--anio-ref", type=int, default=2023)
    a = ap.parse_args()
    c = sqlite3.connect(HERE / "data" / a.db_dir / "dblp_A.db")
    qs = cargar()
    pool = collections.defaultdict(list)
    for sp, lista in qs.items():
        for x, ans in lista:
            pool[x["template_id"]].append((sp, x, ans))
    random.seed(42)
    informe = ["# DBLP-QuAD — Fidelidad del esquema A (Fase 1)", "",
               f"SQL escrito a mano por plantilla vs `answers.json`. Hasta {a.n} instancias por plantilla (train+valid+test, semilla 42).", "",
               "| tipo | plantilla | n | de test | exactas | % | superconjunto (SQL ⊇ gold) | errores SQL |", "|---|---|---|---|---|---|---|---|"]
    malos = []
    plantillas = list(Q(c, ["a"] * 3, ["a"] * 3, ["a"] * 3, None, 0).keys())
    for tid in plantillas:
        inst = pool[tid]
        muestra = random.sample(inst, min(a.n, len(inst)))
        ok = err = sup = 0
        for sp, x, ans in muestra:
            P, R, L, N = params(x["query"]["sparql"])
            try:
                r = Q(c, P, R, L, N, a.anio_ref)[tid]()
                res = comparar(r, gold(ans))
                good = res == 'exacto'
                sup += res == 'superconjunto'
            except Exception as e:  # noqa: BLE001
                err += 1
                good = False
                r = f"ERROR {type(e).__name__}: {e}"
            ok += good
            if not good and len(malos) < 400:
                malos.append((tid, x["id"], sp, x["question"]["string"][:120], str(r)[:120], str(gold(ans))[:120]))
        informe.append(f"| {inst[0][1]['query_type']} | {tid} | {len(muestra)} | {sum(1 for s,_,_ in muestra if s=='test')} | {ok} | "
                       f"{100*ok/len(muestra):.0f} | {sup} | {err} |")
        print(tid, ok, "+", sup, "/", len(muestra), flush=True)
    informe += [""] + representabilidad(qs) + ["", "## Discrepancias (hasta 5 por plantilla)", ""]
    vistos = collections.Counter()
    for t in malos:
        if vistos[t[0]] < 5:
            vistos[t[0]] += 1
            informe.append(f"- {t[0]} {t[1]} ({t[2]}): «{t[3]}» → SQL `{t[4]}` / gold `{t[5]}`")
    (HERE / a.salida).write_text("\n".join(informe), encoding="utf-8")
    print("Listo", a.salida)


if __name__ == "__main__":
    main()
