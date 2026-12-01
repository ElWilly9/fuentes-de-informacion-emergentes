"""Criterio de terminado de la Fase 3: el comparador debe dar 100 % con el SQL de verificar_fidelidad.py (plantillas ya
verificadas, dump 2022-08) y 0 % con respuestas vacías (salvo ASK con gold falso, donde vacío = falso es correcto por la regla).
Uso: python comparador_vs_fidelidad.py [--n 30] [--db-dir db_2022-08]"""
import argparse
import collections
import random
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verificar_fidelidad as vf  # noqa: E402
from comparador import SqliteResolver, comparar, parse_gold  # noqa: E402


def a_filas(r):
    if isinstance(r, bool):
        return [(1,)] if r else []
    if isinstance(r, int):
        return [(r,)]
    return [tuple(t) for t in r]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--db-dir", default="db_2022-08")
    a = ap.parse_args()
    c = sqlite3.connect(HERE / "data" / a.db_dir / "dblp_A.db")
    res = SqliteResolver(c, "A")
    qs = vf.cargar()
    pool = collections.defaultdict(list)
    for sp, lista in qs.items():
        for x, ans in lista:
            pool[x["template_id"]].append((x, ans))
    random.seed(42)
    tot = ok = vac_ok = vac_n = vac_trivial = 0
    for tid in vf.Q(c, ["a"] * 3, ["a"] * 3, ["a"] * 3, None, 0):
        for x, ans in random.sample(pool[tid], min(a.n, len(pool[tid]))):
            P, R, L, N = vf.params(x["query"]["sparql"])
            filas = a_filas(vf.Q(c, P, R, L, N, 2022)[tid]())
            g = parse_gold(ans, x["query"]["sparql"])
            tot += 1
            ok += comparar(filas, g, res, x["query"]["sparql"]).ex
            r0 = comparar([], g, res, x["query"]["sparql"])
            trivial = (g.kind == "bool" and g.value is False) or (g.kind == "set" and not g.value)
            if trivial:
                vac_trivial += 1
            else:
                vac_n += 1
                vac_ok += r0.ex
    print(f"SQL de fidelidad: {ok}/{tot} = {100*ok/tot:.1f} %")
    print(f"Respuesta vacía: {vac_ok}/{vac_n} aciertos = {100*vac_ok/max(vac_n,1):.1f} % "
          f"(se excluyen {vac_trivial} golds ASK=falso, donde vacío = falso es correcto por la regla)")


if __name__ == "__main__":
    main()
