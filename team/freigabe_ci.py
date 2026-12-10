"""Freigabe für das Team-Projekt in GitHub Actions, mit der Regel aus FREIGABE.md von Tag 8.

Liegt im Ordner team/ neben pipeline.py und nimmt von dort ZIEL, KLEINER_IST_BESSER, VERGLEICH
und MINDESTENS_BESSER. Die Regel ändern Sie also wie bisher in pipeline.py und FREIGABE.md.
Die Einstellungen kommen aus params.yaml, wie bei dvc repro.

Aufruf (im Ordner team/):
        python freigabe_ci.py trainieren   Daten laden, trainieren, Kandidat nach kandidat/
        python freigabe_ci.py pruefen      Kandidat und champion (neuestes Team-Release) auf demselben Testteil
"""

import os
import pickle
import sys

import yaml

import pipeline


def parameter():
    """Die Einstellungen für das Training, wie bei dvc repro aus params.yaml."""
    with open("params.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["trainieren"] or {}


def einstellungen_anwenden():
    """params.yaml in pipeline.EINSTELLUNGEN übernehmen (Zeitraum, Städte, Testwochen), wie main() in pipeline.py."""
    pipeline.EINSTELLUNGEN.update(pipeline.einstellungen_lesen())


def trainieren():
    einstellungen_anwenden()
    daten, datenstand = pipeline.laden()
    teile = pipeline.vorbereiten(daten)
    modell = pipeline.trainieren(teile, **parameter())
    kennzahlen = {k: round(float(v), 4) for k, v in pipeline.bewerten(modell, teile).items()}
    # Gleiche Schlüssel wie models/modell.json aus pipeline.lauf(), dazu Commit und Nummer des Laufs
    metadaten = {
        "code": pipeline.__version__,
        "daten": datenstand,
        "einstellungen": pipeline.EINSTELLUNGEN,
        "parameter": parameter(),
        "kennzahlen": kennzahlen,
        "commit": os.environ.get("GITHUB_SHA", "lokal")[:7],
        "lauf_nummer": os.environ.get("GITHUB_RUN_NUMBER", "lokal"),
    }
    pipeline.speichern(modell, metadaten, "kandidat")
    print(f"Kandidat: {pipeline.ZIEL} {kennzahlen[pipeline.ZIEL]:.4f}")


def laden_modell(ordner):
    pfad = os.path.join(ordner, "modell.pkl")
    if not os.path.exists(pfad):
        return None
    with open(pfad, "rb") as f:
        return pickle.load(f)


def besser(neu, alt):
    """True, wenn neu um mindestens MINDESTENS_BESSER besser ist als alt, in der Richtung der Kennzahl."""
    if pipeline.KLEINER_IST_BESSER:
        return neu <= alt * (1 - pipeline.MINDESTENS_BESSER)
    return neu >= alt * (1 + pipeline.MINDESTENS_BESSER)


def pruefen():
    einstellungen_anwenden()
    daten, _datenstand = pipeline.laden()
    teile = pipeline.vorbereiten(daten)
    kandidat = pipeline.bewerten(laden_modell("kandidat"), teile)
    champion_modell = laden_modell("champion")
    neu, einfach = kandidat[pipeline.ZIEL], kandidat[pipeline.VERGLEICH]
    # Wie an Tag 8: besser als die einfache Vergleichsprognose, und besser als der champion, falls es einen gibt
    kriterien = {
        f"besser als {pipeline.VERGLEICH}": (neu < einfach) if pipeline.KLEINER_IST_BESSER else (neu > einfach)
    }
    zeilen = [f"| Kandidat | {neu:.4f} |", f"| {pipeline.VERGLEICH} | {einfach:.4f} |"]
    if champion_modell is None:
        print("Noch kein champion. Der Kandidat kann der erste werden.")
    else:
        alt = pipeline.bewerten(champion_modell, teile)[pipeline.ZIEL]
        kriterien["besser als champion"] = besser(neu, alt)
        zeilen.append(f"| champion | {alt:.4f} |")
    print(f"Kandidat: {pipeline.ZIEL} {neu:.4f}")
    for name, ok in kriterien.items():
        print(f"  {name}: {'ja' if ok else 'nein'}")
    bestanden = all(kriterien.values())
    ergebnis = "bestanden" if bestanden else "nicht bestanden"
    print("Ergebnis:", ergebnis)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(
                f"### Freigabe-Prüfung: {ergebnis}\n\n| Modell | {pipeline.ZIEL} |\n| --- | --- |\n"
                + "\n".join(zeilen)
                + "\n"
            )
    if not bestanden:
        sys.exit(1)
    with open("kandidat/pruefung.json", "w", encoding="utf-8") as f:
        f.write('{"ergebnis": "bestanden"}\n')


if __name__ == "__main__":
    {"trainieren": trainieren, "pruefen": pruefen}[sys.argv[1]]()
