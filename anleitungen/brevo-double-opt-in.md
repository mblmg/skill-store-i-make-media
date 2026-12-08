# Brevo: Double-Opt-in mit Leadmagnet einrichten

Ablauf für Besucher: Formular ausfüllen → Bestätigungsmail (DOI) → Link klicken → Mail mit Download-Link.
Erprobt am 07.12.2026 für japanisch-lehrer.de (Gratis-Anki-Deck).

## 1. Domain authentifizieren (zuerst, sonst geht nichts)

Einstellungen (Zahnrad unten links) → **Absender, Domains & dedizierte IPs** → Tab **Domains** → **Domain hinzufügen**.

Brevo zeigt dann DNS-Einträge an. Beim Hoster setzen:
- TXT `@` = `brevo-code:…`
- CNAME `brevo1._domainkey` → `b1.<domain-mit-bindestrichen>.dkim.brevo.com`
- CNAME `brevo2._domainkey` → `b2.<…>.dkim.brevo.com`
- DMARC: Hat die Domain schon einen `_dmarc`-Eintrag, **behalten**. Nicht durch den Vorschlag von Brevo ersetzen. Fehlt er, den Brevo-Vorschlag nehmen.

Dann in Brevo **Authentifizieren** bzw. **Neu prüfen** klicken.

**Stolperfalle:** Brevo fragt zufällig einen der Nameserver der Domain. Hat einer davon die Änderung noch nicht (Secondary hängt), steht die Domain mal auf „authentifiziert“, mal kommt „Domain nicht authentifiziert … DMARC-Richtlinie“. Prüfen, ob alle Nameserver denselben Stand haben (PowerShell):

```powershell
Resolve-DnsName example.de -Type NS
Resolve-DnsName example.de -Type SOA -Server ns1.hoster.de -DnsOnly   # Serial vergleichen, für jeden NS
Resolve-DnsName brevo1._domainkey.example.de -Type CNAME -Server ns1.hoster.de -DnsOnly
```

Unterschiedliche Serials oder fehlende Einträge auf einem NS → Hoster. Wenn alle stimmen und Brevo trotzdem meckert: unter Domains **neu prüfen** lassen (Brevo merkt sich alte Ergebnisse).

## 2. Absender anlegen

Gleiche Seite, Tab **Absender** → **Absender hinzufügen**: Name und Adresse (z. B. newsletter@…). Das Postfach muss existieren, Brevo schickt evtl. einen Bestätigungscode dorthin.
Grün sind dann: Verifiziert, DKIM-Signatur = eigene Domain, DMARC konfiguriert.

## 3. Kontaktliste anlegen

