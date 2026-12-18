# Konfiguration: Umgebungsvariablen, Ports, Zugangsdaten

Alle Umgebungsvariablen, Ports und Orte für Zugangsdaten an einer Stelle. Jede
Zeile stammt aus der genannten Datei (Stand dieses Branches); wie man die
Dienste startet, steht in [`dienste.md`](dienste.md). Was die Workflows und
`ci/`-Stufen tun, zeigen [`workflows.md`](workflows.md) und
[`zusammenspiel.md`](zusammenspiel.md#stufen-skripte-und-workflows).

## Woher Variablen kommen

- **`.envrc`** (direnv, im Repository): aktiviert die `.venv` und setzt feste
  Werte, darunter zwei Adressen auf einem internen Kursrechner. Danach liest
  `dotenv_if_exists .env` eine `.env` im Wurzelordner, falls es eine gibt.
  Einmal freigeben mit `direnv allow`. Dass die festen Werte in Git stehen,
  ist ein offener Punkt in [`../TODO.md`](../TODO.md).
- **`.env`** (git-ignoriert): persönliche Werte und Zugangsdaten. Eine Vorlage
  liegt in [`../team/vorlage/env-vorlage.txt`](../team/vorlage/env-vorlage.txt).
- **justfile**: `CONTAINER` und `AUTOR` aus der Umgebung, mit Standardwerten.
- **GitHub Actions**: Repository-Variablen (`vars.*`) und die Variablen, die
  GitHub selbst setzt (`GITHUB_*`).

## Projekt und Werkzeuge

| Variable                                                               | Gesetzt in                                                                   | Gelesen von                                               | Wofür                                                                              |
| ---------------------------------------------------------------------- | ---------------------------------------------------------------------------- | --------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `MLFLOW_TRACKING_URI`                                                  | `.envrc` (interner Rechner, Port 5050), `just team-shell`, `env-vorlage.txt` | MLflow in `team/pipeline.py`, `tools/dvc-shell.sh`        | Adresse des MLflow-Servers; aus einem Container `http://host.docker.internal:5050` |
| `AUTOR`                                                                | Umgebung oder `.env`; justfile-Standard `unbekannt`                          | `team/pipeline.py` (Standard von `--autor`)               | Kürzel im MLflow-Tag `autor`                                                       |
| `DVC_STORAGE_ENDPOINT_URL`                                             | `.envrc` (interner Rechner, Port 9000)                                       | `tools/setup_dvc.sh`, `tools/dvc-shell.sh`                | Adresse des S3-Speichers (MinIO) für den DVC-Remote                                |
| `DVC_STORAGE_USER`, `DVC_STORAGE_PASSWORD`                             | nirgends im Repository                                                       | `tools/setup_dvc.sh`                                      | Zugang zum DVC-Remote `minio`, landet mit `--local` in `.dvc/config.local`         |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`                           | `env-vorlage.txt` (leer)                                                     | DVC (S3-Zugang)                                           | laut Vorlage der Zugang zu MinIO für DVC                                           |
| `MINIO_USER`, `MINIO_PASSWORD`                                         | `env-vorlage.txt` (leer)                                                     | Terraform-Provider in `infra/main.tf`                     | laut Kommentar in `infra/main.tf` der Zugang für Terraform                         |
| `TF_VAR_dvc_storage_endpoint_host`, `TF_VAR_dvc_storage_endpoint_port` | nirgends im Repository                                                       | Terraform (`infra/variables.tf`)                          | Host und Port von MinIO; ohne Standardwert, sonst fragt Terraform nach             |
| `KFP_HOST`                                                             | nirgends im Repository                                                       | `team/starten.py`                                         | Adresse von Kubeflow Pipelines, Standard `http://localhost:8080`                   |
| `CONTAINER`                                                            | Umgebung; Standard `docker` (justfile, `ci/lib.sh`)                          | justfile, `ci/build.sh`                                   | `docker` oder `podman`                                                             |
| `WORKSPACE_ROOT`                                                       | `.envrc` (`$PWD`)                                                            | `dvc/*.sh`, `tools/dvc-shell.sh`, `tools/set_language.sh` | Wurzelordner des Repos für die Shell-Skripte                                       |
| `T2_DAY`                                                               | `.envrc` (`09`)                                                              | `dvc/*.sh`                                                | Tag des Images `strom-dvc:<T2_DAY>`                                                |
| `DVC_VERSION`                                                          | `.envrc` (`0.4`)                                                             | `tools/dvc-shell.sh`                                      | Tag des Images `dvc-shell:<DVC_VERSION>`                                           |
| `PROJECT_LANGUAGE`                                                     | `.envrc` (`DE`)                                                              | `tools/set_language.sh`                                   | Sprache des Links `team/GRUPPENAUFGABE.md` (`DE` oder `EN`)                        |
| `TEAM_PROJECT_VERSION`, `TAXI_PROJECT_VERSION`                         | `.envrc`                                                                     | keiner Datei im Repository                                | ohne Verwendung                                                                    |
| `GITHUB_TOKEN`                                                         | `training.yml` (`github.token`)                                              | `notebooks/github_triage_start.ipynb`                     | mehr Anfragen an die GitHub-API; `team/*.py` liest es nicht                        |

Die Images setzen eigene Variablen: `dvc/Dockerfile` unter anderem
`UV_PROJECT_ENVIRONMENT=/opt/venv`, `MLFLOW_DISABLE_TELEMETRY=true` und
`DVC_NO_ANALYTICS=1`; `tools/Dockerfile` `UV_PROJECT_ENVIRONMENT=/opt/venv` und
`UV_CACHE_DIR=/cache/uv` (darum das Volume `shango-cache` unter `/cache`).

## Prüfungen und CI

| Variable                          | Standard | Gelesen von                      | Wofür                                                                                |
| --------------------------------- | -------- | -------------------------------- | ------------------------------------------------------------------------------------ |
| `KHMI_CHECKS`                     | `true`   | `ci/lib.sh`, `checks.yaml`       | `false` schaltet alle Prüfungen aus                                                  |
| `KHMI_CHECK_<STUFE>`              | `true`   | `ci/lib.sh`, `checks.yaml`       | eine Stufe aus: `FORMAT`, `MARKDOWN`, `LINT`, `PARITY`, `TESTS`, `COVERAGE`, `BUILD` |
| `KHMI_COVERAGE_MIN`               | `80`     | `ci/test.sh`, `checks.yaml`      | Mindest-Coverage in Prozent je Projekt, `0` zeigt nur an                             |
| `RUFF_VERSION`                    | `0.17.6` | `ci/lib.sh`                      | ruff-Version für `format` und `lint`                                                 |
| `MONAT`, `BAEUME`, `TIEFE`        | –        | `ci/train.sh`                    | Eingaben der Taxi-Stufe `train` (Ordner `taxi/` fehlt)                               |
| `PRUEFMONAT`                      | –        | `ci/gate.sh`                     | Prüfmonat der Taxi-Stufe `gate`                                                      |
| `LAUF`, `COMMIT`, `GITHUB_ACTOR`  | –        | `ci/release.sh`                  | Taxi-Stufe `release`; `freigabe.yml` hat die Schritte selbst                         |
| `GITHUB_SHA`, `GITHUB_RUN_NUMBER` | `lokal`  | `team/freigabe_ci.py`            | `commit` und `lauf_nummer` in `kandidat/modell.json`                                 |
| `GITHUB_STEP_SUMMARY`             | –        | `team/freigabe_ci.py`            | Tabelle der Prüfung oben auf der Seite des Laufs                                     |
| `GH_TOKEN`, `GITHUB_REPOSITORY`   | –        | `gh` in den Workflows, `ci/*.sh` | Releases lesen und anlegen                                                           |

In GitHub stehen die Schalter unter *Settings, Secrets and variables, Actions,
Variables*. `checks.yaml` liest sie als `vars.*`; lokal gelten Variablen der
Shell, etwa `KHMI_CHECK_COVERAGE=false bash ci/test.sh team`.

## Ports und Dienste

| Port | Dienst                         | Quelle                            | Hinweis                                                                  |
| ---- | ------------------------------ | --------------------------------- | ------------------------------------------------------------------------ |
| 5050 | MLflow (im Container 5000)     | `mlflow/compose.yaml`             | `just mlflow-up`; SQLite und Artefakte im Volume `mlflow-daten`          |
| 9000 | MinIO, S3-Schnittstelle        | `minio/compose.yaml`              | Endpunkt für DVC und Terraform; Bucket `dvc` legt der Dienst `bucket` an |
| 9001 | MinIO, Konsole im Browser      | `minio/compose.yaml`              | Anmeldung mit dem festen Kurswert, siehe unten                           |
| 8080 | Kubeflow Pipelines, Oberfläche | `open_ports.sh`, `.devcontainer/` | `kubectl port-forward`, im Codespace weitergeleitet                      |
| 8888 | JupyterLab                     | `dvc/Dockerfile` (`EXPOSE`)       | nur, wenn man das Image mit `-p` und `jupyter lab` startet               |

Die Compose-Dateien veröffentlichen 5050, 9000 und 9001 ohne IP-Adresse, also
auf allen Netzwerkschnittstellen des Rechners. Auf einem geteilten Rechner
lieber `127.0.0.1:5050:5000` usw. eintragen; das ist eine Entscheidung des
Teams und in diesem Branch nicht geändert. Für Airflow gibt es im Repository
keinen Dienst und keinen Port.

## Zugangsdaten

- Persönliche Zugangsdaten nur in der git-ignorierten `.env` oder, für DVC,
  in `team/.dvc/config.local` (`dvc remote modify --local`). Nie in Git.
- Die MinIO-Anmeldung `kurs` / `kurs-minio-2026` ist ein fester Kurswert für
  den eigenen Rechner (`minio/compose.yaml`), kein Geheimnis.
- `.gitignore` schließt auch `.dvc/config` aus, also auch
  `team/.dvc/config`: Der DVC-Remote steht nicht in Git, jede Person legt ihn
  selbst an (siehe [`dienste.md`](dienste.md#dvc)).
- Terraform-Zustand (`*.tfstate`) und `.terraform/` sind git-ignoriert, weil
  der Zustand Geheimnisse enthalten kann.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-18</sub>
