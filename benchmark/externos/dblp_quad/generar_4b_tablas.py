"""Fase 4b — tablas de la escalera L0/L1/L2 a partir de results/*_valid*.jsonl. Uso: python generar_4b_tablas.py > data/4b_tablas.md"""
import collections
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_dblp_quad import RESULTS, cargar_hechas, mcnemar_p, tag, wilson  # noqa: E402
from analizar_piloto import categoria  # noqa: E402

M = "glm4:9b"
CONF = [("solo", "A"), ("agente2", "A"), ("solo", "B"), ("agente2", "B")]
NIV = ["L0", "L1", "L2", "L2R"]


def carga(m, s, n):
    f = RESULTS / f"{tag(m, s, M, 'valid', n)}.jsonl"
    return {k: r for k, r in cargar_hechas(f).items()} if f.exists() else {}


def cell(rs):
    if not rs:
        return "-"
    k = sum(r["ex"] for r in rs)
    lo, hi = wilson(k, len(rs))
    return f"{k/len(rs):.2f} [{lo:.2f}–{hi:.2f}]"


def sin_neg(d):
    return [r for r in d.values() if r["query_type"] != "NEGATION"]


def main():
    D = {(m, s, n): carga(m, s, n) for m, s in CONF for n in NIV}
    L = ["### Escalera L0 → L1 → L2 (valid, n = 10/tipo × 2 variantes; EX sin NEGATION con IC95 de Wilson, n = 180)", "",
         "| configuración | L0 (BD original) | L1 (+ datos) | L2 (L1 + pistas de autores) | L2R (L1 + mención reescrita) | lat. media L0 / L1 / L2 / L2R (s) | entradas L0 / L1 / L2 / L2R |", "|---|---|---|---|---|---|---|"]
    for m, s in CONF:
        c = [sin_neg(D[(m, s, n)]) for n in NIV]
        lat = [f"{statistics.mean(r['latency_s'] for r in D[(m, s, n)].values()):.1f}" if D[(m, s, n)] else "-" for n in NIV]
        L.append(f"| {m}/{s} | {cell(c[0])} | {cell(c[1])} | {cell(c[2])} | {cell(c[3])} | {' / '.join(lat)} | {' / '.join(str(len(D[(m, s, n)])) for n in NIV)} |")
    L += ["", "### Aporte de cada arreglo (pares de entradas idénticas; sin NEGATION)", "",
          "| configuración | comparación | n | ganadas | perdidas | ΔEX (puntos) | McNemar p |", "|---|---|---|---|---|---|---|"]
    for m, s in CONF:
        for a, b in (("L0", "L1"), ("L1", "L2"), ("L1", "L2R"), ("L2", "L2R"), ("L0", "L2"), ("L0", "L2R")):
            da, db = D[(m, s, a)], D[(m, s, b)]
            ks = [k for k in da if k in db and da[k]["query_type"] != "NEGATION"]
            if not ks:
                continue
            g = sum(db[k]["ex"] and not da[k]["ex"] for k in ks)
            p = sum(da[k]["ex"] and not db[k]["ex"] for k in ks)
            L.append(f"| {m}/{s} | {a} → {b} | {len(ks)} | {g} | {p} | {100*(g-p)/len(ks):+.1f} | {mcnemar_p(g, p):.2f} |")
    L += ["", "### EX por tipo (sin diferenciar configuraciones: solo L0 / L1 / L2 por columna; NEGATION aparte)", ""]
    for m, s in CONF:
        if not any(D[(m, s, n)] for n in NIV):
            continue
        L += [f"**{m}/{s}**", "", "| tipo | L0 | L1 | L2 | L2R |", "|---|---|---|---|---|"]
        tipos = sorted({r["query_type"] for n in NIV for r in D[(m, s, n)].values()})
        for t in tipos:
            L.append(f"| {t}{' (aparte)' if t == 'NEGATION' else ''} | " + " | ".join(cell([r for r in D[(m, s, n)].values() if r["query_type"] == t]) for n in NIV) + " |")
        L.append("")
    L += ["### Uso de las pistas (nivel L2, sin NEGATION)", "",
          "| configuración | entradas con pista | EX con pista | EX sin pista | el SQL usa algún identificador de la pista | EX cuando lo usa |", "|---|---|---|---|---|---|"]
    for m, s in CONF:
        d = sin_neg(D[(m, s, "L2")])
        if not d:
            continue
        con = [r for r in d if r["pistas"]]
        sin = [r for r in d if not r["pistas"]]

        def usa(r):
            ids = re.findall(r"'([^']+)'", " ".join(re.findall(r"IN \(([^)]*)\)", " ".join(r["pistas"]))))
            return any(i in r["pred"] for i in ids)
        u = [r for r in con if usa(r)]
        L.append(f"| {m}/{s} | {len(con)} | {cell(con)} | {cell(sin)} | {len(u)} ({100*len(u)/max(len(con),1):.0f} %) | {cell(u)} |")
    L += ["", "### Fallos restantes por categoría (reglas de `analizar_piloto.py`; sin NEGATION)", ""]
    cfg = [(m, s, n) for m, s in CONF for n in NIV if D[(m, s, n)]]
    L += ["| categoría | " + " | ".join(f"{m}/{s}/{n}" for m, s, n in cfg) + " |", "|---|" + "---|" * len(cfg)]
    cats = collections.defaultdict(collections.Counter)
    for c in cfg:
        for r in sin_neg(D[c]):
            if not r["ex"]:
                cats[categoria(r)][c] += 1
    for k in sorted(cats, key=lambda k: -sum(cats[k].values())):
        L.append(f"| {k} | " + " | ".join(str(cats[k][c]) for c in cfg) + " |")
    L.append("| (fallos) | " + " | ".join(str(sum(1 for r in sin_neg(D[c]) if not r['ex'])) for c in cfg) + " |")
    print("\n".join(L))


if __name__ == "__main__":
    main()
