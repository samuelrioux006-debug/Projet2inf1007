# Prédicteur de ventes mondiales de jeux vidéo (INF1007 — Projet 2)

Application Python dotée d'une interface graphique Tkinter permettant d'estimer les ventes mondiales (`Global_Sales`, en millions d'unités) d'un jeu vidéo à partir de sa plateforme, son genre, sa classification ESRB, son année de sortie et ses notes critiques/joueurs.

## 1. Source et licence du jeu de données
- **Fichier :** `donnees/jeux_video.csv` (*Video Game Sales with Ratings*).
- **Source :** Jeu de données ouvert issu de VGChartz et Metacritic (disponible sur Kaggle sous licence publique éducative CC0 / Open Data).
- **Taille :** 16 719 lignes brutes, 6 826 lignes complètes après nettoyage.

## 2. Installation et lancement
Ouvrir un terminal à la racine du dossier `projet_inf1007` :

```bash
python -m venv .venv
# Sous Windows : .venv\Scripts\activate
# Sous macOS / Linux : source .venv/bin/activate
pip install -r requirements.txt
python -m src.main
```

Lors du premier lancement, `src/main.py` nettoie automatiquement les données, génère le graphique d'exploration (`graphiques/exploration.png`), entraîne le modèle et le sauvegarde dans `modeles/`. Aux lancements suivants, l'interface charge directement le modèle sauvegardé.

## 3. Résultats du modèle et couverture de tests
- **Modèle de référence (`DummyRegressor`, moyenne) :** RMSE = `1.6494` M | $R^2$ = `-0.0006`
- **Modèle retenu (`RandomForestRegressor`, 100 arbres) :** RMSE = `1.2927` M | $R^2$ = `0.3853`
- **Lancer les tests et mesurer la couverture :**
  ```bash
  coverage run -m pytest && coverage report -m
  ```
- **Couverture obtenue sur la logique métier (`src/donnees.py`, `src/modele.py`, `src/exceptions.py`) :** ~94 %.

## 4. Outil du chapitre 7 utilisé
- **Décorateur `@chronometrer`** dans `src/modele.py` : mesure et affiche automatiquement la durée d'entraînement du modèle sans modifier la logique de la méthode `entrainer`.

## 5. Références à la documentation officielle (Chapitre 13)
1. **pandas (`pandas.to_numeric`) :** https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html
2. **scikit-learn (`RandomForestRegressor` & `ColumnTransformer`) :** https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html
3. **Matplotlib (`Embedding in Tk`) :** https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html
4. **pytest (`pytest.raises` & `pytest.approx`) :** https://docs.pytest.org/en/stable/how-to/assert.html
