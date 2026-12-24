#!/bin/bash
# cuit une liste de personnages, N à la fois
cd "$(dirname "$0")"; . ./env.sh; unset QUICK; export PY; P=${PAR:-3}
printf '%s\n' "$@" | xargs -P $P -I{} sh -c '$PY cast.py {} > $OUT/_{}.log 2>&1; tail -2 $OUT/_{}.log'
