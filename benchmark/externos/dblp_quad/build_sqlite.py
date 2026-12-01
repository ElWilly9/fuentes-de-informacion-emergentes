"""Fase 1 — carga del dump RDF de DBLP (N-Triples .gz) en SQLite, en streaming y reanudable.

Etapas (cada una deja una marca en `progreso` y se salta si ya terminó):
  carga : dump -> data/db/dblp_raw.db, tabla triple(s,p,o,es_uri) con los predicados útiles
          (sin firmas ni nodos en blanco). Marca de progreso = nº de línea; se confirma cada LOTE líneas,
          así que si el PC se apaga se retoma desde la última marca (se relee el gzip saltando líneas).
  a     : esquema A (nativo DBLP)  -> data/db/dblp_A.db
  b     : esquema B (tipo Robledo) -> data/db/dblp_B.db
Uso:  python build_sqlite.py [--dump data/dump/dblp-2022-12-01.nt.gz] [--etapas carga,a,b] [--limite N]
"""
import argparse
import gzip
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_DIR = HERE / "data" / "db"
RAW = DB_DIR / "dblp_raw.db"


def usar_dir(nombre: str):
    """Cambia el directorio de salida (data/<nombre>) para convivir con otra version del dump."""
    global DB_DIR, RAW
    DB_DIR = HERE / "data" / nombre
    RAW = DB_DIR / "dblp_raw.db"

LOTE = 5_000_000

DBLP = "https://dblp.org/rdf/schema#"
SKIP_PRED = ("signature", "hasSignature", "documentPage", "primaryDocumentPage")
IGNORAR_EXACTOS = {
    "http://purl.org/spar/datacite/usesIdentifierScheme", "http://purl.org/spar/datacite/hasIdentifier",
    "http://purl.org/spar/literal/hasLiteralValue",
}


def _unesc(s: str) -> str:
    return s.encode("ascii", "backslashreplace").decode("unicode_escape") if "\\" in s else s


def parsear(linea: str):
    """-> (s, p, o, es_uri) o None. Solo sujetos URI (se ignoran nodos en blanco)."""
    if not linea.startswith("<"):
        return None
    try:
        s, p, o = linea.rstrip().rstrip(".").rstrip().split(" ", 2)
    except ValueError:
        return None
    if p in IGNORAR_EXACTOS or o.startswith("_:"):
        return None
    if p.startswith("<" + DBLP) and any(k in p[len(DBLP) + 1:] for k in SKIP_PRED):
        return None
    s, p = s[1:-1], p[1:-1]
    if o.startswith("<"):
        return s, p, o[1:-1], 1
    i = o.rfind('"')
    return s, p, _unesc(o[1:i]), 0


def conn(path: Path) -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(path)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    c.execute("CREATE TABLE IF NOT EXISTS progreso(clave TEXT PRIMARY KEY, valor TEXT)")
    return c


def get(c, k, d=None):
    r = c.execute("SELECT valor FROM progreso WHERE clave=?", (k,)).fetchone()
    return r[0] if r else d


def put(c, k, v):
    c.execute("INSERT OR REPLACE INTO progreso VALUES(?,?)", (k, str(v)))


def carga(dump: Path, limite: int | None):
    c = conn(RAW)
    if get(c, "carga_fin"):
        print("[carga] ya terminada"); return
    c.execute("CREATE TABLE IF NOT EXISTS triple(s TEXT, p TEXT, o TEXT, es_uri INTEGER)")
    hechas = int(get(c, "lineas", 0))
    print(f"[carga] retomando desde la línea {hechas:,}")
    t0 = time.time()
    lote, n = [], 0
    with gzip.open(dump, "rt", encoding="utf-8", errors="replace", newline="\n") as f:
        for n, linea in enumerate(f, 1):
            if n <= hechas:
                continue
            r = parsear(linea)
            if r:
                lote.append(r)
            if n % LOTE == 0:
                c.executemany("INSERT INTO triple VALUES(?,?,?,?)", lote)
                put(c, "lineas", n)
                c.commit()
                lote = []
                print(f"[carga] {n:,} líneas, {time.time()-t0:,.0f}s", flush=True)
            if limite and n >= limite:
                break
    c.executemany("INSERT INTO triple VALUES(?,?,?,?)", lote)
    put(c, "lineas", n)
    if not limite:
        put(c, "carga_fin", 1)
        put(c, "lineas_total", n)
    c.commit()
    print(f"[carga] fin: {n:,} líneas (= tripletas) en {time.time()-t0:,.0f}s")
    if not limite:
        t0 = time.time()
        c.execute("CREATE INDEX IF NOT EXISTS ix_t_p ON triple(p, s)")
        c.execute("CREATE INDEX IF NOT EXISTS ix_t_s ON triple(s)")
        c.commit()
        print(f"[carga] índices en {time.time()-t0:,.0f}s")


def q(pred: str) -> str:
    return DBLP + pred


