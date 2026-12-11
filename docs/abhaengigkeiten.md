# Abhängigkeiten

Wovon das Repository abhängt: Python-Pakete, Images, GitHub Actions, Dienste
und Netzquellen. Versionen sind festgenagelt (`uv.lock`, `==`, feste Tags),
damit jede Person und jeder CI-Lauf dasselbe bekommt.

## Python-Pakete

Quelle: [`../pyproject.toml`](../pyproject.toml), gesperrt in
[`../uv.lock`](../uv.lock). Die Gruppen bauen aufeinander auf:

```mermaid
flowchart LR
  LOCK[("uv.lock")]
  DEF["dependencies<br/>dvc, jupyterlab, matplotlib, mlflow-skinny,<br/>pre-commit, pandas, pyarrow, requests,<br/>scikit-learn"]
  DEV["Gruppe dev<br/>jupytext"]
  TRAIN["Gruppe train<br/>mlflow-skinny, pandas, pyarrow, pygit2,<br/>pyyaml, scikit-learn"]
  TEST["Gruppe test<br/>requests, pytest, pytest-cov"]
  TEST -->|"include-group"| TRAIN
  LOCK --- DEF
  LOCK --- DEV
  LOCK --- TRAIN
  LOCK --- TEST
```

| Gruppe         | Wer installiert sie                                                 |
| -------------- | ------------------------------------------------------------------- |
| `dependencies` | `dvc/Dockerfile` (`uv sync --frozen --no-default-groups`)           |
| `dev`, `test`  | `just setup` (`uv sync --all-groups`), `ci/test.sh` nur Gruppe test |
| `train`        | `ci/train.sh` und `ci/gate.sh` (Taxi, ausgelagert)                  |

## Welche Datei nutzt welche Pakete

| Datei                | Pakete                                                |
| -------------------- | ----------------------------------------------------- |
| `team/pipeline.py`   | mlflow, numpy, pandas, requests, scikit-learn, pyyaml |
| `freigabe_ci.py`     | pyyaml, dazu `pipeline` (und damit alles oben)        |
| `team/tests/*.py`    | pytest, pandas, numpy, pyyaml, dazu `pipeline`        |
| `tools/md_zeilen.py` | nur Standardbibliothek, ruft `git ls-files` auf       |

`numpy` und `pyyaml` kommen als Abhängigkeit anderer Pakete mit. `pyyaml` steht
nur in der Gruppe `train` ausdrücklich im `pyproject.toml`, `numpy` gar nicht.

## Images und Werkzeuge

```mermaid
flowchart TD
  PY["python:3.14-slim"]
  PY --> DVC["dvc/Dockerfile<br/>Image shango-dvc"]
  PY --> TOOLS["tools/Dockerfile<br/>Image shango-tools"]
  UV1["uv 0.13.9<br/>ghcr.io/astral-sh/uv"] --> DVC
  PJ[("pyproject.toml<br/>uv.lock")] --> DVC
  GIT["git"] --> DVC
  GIT --> TOOLS
  UV2["uv 0.11.3<br/>rust-just 1.43.0"] --> TOOLS
  DVC --> SHELL["just team-shell<br/>Shell mit DVC, MLflow, Pakete"]
  TOOLS --> CHECK["just tools-check<br/>ci/check.sh all"]
```

Die beiden Images benutzen verschiedene uv-Versionen (0.13.9 und 0.11.3). Die
Workflows nutzen `setup-uv` mit `0.13.9` (Training) oder der Standardversion
(`checks.yaml`).

## GitHub Actions

| Action                       | Version   | Benutzt in                     |
| ---------------------------- | --------- | ------------------------------ |
| `actions/checkout`           | `v7`      | alle drei Workflows            |
| `astral-sh/setup-uv`         | `v10.4.1` | `checks.yaml`, `training.yml`  |
| `actions/upload-artifact`    | `v7`      | `training.yml`                 |
| `actions/download-artifact`  | `v8`      | `training.yml`, `freigabe.yml` |
| `docker/setup-buildx-action` | `v4`      | `checks.yaml` (build)          |
| `docker/build-push-action`   | `v7`      | `checks.yaml` (build)          |
| `gh` (CLI auf dem Runner)    | Runner    | `training.yml`, `freigabe.yml` |

## Dienste und Netzquellen zur Laufzeit

```mermaid
flowchart LR
  PIPE["team/pipeline.py"]
  DVC["dvc"]
  TF["infra/ Terraform"]
  PIPE -->|"Tracking, Registry"| ML["MLflow 3.18.0<br/>mlflow/compose.yaml<br/>localhost:5050"]
  DVC -->|"S3, Remote"| MINIO["MinIO<br/>minio/compose.yaml<br/>localhost:9000"]
  TF -->|"legt Bucket team-daten an<br/>Provider aminueza/minio 3.46.4"| MINIO
  PIPE -->|"Netzlast"| SMARD["SMARD<br/>smard.de"]
  PIPE -->|"Temperatur"| BS["Bright Sky<br/>api.brightsky.dev"]
```

Aus dem Container erreicht man MLflow und MinIO über `host.docker.internal`
(`just team-shell` setzt `--add-host=host.docker.internal:host-gateway`).

---

<sub>✦ Authored by Claude Sonnet 5.5 (claude-sonnet-5-5) · Anthropic · 2026-12-11</sub>
