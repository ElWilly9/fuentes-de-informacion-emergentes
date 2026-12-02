"""Genera las tablas numéricas de PILOTO.md a partir de results/*_valid.jsonl (para no transcribir a mano).
Uso: python generar_piloto_tablas.py > data/piloto_tablas.md"""
import collections
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_dblp_quad import RESULTS, cargar_hechas, mcnemar_p, tag, wilson  # noqa: E402
from analizar_piloto import categoria  # noqa: E402

CFG = [("solo", "B"), ("agente2", "B"), ("solo", "A"), ("agente2", "A")]
M = "glm4:9b"


def carga(m, s):
    f = RESULTS / f"{tag(m, s, M, 'valid')}.jsonl"
    return list(cargar_hechas(f).values()) if f.exists() else []


def ex(rs):
    return sum(r["ex"] for r in rs) / len(rs) if rs else float("nan")


def cell(rs):
    if not rs:
        return "-"
    k = sum(r["ex"] for r in rs)
    lo, hi = wilson(k, len(rs))
    return f"{k/len(rs):.2f} [{lo:.2f}–{hi:.2f}]"


def main():
    D = {c: carga(*c) for c in CFG}
    L = ["### Resultados globales (partición valid, glm4:9b, n = 10 por tipo × 2 variantes)", "",
         "| configuración | entradas | EX sin NEGATION [IC95] | F1 sin NEGATION | EX con NEGATION | EX solo NEGATION | lat. media / mediana / p90 (s) | tiempo total | excepciones (no SQL) | SQL con error de ejecución | consultas cortadas a 60 s |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (m, s), rs in D.items():
        if not rs:
            L.append(f"| {m}/{s} | 0 | no corrida | | | | | | | | |")
            continue
        sn = [r for r in rs if r["query_type"] != "NEGATION"]
        ng = [r for r in rs if r["query_type"] == "NEGATION"]
        lat = sorted(r["latency_s"] for r in rs)
        exc = sum(1 for r in rs if r["error"] and not any(k in r["error"] for k in (
            "no such", "syntax", "ambiguous", "interrupted", "near ", "incomplete", "misuse", "unrecognized", "wrong number", "not an error")))
        sqlerr = sum(1 for r in rs if r["error"])
        cort = sum(1 for r in rs if "interrupted" in (r["error"] or ""))
        L.append(f"| {m}/{s} | {len(rs)} | {cell(sn)} | {sum(r['f1'] for r in sn)/len(sn):.2f} | {ex(rs):.2f} | {ex(ng):.2f} | "
                 f"{sum(lat)/len(lat):.1f} / {statistics.median(lat):.1f} / {lat[int(.9*len(lat))]:.0f} | {sum(lat)/3600:.1f} h | "
                 f"{exc} ({100*exc/len(rs):.1f} %) | {sqlerr} ({100*sqlerr/len(rs):.0f} %) | {cort} ({100*cort/len(rs):.0f} %) |")
    L += ["", "### EX por tipo de consulta (NEGATION aparte)", "", "| tipo | " + " | ".join(f"{m}/{s}" for m, s in CFG) + " |", "|---|" + "---|" * len(CFG)]
    tipos = sorted({r["query_type"] for rs in D.values() for r in rs})
    for t in tipos:
        L.append(f"| {t}{' (aparte)' if t == 'NEGATION' else ''} | " + " | ".join(cell([r for r in D[c] if r['query_type'] == t]) for c in CFG) + " |")
    L += ["", "### Tiempo medio por tipo (s)", "", "| tipo | " + " | ".join(f"{m}/{s}" for m, s in CFG) + " |", "|---|" + "---|" * len(CFG)]
    for t in tipos:
        L.append(f"| {t} | " + " | ".join(
            (f"{statistics.mean(r['latency_s'] for r in D[c] if r['query_type']==t):.1f}" if any(r['query_type']==t for r in D[c]) else "-") for c in CFG) + " |")
    L += ["", "### Otras divisiones (EX sin NEGATION)", "", "| grupo | " + " | ".join(f"{m}/{s}" for m, s in CFG) + " |", "|---|" + "---|" * len(CFG)]
    for nombre, f in (("temporal (campo del dataset)", lambda r: r["temporal"]), ("no temporal", lambda r: not r["temporal"]),
                      ("TC (autor)", lambda r: r["template_id"].startswith("TC")), ("TP (publicación)", lambda r: r["template_id"].startswith("TP")),
                      ("held_out = False", lambda r: not r["held_out"]), ("held_out = True", lambda r: r["held_out"]),
                      ("original", lambda r: r["variante"] == "orig"), ("parafraseada", lambda r: r["variante"] == "para")):
        L.append(f"| {nombre} | " + " | ".join(cell([r for r in D[c] if r["query_type"] != "NEGATION" and f(r)]) for c in CFG) + " |")
    L += ["", "### Robustez a la paráfrasis (sin NEGATION; pares con ambas variantes)", "",
          "| configuración | pares | ambas | solo original | solo paráfrasis | ninguna | discordancia | McNemar p |", "|---|---|---|---|---|---|---|---|"]
    for c in CFG:
        por = collections.defaultdict(dict)
        for r in D[c]:
            if r["query_type"] != "NEGATION":
                por[r["id"]][r["variante"]] = r
        ps = [(d["orig"], d["para"]) for d in por.values() if len(d) == 2]
        if not ps:
            continue
        am = sum(o["ex"] and p["ex"] for o, p in ps); so = sum(o["ex"] and not p["ex"] for o, p in ps)
        sp = sum(p["ex"] and not o["ex"] for o, p in ps); ni = sum(not o["ex"] and not p["ex"] for o, p in ps)
        L.append(f"| {c[0]}/{c[1]} | {len(ps)} | {am} | {so} | {sp} | {ni} | {(so+sp)/len(ps):.2f} | {mcnemar_p(so, sp):.2f} |")
    L += ["", "### Clasificación automática de fallos (reglas de `analizar_piloto.py`; primera regla que aplica)", "",
          "| categoría | " + " | ".join(f"{m}/{s}" for m, s in CFG) + " |", "|---|" + "---|" * len(CFG)]
    cats = collections.defaultdict(lambda: collections.Counter())
    for c in CFG:
        for r in D[c]:
            if not r["ex"] and r["query_type"] != "NEGATION":
                cats[categoria(r)][c] += 1
    for k in sorted(cats, key=lambda k: -sum(cats[k].values())):
        L.append(f"| {k} | " + " | ".join(str(cats[k][c]) for c in CFG) + " |")
    L.append("| (fallos sin NEGATION) | " + " | ".join(str(sum(1 for r in D[c] if not r['ex'] and r['query_type'] != 'NEGATION')) for c in CFG) + " |")
    print("\n".join(L))


if __name__ == "__main__":
    main()
