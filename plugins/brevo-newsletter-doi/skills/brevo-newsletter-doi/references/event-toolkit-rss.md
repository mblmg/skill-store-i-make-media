# Wöchentlicher Programm-Newsletter mit dem Event Toolkit

Plugin „Event Toolkit for Custom Fields“ (i-make.media, Repo `mblmg/event-toolkit-for-custom-fields`, Ordner `wp-content/plugins/event-toolkit-for-custom-fields/`). Es baut jede Woche eine Programmvorschau und gibt sie als RSS-Feed aus. Brevo holt den Feed und verschickt daraus eine Kampagne. Erprobt auf schreiauf.de mit Version 2.12.1.

## Was das Plugin liefert

- **Feed:** `https://<domain>/kalender/<slug>.xml`, Slug in der Plugin-Option `digest_feed_slug` (Standard `weekly`). Prüfen: `ETCF_Settings::get('digest_feed_slug')` bzw. Ability `etcf/get-weekly-preview` (`issue: next`, liefert auch `feed_url`).
- **Ein Eintrag pro Ausgabe.** Titel z. B. „Wochenvorschau vom 7. Dezember“, `pubDate` = Wochentag und Uhrzeit der Vorschau (Plugin-Einstellung, z. B. Montag 10:00), `content:encoded` = die ganze Vorschau mit Bildern, Inline-Styles in Farben und Schriften der Seite.
- **Leere Wochen:** Ohne Termine (oder ohne neue Termine, wenn „Nur mit Neuigkeiten“ an ist) bleibt der Feed leer, Brevo verschickt dann nichts. Das ist gewollt.
- **Brevo-Template:** fertige YAML für Brevos Drag-and-drop-Editor im Entwicklermodus: `ETCF_Brevo_Template::yaml()` (per `php-eval`) oder als Download auf der Plugin-Seite „Newsletter“. Kopfzeile mit Logo, Titel `{{ item.TITLE }}`, Inhalt `{{ item.CONTENT_ENCODED | safe }}`, Button `{{ item.LINK }}`, Fußzeile mit Adresse, `{{ mirror }}` und `{{ unsubscribe }}`. Der wiederholte Block hat `loop: 'item in params.items | slice:":1"'`.
- **Abruf-Log:** wer den Feed wann geholt hat und ob ein Eintrag drin war: `ETCF_Digest_Feed::hits()` (Zeit, User-Agent, Ausgabe, Eintrag ja/nein). Brevo erscheint als User-Agent „Integry EE“.
- **Eigener Versand per API** (`etcf_nl_settings`, Anbieter Brevo oder Emailit) braucht einen Brevo-API-Schlüssel. Nicht zusammen mit der RSS-Kampagne einschalten, sonst kommen zwei Mails. Der RSS-Weg braucht keinen Schlüssel und ist vorzuziehen.

## Einrichten in Brevo

Zuerst unter Profil-Menü → Integrationen → **Meine Integrationen** nachsehen, ob es schon eine RSS-Kampagne gibt (auf schreiauf.de gab es eine, sie schickte aber an die falsche Liste). Sonst unter „Alle Integrationen“ **RSS campaign** hinzufügen.

Der Assistent hat diese Schritte; jeder lässt sich später über „Bearbeiten“ ändern (Links per `find`/`ref` anklicken, Koordinaten-Klicks greifen dort oft nicht):
1. **RSS Feed konfigurieren:** Feed-URL des Plugins.
2. **Email Design:** „RSS-Standardvorlage“. Darin in den Entwicklermodus wechseln und die YAML des Plugins einsetzen. Einfachere Alternative: im wiederholten Block des Standard-Templates `{{ item.CONTENT_ENCODED | safe }}` statt `{{ item.DESCRIPTION }}` einsetzen.
3. **Empfänger:** die Newsletter-Liste aus dem DOI-Formular. Nicht „Ihre erste Liste“.
4. **Einstellungen der Kampagne:** Kampagnenname, Betreff `{item.TITLE}` (einfache Klammern!), Absender und Absendername.
5. **Kampagnenerstellung:** bestimmte Wochentage, Tag der Vorschau, Uhrzeit mindestens 1 Stunde nach der Vorschau (z. B. Montag 11:00). Brevo zeigt an, aus welchem Zeitraum es Einträge nimmt. Versand: automatisch, oder für die ersten Wochen „Ich sende die Kampagne manuell“ (dann liegt jede Woche ein Entwurf in Marketing → Kampagnen).
6. **Speichern und aktivieren.** Danach steht die Integration unter „Meine Integrationen“ auf „Aktiviert“.

## Prüfen

- **Vorschau zeigt nur Platzhalter.** Brevo setzt die Feed-Daten erst beim Versand ein. Weder die Template- noch die Kampagnen-Vorschau zeigt den echten Inhalt.
- **Ob Brevo den Feed holt:** Abruf-Log im Plugin (`ETCF_Digest_Feed::hits()`), Brevo holt etwa 30 Minuten vor dem Versand.
- **Ob verschickt wurde:** Marketing → Kampagnen, Name der RSS-Kampagne mit Datum; im Bericht stehen Betreff, Liste und Empfänger.
- **Wie die Mail aussieht:** nur in einem echten Postfach. Magnus fragen, ob die Mail vollständig ankam (Bilder, Termine, Links).
- Der nächste Versand fällt aus, wenn die kommende Ausgabe leer ist (`etcf/get-weekly-preview`, `issue: next`). Das Magnus sagen, damit er nicht auf eine Mail wartet.

## Bekannte Punkte (Stand 2.12.1)

- **Abstände im Inhalt:** Bild → Titel und Datum → nächstes Bild waren gleich groß (16 px), man sah nicht, welcher Titel zu welchem Bild gehört. Patch an den Entwickler: in `includes/class-digest.php`, `email_html()`, Bild-Absatz `margin:0 0 12px`, Titel `margin:0 0 4px`, Datum `margin:0 0 40px`. Bis zum Update auf Wunsch per Filter `etcf_digest_email_html` auf der Seite korrigieren. Prüfen, ob eine neuere Plugin-Version das schon enthält.
- **Schriften:** Viele Mailprogramme laden die Webfont nicht. Die Titel erscheinen dann in der Fallback-Schrift.
- Die Abstände kommen aus dem HTML des Plugins, nicht aus der Brevo-Vorlage. Änderungen am Look also im Plugin bzw. per Filter `etcf_newsletter_content` / `etcf_digest_email_html`, nicht in Brevo.
