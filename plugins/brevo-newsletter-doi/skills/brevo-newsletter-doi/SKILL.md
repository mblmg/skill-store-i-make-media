---
name: brevo-newsletter-doi
description: Richtet auf einer Kundenseite (WordPress, Breakdance) einen Newsletter mit Double-Opt-in über Brevo ein - Domain und Absender, Liste, DOI- und Willkommensmail im Stil der Seite, schlankes Brevo-Formular auf einer eigenen Newsletter-Seite, Danke-Seite, Verlinkung auf der Website, optional Leadmagnet und der wöchentliche Programm-Newsletter per RSS-Kampagne aus dem Plugin Event Toolkit. Verwenden, wenn Magnus einen "Newsletter", eine "Newsletter-Anmeldung", "Double-Opt-in", "DOI-Flow", ein "Brevo-Formular" oder einen "RSS-Newsletter" für einen Kunden aufsetzen will.
---

# Newsletter mit Double-Opt-in in Brevo

Ablauf für Besucher: Formular auf der Website → Bestätigungsmail (DOI) → Klick → Danke-Seite und Willkommensmail (oder Leadmagnet-Mail) → Kontakt steht in der Liste → regelmäßiger Newsletter.

Erprobt auf japanisch-lehrer.de (Leadmagnet, 07.12.2026) und schreiauf.de (Newsletter mit Event-Toolkit-RSS, 08.12.2026).

Dateien in diesem Skill:
- `references/formular.html`: schlankes Brevo-Formular zum Einbetten
- `references/formular.css`: CSS dazu
- `references/mailbuild.py`: erzeugt DOI- und Willkommensmail im Stil der Seite
- `references/event-toolkit-rss.md`: wöchentlicher Programm-Newsletter aus dem Event Toolkit

## Arbeitsweise

- **Brevo immer über Claude in Chrome** bedienen, nicht im eingebauten Browser: Dort ist Magnus eingeloggt. Eigenen Tab öffnen, am Ende schließen.
- **WordPress nur über den lokalen MCP-Server des Kundenordners** (siehe Projekt-`CLAUDE.md`), CSS-Präfix aus `site-info`.
- **Texte** (Seiten, Mails, Formularmeldungen): `voice-and-tone`, danach `humanizer-de`. Du- oder Sie-Form wie auf der Kundenseite.
- **Passwörter, API-Schlüssel, DNS-Logins** gibt Magnus selbst ein. Kein Brevo-API-Schlüssel nötig, der ganze Ablauf geht in der Oberfläche.
- **Plugin-Optionen nie komplett ausgeben** (z. B. `etcf_*_settings`): Darin können Tokens für Instagram, Telegram oder Brevo stehen. Nur die Schlüssel abfragen, die gebraucht werden.

## 1. Bestandsaufnahme (zuerst, vor dem Anlegen)

In Brevo nachsehen, was es schon gibt, damit nichts doppelt entsteht:
- **Domains und Absender:** Einstellungen → Absender, Domains & dedizierte IPs.
- **Listen:** Kontakte → Listen (IDs und Kontaktzahl notieren).
- **Templates:** Marketing → Templates.
- **Formulare:** Marketing → Formulare.
- **Integrationen:** Profil-Menü unten links → Integrationen → Tab „Meine Integrationen“ (z. B. eine RSS-Kampagne, die schon läuft).
- **Kampagnen:** Marketing → Kampagnen (wurde schon etwas verschickt, an welche Liste?).

Auf der Website: Gibt es schon eine Newsletter-Seite, ein Formular, Hinweise in der Datenschutzerklärung? Ist das Plugin Event Toolkit aktiv (dann Abschnitt 8)?

## 2. Domain authentifizieren und Absender anlegen

