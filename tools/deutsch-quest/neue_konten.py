#!/usr/bin/env python3
"""Legt Konten für die Deutsch-Quest-Vollversion an (Benutzername + Passwort pro Kind).

  python3 tools/deutsch-quest/neue_konten.py mia lukas            # Passwort wird erzeugt
  python3 tools/deutsch-quest/neue_konten.py mia:Sonne123          # eigenes Passwort

In access.js landet nur der SHA-256-Hash von "benutzername:passwort" – keine Namen, keine Passwörter.
Die Klartext-Liste wird nur ausgegeben bzw. in eine CSV AUSSERHALB des Repos geschrieben (--csv Pfad).
"""
import hashlib, secrets, sys, re, pathlib, datetime
HERE = pathlib.Path(__file__).resolve().parent
ACCESS = HERE.parent.parent / "sinobridge-site" / "dq-vadpzul3" / "access.js"
WORDS = ["baer","fuchs","hase","igel","katze","hund","eule","pinguin","panda","tiger","loewe","delfin","maus","pferd","biene","wal"]
args = sys.argv[1:]; csv = None
if "--csv" in args:
    i = args.index("--csv"); csv = args[i+1]; del args[i:i+2]
s = ACCESS.read_text(encoding="utf-8")
nums = [int(x) for x in re.findall(r'id: "DQ-(\d+)"', s)]
nr = max(nums, default=0)
today = datetime.date.today().isoformat()
lines, rows = [], []
for a in args:
    user, _, pw = a.partition(":")
    user = user.strip().lower()
    pw = pw.strip() or secrets.choice(WORDS) + str(secrets.randbelow(900) + 100)
    pwn = re.sub(r"[^0-9A-Za-z]", "", pw)  # Punkte/Bindestriche/Leerzeichen zählen nicht
    nr += 1
    h = hashlib.sha256(f"{user}:{pwn}".encode()).hexdigest()
    lines.append(f'  {{ id: "DQ-{nr:03d}", hash: "{h}", active: true, note: "angelegt {today}" }},\n')
    rows.append(f"DQ-{nr:03d},{user},{pw},{today}")
s = s.replace("\n];", "\n" + "".join(lines).rstrip("\n") + "\n];", 1)
ACCESS.write_text(s, encoding="utf-8")
print("Nr,Benutzername,Passwort,angelegt"); print("\n".join(rows))
if csv:
    p = pathlib.Path(csv); new = not p.exists()
    with p.open("a", encoding="utf-8") as fh:
        if new: fh.write("Nr,Benutzername,Passwort,angelegt,Kind / Eltern,Versand am,Status\n")
        for r in rows: fh.write(r + ",,,\n")
