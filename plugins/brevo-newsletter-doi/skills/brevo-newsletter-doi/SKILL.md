---
name: brevo-newsletter-doi
description: Richtet auf einer Kundenseite (WordPress, Breakdance) einen Newsletter mit Double-Opt-in über Brevo ein, vorrangig über die Brevo-API - Domain und Absender, Liste, DOI- und Willkommensmail im Stil der Seite, Breakdance-Formular mit eigener Aktion "Brevo Double-Opt-in", Danke-Seite, Verlinkung auf der Website, optional Leadmagnet und der wöchentliche Programm-Newsletter per RSS-Kampagne aus dem Plugin Event Toolkit. Verwenden, wenn Magnus einen "Newsletter", eine "Newsletter-Anmeldung", "Double-Opt-in", "DOI-Flow", ein "Brevo-Formular", die "Brevo-API" oder einen "RSS-Newsletter" für einen Kunden aufsetzen will.
---

# Newsletter mit Double-Opt-in in Brevo

Ablauf für Besucher: Breakdance-Formular auf der Website → WordPress schickt die Adresse an die Brevo-API → Bestätigungsmail (DOI) → Klick → Danke-Seite, Kontakt steht in der Liste → Brevo-Automation schickt die Willkommensmail (oder Leadmagnet-Mail) → regelmäßiger Newsletter.

Erprobt mit Brevo-Formular auf japanisch-lehrer.de (Leadmagnet, 07.12.2026) und schreiauf.de (Newsletter mit Event-Toolkit-RSS, 08.12.2026). Der API-Weg ist seit 08.12.2026 der Standard für neue Formulare und noch nicht an einer echten Anmeldung erprobt: beim ersten Einsatz die Punkte unter „Beim ersten Einsatz prüfen“ abhaken und hier nachtragen.

**Bestehende Formulare** auf schreiauf.de und japanisch-lehrer.de (Brevo-Formular per Shortcode) bleiben, wie sie sind, bis Magnus etwas anderes sagt.

Dateien in diesem Skill:
- `references/brevo-doi-action.php`: mu-plugin, Breakdance-Formularaktion „Brevo Double-Opt-in“
- `references/mailbuild.py`: erzeugt DOI- und Willkommensmail im Stil der Seite
- `references/event-toolkit-rss.md`: wöchentlicher Programm-Newsletter aus dem Event Toolkit
- `references/browser-und-brevo-formular.md`: Fallback ohne API (Brevo im Browser, Brevo-Formular per Shortcode)
- `references/formular.html`, `references/formular.css`: Brevo-Formular für den Fallback

## Arbeitsweise

- **Brevo über die API**, nicht über die Oberfläche. Das spart viele Tokens (keine Screenshots, keine Seitentexte) und umgeht die wackeligen Editoren. Im Browser (Claude in Chrome, eigener Tab) nur, was die API nicht kann: Automation für die Willkommensmail, RSS-Integration, AV-Vertrag. Ohne Schlüssel alles nach `references/browser-und-brevo-formular.md`.
- **WordPress nur über den lokalen MCP-Server des Kundenordners** (siehe Projekt-`CLAUDE.md`), CSS-Präfix aus `site-info`.
- **Texte** (Seiten, Mails, Formularmeldungen): `voice-and-tone`, danach `humanizer-de`. Du- oder Sie-Form wie auf der Kundenseite.
- **Plugin-Optionen nie komplett ausgeben** (z. B. `etcf_*_settings`): Darin können Tokens für Instagram, Telegram oder Brevo stehen. Nur die Schlüssel abfragen, die gebraucht werden.

## 0. API-Schlüssel (macht Magnus)

Schlüssel gibt Magnus selbst ein. Claude liest, zeigt und tippt sie nie, auch nicht zum Prüfen.

1. **Für die Einrichtung:** Brevo → Profil-Menü → SMTP & API → Tab API-Schlüssel → Schlüssel erzeugen, Name „Claude Einrichtung <Datum>“. Magnus legt ihn als Header-Datei außerhalb von Nextcloud ab: `%USERPROFILE%\.brevo\<kunde>.txt` mit genau einer Zeile `api-key: xkeysib-…`. Claude benutzt die Datei nur über curl (`-H @datei`) und öffnet sie nie mit Read, cat o. Ä.
2. **Für die Website:** zweiter Schlüssel „Website <domain>“. Magnus trägt ihn in `wp-config.php` ein: `define( 'BREVO_API_KEY', '…' );` (Hoster-Dateimanager oder SFTP).
3. **Gesperrte IPs:** Ist in Brevo unter Sicherheit „Unbekannte IP-Adressen blockieren“ an, lehnt Brevo Anfragen trotz gültigem Schlüssel ab. Dann gibt Magnus seine IP und die IP des Webservers frei.
4. **Nach der Einrichtung** löscht Magnus den Einrichtungsschlüssel und die Header-Datei. Der Website-Schlüssel bleibt.

