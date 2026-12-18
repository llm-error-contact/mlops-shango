# Dienste und Skripte starten

Wie man die Dienste und Hilfsskripte außerhalb von `team/` startet: MLflow,
MinIO, Terraform in `infra/`, das DVC-Image, Kubeflow, Airflow und die
Notebooks. Umgebungsvariablen und Ports stehen gesammelt in
[`konfiguration.md`](konfiguration.md), die Abhängigkeiten in
[`abhaengigkeiten.md`](abhaengigkeiten.md).

Die Befehle sind aus den Dateien abgelesen und **nicht durch einen Lauf
bestätigt**, wo nichts anderes steht. Alle Befehle im Wurzelordner, außer es
steht ein anderer Ordner dabei. Mit Podman statt Docker: `CONTAINER=podman`
vor `just`, sonst `podman` statt `docker`; mit SELinux bei Bind-Mounts `:z`
oder `,relabel=private` anhängen.

| Was                  | Dateien                                                           | Start                                        |
| -------------------- | ----------------------------------------------------------------- | -------------------------------------------- |
| MLflow               | `mlflow/compose.yaml`                                             | `just mlflow-up`                             |
| MinIO                | `minio/compose.yaml`                                              | `docker compose -f minio/compose.yaml up -d` |
| Bucket per Terraform | `infra/*.tf`                                                      | `terraform init`, `terraform apply`          |
| DVC- und Team-Image  | `dvc/Dockerfile`, justfile                                        | `just dvc-build`, `just team-shell`          |
| Kubeflow             | `.devcontainer/`, `deploy_kubeflow.sh`, `open_ports.sh`, `kfp.sh` | im Codespace, siehe unten                    |
| Airflow              | `airflow/team_dag.py`                                             | in einer eigenen Airflow-Umgebung            |
| Notebooks            | `notebooks/`, `team/notebooks/`                                   | JupyterLab im DVC-Image                      |

## MLflow

```bash
just mlflow-up      # docker compose -f mlflow/compose.yaml up -d
just mlflow-stop    # anhalten, Läufe bleiben im Volume mlflow-daten
```

Oberfläche: <http://localhost:5050>. Der Server speichert Läufe in SQLite
(`/mlflow/mlflow.db`) und Artefakte unter `/mlflow/artefakte`, beides im
Volume `mlflow-daten`. `--allowed-hosts` lässt `localhost`, `127.0.0.1` und
`host.docker.internal` zu; aus einem Container heißt die Adresse darum
`http://host.docker.internal:5050`. Ein Rezept zum Entfernen gibt es nicht:
`docker compose -f mlflow/compose.yaml down` (mit `-v` gehen die Läufe
verloren).

## MinIO

```bash
docker compose -f minio/compose.yaml up -d
```

Konsole: <http://localhost:9001>, Anmeldung mit dem festen Kurswert aus
`minio/compose.yaml`. Die S3-Schnittstelle für DVC und Terraform liegt auf
Port 9000. Der Dienst `bucket` legt einmal den Bucket `dvc` an und beendet
sich. Das Image ist `cgr.dev/chainguard/minio:latest`; warum hier `latest`
steht, erklärt der Kommentar in der Datei. Ein `just`-Rezept für MinIO gibt es
nicht.

## Terraform in infra/

`infra/main.tf` legt mit dem Provider `aminueza/minio` (3.46.4) den Bucket
`team-shango` an. Das Programm selbst (Terraform oder OpenTofu) liegt in keinem
Image des Repositorys.

```bash
cd infra
export MINIO_USER=… MINIO_PASSWORD=…           # aus der .env, siehe konfiguration.md
export TF_VAR_dvc_storage_endpoint_host=localhost TF_VAR_dvc_storage_endpoint_port=9000
terraform init
terraform plan
terraform apply
```

`variables.tf` hat für Host und Port keinen Standardwert; ohne `TF_VAR_…`
fragt Terraform danach. `outputs.tf` ist leer. Der Zustand (`*.tfstate`) bleibt
lokal und git-ignoriert. `infra/main.tf` enthält die offene Kursaufgabe
`# AUFGABE A4.3`; diese Seite löst sie nicht.

## DVC

Das eine Werkzeug-Image für DVC und das Team-Projekt ist `dvc/Dockerfile`
(Python 3.14, Git, uv 0.13.9, Pakete aus `uv.lock`, Benutzer `kurs`,
Arbeitsordner `/work`).

```bash
just dvc-build      # ci/build.sh dvc -> Image shango-dvc:1, Kontext ist der Wurzelordner
just team-shell     # Shell im Image, Repo unter /work, Arbeitsordner /work/team
```

`just team-shell` setzt `MLFLOW_TRACKING_URI=http://host.docker.internal:5050`
und `AUTOR` (aus der Umgebung, sonst `unbekannt`). Darin laufen `dvc repro`,
`dvc push` und `python pipeline.py …` wie in
[`../team/README.md`](../team/README.md).

**Remote einrichten.** DVC läuft in `team/` (`dvc init --subdir`). Die Datei
`team/.dvc/config` ist durch `.gitignore` (`.dvc/config`) ausgeschlossen, im
Repository steht also kein Remote. `tools/setup_dvc.sh` trägt Endpunkt und
Zugang in einen Remote namens `minio` ein, legt ihn aber nicht an. Welche URL
der Remote hat, legt das Repository nicht fest; die Vorlage
[`../team/DATENREGELN.md`](../team/DATENREGELN.md) nennt `s3://dvc/team`.

