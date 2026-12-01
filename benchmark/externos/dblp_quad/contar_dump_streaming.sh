#!/bin/bash
# Cuenta publicaciones/personas/triples de un release de DBLP SIN guardarlo en disco (uso: contar_dump_streaming.sh 2022-01-01)
V=$1
curl -sL https://dblp.org/rdf/release/dblp-$V.nt.gz | zcat | awk -v v=$V '
/^[<_]/ {t++}
$2=="<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>" && $3=="<https://dblp.org/rdf/schema#Publication>" {p++}
$2=="<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>" && $3=="<https://dblp.org/rdf/schema#Person>" {q++}
END {print v, "triples", t, "publicaciones", p, "personas", q}' >> conteos_dumps.txt
