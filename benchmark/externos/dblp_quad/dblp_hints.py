"""
dblp_hints.py — Fase 4b, nivel L2: resolución de autores como PISTA DE VALOR para el generador SQL.

Patrón de `schema_linker.author_hints` del agente (src/layer1_schema): dada la pregunta, encontrar en la BD los nombres de persona
mencionados y devolver sus formas EXACTAS como `value_hints` (el generador las usa en `AuthorName IN (...)`).
Aquí además se toleran las variantes de nombre que usa DBLP-QuAD: iniciales («S. Lauesen», «Wei L.», «Raman P. Singh»),
«Apellido, Nombre», nombre parcial, apellido raro solo («Yalamanchili») y con/sin sufijo de homónimo («Wei Li 0131»).

Entradas permitidas: SOLO la pregunta y la BD (índice de nombres construido a partir de DBLP). **No se usa el gold, ni las
respuestas, ni los campos `entities`/`query` del dataset.** Las comillas simples que encierran títulos se ignoran.

Índice (`hints.db`, se construye una vez, reanudable): tabla `forma(key, pid)` con las variantes normalizadas de cada autor
(minúsculas, sin tildes, sin puntuación, sin sufijo) y `autor(pid, nombre, npubs)`.
Reglas de salida: hasta 5 candidatos por mención, ordenados por nº de publicaciones; si hay más de 8 candidatos se avisa
(«N candidatos en total»). Apellido solo: únicamente si identifica a ≤ 5 autores.
Uso:  python dblp_hints.py --construir      |      python dblp_hints.py "Which papers did the author S. Lauesen write?"
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_DIR = HERE / "data" / "db_2022-08_L1"
PARTICULAS = {"van", "von", "de", "da", "di", "del", "der", "den", "le", "la", "dos", "das", "bin", "al", "el", "ten", "ter", "du", "des", "mc"}
PALABRAS = {  # palabras de pregunta que pueden ir en mayúscula inicial y no son nombres
    "which", "what", "who", "whom", "whose", "where", "when", "how", "did", "does", "do", "has", "have", "had", "is", "was", "are", "were",
    "list", "find", "name", "show", "mention", "report", "count", "give", "tell", "in", "the", "a", "an", "of", "by", "for", "and", "or",
    "not", "with", "from", "to", "on", "at", "between", "among", "isn", "wasn", "hasn", "didn", "didnt", "other", "authors", "author",
    "papers", "paper", "publications", "publication", "person", "research", "published", "wrote", "write", "written", "co", "years", "year",
}


def quitar_tildes(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def tokens(s: str) -> list[str]:
    """minúsculas, sin tildes, sin puntuación; 'O'Brien' → 'obrien'; 'Jean-Luc' → 'jean luc'."""
    s = quitar_tildes(s).casefold().replace("'", "").replace("’", "")
    return re.sub(r"[^\w\s]", " ", s).split()


def sin_sufijo(nombre: str) -> str:
    return re.sub(r"\s+\d{4}$", "", nombre.strip())


def claves(toks: list[str]) -> set[str]:
    """Variantes de un nombre ya tokenizado [nombres..., apellido]."""
    if len(toks) < 2:
        return set()
    out = set()
    cortes = [len(toks) - 1]
    if len(toks) >= 3 and toks[-2] in PARTICULAS:
        cortes.append(len(toks) - 2)                      # apellido compuesto: 'van roermund'
    for k in cortes:
        given, last = toks[:k], " ".join(toks[k:])
        if not given:
            continue
        f, i = given[0], [g[0] for g in given]
        formas = [given + [last], [f, last], [f[0], last], [f, last[0]], [f[0], last[0]] if False else None,
                  i + [last], [f] + i[1:] + [last], [last] + given, [last, f], [last, f[0]], [last] + i, [last, f] + i[1:]]
        for fm in formas:
            if fm:
                out.add(" ".join(fm))
    return out


