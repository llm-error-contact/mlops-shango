# Authored by Claude Sonnet 5.5 (claude-sonnet-5-5) · Anthropic · 2026-12-10
"""Tests für team/freigabe_ci.py: Kandidat trainieren und gegen champion und naive Prognose prüfen.

Wie die übrigen Team-Tests laufen sie ohne Internet und ohne MLflow-Server (siehe conftest.py).
Der Arbeitsordner ist ein leerer tmp_path mit einer params.yaml, so wie die CI im Ordner team/ arbeitet.
"""

import importlib
import json
import pickle
import sys

import pytest

PARAMS = "trainieren:\n  learning_rate: 0.2\n  max_iter: 20\n"


@pytest.fixture
def freigabe_ci(pipeline, tmp_path):
    """freigabe_ci auf Basis der Pipeline-Fixture, im Arbeitsordner liegt eine params.yaml."""
    (tmp_path / "params.yaml").write_text(PARAMS, encoding="utf-8")
    sys.modules.pop("freigabe_ci", None)
    return importlib.import_module("freigabe_ci")


def ablegen(modell, ordner):
    ordner.mkdir(exist_ok=True)
    with open(ordner / "modell.pkl", "wb") as f:
        pickle.dump(modell, f)


def kennzahlen_attrappe(freigabe_ci, monkeypatch, neu, einfach, champion=None):
    """bewerten() liefert feste Werte: für den Kandidaten neu und einfach, für den champion champion."""

    def bewerten(modell, teile):
        wert = champion if modell == "champion" else neu
        return {freigabe_ci.pipeline.ZIEL: wert, freigabe_ci.pipeline.VERGLEICH: einfach}

    monkeypatch.setattr(freigabe_ci.pipeline, "bewerten", bewerten)
    monkeypatch.setattr(
        freigabe_ci, "laden_modell", lambda ordner: ordner if champion or ordner == "kandidat" else None
    )


# --- trainieren -------------------------------------------------------------------------------


