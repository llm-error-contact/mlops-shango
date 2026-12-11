# Workflows von mlops-shango

Die drei GitHub-Actions-Workflows in `.github/workflows/`, je einer als
Diagramm. Die Diagramme sind [Mermaid](https://mermaid.js.org/) und werden von
GitHub direkt gezeichnet. Wie die Workflows zusammenspielen, steht in
[`zusammenspiel.md`](zusammenspiel.md).

| Workflow       | Startet durch                           | Zweck                          |
| -------------- | --------------------------------------- | ------------------------------ |
| `checks.yaml`  | jeden Push und jeden Pull Request       | Code prüfen, Images bauen      |
| `training.yml` | von Hand (*Run workflow*), jeder Branch | Kandidat trainieren und prüfen |
| `freigabe.yml` | von Hand, mit der Kennung eines Laufs   | geprüften Kandidaten freigeben |

## checks.yaml

Drei Prüfungen laufen parallel. Erst wenn alle grün sind, baut `build` die
Images (Matrix mit `fail-fast: false`, Schichten-Cache `type=gha`). Jede Stufe
ruft ein Skript in `ci/` auf, lokal dasselbe über `just`.

```mermaid
flowchart TD
  T(["push auf jeden Branch<br/>oder pull_request"])
  T --> F["format<br/>ci/format.sh, ci/markdown.sh, ci/parity.sh"]
  T --> L["lint<br/>ci/lint.sh"]
  T --> TE["tests, Matrix: team<br/>ci/test.sh team"]
  F --> BUILD
  L --> BUILD
  TE --> BUILD
  subgraph BUILD["build, needs: format, lint, tests"]
    direction LR
    B1["dvc<br/>dvc/Dockerfile"]
    B2["tools<br/>tools/Dockerfile"]
  end
```

Jede Stufe lässt sich in GitHub unter *Settings, Variables* abschalten:
`KHMI_CHECKS=false` (alles) oder `KHMI_CHECK_FORMAT`, `_MARKDOWN`, `_LINT`,
`_TESTS`, `_PARITY`, `_BUILD`, `_COVERAGE`. `KHMI_COVERAGE_MIN` setzt die
Mindest-Coverage (Standard 80 %).

## training.yml

Zwei Jobs. `trainieren` legt den Kandidaten als Artefakt ab, `pruefen` holt
ihn, holt den champion aus dem neuesten Release und wendet die Regel aus
`team/FREIGABE.md` an. Nicht bestanden heißt Exitcode 1: Der Job wird rot und
es entsteht kein Artefakt `pruefung`.

```mermaid
flowchart TD
  S(["Run workflow von Hand<br/>Branch frei wählbar"])
  S --> T1
  subgraph TRAIN["Job trainieren"]
    T1["checkout, setup-uv 0.13.9, Python 3.14"]
    T1 --> T2["uv pip install -r requirements.txt"]
    T2 --> T3["python freigabe_ci.py trainieren"]
    T3 --> T4["upload-artifact kandidat<br/>7 Tage"]
  end
  T4 --> P1
  subgraph PRUEF["Job pruefen, needs: trainieren"]
    P1["download-artifact kandidat"]
    P1 --> P2["gh release download modell.*<br/>der champion, falls es einen gibt"]
    P2 --> P3["python freigabe_ci.py pruefen"]
    P3 -->|"bestanden"| P4["upload-artifact pruefung<br/>pruefung.json, 7 Tage"]
    P3 -->|"nicht bestanden, Exitcode 1"| P5["Job rot<br/>kein Artefakt pruefung"]
  end
```

## freigabe.yml

Ein Mensch startet den Workflow, nachdem er die Tabelle der Prüfung oben auf
der Seite des Laufs angesehen hat. Er trägt die lange Zahl aus der Adresse des
Laufs von *Training* ein (`lauf`). Zwei Sperren schützen das Release: Der Lauf
muss von `main` kommen, und das Artefakt `pruefung` muss existieren.

```mermaid
flowchart TD
  S(["Run workflow von Hand<br/>Eingabe: lauf"])
  S --> H{"Lauf kam von main?<br/>gh run view"}
  H -->|"nein"| X1["Job rot<br/>nur Läufe von main"]
  H -->|"ja, Commit merken"| D1["download-artifact kandidat<br/>aus dem Lauf lauf"]
  D1 --> D2{"download-artifact pruefung<br/>vorhanden?"}
  D2 -->|"nein, Prüfung nicht bestanden"| X2["Job rot<br/>Artifact not found"]
  D2 -->|"ja"| R["gh release create modell-N<br/>modell.pkl, modell.json, pruefung.json<br/>--latest --target Commit"]
  R --> OUT[("Release modell-N<br/>ist der neue champion")]
```

Rechte: `contents: write` nur zum Anlegen des Releases, `actions: read` zum
Lesen der Artefakte eines anderen Laufs. `training.yml` und `checks.yaml`
bekommen nur `contents: read`.

## Beobachtungen beim Zeichnen

Diese Punkte sind aus dem Lesen der Dateien entstanden, keiner wurde durch einen
Lauf auf GitHub bestätigt. Sie stehen auch in [`../TODO.md`](../TODO.md), falls
sie dort noch fehlen, bitte ergänzen.

- `training.yml` installiert `requirements.txt` und startet
  `python freigabe_ci.py`. Eine `requirements.txt` gibt es im Repository nicht
  mehr (Pakete stehen in `uv.lock`), und `freigabe_ci.py` lädt `pipeline.py`
  per `import pipeline`, das Modul liegt aber in `team/`.
- `checks.yaml` startet bei `push` und bei `pull_request`. Ein Branch mit
  offenem Pull Request wird deshalb doppelt geprüft.
- `ci/train.sh`, `ci/gate.sh` und `ci/release.sh` gehören zur Taxi-Pipeline
  (nach `taxi-dm` ausgelagert) und werden von keinem Workflow hier aufgerufen.

---

<sub>✦ Authored by Claude Sonnet 5.5 (claude-sonnet-5-5) · Anthropic · 2026-12-11</sub>