Einstellungen → **Absender, Domains & dedizierte IPs** → Tab **Domains** → Domain hinzufügen. Die DNS-Einträge trägt Magnus beim Hoster ein:
- TXT `@` = `brevo-code:…`
- CNAME `brevo1._domainkey` → `b1.<domain-mit-bindestrichen>.dkim.brevo.com`, ebenso `brevo2`
- **DMARC:** Gibt es schon einen `_dmarc`-Eintrag, behalten. Fehlt er, Brevos Vorschlag nehmen.

Dann in Brevo **Authentifizieren** bzw. **Neu prüfen**.

Stolperfalle: Brevo fragt zufällig einen Nameserver. Hängt ein Secondary, wechselt das Ergebnis zwischen „authentifiziert“ und „DMARC-Fehler“. Prüfen:

```powershell
Resolve-DnsName example.de -Type NS
Resolve-DnsName example.de -Type SOA -Server ns1.hoster.de -DnsOnly   # Serial je NS vergleichen
Resolve-DnsName brevo1._domainkey.example.de -Type CNAME -Server ns1.hoster.de -DnsOnly
```

Tab **Absender** → Absender hinzufügen (z. B. `info@` oder `newsletter@`). Das Postfach muss existieren. Grün sein müssen: verifiziert, DKIM eigene Domain, DMARC.

## 3. Liste anlegen

Kontakte → Listen → **Liste erstellen**, Name „<Kunde> – Newsletter“ (bzw. „– Leadmagnet“). ID merken.

