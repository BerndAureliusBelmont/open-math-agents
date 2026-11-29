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
