"""
fase0_perfil.py — Fase 0 del plan DBLP-QuAD (solo rama SQL): descarga y perfil del dataset
==========================================================================================
Hace, en orden y de forma reanudable (cada paso se salta si su salida ya existe; --force lo repite):
  1. Descarga el dataset de Hugging Face (awalesushil/DBLP-QuAD) a data/hf/.
  2. Lee los metadatos del registro de Zenodo (7643971): nombres y tamaños de archivos. NO descarga el dump.
  3. Revisa el equipo: disco libre, RAM, Java, pyoxigraph.
  4. Perfila el dataset: campos, particiones, tipos de consulta, temporales, SELECT/ASK, uso de NOW(),
     predicados usados en los SPARQL, tamaño de las respuestas si el dataset las trae.
Salidas: data/perfil.json (máquina) y PERFIL.md (legible, va al repo).

    python benchmark/externos/dblp_quad/fase0_perfil.py
Requiere: pip install huggingface_hub pandas pyarrow
"""

import argparse
import collections
import json
import os
import re
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
HF_DIR = DATA / "hf"
REPO = "awalesushil/DBLP-QuAD"
ZENODO = "https://zenodo.org/api/records/7643971"


def descargar_hf(force: bool) -> None:
    if HF_DIR.exists() and any(HF_DIR.rglob("*")) and not force:
        print("[1] HF ya descargado, se salta")
        return
    from huggingface_hub import snapshot_download
    HF_DIR.mkdir(parents=True, exist_ok=True)
    snapshot_download(repo_id=REPO, repo_type="dataset", local_dir=str(HF_DIR))
    print("[1] HF descargado en", HF_DIR)


def descargar_zip_preguntas() -> None:
    """El dataset de HF es solo un script de carga que baja este zip de Zenodo (3,6 MB, solo preguntas)."""
    import urllib.request, zipfile
    dest = DATA / "hf"
    if any(dest.rglob("questions.json")):
        return
    z = DATA / "DBLP-QuAD.zip"
    if not z.exists():
        urllib.request.urlretrieve("https://zenodo.org/record/7643971/files/DBLP-QuAD.zip", z)
    with zipfile.ZipFile(z) as f:
        f.extractall(dest)
    print("[1b] zip de preguntas extraido en", dest)


def metadatos_zenodo(force: bool) -> dict:
    out = DATA / "zenodo.json"
    if out.exists() and not force:
        return json.loads(out.read_text(encoding="utf-8"))
    DATA.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(ZENODO, timeout=60) as r:
            rec = json.load(r)
        info = {
            "titulo": rec.get("metadata", {}).get("title"),
            "fecha": rec.get("metadata", {}).get("publication_date"),
            "doi": rec.get("doi"),
            "archivos": [{"nombre": f.get("key"), "bytes": f.get("size"), "md5": f.get("checksum")}
                         for f in rec.get("files", [])],
        }
    except Exception as e:  # noqa: BLE001
        info = {"error": f"{type(e).__name__}: {e}"}
    out.write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    return info


def equipo() -> dict:
    libre = shutil.disk_usage(HERE).free / 2**30
    ram = None
    try:
        import psutil
        ram = round(psutil.virtual_memory().total / 2**30, 1)
    except Exception:  # noqa: BLE001
        pass
    try:
        import pyoxigraph  # noqa: F401
        oxi = getattr(pyoxigraph, "__version__", "instalado")
    except Exception as e:  # noqa: BLE001
        oxi = f"no disponible ({type(e).__name__})"
    return {"disco_libre_GB": round(libre, 1), "ram_GB": ram, "java": shutil.which("java"),
            "pyoxigraph": oxi, "python": sys.version.split()[0]}


def cargar_tablas():
    import pandas as pd
    tablas = {}
    for p in sorted(HF_DIR.rglob("*")):
        if p.suffix in (".parquet", ".json", ".jsonl", ".csv") and ".cache" not in p.parts:
            try:
                if p.suffix == ".parquet":
                    df = pd.read_parquet(p)
                elif p.suffix == ".csv":
                    df = pd.read_csv(p)
                elif p.suffix == ".jsonl":
                    df = pd.read_json(p, lines=True)
                else:
                    d = json.loads(p.read_text(encoding="utf-8"))
                    if isinstance(d, dict):  # {"questions": [...]} u otra clave con la lista
                        d = next((v for v in d.values() if isinstance(v, list)), [d])
                    df = pd.json_normalize(d)
                tablas[str(p.relative_to(HF_DIR))] = df
            except Exception as e:  # noqa: BLE001
                print("   no se pudo leer", p, e)
    return tablas


