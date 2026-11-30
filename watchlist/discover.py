#!/usr/bin/env python3
"""Findet neu hinzugekommene, noch unbewiesene Aufgaben in einem Upstream-Klon von lefttosolve2/open-math-agents.

Aufruf:  python3 -I watchlist/discover.py <upstream-klon> [--seed] [--no-pr-check]

Quellen: neue Schritte (def Hk in reductions/*.lean) und neue Aussagen (statements/*.lean), jeweils ohne
proofs/<id>.lean und ohne weitere Reduktion <id>.R<n>. Übersprungen wird alles aus gesehen.txt, nie-wieder.txt
und watchlist.tsv. Aussagen mit eindeutig aussichtslosen Stichworten (Primzahlverteilung, Asymptotik, ...)
landen automatisch mit Grund in nie-wieder.txt. Der Rest wird per GitHub-Suche auf offene PRs geprüft und als
NEU ausgegeben; danach entscheidet ein Agent nach dem Lesen der Lean-Aussage: watchlist.tsv, lösen oder nie-wieder.
--seed markiert alle aktuellen Kandidaten als gesehen, ohne etwas auszugeben (einmalig beim Einrichten).
"""
import os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SEEN, NEVER, WATCH = (os.path.join(HERE, f) for f in ("gesehen.txt", "nie-wieder.txt", "watchlist.tsv"))
REPO = "lefttosolve2/open-math-agents"
BAD = re.compile(
    r"atTop|Tendsto|=O\[|=o\[|≪|~\[|Real\.log|Real\.exp|Riemann|riemannZeta|zeta|∫|MeasureTheory|volume|deriv|"
    r"HasSum|tsum|∑'|Summable|HasDensity|density|dimH|primeCounting|Nat\.nth Nat\.Prime|IsTwinPrime|"
    r"Transcendental|Irrational|Infinite|\.Infinite|EllipticCurve|WeierstrassCurve|ModularForm|BusyBeaver|"
    r"\d{6,}")


def ids_of(path):
    if not os.path.exists(path):
        return []
    return [l.split("\t")[0].strip() for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]


def blocked(i, never):
    for n in never:
        if (n.endswith("*") and i.startswith(n[:-1])) or i == n:
            return True
    return False


def candidates(up):
    proofs = set(os.listdir(os.path.join(up, "proofs")))
    reds = os.listdir(os.path.join(up, "reductions"))
    reduced = set(r.rsplit(".R", 1)[0] for r in reds if re.search(r"\.R\d+\.lean$", r))
    out = {}
    for f in reds:
        rid = f[:-5]
        txt = open(os.path.join(up, "reductions", f), encoding="utf-8", errors="replace").read()
        for k in sorted(set(re.findall(r"def H(\d+)\s*:\s*Prop", txt))):
            sid = f"{rid}.H{k}"
            if sid + ".lean" in proofs or sid in reduced:
                continue
            m = re.search(r"def H" + k + r"\s*:\s*Prop\s*:=(.*?)(?=\n\s*\n|\n(?:/--|def |theorem |lemma |end ))", txt, re.S)
            out[sid] = " ".join((m.group(1) if m else "").split())
    for f in os.listdir(os.path.join(up, "statements")):
        sid = f[:-5]
        if not f.endswith(".lean") or f in proofs or sid in reduced:
            continue
        txt = open(os.path.join(up, "statements", f), encoding="utf-8", errors="replace").read()
        m = re.search(r"theorem main(.*?):= by", txt, re.S)
        out[sid] = " ".join((m.group(1) if m else txt[-400:]).split())
    return out


def open_prs(ids):
    """Anzahl offener PRs mit Titel <id> oder <id>.R... je id, in Sechserblöcken."""
    res = {}
    for j in range(0, len(ids), 6):
        chunk = ids[j:j + 6]
        q = " OR ".join(f'"{x}"' for x in chunk)
        r = subprocess.run(["gh", "api", "-X", "GET", "search/issues", "-f",
                            f"q=repo:{REPO} is:pr is:open in:title ({q})", "-F", "advanced_search=true",
                            "-F", "per_page=100", "--jq", ".items[].title"], capture_output=True, text=True)
        titles = [re.sub(r"^(Proof: |proof: |Prove )", "", t) for t in r.stdout.splitlines()]
        for x in chunk:
            res[x] = sum(1 for t in titles if t == x or t.startswith(x + ".R"))
        time.sleep(6)
    return res


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    up, seed, nopr = sys.argv[1], "--seed" in sys.argv, "--no-pr-check" in sys.argv
    seen = set(ids_of(SEEN)); never = ids_of(NEVER); watch = set(ids_of(WATCH))
    cands = candidates(up)
    new = {i: b for i, b in cands.items() if i not in seen and i not in watch and not blocked(i, never)}
    with open(SEEN, "a", encoding="utf-8") as fs:
        if seed:
            for i in sorted(new):
                fs.write(i + "\n")
            print(f"{len(new)} aktuelle Kandidaten als gesehen markiert")
            return
        auto, keep = [], []
        for i, b in sorted(new.items()):
            m = BAD.search(b)
            (auto if m else keep).append((i, b, m.group(0) if m else ""))
        with open(NEVER, "a", encoding="utf-8") as fn:
            for i, b, kw in auto:
                fn.write(f"{i}\tautomatisch aussortiert (Stichwort {kw})\n")
        counts = {} if nopr else open_prs([i for i, _, _ in keep])
        for i, b, _ in keep:
            fs.write(i + "\n")
        for i, _, _ in auto:
            fs.write(i + "\n")
    print(f"{len(new)} neue Kandidaten, {len(auto)} automatisch nach nie-wieder.txt, {len(keep)} zu prüfen")
    for i, b, _ in keep:
        print(f"NEU  {i}  offen={counts.get(i, '?')}  | {b[:160]}")


if __name__ == "__main__":
    main()
