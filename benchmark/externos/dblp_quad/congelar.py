"""Huellas de la configuración congelada (para CONGELADO.md): código, prompts, modelo y bases. Uso: python congelar.py [--bases]"""
import argparse, hashlib, json, subprocess, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FICHEROS = ["src/layer2_agent/sql_generator.py", "src/layer2_agent/refiner.py", "src/layer2_agent/answer_synthesizer.py",
            "src/layer2_agent/sql_validator.py", "src/layer2_agent/graph.py", "benchmark/externos/spider/run_spider.py",
            "benchmark/externos/dblp_quad/run_dblp_quad.py", "benchmark/externos/dblp_quad/dblp_hints.py",
            "benchmark/externos/dblp_quad/comparador.py", "benchmark/externos/dblp_quad/build_sqlite.py",
            "benchmark/externos/dblp_quad/build_l1.py"]


def sha(p: Path, texto=True) -> str:
    h = hashlib.sha256()
    if texto:                      # fin de línea normalizado: mismo hash con CRLF o LF
        h.update(p.read_bytes().replace(b"\r\n", b"\n"))
    else:
        with p.open("rb") as f:
            while b := f.read(1 << 24):
                h.update(b)
    return h.hexdigest()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--bases", action="store_true"); a = ap.parse_args()
    print("| archivo | sha256 (16 primeros) |\n|---|---|")
    for f in FICHEROS:
        print(f"| `{f}` | `{sha(ROOT / f)[:16]}` |")
    try:
        tags = json.load(urllib.request.urlopen("http://localhost:11434/api/tags", timeout=10))["models"]
        print(f"| modelo `glm4:9b` (digest Ollama) | `{next(m['digest'] for m in tags if m['name'] == 'glm4:9b')[:16]}` |")
    except Exception as e:  # noqa: BLE001
        print("| modelo | no disponible:", e, "|")
    if a.bases:
        for f in ("dblp_A.db", "dblp_B.db", "hints.db"):
            print(f"| `data/db_2022-08_L1/{f}` | `{sha(HERE / 'data' / 'db_2022-08_L1' / f, texto=False)[:16]}` |")
