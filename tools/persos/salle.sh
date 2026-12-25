#!/bin/bash
# spectateurs légers, PAR à la fois : salle.sh nom [nom…]   (QUICK=1 : simple aperçu)
cd "$(dirname "$0")"; . ./env.sh; export PY LEGER=${LEGER:-.17} TEXN=${TEXN:-512}; printf '%s\n' "$@" | xargs -P ${PAR:-3} -I{} sh -c '$PY salle.py {} > $OUT/_s_{}.log 2>&1; grep -E "Error|line [0-9]+, in|écrit|aperçu" $OUT/_s_{}.log | tail -5'
