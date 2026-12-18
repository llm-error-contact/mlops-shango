# Dokumentation und Diagramme

Hier liegen die Diagramme zu den Workflows, zu den Python-Dateien und zu den
Abhängigkeiten von mlops-shango. Sie sind in
[Mermaid](https://mermaid.js.org/) geschrieben: Text im Repository, den GitHub
direkt als Bild zeigt und den man im Pull Request wie Code ändert. In VS Code
zeigt die Erweiterung *Markdown Preview Mermaid Support* sie in der Vorschau.

| Datei                                               | Inhalt                                                         |
| --------------------------------------------------- | -------------------------------------------------------------- |
| [`workflows.md`](workflows.md)                      | `checks.yaml`, `training.yml`, `freigabe.yml`, je ein Bild     |
| [`zusammenspiel.md`](zusammenspiel.md)              | Gesamtbild der Workflows, Ablauf bis zum champion, Rollback    |
| [`python-module.md`](python-module.md)              | Wer importiert wen, `pipeline.py`, DVC, Kubeflow, Airflow      |
| [`abhaengigkeiten.md`](abhaengigkeiten.md)          | Pakete, Images, Actions, Dienste, Netzquellen                  |
| [`team/docs/PIPELINE.md`](../team/docs/PIPELINE.md) | vom Team: Schritte von `pipeline.py` als Tabelle, für Kubeflow |

Dazu Seiten ohne Diagramme:

| Datei                                  | Inhalt                                                              |
| -------------------------------------- | ------------------------------------------------------------------- |
| [`konfiguration.md`](konfiguration.md) | Umgebungsvariablen, CI-Schalter, Ports, wo Zugangsdaten liegen      |
| [`dienste.md`](dienste.md)             | MLflow, MinIO, Terraform, DVC, Kubeflow, Airflow, Notebooks starten |
| [`doku-luecken.md`](doku-luecken.md)   | Prüfung der Dokumentation: was behoben ist, was offen bleibt        |

Weitere Dokumentation: Architektur und Entscheidungen des Team-Projekts stehen
in [`../team/docs/`](../team/docs/) (`architektur.md`, `adr-*.md`). Die Logos
für die KI-Kennzeichnung liegen in [`img/`](img/).

## Diagramme pflegen

- Ändert sich ein Workflow, ein Skript in `ci/` oder eine Python-Datei, im
  selben Pull Request das passende Diagramm anpassen.
- Mermaid-Blöcke sind Codeblöcke: Die Zeilenlänge von 80 Zeichen gilt für sie
  nicht, `just fmt` lässt sie unverändert.
- Namen in den Diagrammen sind die echten Namen aus dem Code (deutsch),
  Erklärungen daneben stehen auf Deutsch.
- Die Diagramme beschreiben den Stand von `upstream/main` am 2026-12-18
  (Commit `02ee165`). Was dabei auffiel, steht in den Abschnitten
  *Beobachtungen* von [`workflows.md`](workflows.md#beobachtungen) und
  [`python-module.md`](python-module.md#beobachtungen).

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-18</sub>
