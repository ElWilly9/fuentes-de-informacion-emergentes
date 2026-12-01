"""
comparador.py — compara el resultado de un SQL con el gold de DBLP-QuAD (answers.json).

Entrada: las filas devueltas por el SQL (lista de tuplas) y la respuesta gold (formato SPARQL JSON).
Salida: `Resultado(ex, f1, ...)`. Todo se compara como CONJUNTO (sin orden, sin duplicados).

Reglas (fijas, para que los números sean reproducibles)
-------------------------------------------------------
1. Tipos de gold:
   * `bool`  (ASK)           → la predicción se vuelve booleana con `a_booleano` (ver 3).
   * `num`   (un solo valor numérico: COUNT, AVG, MIN/MAX de años, numberOfCreators…) → la predicción debe ser
             UNA fila y su PRIMERA columna debe ser numérica y coincidir (rel. 1e-4). Un COUNT exacto es un entero exacto.
   * `set`   (todo lo demás)  → conjunto de valores (1 columna) o de tuplas (2 columnas: DOUBLE_INTENT).
2. Normalización de valores: se quitan los prefijos `https://dblp.org/pid/` y `https://dblp.org/rec/`; texto en
   casefold, espacios colapsados, sin punto final; números `2010`, `2010.0` y `'2010'` son iguales.
3. Booleano (ASK) — regla fija: filas vacías → False; una fila y una columna numérica → `>0` es True (así vale
   `SELECT COUNT(*)` y `SELECT EXISTS(...)`); cadenas `true/yes/si/sí` → True y `false/no` → False; cualquier otro
   resultado no vacío → True.
4. URI vs nombre: un valor gold que es un pid o un rec acepta como equivalentes (a) su id (`04/6636`,
   `journals/x/Y12`), (b) su nombre/título en la BD (resolver `aliases`). Homónimos: el nombre con sufijo
   (`Wei Wang 0001`) solo coincide con ese pid; el nombre sin sufijo solo se acepta si identifica a UN SOLO valor
   del gold (si es ambiguo no cuenta). Si la columna trae el pid, se compara por pid.
5. Tuplas (2 columnas): se prueba cada ordenación/selección de columnas de la predicción y se toma la mejor.
6. GROUP_CONCAT (superlativos): el gold `'a, b'` se separa en sus elementos y solo se compara la variable `answer`
   (la variable `count` que acompaña a algunos superlativos no se exige); la predicción también se separa por `', '`.
7. Métricas: `ex` = igualdad exacta de conjuntos (1/0); `f1` = F1 por conjunto (precisión y exhaustividad sobre los
   elementos distintos); para bool/num, `f1 == ex`. Gold vacío y predicción vacía → 1.
"""
from __future__ import annotations

import itertools
import math
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Iterable, Protocol

PID, REC = "https://dblp.org/pid/", "https://dblp.org/rec/"
_NUM_TYPES = ("integer", "decimal", "double", "float", "long", "int")


class Resolver(Protocol):
    def aliases(self, kind: str, ident: str) -> set[str]:
        """Nombres/títulos conocidos para un pid (`kind='pid'`) o un rec (`kind='rec'`)."""


class NullResolver:
    def aliases(self, kind, ident):
        return set()


@dataclass
class Gold:
    kind: str                     # 'bool' | 'num' | 'set'
    value: object                 # bool | float | set de tuplas de claves ('pid:..', 'rec:..', 'lit:..')
    arity: int = 1
    raw: list = field(default_factory=list)   # filas gold crudas (tuplas de str) para depurar


@dataclass
class Resultado:
    ex: bool
    f1: float
    detalle: str = ""


# ── normalización ────────────────────────────────────────────────────────────

def norm_text(s) -> str:
    s = unicodedata.normalize("NFC", str(s)).casefold()
    s = re.sub(r"\s+", " ", s).strip()
    return s[:-1].strip() if s.endswith(".") else s


