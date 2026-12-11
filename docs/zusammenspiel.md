# Wie die Workflows zusammenspielen

Es gibt zwei Pfade, die sich an `main` und am Release treffen:

- **Code-Pfad**: Änderung, Pull Request, `checks.yaml`, Merge nach `main`.
- **Modell-Pfad**: Training, Prüfung, Freigabe, Release. Das Release mit dem
  Zusatz *Latest* ist der champion, mit dem der nächste Kandidat verglichen
  wird.

Die einzelnen Workflows stehen in [`workflows.md`](workflows.md), die Python-
Dateien in [`python-module.md`](python-module.md).

## Gesamtbild

```mermaid
flowchart TD
  DEV["Person<br/>Branch, Commit, Pull Request"]

  subgraph LOKAL["Lokal"]
    JUST["just check, test, build ..."]
    CI["ci/*.sh<br/>format, markdown, parity, lint, test, build"]
    JUST --> CI
  end

  subgraph GH["GitHub Actions"]
    CHK["checks.yaml<br/>format, lint, tests, build"]
    TRN["training.yml<br/>trainieren, pruefen"]
    FRG["freigabe.yml"]
  end

  MAIN["main<br/>Rebase and merge"]
  BR["Branch mit geänderter params.yaml"]
  ART[("Artefakte<br/>kandidat, pruefung<br/>7 Tage")]
  REL[("Release Latest<br/>modell-N = champion")]
  LEG["ci/train.sh, gate.sh, release.sh<br/>Taxi-Stufen, hier nicht benutzt"]

  DEV --> JUST
  DEV -->|"push, Pull Request"| CHK
  CHK -.->|"ruft dieselben Skripte"| CI
  CHK -->|"grün"| MAIN
  MAIN -->|"Run workflow, Mensch"| TRN
  BR -->|"Run workflow, Mensch"| TRN
  TRN --> ART
  ART -->|"Kennung des Laufs, Mensch"| FRG
  FRG -->|"nur Läufe von main"| REL
  REL -->|"champion für die Prüfung"| TRN
  CI -.- LEG
```

Zwei Stellen sind absichtlich Handarbeit: Wer *Training* startet, und wer
*Freigabe* startet. Dazwischen liegt der Blick auf die Prüftabelle. Ein Lauf
von einem anderen Branch als `main` darf trainiert und geprüft, aber nie
freigegeben werden. So passt das Modell im Release immer zum Code auf `main`.

## Von der Änderung zum champion

```mermaid
sequenceDiagram
  actor P as Person
  participant GH as GitHub
  participant C as checks.yaml
  participant T as training.yml
  participant F as freigabe.yml
  participant R as Releases

  P->>GH: Pull Request mit Änderung
  GH->>C: startet
  C-->>GH: format, lint, tests, build grün
  P->>GH: Rebase and merge nach main
  P->>T: Run workflow auf main
  T->>T: trainieren: Kandidat, Artefakt kandidat
  T->>R: pruefen holt den champion (Latest)
  T-->>P: Tabelle, Artefakt pruefung oder Job rot
  P->>F: Run workflow mit der Kennung des Laufs
  F->>F: Lauf von main? Artefakt pruefung da?
  F->>R: Release modell-N mit Latest
  Note over R: modell-N ist ab jetzt der champion
```

## Rollback

Ein älteres Release wird wieder zu *Latest* gemacht (Release bearbeiten, *Set as
the latest release*). Es läuft kein Workflow, und es wird nichts neu trainiert.
Der nächste Lauf von *Training* vergleicht dann mit diesem Modell.

## Stufen, Skripte und Workflows

Die Stufen in `ci/` laufen lokal (`just <stufe>`) und in der CI, der Code ist
derselbe. Die Übersicht steht im Kopf von [`../ci/check.sh`](../ci/check.sh).

| Stufe    | Skript           | just            | Workflow, Job              |
| -------- | ---------------- | --------------- | -------------------------- |
| format   | `ci/format.sh`   | `just format`   | `checks.yaml`, `format`    |
| markdown | `ci/markdown.sh` | `just markdown` | `checks.yaml`, `format`    |
| parity   | `ci/parity.sh`   | `just parity`   | `checks.yaml`, `format`    |
| lint     | `ci/lint.sh`     | `just lint`     | `checks.yaml`, `lint`      |
| test     | `ci/test.sh`     | `just test`     | `checks.yaml`, `tests`     |
| build    | `ci/build.sh`    | `just build`    | `checks.yaml`, `build`     |
| train    | `ci/train.sh`    | `just train`    | keiner (Taxi, ausgelagert) |
| gate     | `ci/gate.sh`     | `just gate`     | keiner (Taxi, ausgelagert) |
| release  | `ci/release.sh`  | ohne            | keiner (Taxi, ausgelagert) |

Der Kopf von `ci/check.sh` ordnet `train`, `gate` und `release` noch
`training.yml` und `freigabe.yml` zu. Die Workflows im Wurzelordner rufen sie
heute nicht auf, sie benutzen `freigabe_ci.py` für das Team-Projekt.

---

<sub>✦ Authored by Claude Sonnet 5.5 (claude-sonnet-5-5) · Anthropic · 2026-12-11</sub>
