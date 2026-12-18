# Doku-Lücken: Prüfung vom 2026-12-18

Ergebnis einer Durchsicht aller Ordner und Wurzeldateien auf fehlende, falsche
oder veraltete Dokumentation, auf dem Stand von `docs-diagramme-2` (Commit
`09555c4`, darunter `upstream/main` `02ee165`). Was schon in den Abschnitten
*Beobachtungen* von [`workflows.md`](workflows.md#beobachtungen) und
[`python-module.md`](python-module.md#beobachtungen) oder in
[`../TODO.md`](../TODO.md) steht, ist hier nicht noch einmal aufgeführt.

Geändert wurde nur Dokumentation: Markdown, Docstrings und ein Kommentar. Kein
Verhalten, keine Kursaufgabe (`# AUFGABE` bleibt offen), keine
`TASKS-*.md` und keine Dateien in `team/DE/` oder `team/EN/`. Die Befunde
stammen aus dem Lesen der Dateien; **nicht durch einen Lauf bestätigt**, außer
wo es dabeisteht.

Priorität: **hoch** = falsche Anleitung oder nirgends beschrieben, was man zum
Arbeiten braucht; **mittel** = vorhanden, aber unvollständig oder verstreut;
**niedrig** = Schönheitsfehler oder nur für Pflegende wichtig.

## Behoben in diesem Branch

| Nr. | Datei                              | Befund                                                                                                      | Priorität | Jetzt                                                                     |
| --- | ---------------------------------- | ----------------------------------------------------------------------------------------------------------- | --------- | ------------------------------------------------------------------------- |
| 1   | ganzes Repo                        | Rund 30 Umgebungsvariablen in `.envrc`, justfile, `ci/`, Python und Workflows, nirgends gesammelt           | hoch      | [`konfiguration.md`](konfiguration.md)                                    |
| 2   | `mlflow/`, `minio/`, Kubeflow      | Ports (5050, 9000, 9001, 8080, 8888) nur in Kommentaren verstreut                                           | hoch      | [`konfiguration.md`](konfiguration.md#ports-und-dienste)                  |
| 3   | `team/README.md`                   | Voraussetzung nennt den Ordner `lab6/mlflow`, den es nicht gibt                                             | hoch      | verweist auf `just mlflow-up` und `mlflow/compose.yaml`                   |
| 4   | `.devcontainer/`, Wurzelskripte    | Kubeflow-Ablauf (Codespace, `deploy_kubeflow.sh`, `open_ports.sh`, `kfp.sh`) ohne Anleitung                 | hoch      | [`dienste.md`](dienste.md#kubeflow)                                       |
| 5   | `team/.dvc/`, `tools/setup_dvc.sh` | Kein Remote in Git (`.dvc/config` ist ignoriert), nirgends beschrieben, wie man ihn anlegt                  | hoch      | [`dienste.md`](dienste.md#dvc)                                            |
| 6   | `minio/`, `infra/`                 | Kein Text, wie man MinIO und Terraform startet; Variablen in `variables.tf` ohne Beschreibung               | mittel    | [`dienste.md`](dienste.md#terraform-in-infra)                             |
| 7   | `airflow/`                         | Keine Beschreibung, wo und wie der DAG läuft                                                                | mittel    | Modul-Docstring in `team_dag.py`, [`dienste.md`](dienste.md#airflow)      |
| 8   | `team/pipeline.py`                 | Kein Docstring an `main()` und `lauf()`                                                                     | mittel    | Docstrings ergänzt                                                        |
| 9   | `team/pipeline.py`                 | Modul-Docstring: „im Ordner mit dieser Datei“, der Befehl hängt aber den Wurzelordner ein (`-w /work/team`) | mittel    | „im Wurzelordner des Repos“                                               |
| 10  | `team/freigabe_ci.py`              | Kein Docstring an `trainieren()`, `laden_modell()`, `pruefen()`                                             | mittel    | Docstrings ergänzt                                                        |
| 11  | `team/starten.py`                  | Kein Docstring an `main()`                                                                                  | niedrig   | Docstring ergänzt                                                         |
| 12  | `tools/README.md`                  | `just rebase-alle` hieß „Basis upstream/main“; das justfile übergibt `origin/main`                          | mittel    | korrigiert                                                                |
| 13  | `tools/README.md`                  | `set_language.sh`, `setup_dvc.sh`, `dvc-shell.sh` fehlten in der Tabelle                                    | mittel    | ergänzt                                                                   |
| 14  | `tools/README.md`                  | Prüf-Image in einem Git-Worktree: `git ls-files` sieht nichts ohne den `.git`-Ordner des Hauptklons         | niedrig   | Hinweis ergänzt; *bestätigt*: ohne den Mount zählt `ci/parity.sh` 0 Texte |
| 15  | `TODO.md`                          | Behauptete, die Rezepte `dvc-build` und `team-shell` gebe es nicht mehr; sie stehen im justfile             | mittel    | Punkt richtiggestellt                                                     |
| 16  | `AGENTS.md`                        | Aufbau nannte `infra/`, `.devcontainer/` und die Wurzelskripte nicht                                        | niedrig   | ergänzt, dazu die neuen Seiten in `docs/`                                 |

## Offen

| Nr. | Datei                                                              | Befund                                                                                                                                                                                                                | Priorität | Warum offen                                                                |
| --- | ------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- | -------------------------------------------------------------------------- |
| 17  | `README.md`                                                        | „jeder Markdown-Text hat ein englisches Gegenstück“; laut `AGENTS.md` gibt es Paare nur für `TASKS-*` und `DE/`/`EN/`                                                                                                 | mittel    | Entscheidung des Teams, welche Regel gilt                                  |
| 18  | `TASKS-DE.md`, `TASKS-EN.md`                                       | 10 Links je Datei zeigen nach `taxi/`, das es nicht mehr gibt (Linkprüfung, *bestätigt*)                                                                                                                              | mittel    | Kursmaterial, wird mit dem nächsten Tag ersetzt                            |
| 19  | `team/.dvc/config`, `.gitignore`                                   | Soll der Remote (ohne Zugangsdaten) in Git? Heute legt ihn jede Person selbst an                                                                                                                                      | mittel    | Entscheidung des Teams                                                     |
| 20  | `mlflow/`, `minio/compose.yaml`                                    | Ports ohne `127.0.0.1`, also auf allen Netzwerkschnittstellen                                                                                                                                                         | mittel    | Änderung an Dienst-Dateien, Entscheidung des Teams                         |
| 21  | Kubeflow                                                           | Kein Skript legt den kind-Cluster an; `deploy_kubeflow.sh` setzt ihn voraus                                                                                                                                           | mittel    | Code, nicht Doku                                                           |
| 22  | `team/team_pipeline.py`                                            | Kein Modul-Docstring und keiner an `team_pipeline()`                                                                                                                                                                  | niedrig   | KFP kann Docstrings beim Übersetzen auswerten, die YAML könnte sich ändern |
| 23  | `kfp.sh`                                                           | Kopfkommentar nennt nur `taxi_pipeline.py`/`taxi_pipeline.yaml` als Beispiel                                                                                                                                          | niedrig   | Kursvorlage; die Team-Befehle stehen in `dienste.md`                       |
| 24  | `team/README.md`                                                   | `docker build -f dvc/Dockerfile … ..` aus `team/`: Podman sucht `-f` relativ zum Kontext und findet die Datei (*bestätigt*, Build begann); für Docker nicht geprüft                                                   | niedrig   | erst mit Docker prüfen                                                     |
| 25  | `infra/main.tf`                                                    | Bucket heißt schon `team-shango`, die `# AUFGABE A4.3` darüber verlangt `team-strombedarf`                                                                                                                            | niedrig   | Kursaufgabe, nicht lösen                                                   |
| 26  | `infra/variables.tf`, `outputs.tf`                                 | Variablen ohne `description`, `outputs.tf` leer                                                                                                                                                                       | niedrig   | Änderung an Terraform-Code                                                 |
| 27  | `.envrc`                                                           | `TEAM_PROJECT_VERSION`, `TAXI_PROJECT_VERSION` liest keine Datei                                                                                                                                                      | niedrig   | ergänzt den Punkt zu `.envrc` in `TODO.md`                                 |
| 28  | `dvc/*.sh`, `tools/set_language.sh`, `tools/setup_dvc.sh`          | ohne Shebang und Kopfkommentar; die beiden `tools/`-Skripte sind nicht ausführbar; `ci/check.sh` ist nicht ausführbar, `ci/check.sh <stufe>` direkt meldet *Permission denied* (*bestätigt*), `bash ci/check.sh` geht | niedrig   | Änderung an Skripten                                                       |
| 29  | `tools/md_zeilen.py`                                               | Kein Docstring an `textzeile`, `zellen`, `trennzelle`, `formatieren`, `dateien`, `main`                                                                                                                               | niedrig   | interne Hilfen, Modul-Docstring beschreibt den Aufruf                      |
| 30  | `template.py`                                                      | leere Datei, Zweck nirgends beschrieben                                                                                                                                                                               | niedrig   | Entscheidung des Teams: füllen oder löschen                                |
| 31  | `team/KONVENTION.md`, `FREIGABE.md`, `DATENREGELN.md`, `README.md` | Vorlagen noch nicht ausgefüllt (`Team ...`, `<Namen>`)                                                                                                                                                                | niedrig   | Teamarbeit früherer Kurstage                                               |
| 32  | `.github/workflows/training.yml`                                   | setzt `GITHUB_TOKEN`, `team/*.py` liest es nicht (Kommentar: „Nur für GitHub-Issues nötig“)                                                                                                                           | niedrig   | Kursvorlage                                                                |

## Was schon gut dokumentiert ist

- Die Stufentabelle im Kopf von `ci/check.sh` steht mit dem, was die Workflows
  wirklich aufrufen, in
  [`zusammenspiel.md`](zusammenspiel.md#stufen-skripte-und-workflows).
- Jedes Skript in `ci/` hat einen Kopf mit Aufruf und Schalter.
- `tools/README.md` beschreibt das Prüf-Image vollständig.
- `pipeline.py`, `freigabe_ci.py` und `starten.py` haben Modul-Docstrings,
  die Tests einen ausführlichen `conftest.py`-Docstring.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-18</sub>