def _num(v):
    """float si `v` es un número (int/float/'12'/'12.0'), si no None."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str) and re.fullmatch(r"\s*-?\d+(\.\d+)?\s*", v):
        return float(v)
    return None


def norm_literal(v) -> str:
    n = _num(v)
    if n is not None:
        return f"{int(n)}" if float(n).is_integer() else f"{n:.10g}"
    return norm_text(v)


def strip_prefix(v: str) -> tuple[str, str] | None:
    if v.startswith(PID):
        return "pid", v[len(PID):]
    if v.startswith(REC):
        return "rec", v[len(REC):]
    return None


def a_booleano(rows) -> bool:
    """Regla 3 del docstring."""
    if not rows:
        return False
    if len(rows) == 1 and len(rows[0]) == 1:
        v = rows[0][0]
        n = _num(v)
        if n is not None:
            return n > 0
        s = str(v).strip().casefold()
        if s in ("true", "yes", "si", "sí"):
            return True
        if s in ("false", "no"):
            return False
    return True


# ── gold ─────────────────────────────────────────────────────────────────────

def parse_gold(answer: dict, sparql: str = "") -> Gold:
    """`answer` es el objeto `answer` de answers.json (SPARQL JSON): {'boolean': ..} o {'head':{vars}, 'results':{bindings}}."""
    a = answer["answer"] if "answer" in answer and isinstance(answer["answer"], dict) else answer
    if "boolean" in a:
        return Gold("bool", bool(a["boolean"]))
    vs = a["head"].get("vars", [])
    filas = a["results"]["bindings"]
    concat = "GROUP_CONCAT" in sparql.upper()
    if concat and "answer" in vs:
        vs = ["answer"]
    if len(vs) == 1 and len(filas) == 1:
        b = filas[0][vs[0]]
        dt = b.get("datatype", "").lower()
        if any(dt.endswith(t) for t in _NUM_TYPES) and _num(b["value"]) is not None:
            return Gold("num", float(b["value"]), 1, [(b["value"],)])
    out, raw = set(), []
    for r in filas:
        cols = []
        for v in vs:
            if v not in r:
                continue
            cols.append(r[v])
        if not cols:
            continue
        raw.append(tuple(c["value"] for c in cols))
        if concat:
            vals = [(c, p.strip()) for c in cols for p in c["value"].split(", ")]
            for c, p in vals:
                out.add((_gold_key(c["type"], p),))
        else:
            out.add(tuple(_gold_key(c["type"], c["value"]) for c in cols))
    arity = len(vs) if not concat else 1
    return Gold("set", out, arity, raw)


def _gold_key(tipo: str, valor: str) -> str:
    if tipo == "uri":
        p = strip_prefix(valor)
        return f"{p[0]}:{p[1]}" if p else f"lit:{norm_literal(valor)}"
    return f"lit:{norm_literal(valor)}"


# ── predicción ───────────────────────────────────────────────────────────────

class _Indice:
    """Para un gold, mapea cualquier representación de un valor (id o nombre) a la clave gold."""

    def __init__(self, gold: Gold, resolver: Resolver):
        self.ids: dict[str, str] = {}
        alias: dict[str, set[str]] = {}
        claves = {k for fila in gold.value for k in fila} if gold.kind == "set" else set()
        for k in claves:
            if k.startswith(("pid:", "rec:")):
                kind, ident = k.split(":", 1)
                self.ids[ident] = k
                for nombre in resolver.aliases(kind, ident):
                    self._add(alias, norm_text(nombre), k)
        self.alias = {a: next(iter(ks)) for a, ks in alias.items() if len(ks) == 1}

    @staticmethod
    def _add(d, a, k):
        d.setdefault(a, set()).add(k)

    def clave(self, v) -> str:
        if v is None:
            return "lit:"
        s = str(v).strip()
        p = strip_prefix(s)
        if p:
            s = p[1]
        if s in self.ids:
            return self.ids[s]
        n = norm_text(s)
        if n in self.alias:
            return self.alias[n]
        if p:
            return f"{p[0]}:{p[1]}"
        return f"lit:{norm_literal(s)}"


def _prf(pred: set, gold: set) -> float:
    if not pred and not gold:
        return 1.0
    inter = len(pred & gold)
    if not pred or not gold or not inter:
        return 0.0
    p, r = inter / len(pred), inter / len(gold)
    return 2 * p * r / (p + r)


def comparar(filas: Iterable, gold: Gold, resolver: Resolver | None = None, sparql: str = "") -> Resultado:
    """`filas`: filas del SQL (tuplas/listas). Devuelve ex y f1 según las reglas del docstring del módulo."""
    filas = [tuple(r) for r in (filas or [])]
    resolver = resolver or NullResolver()
    if gold.kind == "bool":
        ok = a_booleano(filas) == gold.value
        return Resultado(ok, float(ok), f"pred={a_booleano(filas)} gold={gold.value}")
    if gold.kind == "num":
        if len(filas) != 1 or not filas[0]:
            return Resultado(False, 0.0, f"se esperaba 1 fila con 1 valor, hay {len(filas)}")
        n = _num(filas[0][0])
        ok = n is not None and math.isclose(n, gold.value, rel_tol=1e-4, abs_tol=1e-6)
        return Resultado(ok, float(ok), f"pred={filas[0][0]} gold={gold.value:g}")
    idx = _Indice(gold, resolver)
    concat = "GROUP_CONCAT" in sparql.upper()
    gset = gold.value
    if not filas:
        return Resultado(not gset, 1.0 if not gset else 0.0, "predicción vacía")
    k = len(filas[0])
    mejor = Resultado(False, 0.0, "")
    if k < gold.arity:
        return Resultado(False, 0.0, f"la predicción tiene {k} columna(s), el gold {gold.arity}")
    cols = (list(itertools.permutations(range(k), gold.arity)) if k <= 6
            else [tuple(range(gold.arity))])
    for sel in cols:
        pset = set()
        for f in filas:
            if concat and gold.arity == 1:
                for parte in str(f[sel[0]]).split(", "):
                    pset.add((idx.clave(parte.strip()),))
            else:
                pset.add(tuple(idx.clave(f[i]) for i in sel))
        f1 = _prf(pset, gset)
        res = Resultado(pset == gset, f1, f"|pred|={len(pset)} |gold|={len(gset)} ∩={len(pset & gset)}")
        if (res.ex, res.f1) > (mejor.ex, mejor.f1):
            mejor = res
        if mejor.ex:
            break
    return mejor


# ── resolvers sobre las BD ───────────────────────────────────────────────────

class SqliteResolver:
    """pid→nombres y rec→título leyendo la BD (esquema 'A' nativo o 'B' Robledo)."""

    def __init__(self, conn, esquema: str):
        self.c, self.e, self._cache = conn, esquema.upper(), {}

    def _unico(self, kind, nombre, ident) -> bool:
        """¿El nombre/título identifica solo a este id en la BD? (los homónimos no valen como alias)"""
        if self.e == "A":
            sql = ("SELECT COUNT(DISTINCT pid) FROM person_name WHERE name=? AND pid<>?" if kind == "pid"
                   else "SELECT COUNT(*) FROM publication WHERE title=? AND pid<>?")
        else:
            sql = ("SELECT COUNT(*) FROM Author WHERE AuthorName=? AND AuthorID<>?" if kind == "pid"
                   else "SELECT COUNT(*) FROM Article WHERE title=? AND SR<>?")
        return self.c.execute(sql, (nombre, ident)).fetchone()[0] == 0

    def aliases(self, kind, ident):
        key = (kind, ident)
        if key in self._cache:
            return self._cache[key]
        if self.e == "A":
            sql = ("SELECT name FROM person_name WHERE pid=?" if kind == "pid"
                   else "SELECT title FROM publication WHERE pid=?")
        else:
            sql = ("SELECT AuthorName FROM Author WHERE AuthorID=?" if kind == "pid"
                   else "SELECT title FROM Article WHERE SR=?")
        nombres = {r[0] for r in self.c.execute(sql, (ident,)) if r[0]}
        if kind == "pid":  # 'Wei Wang 0001' → 'Wei Wang'
            nombres |= {re.sub(r"\s+\d{4}$", "", n) for n in nombres}
        out = {n for n in nombres if self._unico(kind, n, ident)}
        self._cache[key] = out
        return out
