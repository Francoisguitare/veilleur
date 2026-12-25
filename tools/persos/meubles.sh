#!/bin/bash
# ./meubles.sh nom[:taille] … — fabrique plusieurs meubles à la fois (PAR=3)
cd "$(dirname "$0")"; . ./env.sh
un() { n=${1%%:*}; t=${1##*:}; [ "$t" = "$n" ] && t=512; TEXN=$t OMP_NUM_THREADS=2 $PY ${PROG:-meubles.py} $n > $OUT/_f_$n.log 2>&1; grep -E "écrit|aperçu|Error|error" $OUT/_f_$n.log | grep -v "render  " | tail -4 | cut -c1-200; }
export -f un; export PY OUT PROG; printf '%s\n' "$@" | xargs -P ${PAR:-3} -I{} bash -c 'un {}'
