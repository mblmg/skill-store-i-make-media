# Prompting für Nano Banana

Verdichtet aus den offiziellen Google-Guides, abgerufen am 30.12.2026, plus eigene Erfahrung (markiert mit **E**).
Nur die Abschnitte lesen, die zur Aufgabe passen.

## Aufbau

- Reihenfolge: Motiv, Handlung, Ort, Komposition, Stil und technische Angaben.
- Eine Szene beschreiben, keine Stichwortliste. Kurz geht auch, jedes Detail bringt mehr Kontrolle.
- Positiv formulieren: »leere Pflasterstraße« statt »keine Autos«. Verneinungen nur für klare Ausschlüsse (`no logos, no watermarks`).
- Bildformat auch im Text nennen, etwa `21:9 wide shot`.
- **E** Prompts auf Englisch schreiben. Text, der im Bild stehen soll, bleibt in der Zielsprache und in Anführungszeichen.

## Foto

- Wie ein Briefing an einen Fotografen: Kamera, Brennweite, Blende, Film, Licht, Materialoberfläche, Farbstimmung.
- Jede Lichtquelle benennen, sonst erfindet das Modell welche.
- Gegen den KI-Look: `natural skin texture`, dazu ausschließen: `airbrushed skin, HDR look, CGI sheen`.

## Freiraum für Text auf Webseiten

Lage des Motivs und der leeren Fläche nennen: `subject in the left third, calm uncluttered wall on the right two thirds, space for a headline`.

## Text im Bild

- Exakten Wortlaut in Anführungszeichen, dazu Rolle (Überschrift, Preis, Button), Platz, Schriftstil und HEX-Farbe.
- Bekannte Schriften beim Namen nennen. Hausschriften werden nur angenähert, dafür ein Schriftmuster als Referenz anhängen.
- Kleine Schrift und Rechtschreibung immer im Ausschnitt nachprüfen.

## Referenzbilder

- Jedem Bild eine Rolle geben: `Image 1: the product. Image 2: lighting and palette only, do not copy its background.`
- Sagen, was nicht übernommen werden soll. **E** Sonst wandert auch der Bildaufbau der Stilreferenz mit.
- Google nennt bis zu 14 Bilder. **E** In der App sind acht gescheitert und vier gelungen. Höchstens vier anhängen.
- **E** Keine Montagen anhängen, die Nahtstellen werden übernommen. Lieber den passenden Ausschnitt.
- Figuren: eindeutigen Namen vergeben, klare Ansicht anhängen. **E** Farben und Merkmale trotzdem kurz im Text nennen.

## Bearbeiten

- Im selben Chat, eine Änderung pro Runde. Am Ende festhalten, was bleibt: `Keep everything else identical: ...`
- Das Element eindeutig benennen, über Lage oder eine farbige Markierung im Bild (`remove the marks`).
- **E** Wirkt das Ergebnis zu brav, einen neuen Chat ohne die ordentliche Referenz beginnen.
- **E** Vor dem Abschicken den eigenen Prompt auf räumliche Widersprüche prüfen. Mehrere Fehler kamen von dort.

## Kurzgerüste

- **Produkt:** Image 1 ist das Produkt, Form, Etikett und Farben unverändert. Untergrund, Licht, Kamera, Format.
- **Stil übertragen:** Motiv und Aufbau von Image 1 behalten, neu gezeichnet als [Technik], [Strich], [Palette].
- **Zusammensetzen:** [Element aus Image 1] in [Szene aus Image 2] setzen. Licht, Schatten und Perspektive der Szene übernehmen.
- **Skizze zu Bild:** Aufbau der Skizze folgen, ausgeführt als [Stil], [Material], [Licht]. Keine Skizzenlinien.
- **Icon oder Sticker:** ein Motiv, dicke gleichmäßige Kontur, begrenzte Palette, viel Rand, einfarbiger Hintergrund.
- **Infografik:** Quelle, was daraus gezeigt wird, Darstellungsform. Zahlen selbst liefern und danach prüfen.
- **Mischwesen** (**E**): Je Körperteil sagen, was menschlich bleibt und was tierisch wird, auch was dafür **verschwindet** (`no human ears`). Sonst kommt beides vor, etwa vier Ohren.
- **Figurenblatt** (nicht aus den Guides): Vorder-, Seiten- und Rückansicht, neutraler Grund, gleiche Proportionen.

## Grenzen

- Transparenz, Masken und Ebenen beschreibt Google für die API. Ob die App sie kann, ist ungeprüft. Sicherer: einfarbiger Hintergrund, danach freistellen.
- Schwach bei kleiner Schrift, feinen Details, Fakten in Diagrammen und Figuren über viele Runden.

## Quellen

- https://deepmind.google/models/gemini-image/prompt-guide/
- https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana (9.12.2026, Nano Banana 3)
- https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/ (20.11.2025)
- https://aistudio.google.com/docs/image-generation (nur teilweise ausgewertet)