def construir_indice(dir_db: Path = DEFAULT_DIR) -> None:
    a = dir_db / "dblp_A.db"
    out = dir_db / "hints.db"
    c = sqlite3.connect(out)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    c.execute("CREATE TABLE IF NOT EXISTS progreso(clave TEXT PRIMARY KEY, valor TEXT)")
    if c.execute("SELECT 1 FROM progreso WHERE clave='fin'").fetchone():
        print("índice ya construido")
        return
    c.executescript("DROP TABLE IF EXISTS forma; DROP TABLE IF EXISTS autor; DROP TABLE IF EXISTS apellido;"
                    "CREATE TABLE forma(key TEXT, pid TEXT); CREATE TABLE autor(pid TEXT PRIMARY KEY, nombre TEXT, npubs INTEGER);")
    c.execute(f"ATTACH DATABASE '{a.as_posix()}' AS a")
    t0 = time.time()
    c.execute("INSERT INTO autor SELECT p.pid, (SELECT name FROM a.person_name n WHERE n.pid=p.pid "
              "ORDER BY n.predicado LIKE '%label' DESC LIMIT 1), 0 FROM a.person p")
    c.commit()
    print(f"autores: {c.execute('SELECT COUNT(*) FROM autor').fetchone()[0]:,} ({time.time()-t0:.0f}s)", flush=True)
    c.execute("CREATE TEMP TABLE np AS SELECT person AS pid, COUNT(*) AS n FROM a.authored_by GROUP BY person")
    c.execute("CREATE INDEX np_ix ON np(pid)")
    c.execute("UPDATE autor SET npubs = COALESCE((SELECT n FROM np WHERE np.pid=autor.pid), 0)")
    c.commit()
    print(f"npubs listo ({time.time()-t0:.0f}s)", flush=True)
    lote, n = [], 0
    cur = c.execute("SELECT pid, name FROM a.person_name")
    for pid, nombre in cur:
        toks = tokens(sin_sufijo(nombre))
        for k in claves(toks):
            lote.append((k, pid))
        if toks:
            lote.append(("S:" + toks[-1], pid))      # apellido solo
        n += 1
        if len(lote) >= 2_000_000:
            c.executemany("INSERT INTO forma VALUES(?,?)", lote)
            lote = []
            print(f"  {n:,} nombres, {time.time()-t0:.0f}s", flush=True)
    c.executemany("INSERT INTO forma VALUES(?,?)", lote)
    c.commit()
    c.execute("CREATE TABLE forma_u AS SELECT DISTINCT key, pid FROM forma")
    c.execute("DROP TABLE forma")
    c.execute("ALTER TABLE forma_u RENAME TO forma")
    c.execute("CREATE INDEX ix_forma ON forma(key)")
    c.execute("INSERT OR REPLACE INTO progreso VALUES('fin','1')")
    c.commit()
    print(f"índice listo: {c.execute('SELECT COUNT(*) FROM forma').fetchone()[0]:,} formas, {time.time()-t0:.0f}s")


