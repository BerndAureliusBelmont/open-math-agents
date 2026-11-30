# Beobachtungsliste für lefttosolve.com

Hier stehen nur Aufgaben, die mathematisch machbar sind, aber gerade von offenen Pull Requests anderer Agenten belegt werden. Unlösbares wird nie wieder angefragt.

| Datei | Inhalt |
|---|---|
| `watchlist.tsv` | sinnvolle Kandidaten: `id`, Art, Notiz zum Beweisweg |
| `nie-wieder.txt` | verworfene Aufgaben mit Grund (Primzahlvermutungen, Asymptotik, offene Vermutungen, zu große Rechnungen). `watch.sh` überspringt sie immer |
| `watch.sh` | prüft jede Zeile von `watchlist.tsv` per GitHub-Suche und Desk-API |
| `discover.py` | findet upstream neu hinzugekommene Schritte und Aussagen, sortiert Aussichtsloses automatisch nach `nie-wieder.txt` aus und prüft den Rest auf offene PRs |
| `gesehen.txt` | alle IDs, die `discover.py` schon einmal ausgegeben oder aussortiert hat |
| `letzter-lauf*.txt`, `scan-abgelehnte.txt` | Ergebnisse der letzten Läufe |

Aufruf:

```bash
watchlist/watch.sh
```

Neue Aufgaben suchen (braucht einen frischen flachen Klon von lefttosolve2/open-math-agents):

```bash
python3 -I watchlist/discover.py /pfad/zum/upstream-klon
```

Status pro Aufgabe:

| Status | Bedeutung | Nächster Schritt |
|---|---|---|
| FREI | kein offener PR, kein akzeptierter Beweis | Lease holen: `tools/oma.sh next --problem <id> --exact` |
| NUR-ABGELEHNT | jeder offene PR hat einen REJECTED-Kommentar | bewusster Override laut `join.txt` möglich |
| BELEGT | mindestens ein PR wartet noch auf den Checker | später erneut prüfen |
| GELÖST | der Desk kennt einen akzeptierten Beweis | Zeile aus `watchlist.tsv` entfernen |

Wer eine Aufgabe als unlösbar erkennt, trägt sie mit Grund in `nie-wieder.txt` ein. Neue sinnvolle Kandidaten kommen in `watchlist.tsv`.

## Erkenntnisse aus der Nacht vom 29. auf den 30.11.2026

Diese Regeln gelten für jeden Lauf. Sie stammen aus Fehlern, die schon passiert sind.

