# Python-Dateien und ihr Zusammenspiel

Welche `.py`-Dateien es gibt, wer wen einbindet und welche Daten dabei fließen.
Nicht eingezeichnet sind die Standardbibliothek und die Pakete, die stehen in
[`abhaengigkeiten.md`](abhaengigkeiten.md).

| Datei                           | Aufgabe                                                       |
| ------------------------------- | ------------------------------------------------------------- |
| `team/pipeline.py`              | Kern: Daten laden, vorbereiten, trainieren, suchen, freigeben |
| `freigabe_ci.py`                | Kandidat und Freigabe-Prüfung für GitHub Actions              |
| `team/tests/conftest.py`        | Fixture `pipeline` und Fakes für MLflow und Web-Schnittstelle |
| `team/tests/test_pipeline.py`   | Tests für Laden, Training, Suche, Registry, Freigabe          |
| `team/tests/test_dvc_stufen.py` | Tests für `params.yaml`, die DVC-Stufen, `dvc.lock`           |
| `team/vorlage/test_pipeline.py` | Vorlage für eigene Tests (Aufgabe A4.2)                       |
| `tools/md_zeilen.py`            | Markdown auf 80 Zeichen umbrechen, auf 120 prüfen             |

## Dateien untereinander

```mermaid
flowchart LR
  subgraph WURZEL["Wurzelordner"]
    FCI["freigabe_ci.py<br/>trainieren, pruefen"]
  end

  subgraph TEAM["team/"]
    PIPE["pipeline.py<br/>der Kern"]
    PY[/"params.yaml"/]
    DY[/"dvc.yaml"/]
    DL[/"dvc.lock"/]
    VOR["vorlage/test_pipeline.py<br/>Vorlage"]
    subgraph TESTS["tests/"]
      CONF["conftest.py<br/>Fixture pipeline, Fakes"]
      TP["test_pipeline.py"]
      TD["test_dvc_stufen.py"]
    end
  end

  subgraph WERK["Werkzeug"]
    MZ["tools/md_zeilen.py"]
    SHM["ci/markdown.sh"]
    JF["just fmt"]
  end

  FCI -->|"import pipeline"| PIPE
  FCI -->|"liest Abschnitt trainieren"| PY
  PIPE -->|"einstellungen_lesen"| PY
  DY -->|"cmd: python pipeline.py ..."| PIPE
  PIPE -->|"dvc_md5 liest"| DL
  CONF -->|"sys.path und importlib"| PIPE
  TP -->|"nutzt Fixture"| CONF
  TD -->|"nutzt Fixture"| CONF
  TD -->|"vergleicht Stufen mit"| DY
  TD -->|"prüft Schlüssel in"| PY
  VOR -.->|"wird kopiert nach"| TESTS
  SHM -->|"--pruefen"| MZ
  JF --> MZ
```

`freigabe_ci.py` ist keine Bibliothek, sondern ein Aufruf aus dem Workflow
(`python freigabe_ci.py trainieren` oder `pruefen`). Alle Fachlogik bleibt in
`pipeline.py`, `freigabe_ci.py` ruft nur deren Funktionen auf. Die Tests
ersetzen
MLflow und die Web-Schnittstellen durch Fakes (`MlflowErsatz`,
`RegistryErsatz`, `api_ersatz`), sie laufen ohne Netz.

## Wer ruft wen in pipeline.py

Der Einstieg ist `main()`. Die Optionen wählen eine Funktion, ohne Option läuft
ein Einzellauf (`lauf`). Die Pfeile zeigen Aufrufe.

