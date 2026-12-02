"""Fase 4b, nivel L1 — copias de las bases A y B con arreglos de DATOS (las originales no se tocan):
  * se eliminan las columnas siempre NULL: B.Author.AuthorFullName, B.Affiliation.Country, B.Article.cited_by;
  * el título pierde el punto final («Título.» → «Título»), porque las preguntas no lo traen; B.Article.title y A.publication.title;
  * columnas normalizadas (minúsculas, sin tildes, sin sufijo de homónimo '0001', espacios colapsados):
    B.Author.AuthorNameNorm, A.person_name.name_norm, y su índice;  índices por título.
Reanudable por etapa (marca en la tabla `progreso`).  Uso: python build_l1.py [--origen db_2022-08] [--destino db_2022-08_L1]"""
import argparse
import re
import shutil
import sqlite3
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent


def norm_nombre(s):
    if s is None:
        return None
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).casefold()
    s = re.sub(r"\s+\d{4}$", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s)).strip()


def sin_punto(t):
    return t[:-1] if t and t.endswith(".") else t


def marca(c, k):
    c.execute("CREATE TABLE IF NOT EXISTS progreso(clave TEXT PRIMARY KEY, valor TEXT)")
    return c.execute("SELECT 1 FROM progreso WHERE clave=?", (k,)).fetchone() is not None


def ok(c, k):
    c.execute("INSERT OR REPLACE INTO progreso VALUES(?,1)", (k,))
    c.commit()


def correr(db, etapas):
    c = sqlite3.connect(db)
    c.create_function("norm_nombre", 1, norm_nombre, deterministic=True)
    c.create_function("sin_punto", 1, sin_punto, deterministic=True)
    for nombre, sqls in etapas:
        if marca(c, nombre):
            print("  ya hecho:", nombre)
            continue
        t0 = time.time()
        for s in sqls:
            c.execute(s)
        ok(c, nombre)
        print(f"  {nombre}: {time.time()-t0:.0f}s", flush=True)
    c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origen", default="db_2022-08")
    ap.add_argument("--destino", default="db_2022-08_L1")
    a = ap.parse_args()
    org, dst = HERE / "data" / a.origen, HERE / "data" / a.destino
    dst.mkdir(parents=True, exist_ok=True)
    for f in ("dblp_A.db", "dblp_B.db"):
        if not (dst / f).exists():
            t0 = time.time()
            shutil.copy2(org / f, dst / (f + ".tmp"))
            (dst / (f + ".tmp")).rename(dst / f)
            print("copiado", f, f"{time.time()-t0:.0f}s", flush=True)
    print("B:")
    correr(dst / "dblp_B.db", [
        ("b_drop_nulls", ["ALTER TABLE Author DROP COLUMN AuthorFullName", "ALTER TABLE Affiliation DROP COLUMN Country",
                           "ALTER TABLE Article DROP COLUMN cited_by"]),
        ("b_titulo_sin_punto", ["UPDATE Article SET title = sin_punto(title) WHERE title LIKE '%.'"]),
        ("b_nombre_norm", ["ALTER TABLE Author ADD COLUMN AuthorNameNorm TEXT", "UPDATE Author SET AuthorNameNorm = norm_nombre(AuthorName)",
                            "CREATE INDEX IF NOT EXISTS ix_au_norm ON Author(AuthorNameNorm)"]),
        ("b_indices", ["DROP INDEX IF EXISTS ix_art_title", "CREATE INDEX ix_art_title ON Article(title)"]),
    ])
    print("A:")
    correr(dst / "dblp_A.db", [
        ("a_titulo_sin_punto", ["UPDATE publication SET title = sin_punto(title) WHERE title LIKE '%.'"]),
        ("a_nombre_norm", ["ALTER TABLE person_name ADD COLUMN name_norm TEXT", "UPDATE person_name SET name_norm = norm_nombre(name)",
                            "CREATE INDEX IF NOT EXISTS ix_pn_norm ON person_name(name_norm)"]),
        ("a_indices", ["DROP INDEX IF EXISTS ix_pub_title", "CREATE INDEX ix_pub_title ON publication(title)"]),
    ])
    print("L1 listo en", dst)


if __name__ == "__main__":
    main()
