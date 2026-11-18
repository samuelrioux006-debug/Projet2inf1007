"""Interface graphique Tkinter séparée de la logique métier."""

import csv
from datetime import datetime
import os
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.donnees import Variable, VariableCategorielle, VariableNumerique
from src.exceptions import DonneeInvalideError
from src.modele import ModeleVentes


class ApplicationVentes:
    """Application graphique permettant d'interroger le modèle de ventes."""

    def __init__(
        self,
        racine: tk.Tk,
        modele: ModeleVentes,
        variables: list[Variable],
        metadonnees: dict[str, Any],
        chemin_historique: str,
    ) -> None:
        self._racine = racine
        self._modele = modele
        self._variables = variables
        self._metadonnees = metadonnees
        self._chemin_historique = chemin_historique
        self._champs: dict[str, tk.Widget] = {}

        self._racine.title("Prédicteur de ventes mondiales — Jeux Vidéo (INF1007)")
        self._racine.geometry("950x620")
        self._construire_interface()

    def _construire_interface(self) -> None:
        """Construit les widgets de saisie, la zone résultat et le graphique."""
        cadre_gauche = ttk.Frame(self._racine, padding=15)
        cadre_gauche.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(
            cadre_gauche,
            text="Caractéristiques du jeu vidéo",
            font=("Helvetica", 13, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        for var in self._variables:
            ligne = ttk.Frame(cadre_gauche)
            ligne.pack(fill=tk.X, pady=4)
            ttk.Label(ligne, text=var.libelle, width=26).pack(side=tk.LEFT)

            if isinstance(var, VariableCategorielle):
                combo = ttk.Combobox(ligne, values=var.choix, state="readonly", width=18)
                combo.set(var.choix[0])
                combo.pack(side=tk.RIGHT)
                self._champs[var.nom] = combo
            elif isinstance(var, VariableNumerique):
                entree = ttk.Entry(ligne, width=21)
                defaut = self._metadonnees["numeriques"][var.nom]["mediane"]
                entree.insert(0, str(int(defaut) if defaut.is_integer() else round(defaut, 1)))
                entree.pack(side=tk.RIGHT)
                self._champs[var.nom] = entree

        cadre_boutons = ttk.Frame(cadre_gauche)
        cadre_boutons.pack(fill=tk.X, pady=15)
        ttk.Button(cadre_boutons, text="Prédire", command=self._action_predire).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5)
        )
        ttk.Button(
            cadre_boutons, text="Voir l'historique", command=self._action_afficher_historique
        ).pack(side=tk.RIGHT, expand=True, fill=tk.X)

        self._var_resultat = tk.StringVar(
            value="Entrez les caractéristiques puis cliquez sur « Prédire »."
        )
        ttk.Label(
            cadre_gauche,
            textvariable=self._var_resultat,
            wraplength=340,
            font=("Helvetica", 10, "bold"),
            foreground="#1a365d",
        ).pack(anchor="w", pady=10)

        # Zone droite : Graphique Matplotlib intégré
        cadre_droit = ttk.Frame(self._racine, padding=15)
        cadre_droit.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)

        self._figure = Figure(figsize=(5.5, 4.5), dpi=100)
        self._ax = self._figure.add_subplot(111)
        self._canvas = FigureCanvasTkAgg(self._figure, master=cadre_droit)
        self._canvas.get_tk_widget().pack(expand=True, fill=tk.BOTH)
        self._mettre_a_jour_graphique(prediction=None)

    def _action_predire(self) -> None:
        """Valide les champs, exécute la prédiction, met à jour le graphe et sauvegarde."""
        try:
            entrees_valides: dict[str, Any] = {}
            for var in self._variables:
                widget = self._champs[var.nom]
                entrees_valides[var.nom] = var.valider(widget.get())

            prediction, incertitude = self._modele.predire(entrees_valides)
            self._var_resultat.set(
                f"Ventes mondiales estimées : {prediction:.2f} million(s) d'unités\n"
                f"(Dispersion des arbres : ± {incertitude:.2f} M)"
            )
            self._mettre_a_jour_graphique(prediction)
            self._enregistrer_historique(entrees_valides, prediction)
        except DonneeInvalideError as err:
            messagebox.showwarning("Saisie invalide", str(err))

    def _mettre_a_jour_graphique(self, prediction: float | None) -> None:
        """Affiche la position de la prédiction face aux repères du marché."""
        self._ax.clear()
        dist = self._metadonnees["distribution_cible"]
        etiquettes = [
            "Médiane\ndu marché",
            "Moyenne\ndu marché",
            "Top 25%\n(Q75)",
            "Top 10%\n(Q90)",
        ]
        valeurs = [dist["mediane"], dist["moyenne"], dist["q75"], dist["q90"]]
        couleurs = ["#a0aec0", "#718096", "#4a5568", "#2d3748"]

        if prediction is not None:
            etiquettes.append("Votre jeu\n(Prédit)")
            valeurs.append(prediction)
            couleurs.append("#2b6cb0")

        barres = self._ax.bar(etiquettes, valeurs, color=couleurs)
        self._ax.set_title("Positionnement des ventes mondiales estimées")
        self._ax.set_ylabel("Ventes mondiales (millions d'unités)")
        for barre in barres:
            hauteur = barre.get_height()
            self._ax.annotate(
                f"{hauteur:.2f} M",
                xy=(barre.get_x() + barre.get_width() / 2, hauteur),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )
        self._figure.tight_layout()
        self._canvas.draw()

    def _enregistrer_historique(self, entrees: dict[str, Any], prediction: float) -> None:
        """Ajoute la prédiction au fichier CSV d'historique."""
        dossier = os.path.dirname(self._chemin_historique)
        if dossier:
            os.makedirs(dossier, exist_ok=True)
        fichier_existe = os.path.exists(self._chemin_historique)

        ligne = {"horodatage": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), **entrees}
        ligne["prediction_millions"] = round(prediction, 4)

        with open(self._chemin_historique, "a", newline="", encoding="utf-8") as f:
            ecrivain = csv.DictWriter(f, fieldnames=list(ligne.keys()))
            if not fichier_existe:
                ecrivain.writeheader()
            ecrivain.writerow(ligne)

    def _action_afficher_historique(self) -> None:
        """Ouvre une fenêtre secondaire affichant les prédictions enregistrées."""
        if not os.path.exists(self._chemin_historique):
            messagebox.showinfo("Historique", "Aucune prédiction enregistrée pour le moment.")
            return

        fenetre = tk.Toplevel(self._racine)
        fenetre.title("Historique des prédictions")
        fenetre.geometry("760x320")

        with open(self._chemin_historique, "r", encoding="utf-8") as f:
            lecteur = list(csv.reader(f))

        colonnes = lecteur[0]
        tableau = ttk.Treeview(fenetre, columns=colonnes, show="headings")
        for col in colonnes:
            tableau.heading(col, text=col)
            tableau.column(col, width=85, anchor="center")
        for ligne in lecteur[1:]:
            tableau.insert("", tk.END, values=ligne)
        tableau.pack(expand=True, fill=tk.BOTH)
