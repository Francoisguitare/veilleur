#!/bin/bash
cd "$(dirname "$0")"; . ./env.sh; export PY; printf '%s\n' "$@" | xargs -P ${PAR:-1} -I{} sh -c 'nice -n 3 $PY fp.py {} > $OUT/_{}.log 2>&1; grep -E "Error|line [0-9]+, in|écrit|aperçu" $OUT/_{}.log | tail -5'
