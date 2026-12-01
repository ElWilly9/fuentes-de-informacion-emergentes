"""Pruebas unitarias del comparador (pytest benchmark/externos/dblp_quad/test_comparador.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comparador import a_booleano, comparar, parse_gold  # noqa: E402

PID, REC = "https://dblp.org/pid/", "https://dblp.org/rec/"


class Fake:
    """Resolver de mentira: {('pid','04/6636'): {'Rodríguez, S.'}, ...}"""

    def __init__(self, d):
        self.d = d

    def aliases(self, kind, ident):
        return set(self.d.get((kind, ident), ()))


def g_set(vals, var="answer", tipo="uri"):
    return {"answer": {"head": {"vars": [var]}, "results": {"bindings": [{var: {"type": tipo, "value": v}} for v in vals]}}}


def g_pairs(pares):
    return {"answer": {"head": {"vars": ["firstanswer", "secondanswer"]},
                       "results": {"bindings": [{"firstanswer": {"type": "uri", "value": a},
                                                 "secondanswer": {"type": "literal", "value": b}} for a, b in pares]}}}


def g_num(v, dt="integer"):
    return {"answer": {"head": {"vars": ["count"]}, "results": {"bindings": [
        {"count": {"type": "typed-literal", "datatype": f"http://www.w3.org/2001/XMLSchema#{dt}", "value": str(v)}}]}}}


def g_bool(b):
    return {"answer": {"head": {}, "boolean": b}}


# ── orden y duplicados ──
def test_orden_no_importa():
    g = parse_gold(g_set([REC + "a/1", REC + "a/2", REC + "a/3"]))
    assert comparar([("a/3",), ("a/1",), ("a/2",)], g).ex


def test_duplicados_no_importan():
    g = parse_gold(g_set([REC + "a/1", REC + "a/2"]))
    assert comparar([("a/1",), ("a/1",), ("a/2",), ("a/2",)], g).ex


def test_faltante_y_sobrante():
    g = parse_gold(g_set([REC + "a/1", REC + "a/2"]))
    r = comparar([("a/1",)], g)
    assert not r.ex and abs(r.f1 - 2 / 3) < 1e-9
    r = comparar([("a/1",), ("a/2",), ("a/9",)], g)
    assert not r.ex and abs(r.f1 - 0.8) < 1e-9


# ── URI vs nombre ──
def test_uri_vs_nombre():
    g = parse_gold(g_set([PID + "04/6636", PID + "99/1"]))
    res = Fake({("pid", "04/6636"): {"Rodríguez, S."}, ("pid", "99/1"): {"Ana Gómez"}})
    assert comparar([("rodríguez, s.",), ("Ana Gómez",)], g, res).ex           # por nombre
    assert comparar([("https://dblp.org/pid/04/6636",), ("99/1",)], g, res).ex   # por URI / id


def test_titulo_con_o_sin_punto_final():
    g = parse_gold(g_set([REC + "j/x/A1"]))
    res = Fake({("rec", "j/x/A1"): {"A study of things."}})
    assert comparar([("A study of things",)], g, res).ex


# ── homónimos ──
def test_homonimos_por_pid_y_por_nombre_con_sufijo():
    g = parse_gold(g_set([PID + "w/WeiWang1"]))
    res = Fake({("pid", "w/WeiWang1"): {"Wei Wang 0001"}})
    assert comparar([("w/WeiWang1",)], g, res).ex                  # por pid
    assert comparar([("Wei Wang 0001",)], g, res).ex               # nombre con sufijo
    assert not comparar([("w/WeiWang2",)], g, res).ex              # otro pid
    assert not comparar([("Wei Wang 0002",)], g, res).ex           # otro homónimo


def test_nombre_sin_sufijo_ambiguo_en_el_gold_no_cuenta():
    g = parse_gold(g_set([PID + "w/1", PID + "w/2"]))
    res = Fake({("pid", "w/1"): {"Wei Wang 0001", "Wei Wang"}, ("pid", "w/2"): {"Wei Wang 0002", "Wei Wang"}})
    assert not comparar([("Wei Wang",)], g, res).ex
    assert comparar([("Wei Wang 0001",), ("Wei Wang 0002",)], g, res).ex


# ── COUNT ──
def test_count_entero_exacto():
    g = parse_gold(g_num(179))
    assert comparar([(179,)], g).ex
    assert comparar([("179",)], g).ex
    assert not comparar([(180,)], g).ex
    assert not comparar([(178,)], g).f1


def test_count_requiere_una_fila():
    g = parse_gold(g_num(3))
    assert not comparar([(3,), (3,)], g).ex
    assert not comparar([], g).ex


def test_promedio_decimal():
    g = parse_gold(g_num(3.25, "decimal"))
    assert comparar([(3.25,)], g).ex
    assert not comparar([(3.0,)], g).ex


# ── Boolean (ASK) ──
def test_regla_booleana():
    assert a_booleano([]) is False
    assert a_booleano([(0,)]) is False
    assert a_booleano([(1,)]) is True
    assert a_booleano([(7,)]) is True
    assert a_booleano([("x", "y")]) is True
    assert a_booleano([("false",)]) is False
    assert a_booleano([("Yes",)]) is True


def test_boolean_gold():
    assert comparar([(1,)], parse_gold(g_bool(True))).ex
    assert comparar([], parse_gold(g_bool(False))).ex
    assert not comparar([], parse_gold(g_bool(True))).ex
    assert not comparar([(0,)], parse_gold(g_bool(True))).ex


# ── Union / multi-fact como conjuntos; multi-columna ──
def test_union_como_conjunto():
    g = parse_gold(g_set([REC + "a/1", REC + "b/2", REC + "b/3"]))
    assert comparar([("b/3",), ("a/1",), ("b/2",), ("a/1",)], g).ex


def test_dos_columnas_cualquier_orden():
    g = parse_gold(g_pairs([(PID + "p/1", "MIT"), (PID + "p/2", "CMU")]))
    assert comparar([("p/1", "MIT"), ("p/2", "CMU")], g).ex
    assert comparar([("MIT", "p/1"), ("CMU", "p/2")], g).ex                       # columnas invertidas
    assert comparar([("p/1", "MIT", 99), ("p/2", "CMU", 98)], g).ex               # columna extra
    assert not comparar([("p/1", "MIT"), ("p/2", "MIT")], g).ex


def test_prediccion_con_menos_columnas_falla():
    g = parse_gold(g_pairs([(PID + "p/1", "MIT")]))
    assert not comparar([("p/1",)], g).ex


# ── vacío / numérico como valor de conjunto / group_concat ──
def test_respuesta_vacia_es_cero():
    g = parse_gold(g_set([REC + "a/1"]))
    r = comparar([], g)
    assert not r.ex and r.f1 == 0.0


def test_anios_como_literales():
    g = parse_gold(g_set(["2010", "2011"], tipo="literal"))
    assert comparar([(2011,), (2010,)], g).ex
    assert comparar([("2010",), ("2011.0",)], g).ex


def test_group_concat_ignora_count_y_separa_empates():
    a = {"answer": {"head": {"vars": ["answer", "count"]}, "results": {"bindings": [
        {"answer": {"type": "literal", "value": "1999, 2003"}, "count": {"type": "typed-literal", "value": "4"}}]}}}
    sp = "SELECT (GROUP_CONCAT(?answer; separator=', ') AS ?answer) ?count WHERE { ... }"
    g = parse_gold(a, sp)
    assert comparar([(1999,), (2003,)], g, sparql=sp).ex
    assert comparar([("1999, 2003",)], g, sparql=sp).ex
    assert not comparar([(1999,)], g, sparql=sp).ex


def test_gold_numerico_unico_de_anio_min():
    g = parse_gold(g_num(2017))
    assert comparar([(2017,)], g).ex
