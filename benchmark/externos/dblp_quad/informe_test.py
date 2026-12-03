"""Informe de la corrida final en TEST (solo lee results/*_test_L2.jsonl; no toca la configuración congelada).
TP32 (gold falso por usar dc:bibtexType, predicado que no existe en el dump) se excluye del promedio principal y se reporta
también incluida. NEGATION va aparte. Se declaran las preguntas de test vistas en la prueba de humo de la Fase 3.
Uso: python informe_test.py        (escribe TEST_RESULTADOS.md; sirve también con configuraciones a medias)"""
import collections
import json
import statistics
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analizar_piloto import categoria  # noqa: E402
from run_dblp_quad import RESULTS, cargar_hechas, mcnemar_p, tag, wilson  # noqa: E402

CONF = [("solo", "A"), ("solo", "B"), ("agente2", "A"), ("agente2", "B")]
N_ENTRADAS = 400


def celda(rs):
    if not rs:
        return "-"
    k = sum(r["ex"] for r in rs)
    lo, hi = wilson(k, len(rs))
    return f"{k / len(rs):.3f} [{lo:.3f}–{hi:.3f}] (n={len(rs)})"


def principal(rs):
    return [r for r in rs if r["query_type"] != "NEGATION" and r["template_id"] != "TP32"]


def tabla(titulo, filas, D):
    L = [f"### {titulo}", "", "| grupo | " + " | ".join(f"{m}/{s}" for m, s in CONF) + " |", "|---|" + "---|" * len(CONF)]
    L += [f"| {n} | " + " | ".join(celda([r for r in D[c] if f(r)]) for c in CONF) + " |" for n, f in filas]
    return L + [""]


