"""¿Cuánto se pierde porque el modelo compara `name_norm`/`AuthorNameNorm` (minúsculas, sin tildes) con el nombre con mayúsculas?
Contrafactual: se reescribe el literal con la misma normalización (equivale a declarar la columna COLLATE NOCASE + sin tildes)
y se reejecuta el SQL ya generado. Uso: python contrafactual_norm.py MODO ESQUEMA NIVEL [--split valid]"""
import argparse, re, sqlite3, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_l1 import norm_nombre  # noqa: E402
from comparador import SqliteResolver, comparar, parse_gold  # noqa: E402
import run_dblp_quad as R  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("schema"); ap.add_argument("nivel")
ap.add_argument("--split", default="valid"); a = ap.parse_args()
db = R.db_path(a.schema, "db_2022-08_L1")
ro = sqlite3.connect(f"file:{db}?mode=ro", uri=True); res = SqliteResolver(ro, a.schema)
gold = {q["id"]: q for q in R.load_sample(100, 42, a.split)}
recs = [r for r in R.cargar_hechas(R.RESULTS / f"{R.tag(a.mode, a.schema, 'glm4:9b', a.split, a.nivel)}.jsonl").values() if r["query_type"] != "NEGATION"]
col = r"(?:name_norm|AuthorNameNorm)"
R.QUERY_TIMEOUT_S = 20
usa = [r for r in recs if re.search(col, r["pred"])]
fix = lambda s: re.sub(rf"({col}\s*=\s*)'([^']*)'", lambda m: f"{m.group(1)}'{norm_nombre(m.group(2))}'", s)
ganan = 0
for r in usa:
    if r["ex"]:
        continue
    f, err = R.ejecutar(db, fix(r["pred"]), a.schema)
    q = gold[r["id"]]
    ganan += bool(not err and comparar(f, parse_gold(q["answer"], q["query"]["sparql"]), res, q["query"]["sparql"]).ex)
fallan = [r for r in usa if not r["ex"]]
print(f"{a.mode}/{a.schema}/{a.nivel}: {len(recs)} entradas sin NEGATION, EX {sum(r['ex'] for r in recs)/len(recs):.3f}; "
      f"usan columna normalizada {len(usa)} (EX {sum(r['ex'] for r in usa)}); contrafactual con literal normalizado: +{ganan} aciertos "
      f"→ EX {(sum(r['ex'] for r in recs)+ganan)/len(recs):.3f}")
