#!/bin/bash
# aperçus rapides, 4 à la fois ; affiche les erreurs
cd "$(dirname "$0")"; . ./env.sh; export PY QUICK=1; printf '%s\n' "$@" | xargs -P 4 -I{} sh -c '$PY cast.py {} > $OUT/_{}.log 2>&1; grep -E "Error|line [0-9]|aperçu" $OUT/_{}.log | tail -4'