def esquema_a():
    out = DB_DIR / "dblp_A.db"
    c = conn(out)
    if get(c, "a_fin"):
        print("[a] ya terminado"); return
    c.execute(f"ATTACH DATABASE '{RAW.as_posix()}' AS raw")
    t0 = time.time()
    # pid de publicación = lo que sigue a https://dblp.org/rec/ ; pid de persona = lo que sigue a .../pid/
    for t in ("publication", "person", "authored_by", "person_webpage", "person_name"):
        c.execute(f"DROP TABLE IF EXISTS {t}")
    c.executescript(f"""
    CREATE TABLE publication AS
      SELECT substr(s, 22) AS pid,
             MAX(CASE WHEN p='{q('title')}' THEN o END) AS title,
             CAST(MAX(CASE WHEN p='{q('yearOfPublication')}' THEN o END) AS INTEGER) AS year,
             MAX(CASE WHEN p='{q('bibtexType')}' THEN replace(o,'http://purl.org/net/nknouf/ns/bibtex#','') END) AS bibtex_type,
             CAST(MAX(CASE WHEN p='{q('numberOfCreators')}' THEN o END) AS INTEGER) AS number_of_creators,
             MAX(CASE WHEN p='{q('publishedIn')}' THEN o END) AS published_in,
             MAX(CASE WHEN p='{q('doi')}' THEN o END) AS doi
      FROM raw.triple WHERE s LIKE 'https://dblp.org/rec/%' GROUP BY s;
    CREATE UNIQUE INDEX ix_pub ON publication(pid);
    CREATE TABLE authored_by AS
      SELECT substr(s,22) AS pub, substr(o,22) AS person FROM raw.triple
      WHERE p='{q('authoredBy')}' AND s LIKE 'https://dblp.org/rec/%' AND o LIKE 'https://dblp.org/pid/%';
    CREATE INDEX ix_ab_pub ON authored_by(pub); CREATE INDEX ix_ab_per ON authored_by(person);
    CREATE TABLE person AS
      SELECT substr(s,22) AS pid,
             MAX(CASE WHEN p='{q('primaryAffiliation')}' THEN o END) AS primary_affiliation,
             MAX(CASE WHEN p='{q('orcid')}' THEN o END) AS orcid,
             MAX(CASE WHEN p='{q('wikidata')}' THEN o END) AS wikidata
      FROM raw.triple WHERE s LIKE 'https://dblp.org/pid/%' GROUP BY s;
    CREATE UNIQUE INDEX ix_person ON person(pid);
    CREATE TABLE person_webpage AS
      SELECT substr(s,22) AS pid, o AS url FROM raw.triple WHERE p='{q('webpage')}' AND s LIKE 'https://dblp.org/pid/%';
    CREATE INDEX ix_pw ON person_webpage(pid);
    CREATE TABLE person_name AS
      SELECT substr(s,22) AS pid, p AS predicado, o AS name FROM raw.triple
      WHERE s LIKE 'https://dblp.org/pid/%' AND (p LIKE '%Name%' OR p LIKE '%label');
    CREATE INDEX ix_pn ON person_name(pid);
    CREATE INDEX ix_pn_name ON person_name(name);
    CREATE INDEX ix_pub_title ON publication(title);
    """)
    put(c, "a_fin", 1)
    c.commit()
    print(f"[a] listo en {time.time()-t0:,.0f}s")


def esquema_b():
    out = DB_DIR / "dblp_B.db"
    c = conn(out)
    if get(c, "b_fin"):
        print("[b] ya terminado"); return
    a = DB_DIR / "dblp_A.db"
    c.execute(f"ATTACH DATABASE '{a.as_posix()}' AS a")
    t0 = time.time()
    for t in ("Article", "Author", "AuthorWebpage", "ArticleAuthor", "Affiliation", "journal"):
        c.execute(f"DROP TABLE IF EXISTS {t}")
    c.executescript("""
    CREATE TABLE Article AS
      SELECT pid AS SR, title, year, published_in AS source_title, bibtex_type AS document_type, doi,
             number_of_creators, NULL AS cited_by, 1 AS ismainarticle FROM a.publication;
    CREATE INDEX ix_art ON Article(SR);
    CREATE INDEX ix_art_title ON Article(title);
    CREATE TABLE Author AS
      SELECT p.pid AS AuthorID,
             (SELECT name FROM a.person_name n WHERE n.pid=p.pid
                ORDER BY n.predicado LIKE '%primaryCreatorName' DESC, n.predicado LIMIT 1) AS AuthorName,
             NULL AS AuthorFullName, p.orcid AS Orcid, p.wikidata AS Wikidata
      FROM a.person p;
    CREATE INDEX ix_au ON Author(AuthorID);
    CREATE INDEX ix_au_name ON Author(AuthorName);
    CREATE TABLE AuthorWebpage AS SELECT pid AS AuthorID, url AS Webpage FROM a.person_webpage;
    CREATE INDEX ix_aw ON AuthorWebpage(AuthorID);
    CREATE TABLE ArticleAuthor AS SELECT pub AS SR, person AS AuthorID FROM a.authored_by;
    CREATE INDEX ix_aa ON ArticleAuthor(SR); CREATE INDEX ix_aa2 ON ArticleAuthor(AuthorID);
    CREATE TABLE Affiliation AS
      SELECT ab.pub AS SR, ab.person AS AuthorID, p.primary_affiliation AS Affiliation, NULL AS Country
      FROM a.authored_by ab JOIN a.person p ON p.pid=ab.person WHERE p.primary_affiliation IS NOT NULL;
    CREATE INDEX ix_af ON Affiliation(SR); CREATE INDEX ix_af2 ON Affiliation(AuthorID);
    CREATE TABLE journal AS
      SELECT DISTINCT published_in AS source_title, published_in AS journal FROM a.publication WHERE published_in IS NOT NULL;
    """)
    put(c, "b_fin", 1)
    c.commit()
    print(f"[b] listo en {time.time()-t0:,.0f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", default=str(HERE / "data/dump/dblp-2022-12-01.nt.gz"))
    ap.add_argument("--etapas", default="carga,a,b")
    ap.add_argument("--db-dir", default="db", help="subcarpeta de data/ para las .db (p. ej. db_2022-03)")
    ap.add_argument("--limite", type=int, default=None, help="solo para pruebas (no marca la carga como terminada)")
    a = ap.parse_args()
    usar_dir(a.db_dir)
    for e in a.etapas.split(","):
        {"carga": lambda: carga(Path(a.dump), a.limite), "a": esquema_a, "b": esquema_b}[e]()


if __name__ == "__main__":
    main()
