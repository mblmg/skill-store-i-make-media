---
name: webdesign-projekt-setup
description: Richtet einen Kundenordner im Nextcloud-Ordner Webdesign (IMM-NAS/Dokumente/Webdesign) für Claude Code ein - Projekt-CLAUDE.md mit Ordnerübersicht, Rückfrage-Regeln für große Medienordner und sensible Dateien, lokaler WordPress-MCP-Server per OAuth, Checkbox-Korrektur für Breakdance-Formulare. Verwenden, wenn Magnus ein neues Webprojekt einrichten oder einen Kundenordner "aufsetzen", "vorbereiten" oder "wie naturalvoice.de einrichten" will.
---

# Webdesign-Projekt einrichten

Vorlage ist `Webdesign/naturalvoice.de/`. Die Regeln für alle Webprojekte stehen in `Webdesign/CLAUDE.md` und gelten automatisch; hier nur, was pro Kundenordner dazukommt.

Grundsatz: Beim Einrichten Dateien nicht öffnen, nur Namen, Typen und Größen ansehen. Ziel ist, dass spätere Sitzungen wenig Kontext laden.

Pfade: Der Nextcloud-Ordner liegt auf jedem Rechner woanders. `Webdesign/` ist der Ordner über dem Kundenordner (der mit der `CLAUDE.md` „Webdesign-Regeln“). In alle Dateien, die dieser Skill anlegt, nur relative Pfade schreiben (`./Bilder/**`, `../CLAUDE.md`), nie Laufwerksbuchstaben oder `C:\Users\…`.

## 1. Bestandsaufnahme

- Ordnerinhalt mit Dateianzahl, MB und häufigsten Dateitypen je Unterordner auflisten (PowerShell, `Get-ChildItem -Recurse -File`).
- Domain klären: meist der Ordnername. Prüfen mit `Invoke-RestMethod https://<domain>/wp-json/` (Seitenname, Namespaces).
- MCP-Endpunkt prüfen: Namespace `mcp` und Route `/mcp/mcp-adapter-default-server` vorhanden? POST auf den Endpunkt muss `401` mit `WWW-Authenticate: Bearer resource_metadata=...` liefern, und `https://<domain>/.well-known/oauth-protected-resource` muss JSON liefern. Fehlt das, ist "Agent Connector for WP" nicht installiert: Magnus Bescheid geben, MCP-Schritt überspringen.
- Sensible Dateien erkennen (Steckbriefe, Verträge, Zugangsdaten, Rechnungen, "ausgefüllt", "intern"): nicht öffnen, nur notieren.

## 2. Projekt-CLAUDE.md

`<Kundenordner>/CLAUDE.md` mit:
- Überschrift Domain, ein Satz zur Seite (Name aus `wp-json`), Stack-Hinweis falls abweichend.
- **WordPress-Zugriff:** MCP-Server `<kurzname>-wp`, lokal in `~/.claude.json` eingetragen (OAuth). CSS-Präfix, sobald bekannt (`breakdance-site-info` → `css_prefix`). Zugehöriger claude.ai-Connector, solange er noch aktiv ist. Fremde Breakdance-Connectors nie benutzen.
- **Ordner:** Tabelle Ordner | Inhalt | Umfang. Satz: große Dateien nicht vorsorglich öffnen, Dateinamen reichen für den Überblick.
- **Sensible Dateien:** welche es gibt und welche Version stattdessen benutzt wird (z. B. "ohne sensitive Informationen").
- Satz: Lesezugriffe auf die geschützten Ordner fragen per `.claude/settings.json` nach; Bash nicht nutzen, um das zu umgehen.

## 3. `.claude/settings.json`

```json
{
  "permissions": {
    "ask": [
      "Read(./Bilder/**)",
      "Read(./<sensible Datei>)"
    ]
  }
}
```

`ask` für Medienordner ab etwa 20 MB oder vielen Bildern/Audios/Fonts, und für jede sensible Datei. Keine `deny`-Regeln: Magnus soll Dateien auf Rückfrage trotzdem freigeben können.

Nach dem Schreiben prüfen, ob Nextcloud die Datei hochlädt (Log in `%APPDATA%\Nextcloud\logs`, `PUT ... .claude/settings.json ... 201`). Am 2026-12-04 gab es dort ein Serverproblem mit Punkt-Dateien, das behoben ist; taucht 403 oder eine Löschung wieder auf, Magnus Bescheid geben.

## 4. Lokaler MCP-Server

Keine `.mcp.json` anlegen: Die OAuth-Anmeldung gilt nur auf diesem Rechner. Stattdessen im Kundenordner:

```powershell
& '<claude.exe>' mcp add --transport http --scope local <kurzname>-wp https://<domain>/wp-json/mcp/mcp-adapter-default-server
& '<claude.exe>' mcp get <kurzname>-wp
```

`<claude.exe>` ist die Kommandozeilen-Version der Desktop-App, nicht im PATH. Aktuellen Pfad suchen: `Get-ChildItem "$env:LOCALAPPDATA\Claude-Data" -Recurse -Filter claude.exe | Sort LastWriteTime -Desc | Select -First 1`.

Die Anmeldung macht Magnus selbst. `/mcp` in der Desktop-App zeigt nur claude.ai-Connectors, deshalb:
1. Im Terminal-Panel (`run_in_terminal`, cwd = Kundenordner) `& '<claude.exe>'` starten.
2. Magnus anleiten: `/mcp` → `<kurzname>-wp` → Authenticate → im Browser mit WordPress-Login bestätigen → `/exit`.
3. Danach mit `mcp get` prüfen: `Status: √ Connected`.

## 5. Checkbox-Korrektur und ACPT-Datumsformat

Siehe `Webdesign/CLAUDE.md`, Abschnitte „Checkboxen und Radio-Buttons“ und „ACPT: Datums- und Uhrzeitfelder“. Beides erst möglich, wenn der MCP-Server verbunden ist und in einer Sitzung geladen wird. Steht die Verbindung noch nicht, im Abschlussbericht als offen nennen.

Ob HeadspinUI aktiv ist (entscheidet `--hsp-xs` oder `0.75em`): Die Tokens stehen nicht in `get-css-variables`, sondern im Stylesheet mit `id='headspin-ds-styles-css'`, bei LiteSpeed als zusammengefasste Datei. Links können in einfachen oder doppelten Anführungszeichen stehen; beim Suchen beide erfassen. Ergebnis und CSS-Präfix in die Projekt-CLAUDE.md schreiben.

## 6. Abschluss

Kurzbericht an Magnus: was angelegt wurde, was er noch tun muss (Anmeldung, claude.ai-Connector abschalten, sobald der lokale Server in einer neuen Sitzung läuft), was offen ist.
