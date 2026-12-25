#!/bin/bash
# fabrique et cuit les objets à prendre en main, PAR à la fois : objets.sh nom [nom…]
cd "$(dirname "$0")"; . ./env.sh; export PY ART=${ART:-$(cd ../../art && pwd)/}; printf '%s\n' "$@" | xargs -P ${PAR:-2} -I{} sh -c '$PY objets.py {} > $OUT/_o_{}.log 2>&1; grep -E "Error|line [0-9]+, in|écrit|aperçu" $OUT/_o_{}.log | tail -5'