def main():
    D = {}
    for m, s in CONF:
        f = RESULTS / f"{tag(m, s, 'glm4:9b', 'test', 'L2')}.jsonl"
        D[(m, s)] = list(cargar_hechas(f).values()) if f.exists() else []
    humo = RESULTS / "solo_B_glm4-9b_test.jsonl"
    vistas = {r["id"] for r in cargar_hechas(humo).values()} if humo.exists() else set()
    completas = all(len(D[c]) >= N_ENTRADAS for c in CONF)
    en = lambda r: r["query_type"] != "NEGATION" and r["template_id"] != "TP32"
    L = [f"# DBLP-QuAD — Resultados en TEST ({datetime.now():%Y-%m-%d %H:%M}){'' if completas else ' — PARCIAL'}", "",
         "Configuración congelada (CONGELADO.md): nivel L2, glm4:9b, semilla 42, **n = 20 por tipo** × original y paráfrasis "
         f"({N_ENTRADAS} entradas por configuración). EX = conjunto exacto; IC95 de Wilson.", "",
         "Entradas hechas: " + ", ".join(f"{m}/{s} {len(D[(m, s)])}/{N_ENTRADAS}" for m, s in CONF), ""]
    L += tabla("Global", [
        ("**principal: sin NEGATION ni TP32**", en),
        ("sin NEGATION, con TP32", lambda r: r["query_type"] != "NEGATION"),
        ("todo (con NEGATION y TP32)", lambda r: True),
        ("NEGATION (aparte)", lambda r: r["query_type"] == "NEGATION"),
        ("TP32 (aparte)", lambda r: r["template_id"] == "TP32"),
        ("principal sin las preguntas vistas en la prueba de humo", lambda r: en(r) and r["id"] not in vistas)], D)
    L += ["F1 medio (principal): " + " · ".join(
        f"{m}/{s} {statistics.mean(r['f1'] for r in principal(D[(m, s)])):.3f}" for m, s in CONF if principal(D[(m, s)])), "",
        f"**Declaración:** {len(vistas)} preguntas de test se ejecutaron una vez en la prueba de humo de la Fase 3 (solo/B, L0); no se "
        f"ajustó nada a partir de ellas. Ids: {', '.join(sorted(vistas)) or '-'}. De ellas entran en esta muestra: "
        f"{len(vistas & {r['id'] for rs in D.values() for r in rs})}.", ""]
    tipos = sorted({r["query_type"] for rs in D.values() for r in rs})
    L += tabla("Por tipo de consulta (BOOLEAN sin TP32; NEGATION aparte)",
               [(t + (" (aparte)" if t == "NEGATION" else ""), lambda r, t=t: r["query_type"] == t and r["template_id"] != "TP32")
                for t in tipos], D)
    L += tabla("Otras divisiones (principal)", [
        ("temporal", lambda r: en(r) and r["temporal"]), ("no temporal", lambda r: en(r) and not r["temporal"]),
        ("TC (autor)", lambda r: en(r) and r["template_id"].startswith("TC")),
        ("TP (publicación)", lambda r: en(r) and r["template_id"].startswith("TP")),
        ("held_out = False", lambda r: en(r) and not r["held_out"]), ("held_out = True", lambda r: en(r) and r["held_out"]),
        ("original", lambda r: en(r) and r["variante"] == "orig"), ("parafraseada", lambda r: en(r) and r["variante"] == "para")], D)

    L += ["### Original vs paráfrasis (principal; McNemar exacto)", "",
          "| configuración | subconjunto | pares | ambas | solo original | solo paráfrasis | ninguna | discordancia | p |",
          "|---|---|---|---|---|---|---|---|---|"]
    for c in CONF:
        por = collections.defaultdict(dict)
        for r in principal(D[c]):
            por[r["id"]][r["variante"]] = r
        pares = [(d["orig"], d["para"]) for d in por.values() if len(d) == 2]
        for nombre, ps in (("todos", pares), ("literal igual", [p for p in pares if not p[0]["literal_cambiado"]]),
                           ("literal cambiado", [p for p in pares if p[0]["literal_cambiado"]])):
            if not ps:
                continue
            am = sum(o["ex"] and p["ex"] for o, p in ps)
            so = sum(o["ex"] and not p["ex"] for o, p in ps)
            sp = sum(p["ex"] and not o["ex"] for o, p in ps)
            ni = len(ps) - am - so - sp
            L.append(f"| {c[0]}/{c[1]} | {nombre} | {len(ps)} | {am} | {so} | {sp} | {ni} | {(so + sp) / len(ps):.3f} | {mcnemar_p(so, sp):.3f} |")
    L += ["", "### Tiempos y errores", "",
          "| configuración | media (s) | mediana (s) | p90 (s) | total (h) | SQL con error | cortadas a 60 s | sin respuesta del LLM |",
          "|---|---|---|---|---|---|---|---|"]
    for c in CONF:
        rs = D[c]
        if not rs:
            continue
        lat = sorted(r["latency_s"] for r in rs)
        sin_llm = sum(1 for r in rs if r.get("llm_calls") is None)   # excepción al generar (Ollama caído, contexto...)
        L.append(f"| {c[0]}/{c[1]} | {statistics.mean(lat):.1f} | {statistics.median(lat):.1f} | {lat[int(.9 * len(lat))]:.0f} | "
                 f"{sum(lat) / 3600:.1f} | {sum(bool(r['error']) for r in rs)} | {sum('interrupted' in (r['error'] or '') for r in rs)} | {sin_llm} |")

    L += ["", "### Fallos por categoría (reglas de `analizar_piloto.py`; principal)", "",
          "| categoría | " + " | ".join(f"{m}/{s}" for m, s in CONF) + " |", "|---|" + "---|" * len(CONF)]
    cats = collections.defaultdict(lambda: collections.defaultdict(list))
    for c in CONF:
        for r in principal(D[c]):
            if not r["ex"]:
                cats[categoria(r)][c].append(r)
    orden = sorted(cats, key=lambda k: -sum(len(v) for v in cats[k].values()))
    L += [f"| {k} | " + " | ".join(str(len(cats[k][c])) for c in CONF) + " |" for k in orden]
    L += ["", "### Ejemplos reales por categoría (hasta 4)", ""]
    for k in orden:
        L.append(f"**{k}**")
        todos = [(c, r) for c in CONF for r in cats[k][c]]
        for c, r in sorted(todos, key=lambda x: (x[1]["id"], x[0]))[::max(1, len(todos) // 4)][:4]:
            L.append(f"- {c[0]}/{c[1]} {r['id']}/{r['variante']} «{r['question'][:140]}» → `{r['pred'][:220]}` "
                     f"({r['error'] or r['detalle']})")
        L.append("")
    (HERE / "TEST_RESULTADOS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("TEST_RESULTADOS.md escrito;", {f"{m}/{s}": len(D[(m, s)]) for m, s in CONF})


if __name__ == "__main__":
    main()
