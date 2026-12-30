"""Bringt Verbesserungen am Skill zurück ins Skill-Repo.

  start               frischen Stand holen, Ordner zum Bearbeiten nennen
  pruefen             Änderungen prüfen, nichts hochladen
  fertig "<was>"      prüfen, Version erhöhen, committen, pushen

Gearbeitet wird in einem eigenen Klon, nie im installierten Plugin
(das überschreibt der Sync) und nie in einem Arbeitsordner von Magnus.
"""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

URL = os.environ.get("NB_REPO_URL", "https://github.com/mblmg/skill-store-i-make-media.git")
KLON = Path(os.environ.get("NB_HEIM", Path.home() / ".nano-banana")) / "repo"
PLUGIN = "plugins/nano-banana"
SKILL = f"{PLUGIN}/skills/nano-banana"

# Nur diese Dateien ändert der Skill selbst. SKILL.md enthält die Regeln und
# Grenzen, dieses Skript die Sperren: beides ändert nur Magnus ausdrücklich.
FREI = {f"{SKILL}/references/oberflaeche.md": 140,
        f"{SKILL}/references/prompting.md": 130,
        f"{SKILL}/scripts/nb.py": 260}

# Das Repo ist öffentlich.
PRIVAT = {
    "Chatlink": r"gemini\.google\.com/(app|share|gem)/\w+",
    "E-Mail-Adresse": r"[\w.+-]+@[\w-]+\.[a-z]{2,}",
    "Benutzerordner": r"(?i)[a-z]:[\\/]+users[\\/]+\w+|/(home|Users)/\w+",
    "Laufwerkspfad": r"(?i)\b[d-z]:[\\/]+\w+",
    "Schlüssel": r"AIza[\w-]{20,}|gh[pousr]_\w{20,}|github_pat_\w+|sk-[\w-]{20,}",
}


def git(*a, pruefe=True):
    r = subprocess.run(["git", "-C", str(KLON), *a], capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if pruefe and r.returncode:
        sys.exit(f"git {a[0]} fehlgeschlagen:\n{(r.stderr or r.stdout).strip()}")
    return r.stdout.strip() if pruefe else r


def geaendert():
    zeilen = git("status", "--porcelain", "--untracked-files=all", "--no-renames")
    return [z.split(maxsplit=1)[1].strip('"') for z in zeilen.splitlines()]


def start():
    if not (KLON / ".git").is_dir():
        KLON.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["git", "clone", "-q", URL, str(KLON)], capture_output=True, text=True)
        if r.returncode:
            sys.exit("Klonen fehlgeschlagen:\n" + r.stderr.strip())
    if offen := geaendert():
        print("Achtung, noch nicht hochgeladene Änderungen:", ", ".join(offen))
    else:
        git("pull", "-q", "--rebase")
    print("Bearbeiten in:", (KLON / SKILL).as_posix())


def pruefen():
    dateien, fehler = geaendert(), []
    if not dateien:
        sys.exit("Keine Änderungen.")
    for d in dateien:
        if d not in FREI:
            fehler.append(f"{d}: darf der Skill nicht selbst ändern")
            continue
        pfad = KLON / d
        if not pfad.exists():
            fehler.append(f"{d}: gelöscht")
            continue
        text = pfad.read_text(encoding="utf-8")
        if (n := len(text.splitlines())) > FREI[d]:
            fehler.append(f"{d}: {n} Zeilen, erlaubt {FREI[d]}. Altes zusammenfassen oder streichen")
        if d.endswith(".py"):
            try:
                ast.parse(text)
            except SyntaxError as e:
                fehler.append(f"{d}: {e}")
        neu = "\n".join(z[1:] for z in git("diff", "-U0", "--", d).splitlines()
                        if z.startswith("+") and not z.startswith("+++"))
        fehler += [f"{d}: {was} gefunden: {m.group(0)}"
                   for was, muster in PRIVAT.items() if (m := re.search(muster, neu))]
    if fehler:
        sys.exit("Nicht hochgeladen:\n- " + "\n- ".join(fehler))
    print(git("diff", "--stat"))
    return dateien


def fertig(was):
    if any(re.search(m, was) for m in PRIVAT.values()):
        sys.exit("Die Beschreibung enthält Privates.")
    dateien = pruefen()
    # Erst committen, dann auf den neuesten Stand setzen: So geht bei
    # gleichzeitigen Änderungen auf zwei Geräten nichts verloren.
    git("add", "--", *dateien)
    git("commit", "-q", "-m", f"nano-banana: {was}")
    if git("pull", "-q", "--rebase", pruefe=False).returncode:
        git("rebase", "--abort", pruefe=False)
        sys.exit("Konflikt mit einer Änderung von einem anderen Gerät. Der Commit liegt lokal in "
                 f"{KLON.as_posix()}, bitte dort zusammenführen.")
    pj = KLON / PLUGIN / ".claude-plugin" / "plugin.json"
    text = pj.read_text(encoding="utf-8")
    a, b, c = json.loads(text)["version"].split(".")
    version = f"{a}.{b}.{int(c) + 1}"
    pj.write_text(re.sub(r'("version": ")[^"]+', rf"\g<1>{version}", text), encoding="utf-8", newline="\n")
    git("commit", "-q", "--amend", "-m", f"nano-banana {version}: {was}", "--", str(pj))
    r = git("push", "-q", pruefe=False)
    if r.returncode:
        sys.exit(f"Lokal gesichert, aber Push fehlgeschlagen:\n{r.stderr.strip()}")
    print(f"nano-banana {version} hochgeladen: {was}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    match sys.argv[1:]:
        case ["start"]: start()
        case ["pruefen"]: pruefen()
        case ["fertig", was] if was.strip(): fertig(was.strip())
        case _: sys.exit(__doc__)
