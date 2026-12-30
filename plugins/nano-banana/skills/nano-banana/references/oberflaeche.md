# Gemini-Oberfläche bedienen

Geprüft am 30.12.2026 mit Claude in Chrome, deutsche Oberfläche, Nano Banana 3. Die App bietet 1K und 2K. 2K in 16:9 ergab 2720 x 1530 Pixel.

**Werkzeuge in einem Aufruf laden:** `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__file_upload,mcp__claude-in-chrome__find,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__tabs_close_mcp`

Ist Chrome nicht verbunden, starten (Windows: `chrome.exe` unter `%LOCALAPPDATA%` oder `%ProgramFiles%`, je `Google\Chrome\Application`; Mac: `open -a "Google Chrome"`), nach etwa 15 Sekunden erneut versuchen.

**WECKEN** heißt unten: `computer zoom`, `region [400,500,500,550]`, `scale 0.2`. Hintergrund-Tabs zeichnen sonst nicht neu und Menüs reagieren nicht. Das Bild ist 20 x 10 Pixel groß.

## A. Vorbereiten (ein Batch)

1. `navigate` zu `https://gemini.google.com/image`, 6 s warten. Neuer Chat pro Bild.
2. `javascript_tool` legt die Helfer an. Nach jedem Seitenwechsel neu nötig:

```js
window.nbf=async n=>{for(let i=0;i<8&&document.querySelector('.cdk-overlay-backdrop');i++)await new Promise(r=>setTimeout(r,500));const q=n=='Bildmenü'?[...document.querySelectorAll('model-response')].pop():document;const w=n=='Bildmenü'?'Weitere Optionen':n;const b=n=='Text'?document.querySelector('[role=textbox]'):[...q.querySelectorAll('button')].find(b=>((b.getAttribute('aria-label')||'')+b.innerText.trim()).startsWith(w));if(!b)return n+' fehlt';b.focus();return n+' '+(document.activeElement===b)};
window.nbz=()=>{const t=document.querySelector('[role=textbox]').innerText.trim();return JSON.stringify({zeichen:t.length,anfang:t.slice(0,25),ende:t.slice(-25),anhaenge:document.querySelectorAll('button[aria-label="Anhang entfernen"]').length,knoepfe:[...document.querySelectorAll('button')].map(b=>b.getAttribute('aria-label')||'').filter(l=>/^(Format|Seitenverh|Auflösung)/.test(l))})};
window.nbs=()=>{const a=[...document.querySelectorAll('model-response')].pop();return{pfad:location.pathname,antworten:document.querySelectorAll('model-response').length,laeuft:[...document.querySelectorAll('button')].some(b=>/^Antwort stoppen/.test(b.getAttribute('aria-label')||'')),bilder:a?[...a.querySelectorAll('img')].filter(i=>i.naturalWidth>300).map(i=>i.naturalWidth+'x'+i.naturalHeight):[],text:a?a.innerText.trim().slice(0,160):''}};
window.nbw=async()=>{const t=Date.now();while(Date.now()-t<40000&&nbs().laeuft)await new Promise(r=>setTimeout(r,1000));return JSON.stringify(nbs())};'ok'
```

3. Mit Referenzen: `find` mit `type=file`.

## B. Füllen

1. Referenzen: `file_upload` mit allen Pfaden auf den File-Input ohne den Zusatz »in Uploads …«. Die Nummer kommt aus `find`, sie wechselt. 5 s warten.
2. `await nbf('Text')`, dann `computer type` mit dem Prompt **in einer Zeile**. Ein Zeilenumbruch schickt ab. Nicht über die Zwischenablage einfügen: Magnus arbeitet daneben und kopiert selbst.
3. WECKEN, 1 s warten.
4. Je Menü: `await nbf(<Name>)`, Enter, WECKEN, 1 s, ArrowDown so oft wie unten, Enter, WECKEN.
   - `Format`: Bild 0, GIF 1
   - `Seitenverhältnis`: 1:1 0, 9:16 1, 3:4 2, 4:3 3, 16:9 4
   - `Auflösung`: 1K 0, 2K 1
5. `nbz()`: Zeichenzahl, Anfang, Ende, Zahl der Anhänge und die drei Einstellungen vergleichen. Die Knöpfe nennen ihren Wert, etwa »Auflösung, 2K«. Erst danach abschicken.

## C. Abschicken und warten (ein Batch)

1. `await nbf('Nachricht senden')`, Enter, 5 s warten, WECKEN.
2. `await nbw()` wartet bis zu 40 s. Danach WECKEN und noch einmal, bis `laeuft` false ist und `bilder` eine Größe nennt. Ist `antworten` nicht gestiegen und steht der Text noch im Feld, wurde nicht gesendet: Schritt 1 wiederholen.

## D. Herunterladen

1. `nb marke`
2. `await nbf('Bildmenü')`, Enter, WECKEN, 1 s warten. Per `document.activeElement.innerText` prüfen, dass »Herunterladen« ausgewählt ist, dann Enter.
3. `nb ablegen <projekt> <name>`. Das Original bleibt im Downloadordner liegen.

## E. Korrigieren

Im selben Chat Schritte B2, C und D. Vorher `nbz()` lesen und fehlende Einstellungen neu setzen. Am Ende den Tab schließen.

## Bekannte Probleme

- **Lange Wartezeit:** 18 Sekunden bis über 4 Minuten sind normal. Nicht vor 6 Minuten neu laden. Am 30.12. ging ein Auftrag durch Neuladen nach gut 3 Minuten verloren. Ist der Chat weg, erst in der Seitenleiste nachsehen, dann neu stellen.
- **»no tool calls remain« oder »I encountered an error«:** kein Kontolimit. Im selben Chat noch einmal um das Bild bitten.
- **Klicks:** Direkt nach dem Hochladen kann ein Klick auf Koordinaten den Bildeditor öffnen. Der Weg über `nbf` vermeidet das.
- **Formate außerhalb der Liste**, etwa 2:1 oder 5:7: nächstes Format wählen und zuschneiden. Den Beschnitt im Prompt einplanen.
- **Mehrere Bilder:** je ein eigener Tab, das läuft gleichzeitig.
