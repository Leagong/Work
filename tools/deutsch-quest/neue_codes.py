#!/usr/bin/env python3
"""Erzeugt neue Zugangscodes für die Deutsch-Quest-Vollversion.

  python3 tools/deutsch-quest/neue_codes.py 5        # 5 neue Codes

Die Hashes werden in access.js eingetragen; die Klartext-Codes werden NUR hier
ausgegeben (und in eine CSV außerhalb des Repos geschrieben). Nie committen!
"""
import hashlib, secrets, sys, re, pathlib, datetime
HERE = pathlib.Path(__file__).resolve().parent
ACCESS = HERE.parent.parent / "sinobridge-site" / "dq-vadpzul3" / "access.js"
ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
out = sys.argv[2] if len(sys.argv) > 2 else None
s = ACCESS.read_text(encoding="utf-8")
nums = [int(x) for x in re.findall(r'id: "DQ-(\d+)"', s)]
start = max(nums, default=0) + 1
today = datetime.date.today().isoformat()
lines, rows = [], []
for i in range(start, start + n):
    rnd = "".join(secrets.choice(ALPHA) for _ in range(8))
    code = f"DQ-{i:03d}-{rnd[:4]}-{rnd[4:]}"
    h = hashlib.sha256(re.sub(r"[^A-Z0-9]", "", code.upper()).encode()).hexdigest()
    lines.append(f'  {{ id: "DQ-{i:03d}", hash: "{h}", active: true, note: "angelegt {today}" }},\n')
    rows.append(f"DQ-{i:03d},{code},{today}")
s = s.replace("\n];", "\n" + "".join(lines).rstrip("\n") + "\n];", 1) if "\n];" in s else s
ACCESS.write_text(s, encoding="utf-8")
print("Nr,Zugangscode,angelegt"); print("\n".join(rows))
if out:
    pathlib.Path(out).write_text("Nr,Zugangscode,angelegt,Käufer,Datum Versand\n" + "\n".join(r + ",," for r in rows) + "\n", encoding="utf-8")
