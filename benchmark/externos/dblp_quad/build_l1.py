"""Fase 4b, nivel L1 (v2) — copias de las bases A y B con arreglos de DATOS (las originales no se tocan):
  * se eliminan las columnas siempre NULL: B.Author.AuthorFullName, B.Affiliation.Country, B.Article.cited_by;
  * el título pierde el punto final («Título.» → «Título»), porque las preguntas no lo traen;
  * nombres y títulos con COLLATE NOCASE (`name = 'franz wirl'` encuentra «Franz Wirl»), con sus índices.
v1 (descartada, results/v1_name_norm/) añadía columnas `name_norm`/`AuthorNameNorm` en minúsculas y sin tildes: el modelo las usaba en el
56–63 % de las consultas pero comparándolas con el nombre con mayúsculas → 0 filas; con el literal normalizado el EX habría subido
hasta +12 puntos (contrafactual_norm.py). Por eso v2 no añade columnas: la insensibilidad a mayúsculas va en el propio tipo de columna.
Reanudable por etapa.  Uso: python build_l1.py [--origen db_2022-08] [--destino db_2022-08_L1]"""
import argparse
import shutil
import sqlite3
import time
import unicodedata
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def norm_nombre(s):   # lo usa contrafactual_norm.py para reproducir la v1
    if s is None:
        return None
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).casefold()
    s = re.sub(r"\s+\d{4}$", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s)).strip()


def sin_punto(t):
    return t[:-1] if t and t.endswith(".") else t


def hecho(c, k):
    c.execute("CREATE TABLE IF NOT EXISTS progreso(clave TEXT PRIMARY KEY, valor TEXT)")
    return c.execute("SELECT 1 FROM progreso WHERE clave=?", (k,)).fetchone() is not None


def correr(db, etapas):
    c = sqlite3.connect(db)
    c.create_function("sin_punto", 1, sin_punto, deterministic=True)
    for nombre, sqls in etapas:
        if hecho(c, nombre):
            print("  ya hecho:", nombre)
            continue
        t0 = time.time()
        for s in sqls:
            c.execute(s)
        c.execute("INSERT OR REPLACE INTO progreso VALUES(?,1)", (nombre,))
        c.commit()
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
        ("b_article", ["CREATE TABLE Article_n (SR TEXT, title TEXT COLLATE NOCASE, year INTEGER, source_title TEXT COLLATE NOCASE, "
                       "document_type TEXT, doi TEXT, number_of_creators INTEGER, ismainarticle INTEGER)",
                       "INSERT INTO Article_n SELECT SR, sin_punto(title), year, source_title, document_type, doi, number_of_creators, ismainarticle FROM Article",
                       "DROP TABLE Article", "ALTER TABLE Article_n RENAME TO Article",
                       "CREATE INDEX ix_art ON Article(SR)", "CREATE INDEX ix_art_title ON Article(title)"]),
        ("b_author", ["CREATE TABLE Author_n (AuthorID TEXT, AuthorName TEXT COLLATE NOCASE, Orcid TEXT, Wikidata TEXT)",
                      "INSERT INTO Author_n SELECT AuthorID, AuthorName, Orcid, Wikidata FROM Author",
                      "DROP TABLE Author", "ALTER TABLE Author_n RENAME TO Author",
                      "CREATE INDEX ix_au ON Author(AuthorID)", "CREATE INDEX ix_au_name ON Author(AuthorName)"]),
        ("b_affiliation", ["CREATE TABLE Aff_n (SR TEXT, AuthorID TEXT, Affiliation TEXT COLLATE NOCASE)",
                           "INSERT INTO Aff_n SELECT SR, AuthorID, Affiliation FROM Affiliation",
                           "DROP TABLE Affiliation", "ALTER TABLE Aff_n RENAME TO Affiliation",
                           "CREATE INDEX ix_af ON Affiliation(SR)", "CREATE INDEX ix_af2 ON Affiliation(AuthorID)"]),
    ])
    print("A:")
    correr(dst / "dblp_A.db", [
        ("a_publication", ["CREATE TABLE pub_n (pid TEXT, title TEXT COLLATE NOCASE, year INTEGER, bibtex_type TEXT, number_of_creators INTEGER, "
                           "published_in TEXT COLLATE NOCASE, doi TEXT)",
                           "INSERT INTO pub_n SELECT pid, sin_punto(title), year, bibtex_type, number_of_creators, published_in, doi FROM publication",
                           "DROP TABLE publication", "ALTER TABLE pub_n RENAME TO publication",
                           "CREATE UNIQUE INDEX ix_pub ON publication(pid)", "CREATE INDEX ix_pub_title ON publication(title)"]),
        ("a_person_name", ["CREATE TABLE pn_n (pid TEXT, predicado TEXT, name TEXT COLLATE NOCASE)",
                           "INSERT INTO pn_n SELECT pid, predicado, name FROM person_name",
                           "DROP TABLE person_name", "ALTER TABLE pn_n RENAME TO person_name",
                           "CREATE INDEX ix_pn ON person_name(pid)", "CREATE INDEX ix_pn_name ON person_name(name)"]),
    ])
    print("L1 listo en", dst)


if __name__ == "__main__":
    main()