Kontakte → **Listen** → **Liste erstellen**, Name z. B. „<Kunde> – Leadmagnet“. Die Listen-ID (#…) merken.

## 4. Zwei Mail-Templates anlegen

Marketing → **Templates**. Am einfachsten die Brevo-Standards duplizieren (⋮ → **Duplizieren**), dann Stift → bearbeiten:

| Zweck | Vorlage zum Duplizieren | Wichtig |
|---|---|---|
| Bestätigungsmail (DOI) | „Standard-Template für Double-Opt-In-Bestätigungen“ | Enthält schon den Bestätigungs-Button (Link `{{ doubleoptin }}`). Den Button nicht löschen. |
| Mail nach Bestätigung (Leadmagnet) | „Standard-Template – Endgültige Bestätigungs-E-Mail“ | Hier Button/Link zum Download einfügen (Inhalt → **Bearbeiten**). |

In beiden:
- Absender-E-Mail auf die neue Adresse umstellen (Dropdown). Kommt eine rote Meldung zur DMARC-Richtlinie → zurück zu Schritt 1.
- Absendername, Betreff, Vorschautext setzen.
- Namen oben über den Stift ändern (z. B. „<Kunde> – DOI“ / „<Kunde> – Leadmagnet-Mail“).
- **Speichern → Speichern und aktivieren.** Nur aktive Templates kann man im Formular auswählen.

**Eigenes Design für die Mails:** Die Brevo-Standards sind HTML-Templates (Inhalt → Bearbeiten öffnet einen Code-Editor). Vorlage im Stil der Kundenseite: `japanisch-lehrer.de/entwuerfe/brevo-mails/mailbuild.js` (Farben/Schriften oben anpassen, `node -e "…"` erzeugt das HTML). Regeln für Mail-HTML: Tabellen-Layout, alles inline, keine CSS-Variablen, Bilder als JPG/PNG (kein WebP), Schriften mit Fallback. In der DOI-Mail muss der Button auf `{{ doubleoptin }}` zeigen. Abmeldelink: nicht in die DOI-Mail (da ist noch niemand angemeldet, und sie darf keine Werbung enthalten), aber in die Leadmagnet-Mail und alles danach: `<a href="{{ unsubscribe }}">Hier abmelden</a>` im Fuß. Brevos Vorschau zeigt nur den Platzhalter, ob der Link funktioniert, sieht man erst in der echten Mail. Betreff und Vorschautext (unter 35 Zeichen) stehen im Template neben dem Inhalt. Für Testversand muss die eigene Adresse in Brevos Test-Liste stehen.

## 5. Anmeldeformular

Marketing → **Formulare** → **Anmeldeformular erstellen**, Typ **eingebettet**.

1. **Einstellungen:** Name, Liste aus Schritt 3 wählen.
2. **Gestaltung:** Felder (meist nur E-Mail), Datenschutz-Checkbox/-hinweis, Button-Text, Erfolgs- und Fehlermeldung.
3. **Bestätigung:**
   - **Double-Opt-in** wählen.
   - DOI-Template aus Schritt 4 auswählen.
   - Weiterleitungs-URL nach Klick auf den Bestätigungslink: eigene Danke-Seite auf der Website (optional, sonst Brevo-Standardseite).
   - **Finale Bestätigungs-E-Mail** aktivieren und das Leadmagnet-Template auswählen.
4. **Speichern**, dann **Teilen**: HTML-Code zum Einbetten kopieren (oder nur den Formular-Link).

## 6. Auf der Website einbinden

Breakdance-Formulare haben **keine Brevo-Aktion** (nur Mailchimp, MailerLite, ActiveCampaign usw.). Deshalb Brevos eigenes Formular einbetten:

- Aufbau: ein **Div** (vertikal, Abstand `--hsp-xs`) mit zwei Kindern: oben ein **Shortcode-Element** (Breakdance-Standard, gibt HTML ungefiltert aus) nur mit dem Formular, darunter ein **RichText** mit dem Hinweistext. So stehen alle Texte, die man später ändern will, in normalen Textelementen. Im Shortcode bleibt nur Technik, die niemand anfasst. Das HTML im Shortcode ohne Zeilenumbrüche speichern (`>\s+<` → `><`): Wird es im Builder bearbeitet, entstehen sonst große Abstände (so auf schreiauf.de, 08.12.2026).
- Nicht mit dem eigenen Element **Responsive Iframe Wrapper** (IMM Custom Elements): Es gibt den Code genauso roh aus wie das Shortcode-Element, setzt sich aber selbst die Klasse `immce-responsive-iframe-wrapper` (16:9, `height: 0`, `overflow: hidden`) und schneidet das Formular auf dem Handy ab. Es ist nur für echte iframes (Videos, Karten) gedacht. Wo es noch steckt (japanisch-lehrer.de), hilft `body .immce-responsive-iframe-wrapper:has(> .mein-formular) { padding-bottom: 0 !important; height: auto !important; overflow: visible !important; }`. Brevos eigenes iframe-Formular ist auch keine Lösung: feste Höhe, Brevo-Gestaltung statt der Seiten-Buttons.
- Code: in Brevo unter Teilen → Tab **HTML** (nicht „Einfaches HTML“, sonst funktionieren die Brevo-Meldungen nicht). Man kann ihn komplett übernehmen oder schlank nachbauen (so bei japanisch-lehrer.de, Vorlage: Startseite, Element 440):
  - Pflicht-IDs/Klassen für Brevos `main.js`: `#sib-form-container`, `#error-message` und `#success-message` (Klasse `sib-form-message-panel`), `#sib-container`, `form#sib-form` mit der `action`-URL aus Brevo, Feld `name="EMAIL"`, verstecktes Feld `email_address_check`, `locale`.
  - Der Button **muss** die Klasse `sib-form-block__button-with-loader` und darin ein `<svg class="… progress-indicator__icon sib-hide-loader-icon">` haben, sonst bricht `main.js` mit „Cannot read properties of null (reading 'removeClass')“ ab. CSS dazu: `.sib-hide-loader-icon { display: none !important; }`.
  - Danach `<script defer src="https://sibforms.com/forms/end-form/build/main.js">`. `sib-styles.css` ist nicht nötig, wenn man Meldungen (`.sib-form-message-panel` / `--active`) und `.input--hidden` selbst stylt.
  - Button sieht aus wie die anderen, wenn man ihm die Klassen des Breakdance-Button-Presets gibt (Wrapper `bde-button bde-preset-<id>`, Button `button-atom button-atom--custom bde-button__button`).
- Unter dem Feld kurz sagen, was passiert (Bestätigungsmail, Newsletter, Abmeldung jederzeit) und auf die Datenschutzerklärung verlinken. Dieser Text kommt in den RichText unter dem Shortcode, nicht ins Formular-HTML.
- Die Erfolgsmeldung kommt aus Brevo (Formular → Nachrichten), nicht aus dem eigenen HTML: dort z. B. „Schau in dein Postfach und klick auf den Bestätigungslink“ eintragen.
- Nach CSS-Änderungen: Breakdance-CSS-Cache neu erzeugen und Seiten-Cache (WP-Optimize o. Ä.) leeren, sonst fehlen neue Regeln.

Download-Seite: eigene Seite, nicht im Menü, in Yoast auf `noindex`; Button direkt zur Datei. In Brevo als „Bestätigungsseite nach Klicken auf den Bestätigungslink“ eintragen und dieselbe Seite als Button in die Mail nach der Bestätigung. Das Template dafür ist ein HTML-Template: Inhalt → Bearbeiten öffnet einen Code-Editor, Button als `<a … style="…">` einfügen.

Den Download-Link **nicht** in die Bestätigungsmail selbst setzen, sonst bekommt jeder das Deck auch ohne Bestätigung.

## 7. Testen

Ob die Bestätigungsmail rausging, steht in Brevo unter Transaktional → Logs (Tag `optin`). Die Zeitzone dort ist die des Kontos, nicht unbedingt deutsche Zeit.

Mit eigener Adresse anmelden → DOI-Mail kommt? Absender richtig? Link bestätigen → Weiterleitung, Leadmagnet-Mail mit funktionierendem Download? Kontakt steht danach in der Liste.
Mails im Spam? Header ansehen: `dkim=pass` für die eigene Domain und `dmarc=pass` müssen drinstehen.

## 8. Rechtliches

Datenschutzerklärung um Brevo (Auftragsverarbeiter, Sendinblue GmbH, Berlin) und den Newsletter ergänzen. AV-Vertrag: steckt als Anhang 3 (DPA) in Brevos Nutzungsbedingungen (https://www.brevo.com/legal/termsofuse/#appendix-3-data-processing-agreement-dpa) und gilt mit deren Annahme. Nichts extra abschließen, nur als PDF mit Datum ablegen.
