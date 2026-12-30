# meine-skills

Claude-Plugin-Marktplatz mit Spiegeln von Skills, die selbst keinen Marktplatz haben.

| Plugin | Quelle | Aktualisierung |
|---|---|---|
| be-ambitious | [robonuggets/be-ambitious](https://github.com/robonuggets/be-ambitious) | GitHub Action, täglich 04:17 UTC |
| humanizer-de | [marmbiz/humanizer-de](https://github.com/marmbiz/humanizer-de) | GitHub Action, täglich 04:17 UTC |
| voice-and-tone | Eigener Skill nach dem [Mailchimp Content Style Guide](https://styleguide.mailchimp.com/voice-and-tone/) | Von Hand |
| kundentexte | Eigener Skill für Kundentexte (E-Mails, Konzepte, Angebote) | Von Hand |
| headspin-tokens | Eigener Skill für HeadspinUI-Design-Tokens | Von Hand |
| webdesign-projekt-setup | Eigener Skill zum Einrichten neuer Webdesign-Kundenordner | Von Hand |
| brevo-newsletter-doi | Eigener Skill: Newsletter mit Double-Opt-in über Brevo (per API) | Von Hand |
| unslop | [heydamir/unslop](https://github.com/heydamir/unslop) | GitHub Action, täglich 04:17 UTC |

## Anleitungen zum Selbermachen

Schritt-für-Schritt-Anleitungen für Menschen, wenn ein Ablauf von Hand durchgespielt werden soll:

- [Brevo: Newsletter mit Double-Opt-in einrichten](anleitungen/brevo-double-opt-in.md) (passender Skill: `brevo-newsletter-doi`)
| nano-banana | Eigener Skill, Bilder über das Gemini-Abo | Verbessert sich selbst, siehe unten |

## Einrichtung in claude.ai

1. claude.ai → **Anpassen** → **Plugins** → **Hinzufügen** → **Marktplatz hinzufügen** → `mblmg/skill-store-i-make-media`
2. Beim Marktplatz **Automatisch synchronisieren** einschalten.
3. Plugin `be-ambitious` installieren.

## Weitere Skills spiegeln

Neuen Ordner unter `plugins/<name>/` anlegen (mit `.claude-plugin/plugin.json` und `skills/<name>/SKILL.md`),
in `.claude-plugin/marketplace.json` eintragen und im Workflow einen weiteren Job ergänzen.

## nano-banana

Braucht je Gerät Chrome mit der Claude-Erweiterung, eine Anmeldung bei Gemini, Python mit Pillow und Git mit Schreibrecht
auf dieses Repo. Ohne Schreibrecht funktioniert der Skill, lernt aber nur lokal.

Der Skill pflegt `references/` und `scripts/nb.py` selbst und pusht nach `main`. `scripts/lernen.py` prüft vorher Umfang und
private Angaben. Regeln in `SKILL.md` ändert er nicht. Eine falsche Erkenntnis mit `git revert <Commit>` zurücknehmen.

## Lizenz

Die gespiegelten Skills behalten ihre Original-Lizenz (siehe jeweilige `LICENSE`).
