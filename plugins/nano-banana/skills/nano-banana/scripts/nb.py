"""Helfer für Nano Banana über die Gemini-App. Aufrufe siehe SKILL.md.

  ref <projekt> <bild> [...]   Referenzen verkleinert nach upload/ legen
  marke                        Zeitpunkt vor dem Download merken
  ablegen <projekt> <name>     neuen Gemini-Download nach bilder/ kopieren, Vorschau bauen
  stand <projekt>              Prompts und fertige Bilder auflisten
  config [<name> <wert>]       Einstellungen dieses Geräts zeigen oder setzen

<projekt> ist ein Name in der Ablage oder ein vollständiger Ordnerpfad.
"""
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow fehlt: python -m pip install pillow")

HEIM = Path(os.environ.get("NB_HEIM", Path.home() / ".nano-banana"))
MARKE = HEIM / "marke"


def downloadordner():
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows"
                                r"\CurrentVersion\Explorer\User Shell Folders") as k:
                wert = winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")[0]
            return os.path.expandvars(wert)
        except OSError:
            pass
    return str(Path.home() / "Downloads")


STANDARD = {"ablage": str(Path.home() / "Nano Banana"), "downloads": downloadordner(),
            "referenz_kante": 2048, "vorschau_kante": 800}
EIGENE = json.loads((HEIM / "config.json").read_text(encoding="utf-8")) if (HEIM / "config.json").exists() else {}
CONFIG = {**STANDARD, **EIGENE}
ENDUNGEN = {".png", ".jpg", ".jpeg", ".webp"}


def sicher(name):
    if not re.fullmatch(r"[A-Za-z0-9ÄÖÜäöüß_-]+", name):
        sys.exit(f"Ungültiger Name: {name!r} (nur Buchstaben, Ziffern, - und _)")
    return name


def basis(projekt):
    p = Path(projekt)
    return p if p.is_absolute() else Path(CONFIG["ablage"]) / sicher(projekt)


def ordner(projekt, unter):
    p = basis(projekt) / unter
    p.mkdir(parents=True, exist_ok=True)
    return p


def verkleinert(quelle, ziel, kante, qualitaet):
    with Image.open(quelle) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            grund = Image.new("RGBA", im.size, "white")
            im = Image.alpha_composite(grund, im)
        im = im.convert("RGB")
        im.thumbnail((kante, kante), Image.LANCZOS)
        im.save(ziel, quality=qualitaet)
        return im.size


def ref(projekt, *bilder):
    ziel = ordner(projekt, "upload")
    for b in map(Path, bilder):
        z = ziel / (re.sub(r"[^A-Za-z0-9_-]+", "-", b.stem).strip("-") + ".jpg")
        n = 2
        while z.exists():
            z = ziel / f"{z.stem.rsplit('--', 1)[0]}--{n}.jpg"
            n += 1
        groesse = verkleinert(b, z, CONFIG["referenz_kante"], 92)
        print(z.as_posix(), f"{groesse[0]}x{groesse[1]}", f"{z.stat().st_size // 1024} KB")


def marke():
    HEIM.mkdir(parents=True, exist_ok=True)
    MARKE.write_text(str(time.time()), encoding="utf-8")
    print("gemerkt")


def ablegen(projekt, name):
    sicher(name)
    if not MARKE.exists():
        sys.exit("Erst `marke` aufrufen, dann herunterladen.")
    seit = float(MARKE.read_text(encoding="utf-8"))
    downloads = Path(CONFIG["downloads"])

    def neue():
        return sorted((p for p in downloads.glob("Gemini_Generated_Image*")
                       if p.suffix.lower() in ENDUNGEN and p.stat().st_mtime >= seit),
                      key=lambda p: p.stat().st_mtime)

    ende = time.time() + 40
    while not (funde := neue()) and time.time() < ende:
        time.sleep(1)
    if not funde:
        sys.exit(f"Kein neuer Gemini-Download in {downloads}")
    if len(funde) > 1:
        sys.exit("Mehrere neue Downloads, bitte einzeln holen:\n" + "\n".join(map(str, funde)))
    quelle = funde[0]
    ziele = ordner(projekt, "bilder")
    v = 1
    while list(ziele.glob(f"{name}-v{v}.*")):
        v += 1
    ziel = ziele / f"{name}-v{v}{quelle.suffix.lower()}"
    shutil.copy2(quelle, ziel)
    with Image.open(ziel) as im:
        groesse = im.size
    vorschau = ordner(projekt, "vorschau") / f"{name}-v{v}.jpg"
    verkleinert(ziel, vorschau, CONFIG["vorschau_kante"], 82)
    # Der Prompt wird je Fassung mitgesichert, sonst ist er nach Korrekturen weg.
    prompt = ordner(projekt, "prompts") / f"{name}.txt"
    eintrag = {"zeit": datetime.now().isoformat(timespec="seconds"), "bild": ziel.name,
               "groesse": f"{groesse[0]}x{groesse[1]}", "download": quelle.name,
               "prompt": prompt.read_text(encoding="utf-8").strip() if prompt.exists() else None}
    with open(basis(projekt) / "protokoll.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")
    MARKE.unlink()
    print("Bild:    ", ziel.as_posix(), eintrag["groesse"])
    print("Vorschau:", vorschau.as_posix())


def stand(projekt):
    p = basis(projekt)
    if not p.is_dir():
        sys.exit("Projekt gibt es nicht. Vorhanden: "
                 + ", ".join(sorted(x.name for x in Path(CONFIG["ablage"]).glob("*") if x.is_dir())))
    for t in sorted((p / "prompts").glob("*.txt")):
        fertig = sorted(b.name for b in (p / "bilder").glob(f"{t.stem}-v*.*"))
        print(t.stem, "->", ", ".join(fertig) or "noch kein Bild")


def config(name=None, wert=None):
    if name:
        if name not in STANDARD or wert is None:
            sys.exit("Erlaubt: " + ", ".join(STANDARD) + ", jeweils mit Wert")
        EIGENE[name] = type(STANDARD[name])(wert)
        HEIM.mkdir(parents=True, exist_ok=True)
        (HEIM / "config.json").write_text(json.dumps(EIGENE, indent=2, ensure_ascii=False), encoding="utf-8")
    for k, v in {**CONFIG, **EIGENE}.items():
        print(f"{k}: {v}{'' if k in EIGENE else '  (Standard)'}")


BEFEHLE = {"ref": (ref, 2, 99), "marke": (marke, 0, 0),
           "ablegen": (ablegen, 2, 2), "stand": (stand, 1, 1), "config": (config, 0, 2)}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a or a[0] not in BEFEHLE or not BEFEHLE[a[0]][1] <= len(a) - 1 <= BEFEHLE[a[0]][2]:
        sys.exit(__doc__)
    BEFEHLE[a[0]][0](*a[1:])
