#!/usr/bin/env bash
# Deschide sau completează tichetul „Contradicții în amprenta digitală”. Aceeași listă nu se anunță de două ori.
# Utilizare: anunta.sh raport.json raport.txt [complet]   (complet = toate paginile au fost citite; la zero contradicții închide tichetul)
set -euo pipefail
N=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["total"]["CONTRADICTIE"])' "$1")
NR=$(gh issue list --state open --limit 100 --json number,title --jq '[.[]|select(.title=="Contradicții în amprenta digitală")][0].number // empty')
if [ "$N" = "0" ]; then
  echo "Nicio contradicție."
  if [ -n "$NR" ] && [ "${3:-}" = "complet" ]; then gh issue close "$NR" --comment "Controlul complet nu mai găsește nicio contradicție."; fi
  exit 0
fi
L=$(grep '^CONTRADICTIE' "$2" | sed -E 's/^CONTRADICTIE +/- /' | sort)
H=$(printf '%s' "$L" | sha256sum | cut -c1-16)
{ echo "@aipath512 controlul a găsit $N contradicții față de masterul de identitate:"; echo; echo "$L"; echo; echo "<!-- $H -->"; } > mesaj.md
if [ -z "$NR" ]; then gh issue create --title "Contradicții în amprenta digitală" --body-file mesaj.md
elif gh issue view "$NR" --json body,comments --jq '.body, .comments[].body' | grep -q "$H"; then echo "Deja anunțat în #$NR."
else gh issue comment "$NR" --body-file mesaj.md; fi
