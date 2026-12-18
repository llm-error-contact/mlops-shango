- [ ] update/migrate Dockerfile
- [ ] add ci-cd for docker build (day 13: `taxi-build`, `team-build`, only
      built, not pushed)
- [ ] add ci-cd for model train
- [ ] add ci-cd for model deploy
- [ ] add code signing
- [ ] lock main branch and require pull requests

## Repo upkeep (not course tasks)

- [ ] get `main` green again: `bash ci/check.sh all` currently fails
  - [ ] ruff format for `notebooks/*.ipynb` (and any new code): `just fmt`
- [ ] findings from the diagrams in `docs/` (2026-12-18, commit `02ee165`;
      details in `docs/workflows.md` and `docs/python-module.md`, section
      *Beobachtungen*; not confirmed by a run unless marked)
  - [ ] `ci/test.sh team` fails: coverage 76 % < 80 %, because
        `team/freigabe_ci.py` and `team/starten.py` have no tests (0 %).
        Confirmed by a local run in the check image; `tests (team)` is red on
        GitHub for `02ee165`. Add tests or extend `omit` in `ci/coveragerc`
  - [ ] `ci/lib.sh` still has `PROJEKTE=(taxi team)`: `just test` and
        `just check` fail with "taxi/tests gibt es nicht" (confirmed locally).
        `ci/build.sh` still offers `taxi` (and `all` builds it),
        `ci/train.sh`, `ci/gate.sh`, `ci/release.sh` work in `taxi/`;
        `ci/check.sh` maps them to `training.yml`/`freigabe.yml`, which do not
        call them. Remove them here or reconnect them
  - [ ] `checks.yaml` runs on `push` to every branch and on `pull_request`: a
        branch with an open pull request is checked twice
  - [ ] two different "champions": MLflow aliases in `pipeline.freigabe()` and
        the GitHub release with Latest in `freigabe_ci.pruefen()`; decide which
        one counts, or document both in `team/FREIGABE.md`
  - [ ] `freigabe_ci.py` reads only the `trainieren` section of `params.yaml`;
        `daten_von`, `daten_bis`, `staedte`, `test_wochen`, `seed` come from
        the defaults in `pipeline.EINSTELLUNGEN`
  - [ ] uv 0.11.3 in `tools/Dockerfile`, 0.13.9 in `dvc/Dockerfile` and
        `training.yml`, default version in `checks.yaml`: align
  - [ ] `team/team_pipeline.yaml` is older than `team/team_pipeline.py` (no
        component `vorhersagen`): compile again
  - [ ] loading SMARD and Bright Sky is copied three times
        (`pipeline.laden`, `team_pipeline.daten_laden`, `airflow/team_dag.py`)
- [ ] `dvc/*.sh`, `team/dvc-shell.sh`, `tools/dvc-shell.sh` still use image
      names that no recipe builds (`strom-dvc`, `dvc-shell:${DVC_VERSION}`);
      `just dvc-build` and `just team-shell` use `shango-dvc:1` instead:
      point the scripts there or remove them
- [ ] `.envrc`: `MLFLOW_TRACKING_URI` points to an internal host and
      `T2_DAY=09` is fixed; move both into the git-ignored `.env` (day 12
      adds `team/.env.example`;
      `dotenv_if_exists .env` only reads a root `.env`)
- [ ] secret scan in CI and pre-commit: gitleaks (`ghcr.io/gitleaks/gitleaks`,
      pinned) on every push, same as the day-12 self-study task
- [ ] Terraform state (`infra/`, `team/infra` from day 12) is local per
      person; a shared backend with locking (S3 on MinIO) before the team
      relies on it
- [ ] smoke-test the start notebooks in CI (`jupyter nbconvert --execute`
      with downloads faked or skipped offline)
- [ ] a CI job that runs `dvc repro` for `team/` against a MinIO service
      container, so pipeline breaks show up before class
- [ ] dependency updates: Dependabot or Renovate for `uv.lock`, the
      Dockerfiles and GitHub Actions, grouped and pinned to course versions
- [ ] pre-commit hook (ruff format, ruff check, `tools/md_zeilen.py --pruefen`)
- [ ] publish the check image `tools/Dockerfile` to GHCR, so nobody needs to
      build it locally

