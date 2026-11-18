"""Module d'entraînement, d'évaluation NumPy, de sauvegarde et de prédiction."""

from functools import wraps
import os
import time
from typing import Any, Callable
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.donnees import (
    COLONNE_CIBLE,
    COLONNES_CATEGORIELLES,
    COLONNES_NUMERIQUES,
    charger_et_nettoyer_donnees,
    sauvegarder_metadonnees,
)
from src.exceptions import FichierIntrouvableError


def chronometrer(fonction: Callable[..., Any]) -> Callable[..., Any]:
    """Décorateur (Ch. 7) mesurant le temps d'exécution d'une fonction."""

    @wraps(fonction)
    def enveloppe(*args: Any, **kwargs: Any) -> Any:
        debut = time.perf_counter()
        resultat = fonction(*args, **kwargs)
        duree = time.perf_counter() - debut
        print(f"[INFO] {fonction.__name__} exécutée en {duree:.3f} s.")
        return resultat

    return enveloppe


def calculer_metriques_numpy(
    y_reel: np.ndarray, y_predit: np.ndarray
) -> tuple[float, float]:
    """Calcule RMSE et R² de manière vectorisée avec NumPy (sans boucle Python)."""
    erreurs = y_reel - y_predit
    rmse = float(np.sqrt(np.mean(erreurs**2)))
    ss_res = float(np.sum(erreurs**2))
    ss_tot = float(np.sum((y_reel - np.mean(y_reel)) ** 2))
    r2 = float(1.0 - (ss_res / ss_tot)) if ss_tot > 0 else 0.0
    return rmse, r2


class ModeleVentes:
    """Encapsule le pipeline scikit-learn entraîné et sa logique de prédiction."""

    def __init__(self, pipeline: Pipeline | None = None) -> None:
        self._pipeline = pipeline

    @chronometrer
    def entrainer(self, df: pd.DataFrame, random_state: int = 42) -> dict[str, float]:
        """Entraîne la référence et la forêt aléatoire, puis retourne les métriques."""
        colonnes_x = COLONNES_CATEGORIELLES + COLONNES_NUMERIQUES
        X = df[colonnes_x]
        y = df[COLONNE_CIBLE]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=random_state
        )

        # Modèle de référence trivial (moyenne)
        reference = DummyRegressor(strategy="mean")
        reference.fit(X_train, y_train)
        pred_ref = reference.predict(X_test)
        rmse_ref = float(np.sqrt(mean_squared_error(y_test, pred_ref)))
        r2_ref = float(r2_score(y_test, pred_ref))

        # Modèle retenu : Forêt aléatoire
        preprocesseur = ColumnTransformer(
            transformers=[
                ("cat", OneHotEncoder(handle_unknown="ignore"), COLONNES_CATEGORIELLES),
                ("num", "passthrough", COLONNES_NUMERIQUES),
            ]
        )
        self._pipeline = Pipeline(
            steps=[
                ("preprocesseur", preprocesseur),
                ("regresseur", RandomForestRegressor(n_estimators=100, random_state=random_state)),
            ]
        )
        self._pipeline.fit(X_train, y_train)

        pred_test = self._pipeline.predict(X_test)
        rmse_sk = float(np.sqrt(mean_squared_error(y_test, pred_test)))
        r2_sk = float(r2_score(y_test, pred_test))
        rmse_np, r2_np = calculer_metriques_numpy(y_test.to_numpy(), pred_test)

        return {
            "rmse_reference": round(rmse_ref, 4),
            "r2_reference": round(r2_ref, 4),
            "rmse_test": round(rmse_sk, 4),
            "r2_test": round(r2_sk, 4),
            "rmse_numpy": round(rmse_np, 4),
            "r2_numpy": round(r2_np, 4),
        }

    def predire(self, entree: dict[str, Any]) -> tuple[float, float]:
        """Retourne (prediction_millions, ecart_type_arbres) pour une observation."""
        if self._pipeline is None:
            raise ValueError("Le modèle n'est pas encore entraîné ou chargé.")

        df_entree = pd.DataFrame([entree])
        prediction = float(self._pipeline.predict(df_entree)[0])

        # Estimation d'incertitude via la dispersion des 100 arbres de la forêt
        x_trans = self._pipeline.named_steps["preprocesseur"].transform(df_entree)
        predictions_arbres = np.array(
            [
                arbre.predict(x_trans)[0]
                for arbre in self._pipeline.named_steps["regresseur"].estimators_
            ]
        )
        incertitude = float(np.std(predictions_arbres))
        return max(0.01, prediction), incertitude

    def sauvegarder(self, chemin_joblib: str) -> None:
        """Sauvegarde le pipeline sur disque avec joblib."""
        if self._pipeline is None:
            raise ValueError("Aucun modèle entraîné à sauvegarder.")
        dossier = os.path.dirname(chemin_joblib)
        if dossier:
            os.makedirs(dossier, exist_ok=True)
        joblib.dump(self._pipeline, chemin_joblib)

    @classmethod
    def charger(cls, chemin_joblib: str) -> "ModeleVentes":
        """Charge un pipeline sauvegardé depuis disque."""
        if not os.path.exists(chemin_joblib):
            raise FichierIntrouvableError(f"Modèle introuvable : {chemin_joblib}")
        return cls(pipeline=joblib.load(chemin_joblib))


def generer_graphique_exploration(df: pd.DataFrame, chemin_png: str) -> None:
    """Génère et sauvegarde le graphique d'exploration (Ch. 13)."""
    dossier = os.path.dirname(chemin_png)
    if dossier:
        os.makedirs(dossier, exist_ok=True)

    ventes_par_genre = df.groupby("Genre")[COLONNE_CIBLE].mean().sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ventes_par_genre.plot(kind="barh", ax=ax, color="#2b6cb0")
    ax.set_title("Ventes mondiales moyennes par genre de jeu vidéo")
    ax.set_xlabel("Ventes moyennes (millions d'unités)")
    ax.set_ylabel("Genre")
    plt.tight_layout()
    fig.savefig(chemin_png, dpi=150)
    plt.close(fig)


def executer_pipeline_complet(
    chemin_csv: str,
    chemin_joblib: str,
    chemin_json: str,
    chemin_graphique: str,
) -> dict[str, Any]:
    """Exécute la préparation, l'entraînement, le graphique et la sauvegarde."""
    df = charger_et_nettoyer_donnees(chemin_csv)
    generer_graphique_exploration(df, chemin_graphique)

    modele = ModeleVentes()
    metriques = modele.entrainer(df)
    modele.sauvegarder(chemin_joblib)

    metadonnees: dict[str, Any] = {
        "nombre_observations": int(len(df)),
        "cible": COLONNE_CIBLE,
        "categories": {
            col: sorted(df[col].unique().tolist()) for col in COLONNES_CATEGORIELLES
        },
        "numeriques": {
            col: {
                "min": float(df[col].min()),
                "max": float(df[col].max()),
                "mediane": float(df[col].median()),
            }
            for col in COLONNES_NUMERIQUES
        },
        "distribution_cible": {
            "mediane": float(df[COLONNE_CIBLE].median()),
            "q75": float(df[COLONNE_CIBLE].quantile(0.75)),
            "q90": float(df[COLONNE_CIBLE].quantile(0.90)),
            "moyenne": float(df[COLONNE_CIBLE].mean()),
        },
        "metriques": metriques,
    }
    sauvegarder_metadonnees(metadonnees, chemin_json)
    return metadonnees