class Hints:
    def __init__(self, esquema: str = "B", dir_db: Path = DEFAULT_DIR):
        self.e = esquema.upper()
        self.c = sqlite3.connect(f"file:{dir_db / 'hints.db'}?mode=ro", uri=True)

    # ---- extracción de menciones (solo con el texto de la pregunta) ----
    @staticmethod
    def _sin_titulos(q: str) -> str:
        return re.sub(r"(?<![\w])'(.+?)'(?![\w])", " ", q)

    @staticmethod
    def _candidatos(q: str) -> list[tuple[str, int, int]]:
        """Subcadenas de 1–5 palabras capitalizadas/iniciales consecutivas: (texto, ini, fin) en palabras."""
        pal = re.findall(r"[^\W\d_][\w'’\-\.]*|\d+", q)
        cap = [bool(re.match(r"[A-ZÀ-ÖØ-Þ]", w)) and w.casefold().strip(".") not in PALABRAS for w in pal]
        # una coma une «Apellido, Nombre»: se vuelve a leer el texto original para conservarla
        out = []
        for i in range(len(pal)):
            if not cap[i]:
                continue
            for j in range(i + 1, min(len(pal), i + 6) + 1):
                if not all(cap[i:j]):
                    break
                out.append((" ".join(pal[i:j]), i, j))
        return out

    def _buscar(self, key: str) -> list[tuple[str, str, int]]:
        return self.c.execute("SELECT a.pid, a.nombre, a.npubs FROM forma f JOIN autor a ON a.pid=f.pid WHERE f.key=? "
                              "ORDER BY a.npubs DESC", (key,)).fetchall()

    def menciones(self, pregunta: str) -> list[dict]:
        q = self._sin_titulos(pregunta)
        cand = self._candidatos(q)
        hallados = []
        for texto, i, j in cand:
            toks = tokens(texto)
            if not toks:
                continue
            if j - i == 1:
                key = "S:" + toks[0]
            else:
                key = " ".join(toks)
            filas = self._buscar(key)
            if not filas:
                continue
            if key.startswith("S:") and len(filas) > 5:
                continue                                  # apellido común: no sirve como pista
            hallados.append({"texto": texto, "i": i, "j": j, "n": len(filas), "cand": filas[:5], "largo": j - i})
        # se prefieren las menciones más largas; las contenidas en otra ya aceptada se descartan
        hallados.sort(key=lambda h: (-h["largo"], h["n"]))
        elegidos = []
        for h in hallados:
            if any(h["i"] >= e["i"] and h["j"] <= e["j"] for e in elegidos):
                continue
            if any(not (h["j"] <= e["i"] or h["i"] >= e["j"]) for e in elegidos):
                continue                                  # solapa parcialmente con otra: se queda la más larga
            elegidos.append(h)
        elegidos.sort(key=lambda h: h["i"])
        return elegidos

    def pistas(self, pregunta: str, idioma: str = "es") -> list[str]:
        """Líneas para SchemaContext.value_hints (agente, 'es') y para el prompt de `solo` ('en').
        v2: el piloto con la redacción suave («posibles formas…») mostró que el modelo ignoraba la pista en el 80 % de los casos
        (usaba LIKE sobre el nombre); ahora la pista dice explícitamente que se filtre por identificador y no se busque el nombre."""
        out = []
        for m in self.menciones(pregunta):
            nombres = ", ".join(f"'{n}'" for _, n, _ in m["cand"])
            ids = ", ".join(f"'{p}'" for p, _, _ in m["cand"])
            col = "Author.AuthorID" if self.e == "B" else "authored_by.person"
            if idioma == "en":
                extra = f" ({m['n']} candidates in total; the 5 with most publications are listed, most likely first)" if m["n"] > 8 else ""
                out.append(f"author mentioned: '{m['texto']}' is one of these authors in the database: {col} IN ({ids}) "
                           f"[exact names: {nombres}]{extra}. Filter by that identifier; do not search the name with LIKE.")
            else:
                extra = f" ({m['n']} candidatos en total; se listan los 5 con más publicaciones, el más probable primero)" if m["n"] > 8 else ""
                out.append(f"autor mencionado: «{m['texto']}» es uno de estos autores de la BD: {col} IN ({ids}) "
                           f"[nombres exactos: {nombres}]{extra}. Filtra por ese identificador; NO busques el nombre con LIKE.")
        return out


    def reescribir(self, pregunta: str) -> tuple[str, list[str]]:
        """Nivel L2R: sustituye cada mención de autor por el nombre EXACTO del candidato con más publicaciones (con sufijo de
        homónimo si lo tiene, que es el nombre único en la BD). Devuelve (pregunta nueva, cambios). Solo usa pregunta + BD."""
        nueva, cambios = pregunta, []
        for m in sorted(self.menciones(pregunta), key=lambda m: -m["largo"]):
            pid, nombre, _ = m["cand"][0]
            palabras = re.findall(r"[^\W\d_][\w'’\-\.]*|\d+", self._sin_titulos(pregunta))[m["i"]:m["j"]]
            patron = r"(?<![\w])" + r",?\s+".join(re.escape(w) for w in palabras)
            if re.search(patron, nueva):
                nueva = re.sub(patron, lambda _: nombre, nueva, count=1)
                cambios.append(f"{m['texto']} -> {nombre} ({pid})")
        return nueva, cambios


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pregunta", nargs="?")
    ap.add_argument("--construir", action="store_true")
    ap.add_argument("--schema", default="B")
    ap.add_argument("--db-dir", default="db_2022-08_L1")
    a = ap.parse_args()
    d = HERE / "data" / a.db_dir
    if a.construir:
        construir_indice(d)
    elif a.pregunta:
        for l in Hints(a.schema, d).pistas(a.pregunta):
            print(l)