def elegir(df, candidatos):
    bajo = {c.lower(): c for c in df.columns}
    for c in candidatos:
        if c in bajo:
            return bajo[c]
    for c in df.columns:
        if any(k in c.lower() for k in candidatos):
            return c
    return None


def perfilar(tablas: dict) -> dict:
    res = {}
    for nombre, df in tablas.items():
        info = {"filas": len(df), "columnas": {c: str(t) for c, t in df.dtypes.items()}}
        info["ejemplo"] = {c: (str(v)[:300]) for c, v in df.iloc[0].items()} if len(df) else {}
        c_tipo = elegir(df, ["query_type", "querytype", "type"])
        c_sparql = elegir(df, ["query.sparql", "sparql_dblp", "sparql", "query"])
        c_temp = elegir(df, ["temporal"])
        c_ans = elegir(df, ["answer", "answers", "result"])
        if c_tipo:
            info["por_tipo"] = df[c_tipo].astype(str).value_counts().to_dict()
        if c_temp:
            info["temporales"] = int(df[c_temp].astype(str).str.lower().isin(["true", "1"]).sum())
        if "answer.boolean" in df.columns:
            info["respuestas_booleanas"] = int(df["answer.boolean"].notna().sum())
        info["campo_respuesta"] = c_ans
        if c_sparql:
            q = df[c_sparql].astype(str)
            info["campo_sparql"] = c_sparql
            info["ask"] = int(q.str.contains(r"\bASK\b", case=False).sum())
            info["select"] = int(q.str.contains(r"\bSELECT\b", case=False).sum())
            info["usa_now"] = int(q.str.contains(r"\bNOW\s*\(", case=False).sum())
            info["usa_year_now"] = int(q.str.contains(r"YEAR\s*\(\s*NOW", case=False).sum())
            info["con_count"] = int(q.str.contains(r"\bCOUNT\s*\(", case=False).sum())
            info["con_order_limit"] = int(q.str.contains(r"\bORDER BY\b", case=False).sum())
            info["con_filter_not_exists"] = int(q.str.contains(r"NOT EXISTS|MINUS|!=", case=False).sum())
            info["con_union"] = int(q.str.contains(r"\bUNION\b", case=False).sum())
            preds = collections.Counter()
            for s in q:
                preds.update(set(re.findall(r"(?:dblp|rdf|rdfs|xsd|datacite|litre|foaf|owl|schema):[A-Za-z]+", s)))
                preds.update(set(re.findall(r"<https?://[^>\s]*dblp\.org/rdf/schema#([A-Za-z]+)>", s)))
            info["predicados"] = dict(preds.most_common(40))
            info["largo_sparql_medio"] = round(float(q.str.len().mean()), 1)
        res[nombre] = info
    return res


def md(perfil, zen, eq) -> str:
    L = ["# DBLP-QuAD — Perfil (Fase 0)", "",
         "Generado por `fase0_perfil.py`. Los datos crudos están en `data/` (no versionado).", "",
         "## Equipo", "```json", json.dumps(eq, indent=2, ensure_ascii=False), "```", "",
         "## Zenodo 7643971 (solo metadatos, sin descargar)", "```json",
         json.dumps(zen, indent=2, ensure_ascii=False), "```", ""]
    for n, i in perfil.items():
        L += [f"## Archivo `{n}` — {i['filas']} filas", "", "Columnas: " + ", ".join(f"`{c}`" for c in i["columnas"]), ""]
        for k in ("por_tipo", "temporales", "campo_respuesta", "respuestas_booleanas", "campo_sparql", "ask", "select", "usa_now",
                  "usa_year_now", "con_count", "con_order_limit", "con_filter_not_exists", "con_union",
                  "largo_sparql_medio", "predicados"):
            if k in i:
                L.append(f"- **{k}**: `{json.dumps(i[k], ensure_ascii=False)}`")
        L += ["", "Ejemplo (primera fila):", "```json", json.dumps(i["ejemplo"], indent=1, ensure_ascii=False), "```", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    descargar_hf(a.force)
    descargar_zip_preguntas()
    zen = metadatos_zenodo(a.force)
    eq = equipo()
    tablas = cargar_tablas()
    if not tablas:
        sys.exit("No se encontró ningún .parquet/.json/.csv en data/hf/")
    perfil = perfilar(tablas)
    (DATA / "perfil.json").write_text(json.dumps({"equipo": eq, "zenodo": zen, "perfil": perfil},
                                                 indent=2, ensure_ascii=False), encoding="utf-8")
    (HERE / "PERFIL.md").write_text(md(perfil, zen, eq), encoding="utf-8")
    print("Listo: PERFIL.md y data/perfil.json")


if __name__ == "__main__":
    main()