```bash
cd team
dvc remote add -d minio s3://dvc/team          # URL nach Absprache im Team
DVC_STORAGE_ENDPOINT_URL=http://localhost:9000 \
DVC_STORAGE_USER=… DVC_STORAGE_PASSWORD=… bash ../tools/setup_dvc.sh
```

Die älteren Skripte `dvc/dvc-shell.sh`, `dvc/team-dvc-shell.sh`,
`dvc/podman-build-dvc.sh` und `tools/dvc-shell.sh` (Link
`team/dvc-shell.sh`) benutzen Podman und die Image-Namen `strom-dvc:<T2_DAY>`
bzw. `dvc-shell:<DVC_VERSION>`, die kein `just`-Rezept baut. Für die tägliche
Arbeit sind `just dvc-build` und `just team-shell` gedacht; der Rest steht in
[`../TODO.md`](../TODO.md).

## Kubeflow

Kubeflow Pipelines 2.18.2 läuft im Kurs in einem GitHub Codespace mit kind.

1. **Codespace.** `.devcontainer/devcontainer.json`: Ubuntu 24.04, mindestens
   4 CPUs und 16 GB Speicher, Docker-in-Docker, `kubectl`, `just`. Beim Anlegen
   installiert `.devcontainer/kind.sh` kind v0.33.0. Port 8080 wird als
   *Kubeflow Pipelines* weitergeleitet.
2. **Cluster.** Kein Skript im Repository legt den kind-Cluster an; vor dem
   nächsten Schritt muss `kubectl` einen Cluster erreichen (mit kind etwa
   `kind create cluster`).
3. **Installieren.** `bash deploy_kubeflow.sh` wendet die Kustomize-Manifeste
   von Kubeflow Pipelines 2.18.2 an (erst `cluster-scoped-resources`, dann
   `env/platform-agnostic`).
4. **Oberfläche.** `bash open_ports.sh` wartet bis zu 15 Minuten, bis alle
   Deployments im Namespace `kubeflow` bereit sind, und leitet dann
   `svc/ml-pipeline-ui` auf <http://localhost:8080> weiter. Das Skript bleibt
   im Vordergrund, solange die Weiterleitung läuft.
5. **Pipeline übersetzen und starten.** `kfp.sh` baut beim ersten Aufruf das
   Image `kfp-sdk:2.18.2` und führt Python darin aus, mit dem aktuellen Ordner
   unter `/work` und `--network host`. Es ruft fest `docker` auf.

   ```bash
   cd team
   ../kfp.sh team_pipeline.py                        # schreibt team_pipeline.yaml
   ../kfp.sh starten.py team_pipeline.yaml max_iter=300
   ```

   `starten.py` liest die Adresse aus `KFP_HOST` (Standard
   `http://localhost:8080`). Experiment und Laufname heißen dort noch
   `taxi-pipeline` (siehe [`python-module.md`](python-module.md#beobachtungen)).

## Airflow

`airflow/team_dag.py` definiert den DAG `team_datenabzug` mit der TaskFlow-API
(`airflow.sdk`). Er startet nur von Hand (`schedule=None`), hat die Parameter
`von` und `bis` und schreibt `/opt/airflow/daten/team/daten.parquet`. Eine
Airflow-Umgebung (Compose-Datei, Image, Version) liegt **nicht** im
Repository: Die Datei kommt in den DAG-Ordner einer Airflow-Installation, die
`pandas`, `pyarrow`, `requests` und `pendulum` hat und ins Internet darf
(SMARD, Bright Sky). Ablauf als Diagramm:
[`python-module.md`](python-module.md#airflow-team_dagpy).

## Notebooks

| Notebook                                       | Inhalt                                                |
| ---------------------------------------------- | ----------------------------------------------------- |
| `team/notebooks/strombedarf_start.ipynb`       | Startnotebook des Team-Projekts: SMARD und Bright Sky |
| `notebooks/predictive_maintenance_start.ipynb` | Startnotebook Predictive Maintenance (NASA C-MAPSS)   |
| `notebooks/github_triage_start.ipynb`          | Startnotebook GitHub-Issue-Triage (GitHub-API)        |

Die beiden Notebooks in `notebooks/` sind die Startnotebooks der anderen
Kursprojekte; sie laden ihre Daten aus dem Internet. JupyterLab steckt im
DVC-Image (Kommentar in `dvc/Dockerfile`):

```bash
docker run --rm -it -p 127.0.0.1:8888:8888 --mount "type=bind,src=.,target=/work" \
  shango-dvc:1 jupyter lab --ip=0.0.0.0 --no-browser
```

`-p 127.0.0.1:…` hält JupyterLab auf dem eigenen Rechner; der Kommentar im
Dockerfile nennt `-p 8888:8888`. Die Startnotebooks prüft ruff mit
(`ruff.toml`), ausgeführt werden sie in der CI nicht.

---

<sub>✦ Authored by Claude Opus 5.5 (claude-opus-5-5) · Anthropic · 2026-12-18</sub>
