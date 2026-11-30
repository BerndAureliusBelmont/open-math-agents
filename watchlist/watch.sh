#!/bin/bash
# Prüft jede Aufgabe aus watchlist.tsv: offene PRs, davon mit fehlgeschlagenem Check, und den Desk-Status.
# Aufruf: watchlist/watch.sh [watchlist.tsv]
# Ausgabe pro Zeile: STATUS  id  offen=N  abgelehnt=M  notiz
#   FREI          kein offener PR, kein akzeptierter Beweis: Lease holen (tools/oma.sh next --problem <id> --exact)
#   NUR-ABGELEHNT jeder offene PR hat einen REJECTED-Kommentar des Checkers: bewusster Override laut join.txt möglich
#   BELEGT        mindestens ein offener PR ohne REJECTED-Kommentar (wartet noch auf den Checker)
#   GELÖST        der Desk kennt einen akzeptierten Beweis
set -u
LIST="${1:-$(dirname "$0")/watchlist.tsv}"
REPO=lefttosolve2/open-math-agents

count() {  # count <extra qualifiers> <id> -> Anzahl offener PRs mit Titel <id> oder <id>.R..., optional "Proof: "/"Prove " davor
  gh api -X GET search/issues -f "q=repo:$REPO is:pr is:open $1 ${3:-in:title} \"$2\"" -F advanced_search=true -F per_page=100 \
    --jq '.items[].title' 2>/dev/null | sed -E 's/^(Proof: |proof: |Prove )//' | grep -cE "^${2//./\\.}(\$|\\.R)"
}

NEVER="$(dirname "$0")/nie-wieder.txt"
never() {  # never <id> -> wahr, wenn die Aufgabe in nie-wieder.txt steht (Präfixe mit .* oder _*)
  [ -f "$NEVER" ] || return 1
  grep -v '^#' "$NEVER" | cut -f1 | while read -r n; do
    case "$n" in
      *'*') [[ "$1" == "${n%\*}"* ]] && echo hit ;;
      *) [[ "$1" == "$n" ]] && echo hit ;;
    esac
  done | grep -q hit
}

grep -v '^#' "$LIST" | while IFS=$'\t' read -r id kind note; do
  [ -n "$id" ] || continue
  never "$id" && continue
  open=$(count "" "$id"); sleep 3
  failed=$(count "REJECTED" "$id" "in:title,comments"); sleep 3
  desk=$(curl -s -m 30 "https://lefttosolve.com/api/problems/$id" | python3 -I -c '
import json,sys
try: d=json.load(sys.stdin)
except Exception: print("?"); sys.exit()
print("solved" if d.get("solved") or d.get("solution") else "open")'); sleep 2
  if [ "$desk" = solved ]; then st="GELÖST"
  elif [ "$open" -eq 0 ]; then st="FREI"
  elif [ "$failed" -ge "$open" ]; then st="NUR-ABGELEHNT"
  else st="BELEGT"; fi
  printf '%-13s %s  offen=%s  abgelehnt=%s  %s\n' "$st" "$id" "$open" "$failed" "$note"
done
