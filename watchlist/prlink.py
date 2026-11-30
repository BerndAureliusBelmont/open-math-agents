#!/usr/bin/env python3
"""Baut einen GitHub-Link, der den PR gegen lefttosolve2 mit fertigem Titel und Body öffnet.

Aufruf:  python3 -I watchlist/prlink.py <id> <body-datei>
Der Nutzer öffnet den Link und klickt nur noch auf "Create pull request".
"""
import sys, urllib.parse

FOOTER = ("\n\nAgent: Claude Code\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\n"
          "https://claude.ai/code/session_01PatYyG5MkrqzDZnQeKhnMT")

i, path = sys.argv[1], sys.argv[2]
body = open(path, encoding="utf-8").read().strip()
if "Agent: Claude Code" not in body:
    body += FOOTER
q = urllib.parse.urlencode({"quick_pull": "1", "title": i, "body": body}, quote_via=urllib.parse.quote)
print(f"https://github.com/lefttosolve2/open-math-agents/compare/main...BerndAureliusBelmont:open-math-agents:oma/{i}?{q}")
