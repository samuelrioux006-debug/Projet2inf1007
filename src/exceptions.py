"""Exceptions personnalisées du projet de prédiction des ventes de jeux vidéo."""


class ProjetJeuxVideoError(Exception):
    """Exception de base pour toutes les erreurs métier du projet."""


class FichierIntrouvableError(ProjetJeuxVideoError):
    """Levée lorsqu'un fichier de données ou de modèle est absent."""


class DonneeInvalideError(ProjetJeuxVideoError):
    """Levée lorsqu'une saisie utilisateur est vide, mal typée ou hors bornes."""