Aufruf (Bash, Basis `https://api.brevo.com/v3`):

```bash
K="$HOME/.brevo/<kunde>.txt"; B=https://api.brevo.com/v3
curl -s -H @"$K" -H 'accept: application/json' "$B/account" | python -c "import json,sys; d=json.load(sys.stdin); print(d.get('companyName'), d.get('email'))"
```

JSON-Bodies vorher mit Python in eine Datei im Scratchpad schreiben und mit `--data @datei -H 'content-type: application/json'` schicken, statt sie in der Kommandozeile zu escapen. Antworten mit Python auf die nötigen Felder kürzen. Bei 401 „Key not found“ ist der Schlüssel falsch, bei einer Ablehnung trotz gültigem Schlüssel die IP-Sperre prüfen.

## 1. Bestandsaufnahme (zuerst, vor dem Anlegen)

Per API nachsehen, was es schon gibt, damit nichts doppelt entsteht:
- `GET /senders/domains` und `GET /senders`: Domains (authentifiziert?) und Absender.
- `GET /contacts/lists?limit=50` und `GET /contacts/folders`: Listen mit IDs und Kontaktzahl.
- `GET /smtp/templates?limit=100`: vorhandene Templates (IDs, aktiv?).
- `GET /emailCampaigns?limit=20`: Wurde schon etwas verschickt, an welche Liste?
- Nur im Browser: Profil-Menü → Integrationen → „Meine Integrationen“ (läuft schon eine RSS-Kampagne?) und Automationen.

Auf der Website: Gibt es schon eine Newsletter-Seite, ein Formular, Hinweise in der Datenschutzerklärung? Ist das Plugin Event Toolkit aktiv (dann Abschnitt 8)?

## 2. Domain authentifizieren und Absender anlegen

1. `POST /senders/domains` mit `{"name": "<domain>"}`. Die Antwort enthält `dns_records` (`brevo_code`, `dkim_record`, `dmarc_record`, je mit `host_name`, `type`, `value`, `status`). Ist die Domain schon da: `GET /senders/domains/<domain>`.
2. Die Einträge Magnus als Tabelle geben, er trägt sie beim Hoster ein. **DMARC:** Gibt es schon einen `_dmarc`-Eintrag, behalten. Fehlt er, Brevos Vorschlag nehmen.
3. Mit `Resolve-DnsName` prüfen, ob die Einträge sichtbar sind, dann `PUT /senders/domains/<domain>/authenticate`. „DNS records not properly configured“ heißt: noch warten oder Eintrag falsch. Danach `GET /senders/domains/<domain>`: `verified` und `authenticated` müssen `true` sein.
4. `POST /senders` mit `{"name": "<Absendername>", "email": "info@<domain>"}`. Das Postfach muss existieren; Brevo schickt dorthin eine Bestätigung, die Magnus anklickt.

Stolperfalle: Brevo fragt zufällig einen Nameserver. Hängt ein Secondary, wechselt das Ergebnis zwischen „authentifiziert“ und „DMARC-Fehler“. Prüfen:

```powershell
Resolve-DnsName example.de -Type NS
Resolve-DnsName example.de -Type SOA -Server ns1.hoster.de -DnsOnly   # Serial je NS vergleichen
Resolve-DnsName brevo1._domainkey.example.de -Type CNAME -Server ns1.hoster.de -DnsOnly
```

## 3. Liste anlegen

`GET /contacts/folders` (Ordner-ID, sonst Ordner anlegen), dann `POST /contacts/lists` mit `{"name": "<Kunde> – Newsletter", "folderId": <id>}` (bzw. „– Leadmagnet“). Die zurückgegebene `id` notieren.

