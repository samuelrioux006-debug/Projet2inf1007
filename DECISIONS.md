# Fiche de décisions — Projet 2 (INF1007)

| Choix | Options envisagées | Choix retenu et justification | Validé par l'auxiliaire |
| :--- | :--- | :--- | :--- |
| **Domaine et jeu de données** | Immobilier, Transport, Jeux vidéo (`jeux_video.csv`) | **Jeux vidéo (`jeux_video.csv`)** : 16 719 lignes, variables mixtes (plateforme, genre, classification, scores critiques et joueurs), domaine concret et intuitif. | Oui (Validations A & B) |
| **Cible et métrique** | Classification (succès > 1 M) vs Régression (`Global_Sales`) | **Régression sur `Global_Sales` avec RMSE et $R^2$** : permet d'estimer un volume précis en millions d'unités et de pénaliser les grosses erreurs (RMSE). | Oui (Validation C) |
| **Nettoyage des données** | Imputation des `NaN` vs suppression | **Conversion de `'tbd'` en `NaN` puis `dropna()`** : 6 826 lignes complètes restent disponibles (au-dessus du seuil de 500) sans inventer de fausses notes critiques. | Oui (Validation C) |
| **Modèle** | Régression linéaire, Arbre de décision, Forêt aléatoire | **Forêt aléatoire (`RandomForestRegressor`)** : capture les relations non linéaires entre notes critiques et ventes ($R^2 = 0.3853$ vs `0.24` en linéaire) et permet d'estimer la dispersion entre arbres. | Oui (Validation C) |
| **Technologie d'interface** | Streamlit, Gradio, Tkinter | **Tkinter** : inclus dans la bibliothèque standard Python, aucune dépendance serveur externe, intégration native de Matplotlib via `FigureCanvasTkAgg`. | Oui (Validation D) |
