#!/bin/bash
# Descarga reanudable del dump RDF de DBLP (uso: descargar_dump.sh 2022-12-01)
V=${1:-2022-12-01}
cd "$(dirname "$0")/data/dump"
until curl -L -C - --retry 10 --retry-delay 5 -o dblp-$V.nt.gz https://dblp.org/rdf/release/dblp-$V.nt.gz; do sleep 10; done
echo OK > dblp-$V.done