Achtung: Brevo hat eine „Ihre erste Liste“ (#2), in der oft nur die Kontoadresse steht. Neue Formulare und Kampagnen nie aus Versehen dorthin schicken.

## 4. Mails: DOI und Willkommen

Marketing → Templates. Am einfachsten die Brevo-Standards duplizieren (⋮ → Duplizieren):

| Zweck | Vorlage | Wichtig |
|---|---|---|
| Bestätigungsmail (DOI) | „Standard-Template für Double-Opt-In-Bestätigungen“ | Button auf `{{ doubleoptin }}`. Kein Abmeldelink, keine Werbung. |
| Willkommensmail bzw. Leadmagnet | „Standard-Template – Endgültige Bestätigungs-E-Mail“ | Abmeldelink `{{ unsubscribe }}` im Fuß. Leadmagnet: Download-Button hierhin, nie in die DOI-Mail. |

Brevo legt diese Standard-Templates beim ersten DOI-Formular selbst an, falls sie fehlen.

**Eigenes Design:** `references/mailbuild.py` anpassen (Farben, Schriften, Texte, Adresse oben im Skript) und ausführen: `python references/mailbuild.py <Ausgabeordner>`. Farben und Schriften von der Kundenseite holen (HeadspinUI-Tokens bzw. Breakdance-Globals), als feste Hex-Werte: Mails kennen keine CSS-Variablen. Regeln für Mail-HTML: Tabellen-Layout, alles inline, Bilder JPG/PNG (kein WebP), Webfonts nur mit Fallback (viele Mailprogramme laden sie nicht).

**HTML in Brevo einsetzen** (Template → Inhalt → Bearbeiten öffnet einen Code-Editor):
1. Inhalt per JavaScript in die Textarea setzen: nativen `value`-Setter von `HTMLTextAreaElement.prototype` aufrufen, dann ein `input`-Event auslösen.
2. Danach einmal in die Textarea klicken und `End`, `Leertaste`, `Backspace` drücken. Erst dann übernimmt Brevo die Änderung.
3. Speichern, im Template Absender, Absendername, Betreff und Vorschautext (unter 35 Zeichen) setzen.
4. Namen ändern: auf das Namensfeld oben klicken bzw. per Dreifachklick markieren, dann tippen.
5. **Speichern → Speichern und aktivieren.** Nur aktive Templates lassen sich im Formular auswählen.

Brevos Vorschau zeigt Platzhalter wie `{{ doubleoptin }}` nur als Text. Ob die Links gehen, zeigt erst die echte Mail.

## 5. Anmeldeformular in Brevo

Marketing → Formulare → **Anmeldeformular erstellen**:
1. **Einstellungen:** Name „<Kunde> – Newsletter-Anmeldung“, Liste aus Schritt 3.
2. **Gestaltung:** nur das Feld E-Mail. Erfolgs- und Fehlermeldung auf Deutsch (z. B. „Fast geschafft. Schau in dein Postfach und klick auf den Link in unserer E-Mail.“).
3. **Bestätigung:** Double-Opt-in, DOI-Template aus Schritt 4. Weiterleitung nach dem Bestätigungsklick auf die Danke-Seite (Schritt 6). **Finale Bestätigungs-E-Mail** an, Willkommens- bzw. Leadmagnet-Template wählen.
4. Speichern → **Teilen** → Tab **HTML** (nicht „Einfaches HTML“). Daraus wird nur die `action`-URL von `form#sib-form` gebraucht.

## 6. Auf der Website einbinden

Breakdance-Formulare haben keine Brevo-Aktion, deshalb Brevos Formular schlank nachbauen.

**Newsletter-Seite** (z. B. `/newsletter/`): Section, kurzer Intro-Text (RichText), darunter ein **Div** „Anmeldeformular“ (vertikal, Abstand `--hsp-xs`, Klasse für die Lesebreite) mit zwei Kindern:
1. **Shortcode-Element** (Standard-Element, gibt HTML ungefiltert aus) mit `references/formular.html`, nur das Formular.
2. **RichText** mit Klasse `<prefix>-newsletter-form__hinweis`: was nach der Anmeldung passiert, Abmeldung, Link zur Datenschutzerklärung (Beispieltext unten in `formular.html`).

Alle Texte, die Magnus später ändern will, gehören in normale Textelemente. Im Shortcode bleibt nur Technik. Das HTML im Shortcode ohne Zeilenumbrüche speichern (`>\s+<` → `><`, Zeilen im `<script>` mit Leerzeichen verbinden): Bearbeitet Magnus den Shortcode im Builder, wurden die Abstände sonst viel zu groß (schreiauf.de, 08.12.2026).

Zum Formular-HTML:
- `<prefix>` durch das CSS-Präfix der Seite ersetzen, `ACTION_URL` durch die URL aus Schritt 5.
- Texte, Datenschutz-Link und `locale` anpassen.
- Pflicht für Brevos `main.js`: `#sib-form-container`, `#error-message` und `#success-message` (Klasse `sib-form-message-panel`), `#sib-container`, `form#sib-form`, Feld `name="EMAIL"`, verstecktes `email_address_check`, `locale`. Der Button braucht die Klasse `sib-form-block__button-with-loader` und darin das SVG mit `progress-indicator__icon sib-hide-loader-icon`, sonst bricht `main.js` mit „Cannot read properties of null (reading 'removeClass')“ ab.
- Damit der Button wie die anderen aussieht: Klassen des Breakdance-Buttons übernehmen (`button-atom button-atom--primary bde-button__button` in einem Wrapper `bde-button`, bei Presets `button-atom--custom` und `bde-preset-<id>`). Auf einer Seite nachsehen, wie Buttons gerendert werden.
- Button in dieselbe Zeile wie das Eingabefeld (`__zeile`), sonst rutscht er bei einer Fehlermeldung aus der Reihe.

CSS aus `references/formular.css` mit `insert-stylesheet` in eine Sammlung „Newsletter“ importieren, Präfix ersetzen, nur Tokens statt fester Werte (Skill `headspin-tokens`).

Bekannte Breakdance-Stolperfallen:
- RichText, Text und Div sind über `edit-post` teils gesperrt („Unknown or hidden element_type“), und das Section-Schema lehnt `draft` und Klassen ab. Dann den Baum per `php-eval` ändern: `\Breakdance\Data\get_meta($id,'_breakdance_data')`, JSON aus `tree_json_string` ändern, `\Breakdance\Data\set_meta(...)` zurückschreiben, `_nextNodeId` hochzählen. In PHP bei `foreach (... as &$x)` nie `$n['children'] ?? []` schreiben: Die Referenz zeigt dann auf eine Kopie, und nichts wird gespeichert. Vorher den alten Baum als Post-Meta sichern.
- Die globale Regel `.bde-themeless-template-content-area .section-container { padding-left/right: 0 !important }` lässt Sections auf dem Handy ohne Seitenrand. Gegenmittel mit eigener Klasse und `!important`.
- Nicht das IMM-Element „Responsive Iframe Wrapper“ nehmen: Es gibt den Code genauso roh aus wie das Shortcode-Element, erzwingt aber 16:9 (`height: 0`, `overflow: hidden`) und schneidet das Formular mobil ab. Es ist für echte iframes (Video, Karte) gedacht. Wo es noch steckt, hilft `body .immce-responsive-iframe-wrapper:has(> .<prefix>-newsletter-form) { padding-bottom: 0 !important; height: auto !important; overflow: visible !important; }`. Brevos iframe-Einbettung passt auch nicht: feste Höhe, Brevo-Gestaltung statt der Seiten-Buttons.

**Danke-Seite** (z. B. `/newsletter-bestaetigt/`): ein kurzer Satz, Link ins Programm oder zum Download. Nicht im Menü, in Yoast `noindex`. In Brevo als Weiterleitung eintragen.

**Verlinken:** Section auf der Startseite (Überschrift, ein Satz, Button zur Newsletter-Seite) und überall, wo die Seite schon zum Abonnieren einlädt (z. B. Kalender- oder Telegram-Kasten). Dort Links als Breakdance-Standardbuttons (`EssentialElements\Button`, Stil `secondary`) statt Textlinks: so ist klar, dass man klicken soll. Ein langer Button-Text bricht in schmalen Spalten auf mehrere Zeilen um, mit Magnus klären.

Meta-Beschreibung der Newsletter-Seite in Yoast setzen.

Nach jeder Änderung: `regenerate-css-cache` für die betroffenen Posts und den Seiten-Cache leeren (WP-Optimize: `wpo_cache_flush(); WP_Optimize_Minify_Cache_Functions::purge();`). Dann im Browser auf Desktop und Handy prüfen (Abstände, Button neben dem Feld, Meldungen).

## 7. Testen

Den Anmeldetest macht Magnus mit einer eigenen Adresse, Claude kann keine Mails empfangen. Vorher mit Fehleingaben prüfen, ob die deutschen Meldungen erscheinen.

Prüfliste für Magnus: DOI-Mail kommt, Absender und Design stimmen, Klick führt zur Danke-Seite, Willkommensmail kommt mit funktionierendem Abmeldelink, Kontakt steht in der Liste. Im Spam? Header: `dkim=pass` und `dmarc=pass` für die eigene Domain.

Ob die DOI-Mail rausging: Brevo → Transaktional → Logs (Tag `optin`, Zeitzone des Kontos).

## 8. Regelmäßiger Newsletter

- **Mit dem Plugin Event Toolkit:** RSS-Kampagne in Brevo, siehe `references/event-toolkit-rss.md`.
- **Ohne:** Kampagnen von Hand in Brevo, Empfänger = Liste aus Schritt 3, Template im Stil der Willkommensmail.

## 9. Rechtliches und Abschluss

Für Magnus offen lassen und im Bericht nennen:
- Datenschutzerklärung um Brevo (Auftragsverarbeiter Sendinblue GmbH, Berlin) und den Newsletter ergänzen (bei eRecht24 o. Ä. neu erzeugen).
- AV-Vertrag in Brevo abschließen (Einstellungen).

Bericht: was in Brevo angelegt wurde (IDs von Liste, Templates, Formular), welche Seiten und CSS-Sammlungen auf der Website neu sind, was Magnus noch testen oder erledigen muss.
