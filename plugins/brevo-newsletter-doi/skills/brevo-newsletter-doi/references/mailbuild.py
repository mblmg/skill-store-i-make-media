"""
Erzeugt DOI- und Willkommensmail im Stil der Kundenseite als HTML für Brevos Code-Editor.

Aufruf:  python mailbuild.py <Ausgabeordner>
Ergebnis: mail-doi.html, mail-willkommen.html

Oben die KONFIGURATION an die Seite anpassen:
- Farben als Hex (Mails kennen keine CSS-Variablen): von der Seite holen, z. B. HeadspinUI-Tokens
  --hcl-neutral-2 (Hintergrund), --hcl-neutral-12 (Text), --hcl-neutral-11 (gedämpft).
- Schriften: Webfont zuerst, dann Fallback. Viele Mailprogramme laden keine Webfonts.
- Texte mit voice-and-tone und humanizer-de schreiben, Du/Sie wie auf der Seite.
Brevo-Platzhalter: DOI-Link (nur DOI-Mail, siehe DOI_LINK), {{ unsubscribe }} (nur Mails nach der Bestätigung).
"""
import sys, pathlib

# ------------------------------------------------------------ KONFIGURATION
NAME     = "Beispiel e.V."
SITE     = "https://example.de/"
ADRESSE  = "Beispiel e.V. · Musterstraße 1 · 12345 Musterstadt"
IMPRESSUM = SITE + "impressum/"
DATENSCHUTZ = SITE + "datenschutzerklaerung/"

BG    = "#f2eff3"   # Fläche um die Karte
CARD  = "#ffffff"   # Karte
TEXT  = "#211f26"
MUTED = "#65636d"
BTN   = "#000000"   # Button-Hintergrund
BTN_TEXT = "#ffffff"
HEAD  = "'Syne', Arial, Helvetica, sans-serif"
BODY  = "'Atkinson Hyperlegible Mono', 'Courier New', monospace"
# Link in der DOI-Mail: "{{ params.DOIurl }}" bei Anmeldung per API (Standard),
# "{{ doubleoptin }}" bei einem Brevo-Formular.
DOI_LINK = "{{ params.DOIurl }}"
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Mono:wght@400;700&family=Syne:wght@800&display=swap" rel="stylesheet">'

DOI = dict(
    title="Bitte bestätige deine Anmeldung",
    preheader="Ein Klick, dann bist du dabei.",
    heading="Fast geschafft",
    intro="Du hast dich auf example.de für unseren Newsletter angemeldet. Bitte bestätige das mit einem Klick auf den Button.",
    button="Anmeldung bestätigen",
    outro="Wenn du dich nicht angemeldet hast, ignorier diese E-Mail einfach. Dann bekommst du keine weiteren Nachrichten von uns.",
)
WILLKOMMEN = dict(
    title="Willkommen beim Newsletter",
    preheader="Schön, dass du dabei bist.",
    heading="Du bist dabei",
    paras=["Schön, dass du dabei bist. Ab jetzt schreiben wir dir, was bei uns ansteht.",
           "Die nächsten Termine findest du schon jetzt im Programm."],
    button="Zum Programm",           # bei Leadmagnet: "Jetzt herunterladen"
    href=SITE + "programm/",         # bei Leadmagnet: Download-Seite
)
# ------------------------------------------------------------ BAUSTEINE

def p(t):
    return f'<p style="margin:0 0 18px 0;font-family:{BODY};font-size:16px;line-height:1.55;color:{TEXT};">{t}</p>'

def button(label, href):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 26px 0;"><tr>'
            f'<td bgcolor="{BTN}" style="background:{BTN};">'
            f'<a href="{href}" target="_blank" style="display:inline-block;padding:15px 26px;font-family:{BODY};font-size:15px;font-weight:700;'
            f'letter-spacing:0.04em;text-transform:uppercase;color:{BTN_TEXT};text-decoration:none;">{label}</a></td></tr></table>')

def mail(title, preheader, heading, body, footer_extra):
    return f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>{FONTS}</head>
<body style="margin:0;padding:0;background:{BG};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{preheader}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{BG}" style="background:{BG};">
<tr><td align="center" style="padding:32px 16px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;">
<tr><td style="padding:0 0 18px 0;font-family:{HEAD};font-size:22px;font-weight:800;text-transform:uppercase;letter-spacing:0.02em;color:{TEXT};">
<a href="{SITE}" target="_blank" style="color:{TEXT};text-decoration:none;">{NAME}</a></td></tr>
<tr><td bgcolor="{CARD}" style="background:{CARD};border:2px solid {TEXT};padding:36px 32px 18px 32px;">
<h1 style="margin:0 0 22px 0;font-family:{HEAD};font-size:30px;line-height:1;font-weight:800;text-transform:uppercase;color:{TEXT};">{heading}</h1>
{body}
</td></tr>
<tr><td style="padding:22px 4px 0 4px;font-family:{BODY};font-size:13px;line-height:1.5;color:{MUTED};">
{ADRESSE}<br>
<a href="{SITE}" target="_blank" style="color:{MUTED};">{SITE.split("//")[1].rstrip("/")}</a> · <a href="{IMPRESSUM}" target="_blank" style="color:{MUTED};">Impressum</a> · <a href="{DATENSCHUTZ}" target="_blank" style="color:{MUTED};">Datenschutz</a>{footer_extra}
</td></tr>
</table></td></tr></table>
</body></html>'''

# ------------------------------------------------------------ MAILS

doi = mail(DOI["title"], DOI["preheader"], DOI["heading"],
    p(DOI["intro"]) + button(DOI["button"], DOI_LINK) + p(DOI["outro"]),
    "")  # Kein Abmeldelink: Wer die DOI-Mail bekommt, ist noch nicht angemeldet.

welcome = mail(WILLKOMMEN["title"], WILLKOMMEN["preheader"], WILLKOMMEN["heading"],
    "".join(p(t) for t in WILLKOMMEN["paras"]) + button(WILLKOMMEN["button"], WILLKOMMEN["href"]),
    f'<br><br>Du bekommst diese E-Mail, weil du dich für unseren Newsletter angemeldet hast. <a href="{{{{ unsubscribe }}}}" style="color:{MUTED};">Hier abmelden</a>')

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out.mkdir(parents=True, exist_ok=True)
(out / "mail-doi.html").write_text(doi, encoding="utf-8")
(out / "mail-willkommen.html").write_text(welcome, encoding="utf-8")
print("ok:", out / "mail-doi.html", out / "mail-willkommen.html")
