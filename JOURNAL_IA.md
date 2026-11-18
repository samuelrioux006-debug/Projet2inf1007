# Journal d'utilisation de l'IA — Projet 2 (INF1007)

| Outil | Ce que vous avez demandé | Réponse reçue | Vérification faite (documentation, test, exécution) | Décision |
| :--- | :--- | :--- | :--- | :--- |
| Gemini | Quelles colonnes utiliser pour prédire `Global_Sales` dans `jeux_video.csv` ? | L'IA a initialement proposé d'inclure toutes les colonnes numériques, dont `NA_Sales` et `EU_Sales`. | Vérification mathématique dans pandas : `NA_Sales + EU_Sales + JP_Sales + Other_Sales == Global_Sales` (fuite de données totale). | **Modifié** : exclusion stricte des ventes régionales. |
| Gemini | Comment convertir la colonne `User_Score` en flottants avec `pandas` ? | Utilisation de `pd.to_numeric(df['User_Score'], errors='coerce')`. | Exécution dans Python et consultation de la documentation officielle `pandas.to_numeric` pour confirmer que `'tbd'` devient `NaN`. | **Gardé** |
| Gemini | Comment intégrer un graphique Matplotlib dans Tkinter ? | Utilisation de `Figure` et `FigureCanvasTkAgg` de `matplotlib.backends.backend_tkagg`. | Exécution locale et comparaison avec l'exemple officiel *Embedding in Tk* de `matplotlib.org`. | **Gardé** |
| Gemini | Comment valider la saisie d'un flottant avec une virgule décimale en français ? | Utilisation directe de `float(valeur)` sans prétraitement. | Test unitaire avec `"8,5"` : lève `ValueError` en Python standard. | **Modifié** : ajout de `.replace(",", ".")` avant `float()`. |
| Gemini | Comment écrire les tests `pytest` pour les exceptions personnalisées ? | Utilisation d'un bloc `try/except` manuel dans le test. | Consultation de `docs.pytest.org` : `with pytest.raises(DonneeInvalideError):` est la syntaxe idiomatique exigée par le cours. | **Modifié** : remplacement par `pytest.raises`. |
