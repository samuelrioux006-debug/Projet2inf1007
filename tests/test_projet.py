"""Tests unitaires pytest de la logique métier (hors interface graphique)."""

import os
import numpy as np
import pandas as pd
import pytest

from src.donnees import (
    VariableCategorielle,
    VariableNumerique,
    charger_et_nettoyer_donnees,
    charger_metadonnees,
    sauvegarder_metadonnees,
)
from src.exceptions import DonneeInvalideError, FichierIntrouvableError
from src.modele import ModeleVentes, calculer_metriques_numpy


def test_variable_numerique_valide() -> None:
    var = VariableNumerique("Critic_Score", "Note critique", 0.0, 100.0)
    assert var.valider("85.5") == pytest.approx(85.5)


def test_variable_numerique_bornes_limites() -> None:
    var = VariableNumerique("Year_of_Release", "Année", 1985, 2016, est_entier=True)
    assert var.valider("1985") == 1985
    assert var.valider("2016") == 2016


@pytest.mark.parametrize("entree_invalide", ["", "abc", "-5", "105"])
def test_variable_numerique_erreurs(entree_invalide: str) -> None:
    var = VariableNumerique("Critic_Score", "Note critique", 0.0, 100.0)
    with pytest.raises(DonneeInvalideError):
        var.valider(entree_invalide)


def test_variable_categorielle_valide_et_erreur() -> None:
    var = VariableCategorielle("Genre", "Genre", ["Action", "Sports"])
    assert var.valider("Action") == "Action"
    with pytest.raises(DonneeInvalideError):
        var.valider("Inconnu")


def test_calcul_metriques_numpy() -> None:
    y_reel = np.array([1.0, 2.0, 3.0, 4.0])
    y_pred = np.array([1.5, 2.0, 2.5, 4.0])
    rmse, r2 = calculer_metriques_numpy(y_reel, y_pred)
    assert rmse == pytest.approx(np.sqrt(0.125))
    assert r2 == pytest.approx(0.90)


def test_fichier_introuvable_leve_exception() -> None:
    with pytest.raises(FichierIntrouvableError):
        charger_et_nettoyer_donnees("chemin/inexistant.csv")


def test_sauvegarde_et_chargement_metadonnees(tmp_path: os.PathLike) -> None:
    chemin = os.path.join(tmp_path, "meta.json")
    donnees = {"cible": "Global_Sales", "version": 1}
    sauvegarder_metadonnees(donnees, chemin)
    assert charger_metadonnees(chemin) == donnees


def test_nettoyage_convertit_tbd_et_retire_nan(tmp_path: os.PathLike) -> None:
    chemin = os.path.join(tmp_path, "mini.csv")
    df_test = pd.DataFrame(
        {
            "Platform": ["PS4", "Wii"],
            "Genre": ["Action", "Sports"],
            "Rating": ["M", "E"],
            "Year_of_Release": [2015.0, 2006.0],
            "Critic_Score": [85.0, 76.0],
            "Critic_Count": [40.0, 51.0],
            "User_Score": ["8.2", "tbd"],
            "User_Count": [300.0, 100.0],
            "Global_Sales": [4.5, 1.2],
        }
    )
    df_test.to_csv(chemin, index=False)
    propre = charger_et_nettoyer_donnees(chemin)
    assert len(propre) == 1
    assert propre["User_Score"].iloc[0] == pytest.approx(8.2)


def test_pipeline_entrainement_et_prediction() -> None:
    rng = np.random.default_rng(42)
    n = 60
    df_synth = pd.DataFrame(
        {
            "Platform": rng.choice(["PS4", "PC", "Wii"], size=n),
            "Genre": rng.choice(["Action", "Sports"], size=n),
            "Rating": rng.choice(["E", "M"], size=n),
            "Year_of_Release": rng.integers(2005, 2016, size=n),
            "Critic_Score": rng.uniform(50, 95, size=n),
            "Critic_Count": rng.integers(10, 80, size=n),
            "User_Score": rng.uniform(5.0, 9.0, size=n),
            "User_Count": rng.integers(20, 500, size=n),
            "Global_Sales": rng.uniform(0.1, 5.0, size=n),
        }
    )
    modele = ModeleVentes()
    metriques = modele.entrainer(df_synth)
    assert metriques["rmse_test"] == pytest.approx(metriques["rmse_numpy"])
    pred, incertitude = modele.predire(
        {
            "Platform": "PS4",
            "Genre": "Action",
            "Rating": "M",
            "Year_of_Release": 2015,
            "Critic_Score": 88.0,
            "Critic_Count": 50,
            "User_Score": 8.5,
            "User_Count": 400,
        }
    )
    assert pred > 0
    assert incertitude >= 0