Achtung: Brevo hat eine „Ihre erste Liste“ (#2), in der oft nur die Kontoadresse steht. Neue Formulare und Kampagnen nie aus Versehen dorthin schicken.

## 4. Mails: DOI und Willkommen

**HTML erzeugen:** `references/mailbuild.py` anpassen (Farben, Schriften, Texte, Adresse oben im Skript; `DOI_LINK = "{{ params.DOIurl }}"` für den API-Weg) und ausführen: `python references/mailbuild.py <Ausgabeordner>`. Farben und Schriften von der Kundenseite holen (HeadspinUI-Tokens bzw. Breakdance-Globals), als feste Hex-Werte: Mails kennen keine CSS-Variablen. Regeln für Mail-HTML: Tabellen-Layout, alles inline, Bilder JPG/PNG (kein WebP), Webfonts nur mit Fallback.

**Hochladen** mit `POST /smtp/templates`, Body (mit Python aus der HTML-Datei bauen):

```json
{"templateName": "<Kunde> – DOI-Bestätigung", "subject": "Bitte bestätige deine Anmeldung",
 "sender": {"name": "<Absendername>", "email": "info@<domain>"}, "replyTo": "info@<domain>",
 "htmlContent": "<html…>", "isActive": true, "tag": "optin"}
```

Antwort: `{"id": …}`, die ID notieren. Willkommensmail genauso, ohne `tag`. Ändern mit `PUT /smtp/templates/<id>` (alle Felder optional, Antwort 204). Vorschautext steht im HTML (Preheader aus `mailbuild.py`).

| Zweck | Wichtig |
|---|---|
| Bestätigungsmail (DOI) | Button auf `{{ params.DOIurl }}`. Kein Abmeldelink, keine Werbung. |
| Willkommensmail bzw. Leadmagnet | Abmeldelink `{{ unsubscribe }}` im Fuß. Leadmagnet: Download-Button hierhin, nie in die DOI-Mail. |

**Willkommensmail verschicken (Browser, einmalig):** Die API kennt keine Willkommensmail nach der Bestätigung und kann keine Automationen anlegen. In Brevo → Automationen → neue Automation mit Auslöser „Kontakt zu einer Liste hinzugefügt“ (Liste aus Schritt 3) → „E-Mail senden“ mit dem Willkommens-Template → aktivieren.

## 5. Anmeldeformular in Breakdance

**mu-plugin installieren:** `references/brevo-doi-action.php` als `wp-content/mu-plugins/brevo-doi-action.php` ablegen (per `php-eval` mit `file_put_contents`, Ordner vorher mit `wp_mkdir_p` anlegen). Eine Datei, keine Unterordner: mu-plugins lädt nur Dateien direkt im Ordner. Die Aktion registriert sich auf `init` und taucht im Formular unter „Actions After Submit“ als „Brevo Double-Opt-in“ auf (Slug `imm_brevo_doi`). Prüfen:

```php
return array_map(fn($a) => $a::slug(), \Breakdance\Forms\Actions\ActionProvider::getInstance()->actions);
```

**Formular:** Breakdance-Standardelement Form Builder (`EssentialElements\FormBuilder`):
- Ein Feld E-Mail (Typ `email`, ID `email`, Pflicht, Label „Deine E-Mail-Adresse“). Optional Vorname mit eigener ID (wird Attribut `FIRSTNAME`).
- Aktion „Brevo Double-Opt-in“: Listen-IDs (Schritt 3), DOI-Template-ID (Schritt 4), Weiterleitung nach Bestätigung = Danke-Seite (Schritt 6), Feld-ID E-Mail (leer = `email`), Fehlermeldung auf Deutsch.
- Erfolgsmeldung des Formulars: z. B. „Fast geschafft. Schau in dein Postfach und klick auf den Link in unserer E-Mail.“
- „Store Submission“ nur zum Testen anschalten: Dann steht im Eintrag unter „Brevo“ Status und Antwort der API (nie der Schlüssel). Danach wieder aus, damit keine Adressen in WordPress liegen.
- Button-Stil und Abstände über das Formular-Design bzw. globale Formular-Einstellungen der Seite, Tokens statt fester Werte (Skill `headspin-tokens`). Checkbox-Korrektur aus der Webdesign-`CLAUDE.md` prüfen, falls Checkboxen dazukommen.

Formularaktionen lassen sich über `edit-post` womöglich nicht setzen (`set-element-form` oder `php-eval` versuchen). Klappt beides nicht, trägt Magnus die Aktion im Builder ein; Claude gibt ihm die Werte.

## 6. Auf der Website einbinden

**Newsletter-Seite** (z. B. `/newsletter/`): Section, kurzer Intro-Text (RichText), darunter das Formular, darunter ein RichText mit kleinem Hinweis: was nach der Anmeldung passiert, „In jedem Newsletter steht ein Link, mit dem du dich wieder abmelden kannst.“, Link zur Datenschutzerklärung. Alle Texte in normalen Textelementen, damit Magnus sie im Builder ändern kann.

**Danke-Seite** (z. B. `/newsletter-bestaetigt/`): ein kurzer Satz, Link ins Programm oder zum Download. Nicht im Menü, in Yoast `noindex`. Ist die Weiterleitung der Formularaktion.

**Verlinken:** Section auf der Startseite (Überschrift, ein Satz, Button zur Newsletter-Seite) und überall, wo die Seite schon zum Abonnieren einlädt (z. B. Kalender- oder Telegram-Kasten). Dort Links als Breakdance-Standardbuttons (`EssentialElements\Button`, Stil `secondary`) statt Textlinks. Ein langer Button-Text bricht in schmalen Spalten um, mit Magnus klären.

Meta-Beschreibung der Newsletter-Seite in Yoast setzen.

Bekannte Breakdance-Stolperfallen:
- RichText, Text und Div sind über `edit-post` teils gesperrt („Unknown or hidden element_type“), und das Section-Schema lehnt `draft` und Klassen ab. Dann den Baum per `php-eval` ändern: `\Breakdance\Data\get_meta($id,'_breakdance_data')`, JSON aus `tree_json_string` ändern, `\Breakdance\Data\set_meta(...)` zurückschreiben, `_nextNodeId` hochzählen. In PHP bei `foreach (... as &$x)` nie `$n['children'] ?? []` schreiben: Die Referenz zeigt dann auf eine Kopie, und nichts wird gespeichert. Vorher den alten Baum als Post-Meta sichern.
- Die globale Regel `.bde-themeless-template-content-area .section-container { padding-left/right: 0 !important }` lässt Sections auf dem Handy ohne Seitenrand. Gegenmittel mit eigener Klasse und `!important`.
- Kein rohes HTML in Shortcode- oder „Responsive Iframe Wrapper“-Elementen für das Formular (siehe Fallback-Datei, falls doch nötig).

Nach jeder Änderung: `regenerate-css-cache` für die betroffenen Posts und den Seiten-Cache leeren (WP-Optimize: `wpo_cache_flush(); WP_Optimize_Minify_Cache_Functions::purge();`). Dann im Browser auf Desktop und Handy prüfen (Abstände, Meldungen).

## 7. Testen

Den Anmeldetest macht Magnus mit einer eigenen Adresse, Claude kann keine Mails empfangen. Vorher selbst prüfen: leeres Feld und kaputte Adresse zeigen deutsche Meldungen; mit „Store Submission“ an steht nach Magnus' Test im Eintrag Status 201 (bzw. 2xx) von Brevo.

Prüfliste für Magnus: DOI-Mail kommt, Absender und Design stimmen, Klick führt zur Danke-Seite, Willkommensmail kommt mit funktionierendem Abmeldelink. Im Spam? Header: `dkim=pass` und `dmarc=pass` für die eigene Domain.

Per API nachsehen: `GET /contacts/<email>` (URL-kodiert; `listIds` muss die Liste enthalten, vor dem Klick steht der Kontakt noch nicht drin). Ob die DOI-Mail rausging: `GET /smtp/statistics/events?email=<email>&limit=20` oder Brevo → Transaktional → Logs.

**Beim ersten Einsatz prüfen** (und hier nachtragen):
- Muss das DOI-Template den Tag `optin` haben, und funktioniert `{{ params.DOIurl }}` als Link? (Doku nennt den Platzhalter, die Tag-Regel war nicht nachlesbar.)
- Antwort und Verhalten, wenn die Adresse schon in der Liste steht oder abgemeldet ist.
- Kommt die Willkommensmail über die Automation zuverlässig nach dem Klick?

## 8. Regelmäßiger Newsletter

- **Mit dem Plugin Event Toolkit:** RSS-Kampagne in Brevo, siehe `references/event-toolkit-rss.md`.
- **Ohne:** Kampagnen von Hand in Brevo, Empfänger = Liste aus Schritt 3, Template im Stil der Willkommensmail.

## 9. Rechtliches und Abschluss

Für Magnus offen lassen und im Bericht nennen:
- Datenschutzerklärung um Brevo (Auftragsverarbeiter Sendinblue GmbH, Berlin) und den Newsletter ergänzen (bei eRecht24 o. Ä. neu erzeugen).
- AV-Vertrag in Brevo abschließen (Einstellungen).

Bericht: was in Brevo angelegt wurde (IDs von Domain, Absender, Liste, Templates, Automation), was auf der Website neu ist (mu-plugin, Seiten, Formular), was Magnus noch testen oder erledigen muss. Erinnern: Einrichtungsschlüssel und Header-Datei löschen.