def test_trainieren_legt_kandidat_mit_metadaten_ab(freigabe_ci, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("GITHUB_SHA", "abcdef1234567890")
    monkeypatch.setenv("GITHUB_RUN_NUMBER", "17")
    freigabe_ci.trainieren()
    assert (tmp_path / "kandidat" / "modell.pkl").exists()
    meta = json.loads((tmp_path / "kandidat" / "modell.json").read_text(encoding="utf-8"))
    assert meta["commit"] == "abcdef1"
    assert meta["lauf_nummer"] == "17"
    assert meta["parameter"] == {"learning_rate": 0.2, "max_iter": 20}
    assert meta["code"] == freigabe_ci.pipeline.__version__
    # dieselben Schlüssel wie models/modell.json aus pipeline.lauf()
    assert {"daten", "einstellungen", "kennzahlen"} <= set(meta)
    assert meta["daten"]["sha256"]
    assert freigabe_ci.pipeline.ZIEL in meta["kennzahlen"]
    assert "Kandidat:" in capsys.readouterr().out


def test_trainieren_ohne_ci_umgebung_nennt_lokal(freigabe_ci, tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_SHA", raising=False)
    monkeypatch.delenv("GITHUB_RUN_NUMBER", raising=False)
    freigabe_ci.trainieren()
    meta = json.loads((tmp_path / "kandidat" / "modell.json").read_text(encoding="utf-8"))
    assert meta["commit"] == "lokal"
    assert meta["lauf_nummer"] == "lokal"


def test_params_yaml_wirkt_auf_die_pipeline(freigabe_ci, tmp_path):
    (tmp_path / "params.yaml").write_text("test_wochen: 4\n" + PARAMS, encoding="utf-8")
    freigabe_ci.trainieren()
    assert freigabe_ci.pipeline.EINSTELLUNGEN["test_wochen"] == 4


def test_parameter_leerer_abschnitt_gibt_leeres_dict(freigabe_ci, tmp_path):
    (tmp_path / "params.yaml").write_text("trainieren:\n", encoding="utf-8")
    assert freigabe_ci.parameter() == {}


# --- laden_modell und besser ------------------------------------------------------------------


def test_laden_modell_ohne_datei_gibt_none(freigabe_ci, tmp_path):
    assert freigabe_ci.laden_modell(str(tmp_path / "champion")) is None


def test_laden_modell_liest_pickle(freigabe_ci, tmp_path):
    ablegen({"a": 1}, tmp_path / "champion")
    assert freigabe_ci.laden_modell(str(tmp_path / "champion")) == {"a": 1}


def test_besser_kleiner_ist_besser(freigabe_ci, monkeypatch):
    monkeypatch.setattr(freigabe_ci.pipeline, "KLEINER_IST_BESSER", True)
    monkeypatch.setattr(freigabe_ci.pipeline, "MINDESTENS_BESSER", 0.01)
    assert freigabe_ci.besser(0.0989, 0.1)  # mehr als 1 % kleiner
    assert freigabe_ci.besser(0.099, 0.1)  # genau auf der Grenze zählt
    assert not freigabe_ci.besser(0.0995, 0.1)


def test_besser_groesser_ist_besser(freigabe_ci, monkeypatch):
    monkeypatch.setattr(freigabe_ci.pipeline, "KLEINER_IST_BESSER", False)
    monkeypatch.setattr(freigabe_ci.pipeline, "MINDESTENS_BESSER", 0.01)
    assert freigabe_ci.besser(0.9, 0.8)
    assert not freigabe_ci.besser(0.805, 0.8)


# --- pruefen mit echtem Modell ----------------------------------------------------------------


def test_pruefen_ohne_champion_besteht_und_schreibt_pruefung(freigabe_ci, tmp_path, capsys):
    freigabe_ci.trainieren()
    freigabe_ci.pruefen()
    out = capsys.readouterr().out
    assert "Noch kein champion" in out
    assert "Ergebnis: bestanden" in out
    assert json.loads((tmp_path / "kandidat" / "pruefung.json").read_text()) == {"ergebnis": "bestanden"}


def test_pruefen_gegen_schwachen_champion_besteht(freigabe_ci, tmp_path, capsys):
    freigabe_ci.trainieren()
    pipeline = freigabe_ci.pipeline
    teile = pipeline.vorbereiten(pipeline.laden()[0])
    ablegen(pipeline.trainieren(teile, max_iter=1), tmp_path / "champion")
    freigabe_ci.pruefen()
    assert "besser als champion: ja" in capsys.readouterr().out
    assert (tmp_path / "kandidat" / "pruefung.json").exists()


def test_pruefen_gegen_gleichen_champion_faellt_durch(freigabe_ci, tmp_path, capsys):
    freigabe_ci.trainieren()
    # derselbe Kandidat als champion: nicht um 1 % besser, also keine Freigabe
    (tmp_path / "champion").mkdir()
    (tmp_path / "champion" / "modell.pkl").write_bytes((tmp_path / "kandidat" / "modell.pkl").read_bytes())
    with pytest.raises(SystemExit) as ende:
        freigabe_ci.pruefen()
    assert ende.value.code == 1
    assert "besser als champion: nein" in capsys.readouterr().out
    assert not (tmp_path / "kandidat" / "pruefung.json").exists()


# --- pruefen mit festen Kennzahlen ------------------------------------------------------------


def test_pruefen_schlechter_als_einfache_prognose_faellt_durch(freigabe_ci, tmp_path, monkeypatch, capsys):
    (tmp_path / "kandidat").mkdir()
    kennzahlen_attrappe(freigabe_ci, monkeypatch, neu=0.5, einfach=0.1)
    with pytest.raises(SystemExit):
        freigabe_ci.pruefen()
    assert f"besser als {freigabe_ci.pipeline.VERGLEICH}: nein" in capsys.readouterr().out
    assert not (tmp_path / "kandidat" / "pruefung.json").exists()


def test_pruefen_richtung_groesser_ist_besser(freigabe_ci, tmp_path, monkeypatch):
    (tmp_path / "kandidat").mkdir()
    monkeypatch.setattr(freigabe_ci.pipeline, "KLEINER_IST_BESSER", False)
    kennzahlen_attrappe(freigabe_ci, monkeypatch, neu=0.9, einfach=0.5, champion=0.8)
    freigabe_ci.pruefen()
    assert (tmp_path / "kandidat" / "pruefung.json").exists()


def test_pruefen_schreibt_zusammenfassung_fuer_github(freigabe_ci, tmp_path, monkeypatch):
    (tmp_path / "kandidat").mkdir()
    zusammenfassung = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(zusammenfassung))
    kennzahlen_attrappe(freigabe_ci, monkeypatch, neu=0.02, einfach=0.05, champion=0.04)
    freigabe_ci.pruefen()
    text = zusammenfassung.read_text(encoding="utf-8")
    assert "### Freigabe-Prüfung: bestanden" in text
    assert "| Kandidat | 0.0200 |" in text
    assert "| champion | 0.0400 |" in text
