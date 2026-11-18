"""Module de gestion des données, validation des variables et métadonnées."""

from abc import ABC, abstractmethod
import json
import os
from typing import Any
import pandas as pd

from src.exceptions import DonneeInvalideError, FichierIntrouvableError

COLONNES_CATEGORIELLES: list[str] = ["Platform", "Genre", "Rating"]
COLONNES_NUMERIQUES: list[str] = [
    "Year_of_Release",
    "Critic_Score",
    "Critic_Count",
    "User_Score",
    "User_Count",
]
COLONNE_CIBLE: str = "Global_Sales"


class Variable(ABC):
    """Classe parente abstraite représentant une caractéristique d'entrée."""

    def __init__(self, nom: str, libelle: str) -> None:
        self._nom = nom
        self._libelle = libelle

    @property
    def nom(self) -> str:
        """Retourne le nom technique de la colonne."""
        return self._nom

    @property
    def libelle(self) -> str:
        """Retourne le libellé lisible pour l'interface."""
        return self._libelle

    @abstractmethod
    def valider(self, valeur_brute: str) -> Any:
        """Valide et convertit une saisie utilisateur brute."""

    def __str__(self) -> str:
        return f"{self._libelle} ({self._nom})"


class VariableNumerique(Variable):
    """Caractéristique numérique bornée par un minimum et un maximum."""

    def __init__(
        self,
        nom: str,
        libelle: str,
        minimum: float,
        maximum: float,
        est_entier: bool = False,
    ) -> None:
        super().__init__(nom, libelle)
        self._minimum = minimum
        self._maximum = maximum
        self._est_entier = est_entier

    @property
    def minimum(self) -> float:
        return self._minimum

    @property
    def maximum(self) -> float:
        return self._maximum

    def valider(self, valeur_brute: str) -> float | int:
        """Convertit en nombre et vérifie l'appartenance à [minimum, maximum]."""
        texte = str(valeur_brute).strip().replace(",", ".")
        if not texte:
            raise DonneeInvalideError(f"Le champ « {self._libelle} » ne peut pas être vide.")
        try:
            valeur = float(texte)
        except ValueError as err:
            raise DonneeInvalideError(
                f"« {self._libelle} » doit être un nombre valide (reçu : {valeur_brute!r})."
            ) from err

        if valeur < self._minimum or valeur > self._maximum:
            raise DonneeInvalideError(
                f"« {self._libelle} » doit être entre {self._minimum} et {self._maximum}."
            )
        return int(round(valeur)) if self._est_entier else valeur


class VariableCategorielle(Variable):
    """Caractéristique catégorielle restreinte à une liste de choix valides."""

    def __init__(self, nom: str, libelle: str, choix: list[str]) -> None:
        super().__init__(nom, libelle)
        self._choix = list(choix)

    @property
    def choix(self) -> list[str]:
        return list(self._choix)

    def valider(self, valeur_brute: str) -> str:
        """Vérifie que la catégorie sélectionnée fait partie des choix autorisés."""
        texte = str(valeur_brute).strip()
        if not texte:
            raise DonneeInvalideError(f"Veuillez sélectionner une valeur pour « {self._libelle} ».")
        if texte not in self._choix:
            raise DonneeInvalideError(
                f"Valeur invalide pour « {self._libelle} » : {texte!r}."
            )
        return texte


def charger_et_nettoyer_donnees(chemin_csv: str) -> pd.DataFrame:
    """Charge le CSV des jeux vidéo, convertit User_Score et retire les NaN.

    Lève FichierIntrouvableError si le chemin n'existe pas.
    """
    if not os.path.exists(chemin_csv):
        raise FichierIntrouvableError(f"Fichier CSV introuvable : {chemin_csv}")

    df = pd.read_csv(chemin_csv)
    df["User_Score"] = pd.to_numeric(df["User_Score"], errors="coerce")

    colonnes_utiles = COLONNES_CATEGORIELLES + COLONNES_NUMERIQUES + [COLONNE_CIBLE]
    df_propre = df[colonnes_utiles].dropna().copy()
    df_propre["Year_of_Release"] = df_propre["Year_of_Release"].astype(int)
    return df_propre


def sauvegarder_metadonnees(metadonnees: dict[str, Any], chemin_json: str) -> None:
    """Écrit le dictionnaire de métadonnées dans un fichier JSON."""
    dossier = os.path.dirname(chemin_json)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    with open(chemin_json, "w", encoding="utf-8") as fichier:
        json.dump(metadonnees, fichier, indent=2, ensure_ascii=False)


def charger_metadonnees(chemin_json: str) -> dict[str, Any]:
    """Charge les métadonnées depuis un fichier JSON existant."""
    if not os.path.exists(chemin_json):
        raise FichierIntrouvableError(f"Fichier de métadonnées introuvable : {chemin_json}")
    with open(chemin_json, "r", encoding="utf-8") as fichier:
        return json.load(fichier)


def construire_variables_depuis_metadonnees(metadonnees: dict[str, Any]) -> list[Variable]:
    """Instancie la liste polymorphique des objets Variable à partir du JSON."""
    libelles = {
        "Platform": "Plateforme",
        "Genre": "Genre du jeu",
        "Rating": "Classification ESRB",
        "Year_of_Release": "Année de sortie",
        "Critic_Score": "Note des critiques (/100)",
        "Critic_Count": "Nombre de critiques",
        "User_Score": "Note des joueurs (/10)",
        "User_Count": "Nombre d'avis joueurs",
    }
    variables: list[Variable] = []
    for col in COLONNES_CATEGORIELLES:
        variables.append(
            VariableCategorielle(col, libelles[col], metadonnees["categories"][col])
        )
    for col in COLONNES_NUMERIQUES:
        bornes = metadonnees["numeriques"][col]
        variables.append(
            VariableNumerique(
                col,
                libelles[col],
                minimum=bornes["min"],
                maximum=bornes["max"],
                est_entier=col in {"Year_of_Release", "Critic_Count", "User_Count"},
            )
        )
    return variables
