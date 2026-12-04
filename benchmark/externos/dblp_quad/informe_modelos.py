"""Comparativo en TEST entre dos modelos con la misma configuración congelada (nivel L2). Solo lee results/.
Principal: sin NEGATION ni TP32. McNemar exacto pareado por (id, variante). Uso: python informe_modelos.py
(escribe COMPARATIVO_MODELOS.md; sirve también con configuraciones a medias, comparando las entradas comunes)."""
import collections
import statistics
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analizar_piloto import categoria  # noqa: E402
from run_dblp_quad import RESULTS, cargar_hechas, mcnemar_p, tag, wilson  # noqa: E402

BASE, NUEVO = "glm4:9b", "qwen2.5-coder:7b"
CONF = [("solo", "A"), ("solo", "B"), ("agente2", "A"), ("agente2", "B")]


TIPOS = [   # qué evalúa cada tipo de consulta de DBLP-QuAD, con un ejemplo real del dataset
    ("SINGLE_FACT", "Recuperar un solo dato con una relación directa", "Who wrote the paper 'Constraint-based document layout for the Web'?"),
    ("MULTI_FACT", "Combinar varias condiciones o relaciones (autor + venue, coautores…)", "In AGIT Journal, which papers did the author Ralf Bill publish?"),
    ("DOUBLE_INTENT", "Pedir dos cosas en la misma pregunta (dos columnas)", "In which venue was the paper 'Cooperative Control of Multiple Nonlinear Benchmark Systems…' published and when?"),
    ("BOOLEAN", "Responder sí o no verificando un hecho", "Does C. M. H. de Figueiredo have an ORCID?"),
    ("NEGATION", "Preguntas negadas (aparte: su gold es siempre falso, defecto del dataset)", "Did Volker Graefe not publish in Mach. Vis. Appl.?"),
    ("DOUBLE_NEGATION", "Entender que dos negaciones afirman", "Did the author Satoru Hanzawa not not publish in 2005?"),
    ("UNION", "Unir los resultados de dos conjuntos", "List all the papers that Brianna A. Alanis and Allen, Andrew E. published."),
    ("COUNT", "Contar o promediar", "How many papers has Hashimoto, Hiroshi published?"),
    ("SUPERLATIVE+COMPARATIVE", "El máximo, el mínimo o comparar (el año con más artículos, cuál fue primero)", "In which year did Masafumi Inaba publish the most papers?"),
    ("DISAMBIGUATION", "Identificar la entidad correcta a partir de pistas parciales (apellido y tema del artículo)", "Which author published the paper on Transportation performance and has the name Apichit?"),
]


def carga(c, modelo):
    f = RESULTS / f"{tag(c[0], c[1], modelo, 'test', 'L2')}.jsonl"
    return cargar_hechas(f) if f.exists() else {}


def principal(r):
    return r["query_type"] != "NEGATION" and r["template_id"] != "TP32"


def celda(rs):
    if not rs:
        return "-"
    k = sum(r["ex"] for r in rs)
    lo, hi = wilson(k, len(rs))
    return f"{k / len(rs):.3f} [{lo:.3f}–{hi:.3f}]"


def main():
    D = {c: (carga(c, BASE), carga(c, NUEVO)) for c in CONF}
    L = [f"# DBLP-QuAD test — {BASE} vs {NUEVO} ({datetime.now():%Y-%m-%d %H:%M})", "",
         "Misma configuración congelada (L2, n = 20/tipo, semilla 42, mismos prompts y datos); solo cambia el modelo. "
         "Principal: sin NEGATION ni TP32, sobre las entradas que tienen ambos modelos.", "",
         "## Qué evalúa cada tipo de pregunta", "", "| tipo | qué evalúa | ejemplo |", "|---|---|---|",
         *[f"| {t} | {q} | «{e}» |" for t, q, e in TIPOS], "",
         "## Puntaje", "",
         f"| configuración | n | EX {BASE} | EX {NUEVO} | F1 {BASE} | F1 {NUEVO} | solo acierta {BASE} | solo acierta {NUEVO} | McNemar p |",
         "|---|---|---|---|---|---|---|---|---|"]
    pares = {}
    for c, (a, b) in D.items():
        ks = [k for k in a if k in b and principal(a[k])]
        pares[c] = ([a[k] for k in ks], [b[k] for k in ks])
        if not ks:
            L.append(f"| {c[0]}/{c[1]} | 0 | - | - | - | - | - | - | - |")
            continue
        x = sum(a[k]["ex"] and not b[k]["ex"] for k in ks)
        y = sum(b[k]["ex"] and not a[k]["ex"] for k in ks)
        L.append(f"| {c[0]}/{c[1]} | {len(ks)} | {celda(pares[c][0])} | {celda(pares[c][1])} | "
                 f"{statistics.mean(r['f1'] for r in pares[c][0]):.3f} | {statistics.mean(r['f1'] for r in pares[c][1]):.3f} | "
                 f"{x} | {y} | {mcnemar_p(x, y):.4f} |")
    cab = [f"{m}/{s} {x}" for m, s in CONF for x in ("glm4", "qwen")]
    L += ["", "## EX por tipo (NEGATION aparte)", "", "| tipo | " + " | ".join(cab) + " |", "|---|" + "---|" * len(cab)]
    tipos = sorted({r["query_type"] for a, b in D.values() for r in a.values()})
    for t in tipos:
        fila = []
        for c, (a, b) in D.items():
            ks = [k for k in a if k in b and a[k]["query_type"] == t and a[k]["template_id"] != "TP32"]
            for d in (a, b):
                fila.append(f"{statistics.mean(d[k]['ex'] for k in ks):.3f}" if ks else "-")
        L.append(f"| {t}{' (aparte)' if t == 'NEGATION' else ''} | " + " | ".join(fila) + " |")
    L += ["", "## Tiempos y errores (todas las entradas hechas)", "",
          "| configuración | modelo | entradas | media (s) | mediana (s) | total (h) | SQL con error | cortadas a 60 s | sin respuesta del LLM |",
          "|---|---|---|---|---|---|---|---|---|"]
    for c, (a, b) in D.items():
        for nombre, d in ((BASE, a), (NUEVO, b)):
            rs = list(d.values())
            if rs:
                L.append(f"| {c[0]}/{c[1]} | {nombre} | {len(rs)} | {statistics.mean(r['latency_s'] for r in rs):.1f} | "
                         f"{statistics.median(r['latency_s'] for r in rs):.1f} | {sum(r['latency_s'] for r in rs) / 3600:.1f} | "
                         f"{sum(bool(r['error']) for r in rs)} | {sum('interrupted' in (r['error'] or '') for r in rs)} | "
                         f"{sum(r.get('llm_calls') is None for r in rs)} |")
    L += ["", "## Fallos por categoría (principal, entradas comunes)", "", "| categoría | " + " | ".join(cab) + " |", "|---|" + "---|" * len(cab)]
    cats = collections.defaultdict(collections.Counter)
    for c in CONF:
        for x, rs in zip(("glm4", "qwen"), pares[c]):
            for r in rs:
                if not r["ex"]:
                    cats[categoria(r)][f"{c[0]}/{c[1]} {x}"] += 1
    for k in sorted(cats, key=lambda k: -sum(cats[k].values())):
        L.append(f"| {k} | " + " | ".join(str(cats[k][h]) for h in cab) + " |")
    (HERE / "COMPARATIVO_MODELOS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("COMPARATIVO_MODELOS.md escrito;", {f"{c[0]}/{c[1]}": len(b) for c, (a, b) in D.items()})


if __name__ == "__main__":
    main()
