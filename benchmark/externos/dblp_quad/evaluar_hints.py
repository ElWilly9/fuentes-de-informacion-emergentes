"""Evalúa SOLO el módulo de pistas (no el agente): ¿el pid de la persona de la pregunta está entre los candidatos? Aquí sí se
mira el campo `query` del dataset, únicamente para medir el recall; las pistas se construyen sin él.
Uso: python evaluar_hints.py [--split valid]"""
import argparse, collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dblp_hints import Hints  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--split", default="valid"); a = ap.parse_args()
H = Hints("B", HERE / "data" / "db_2022-08_L1")
Q = json.load(open(HERE / "data/hf/DBLP-QuAD" / a.split / "questions.json", encoding="utf-8"))["questions"]
cnt = collections.Counter(); amb = collections.Counter()
for q in Q:
    # personas que la pregunta nombra en el texto: pids del SPARQL que aparecen como sujeto/objeto de authoredBy con nombre en la pregunta no se pueden saber sin el gold;
    # se mide sobre las preguntas TC (centradas en autor), cuyo primer pid es la persona mencionada
    if not q["template_id"].startswith("TC"):
        continue
    pids = re.findall(r"<https://dblp\.org/pid/([^>]+)>", q["query"]["sparql"])
    if not pids:
        continue
    for var in ("question", "paraphrased_question"):
        ms = H.menciones(q[var]["string"])
        cand = {p for m in ms for p, _, _ in m["cand"]}
        hit = pids[0] in cand
        cnt[(var, "con pista" if ms else "sin pista", "pid en candidatos" if hit else "pid NO en candidatos")] += 1
        if ms and hit:
            amb["unico" if any(m["n"] == 1 and pids[0] in {p for p,_,_ in m['cand']} for m in ms) else "ambiguo"] += 1
tot = sum(cnt.values())
for k, v in sorted(cnt.items()):
    print(f"{v:4d} ({100*v/tot:.0f} %) {k}")
print(dict(amb), "total", tot)