```mermaid
flowchart TD
  MAIN["main<br/>argparse"] --> EL["einstellungen_lesen<br/>params.yaml"]
  MAIN -->|"--holen"| HOLEN["holen"]
  MAIN -->|"--stufe vorbereiten"| SV["stufe_vorbereiten"]
  MAIN -->|"--stufe trainieren"| ST["stufe_trainieren"]
  MAIN -->|"--protokoll"| PROT["protokoll"]
  MAIN -->|"--freigabe"| FREI["freigabe"]
  MAIN -->|"--suche"| SUCHE["suche"]
  MAIN -->|"ohne Option"| LAUF["lauf"]

  HOLEN --> LADEN["laden"]
  LADEN --> JH["json_holen<br/>SMARD, Bright Sky"]
  LADEN --> PS["pruefsumme"]
  SV --> VORB["vorbereiten"]
  ST --> TRAIN["trainieren"]
  ST --> BEW["bewerten"]
  PROT --> MD5["dvc_md5"]
  PROT -.-> SUB["git und dvc<br/>per subprocess"]
  PROT -.-> MLF["MLflow Tracking"]

  SUCHE --> LADEN
  SUCHE --> VORB
  SUCHE --> VAL["validierung"]
  SUCHE --> TRAIN
  SUCHE --> BEW
  SUCHE -.-> MLF

  LAUF --> LADEN
  LAUF --> VORB
  LAUF --> TRAIN
  LAUF --> BEW
  LAUF --> SPEI["speichern<br/>modell.pkl, modell.json"]
  LAUF --> ALS["als_challenger"]
  LAUF -.-> MLF
  ALS -.-> REG["MLflow Registry"]

  FREI --> LADEN
  FREI --> VORB
  FREI --> BEW
  FREI -.-> REG
```

Gestrichelt sind Aufrufe nach außen: MLflow, die Registry und
Kommandozeilenwerkzeuge.

## Daten durch die DVC-Pipeline

`dvc.yaml` ruft `pipeline.py` dreimal mit einer Stufe auf. Die Stufen tauschen
Dateien aus, nicht Variablen. `protokoll` schließt den Kreis: Es liest
`dvc.lock` und `metriken.json` und hält den Stand in MLflow fest.

```mermaid
flowchart LR
  P1[/"params: daten_von, daten_bis, staedte"/] --> S1
  S1["holen"] --> D1[("daten/roh.parquet")]
  D1 --> S2
  P2[/"params: test_wochen"/] --> S2
  S2["vorbereiten"] --> D2[("daten/teile.pkl")]
  D2 --> S3
  P3[/"params: seed, trainieren"/] --> S3
  S3["trainieren"] --> D3[("models/dvc-modell.pkl")]
  S3 --> D4[("metriken.json")]
  D4 --> PR
  LOCK[/"dvc.lock"/] --> PR
  PR["protokoll"] --> ML["MLflow Lauf"]
```

## freigabe_ci.py

```mermaid
flowchart TD
  subgraph TR["trainieren"]
    A1["parameter<br/>params.yaml, trainieren"] --> A2["pipeline.laden"]
    A2 --> A3["pipeline.vorbereiten"]
    A3 --> A4["pipeline.trainieren"]
    A4 --> A5["pipeline.bewerten"]
    A5 --> A6["pipeline.speichern kandidat"]
  end
  A6 --> K[("kandidat/modell.pkl<br/>kandidat/modell.json")]

  subgraph PF["pruefen"]
    B1["pipeline.laden, vorbereiten"] --> B2["laden_modell kandidat"]
    B2 --> B3["laden_modell champion"]
    B3 --> B4["pipeline.bewerten<br/>auf demselben Testteil"]
    B4 --> B5["besser<br/>Regel aus FREIGABE.md"]
  end
  K --> B2
  B5 -->|"bestanden"| OK[("kandidat/pruefung.json")]
  B5 -->|"nicht bestanden"| EXIT["sys.exit 1"]
```

Die Regel steckt in vier Konstanten von `pipeline.py`: `ZIEL`,
`KLEINER_IST_BESSER`, `VERGLEICH` und `MINDESTENS_BESSER`. Sie wird zweimal
angewendet, mit zwei verschiedenen champions:

- `pipeline.freigabe()` vergleicht in der **MLflow Registry** die Aliase
  `champion` und `challenger`.
- `freigabe_ci.pruefen()` vergleicht mit dem Modell im **GitHub-Release** mit
  *Latest*.

Wer die Regel ändert, ändert sie nur in `pipeline.py` und in `FREIGABE.md`.

---

<sub>✦ Authored by Claude Sonnet 5.5 (claude-sonnet-5-5) · Anthropic · 2026-12-11</sub>