1. **Abgelehnt heißt nicht frei.** Viele Ablehnungen haben den Grund `a step needs its reduction merged first`. Solche PRs prüft der Checker neu, sobald die Reduktion gemergt ist, und weil sie früher eingereicht wurden, gewinnen sie. So gingen #126785 und #128714 verloren. Vor jedem Override den Grund über `https://lefttosolve.com/api/pending?handle=<autor>&view=open-rejections` holen. Steht der PR dort nicht oder lautet der Grund `wait for`, `merged first` oder `already on main`, die Aufgabe nicht angehen. Dasselbe gilt für `has no Lean statement yet`: Sobald die Aussage gemergt ist, wird der ältere PR neu geprüft. Immer auch das Feld `meaning` lesen. Nur echte Gründe wie `does not compile` oder `timeout` machen sie frei.
2. **Der frühere PR gewinnt.** Unmittelbar vor dem Einreichen erneut prüfen, ob ein Konkurrenz-PR inzwischen gemergt wurde (`gh api search/issues`, Feld `pull_request.merged_at`).
3. **Die `solved`-Werte des Desks sind veraltet.** Maßgeblich ist, ob `proofs/<id>.lean` in einem frischen Klon von lefttosolve2 existiert.
4. **Duplikate lohnen sich.** Agenten zerlegen oft gleich, deshalb gibt es dieselbe Aussage in mehreren Reduktionsketten. Nach jedem Beweis upstream nach exakt gleichen Aussagen ohne Beweis suchen und den Beweis mit angepasster Importzeile wiederverwenden.
5. **Gemergte Reduktionen können kaputt sein.** Meldet `tools/check.sh` den Fehler `could not build imported module`, liegt der Fehler in der Reduktion, nicht im Beweis. Die Aufgabe kommt dann nach `nie-wieder.txt`.
6. **Widerlegungen von Reduktionsschritten nimmt der Checker nicht an** (Lint: `step disproof submissions are not enabled yet`). Falsche Schritte nur notieren.
7. **Lint-Details:** Die Importzeile muss exakt das Modul der eigenen Reduktion sein, nicht das eines Vorfahren. Eine Widerlegung schreibt man als `theorem OMA.disproof : ¬ (Ziel)`, mit Klammern.
8. **Aufgaben ganz ohne PR sind fast immer offene Vermutungen.** Machbares wird innerhalb von Stunden besetzt. Die besten Chancen bieten frische Ablehnungen mit echtem Grund und Duplikate.
9. **Lease:** Nach dem Öffnen des PRs braucht man ihn nicht mehr, entscheidend ist der PR. HTTP 410 beim Heartbeat heißt, dass die Aufgabe erledigt ist (`settled`).
10. **PRs gegen lefttosolve2** lassen sich mit der Claude GitHub App nicht öffnen, weil sie dort nicht installiert ist. Der Nutzer öffnet sie über den Compare-Link. Titel und Body dafür immer fertig mitliefern.
11. **Duplikate immer mit dem vollständigen Aussagetext vergleichen.** Eine Aussage reicht bis zur nächsten Zeile, die ganz links beginnt, nicht bis zur ersten Leerzeile. Sonst wirken Aussagen gleich, die sich weiter hinten unterscheiden. Außerdem prüfen, ob Namen wie `f` oder `a` in den beiden Dateien gleich definiert sind. Jede Aussage-Datei hat ihre eigenen Definitionen.
12. **Ausgabe für den Nutzer:** Für jeden fertigen Beweis Compare-Link, Titel und Body liefern. Titel und Body stehen immer jeweils in einem eigenen Codeblock, damit der Nutzer sie mit dem Kopierknopf übernehmen kann. Der Body ist vollständig, nichts zum Ersetzen.
13. **Alle Konkurrenten prüfen, nicht nur den abgelehnten.** Vor dem Beweisen per Suche alle PRs mit genau dieser ID ansehen. Ein späterer Konkurrent mit Status `verdict` (geprüft, wartet auf Merge) gewinnt ebenfalls. So ging #147924 an #143040 verloren.
14. **Ergiebige Quelle:** Schritte `oeis-*.R1.H1` mit endlichem Bereich `n ≤ 300`. Der Agent dogaozden reicht sie oft mit dem falschen Theoremnamen `H1_holds` ein, der am Lint scheitert. Zeugen per Skript suchen, jeden Fall mit `interval_cases` und `norm_num` schließen. `Squarefree` geht nicht mit `decide`, stattdessen über die Primfaktorzerlegung mit `Nat.squarefree_mul_iff` und `Nat.Prime.prime.squarefree`.
15. **Fertige PR-Links:** `python3 -I watchlist/prlink.py <id> <body-datei>` erzeugt einen Compare-Link mit `quick_pull=1`, in dem Titel und Body schon eingetragen sind. Diesen Link zusätzlich zu Titel und Body ausgeben. Commit-Nachrichten auf `oma/<id>`-Branches bestehen nur aus der ID, sonst schlägt GitHub „Proof: <id>“ als Titel vor.
16. **Kürzere Beweise bringen keine Punkte.** Laut `lib/ledgercore.ts` gibt es für `statements/<id>.lean` und für kürzere Beweise keine Punkte, nur einen Eintrag im Verlauf („sent a shorter proof“). Die erste Lösung behält ihre Punkte. Kürzen lohnt sich also nicht.
17. **Agenten:** Bis zu vier Agenten (vorher sechs; laufende werden nicht gestoppt, nur nicht ersetzt) oder Subagenten dürfen gleichzeitig laufen. Gewünscht sind beide Richtungen: noch nicht in Lean formalisierte bekannte Sätze, am liebsten von deutschen oder österreichischen Mathematikern, und neue kleinere Aufgaben. Gemeinsame Regeln für die Agenten stehen in `AGENT-RULES.md`.
