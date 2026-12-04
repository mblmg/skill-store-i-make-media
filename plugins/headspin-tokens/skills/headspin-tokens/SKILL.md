---
name: headspin-tokens
description: Design-Tokens von HeadspinUI für jede Änderung an WordPress-Seiten mit dem Plugin `headspinui` (Breakdance-Elemente, globale CSS-Klassen, globale Einstellungen, Stylesheets). Verwenden, sobald auf so einer Seite CSS, Farben, Abstände, Schriftgrößen, Radien oder Layoutbreiten gesetzt oder geändert werden.
---

# HeadspinUI Design-Tokens

Auf Seiten mit HeadspinUI folgt die ganze Seite einem zentralen Design-System. Wo es einen passenden Token gibt, kommt kein fester Wert (px, rem, Hex) ins CSS.

## Token-Gruppen

- **Farben** `--hcl-{skala}-{1–12}`. Welche Skalen es gibt, ist je Seite verschieden (immer `brand` und `neutral`, dazu weitere): am Frontend nachsehen.
  Stufen: 1–2 Hintergründe · 3–5 Komponenten-Hintergründe (3 normal, 4 Hover, 5 aktiv) · 6–8 Rahmen · 9–10 Volltonflächen wie Buttons (10 = Hover) · 11–12 Text (11 gedämpft, 12 kontrastreich).
  Transparente Varianten mit `a`-Suffix (z. B. `--hcl-brand-3a`). Text auf Stufe 9: `--hcl-on-{skala}`.
- **Schriftgrößen:** `--hfs-h0` bis `--hfs-h6`, `--hfs-text-l`, `--hfs-text-m`, `--hfs-text-s`
- **Abstände in Komponenten** (gap, padding, margin): `--hsp-xxs` bis `--hsp-xxl`
- **Vertikale Sektionsabstände:** `--hss-xxs` bis `--hss-xxl`
- **Radien:** `--hrd-s`, `--hrd-m`, `--hrd-l`, `--hrd-pill`, `--hrd-atom`. Auch setzen, wenn der Wert gerade 0 ist, damit eine spätere Änderung überall greift.
- **Layout:** `--hsx-page-width`, `--hsx-page-gap`, `--hsx-min-offset`, `--hsx-bleed-offset`, dazu `--bde-section-width`

## Regeln

1. **Tokens vor dem Edit am Frontend prüfen**, nicht aus dem Gedächtnis. HeadspinUI gibt sie über ein eigenes Stylesheet im Seitenkopf aus (bei Minify-Plugins im zusammengefassten Header-CSS). In den Breakdance-Variablen (`get-css-variables`) stehen sie nicht; nur die Farben liegen zusätzlich in der Breakdance-Palette.
2. **Farben nie als Hex-Wert**, auch nicht `#fff`. Die Tokens schalten über `data-hsx="dark"` in den Dunkelmodus um, feste Werte nicht.
3. **Keine eigenen Variablen oder Skalen**, die Headspin-Tokens doppeln. Fehlt ein Wert, den nächstliegenden Token nehmen; reicht das nicht, kurz nachfragen.
4. **Schrift über die globalen Typografie-Presets** und Überschriften-Einstellungen steuern, nicht pro Element überschreiben.
5. **Feste Werte nur ohne passenden Token:** Rahmenstärken (1px, 2px), Icon-Größen, Zeilenhöhen, Grid- und Prozentangaben, Lesebreiten in ch oder rem, Breakpoints.
6. **Neue Klassen** bekommen das CSS-Präfix der Seite (`css_prefix` aus `site-info`).
7. **Ältere Palettenfarben** außerhalb von HeadspinUI (`--bde-palette-*`) nur dort weiterverwenden, wo sie schon stehen. Für Neues immer `--hcl-*`.
8. **Feste Werte gefunden**, für die es einen Token gibt: umstellen und in der Statusnotiz erwähnen.
