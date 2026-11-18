"""Point d'entrée principal de l'application INF1007."""

import os
import tkinter as tk

from src.donnees import charger_metadonnees, construire_variables_depuis_metadonnees
from src.interface import ApplicationVentes
from src.modele import ModeleVentes, executer_pipeline_complet


def main() -> None:
    """Entraîne le modèle si absent, puis lance l'interface graphique."""
    racine_projet = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    chemin_csv = os.path.join(racine_projet, "donnees", "jeux_video.csv")
    chemin_joblib = os.path.join(racine_projet, "modeles", "modele_ventes.joblib")
    chemin_json = os.path.join(racine_projet, "modeles", "metadonnees.json")
    chemin_graphique = os.path.join(racine_projet, "graphiques", "exploration.png")
    chemin_historique = os.path.join(racine_projet, "modeles", "historique_predictions.csv")

    if not (os.path.exists(chemin_joblib) and os.path.exists(chemin_json)):
        executer_pipeline_complet(chemin_csv, chemin_joblib, chemin_json, chemin_graphique)

    metadonnees = charger_metadonnees(chemin_json)
    variables = construire_variables_depuis_metadonnees(metadonnees)
    modele = ModeleVentes.charger(chemin_joblib)

    fenetre = tk.Tk()
    ApplicationVentes(fenetre, modele, variables, metadonnees, chemin_historique)
    fenetre.mainloop()


if __name__ == "__main__":
    main()
