# Projet Data Science

Projet complet autour des courbes de charge fictives Enedis `RES2-6-9`.

Le dépôt couvre 4 briques :

- détection `RS / RP` par clustering `k-means`
- classification supervisée
- forecasting quotidien
- génération conditionnelle de profils

Le projet contient aussi :

- un dashboard `Streamlit`
- une présentation PowerPoint prête pour la soutenance
- les métriques finales déjà calculées

## Résultats principaux

Jeu d'évaluation final :

- `144` clients
- `72 RP`
- `72 RS`
- jeu équilibré pour l'évaluation

Résultats obtenus :

- `Clustering` : `Accuracy = 0.910`, `Balanced accuracy = 0.910`, `F1 = 0.904`
- `Classification` : meilleur modèle `MLP`, `F1 = 0.941`
- `Forecasting` : meilleur modèle `HistGradientBoosting`, `MAE = 2.108 kWh`, `RMSE = 3.211 kWh`
- `Génération` : `mean profile RMSE = 0.00079`

## Structure du dépôt

- `app.py` : dashboard Streamlit
- `src/rs_project/` : code source du projet
- `scripts/train_pipeline.py` : relance tout le pipeline
- `scripts/build_presentation.py` : génère une version automatique de la soutenance
- `data/processed/` : fichiers utilisés par le dashboard
- `artifacts/summary_metrics.json` : résumé global des performances
- `artifacts/presentation/presentation_soutenance.pptx` : présentation finale
- `artifacts/presentation/notes_orales.md` : texte d'oral détaillé

## Installation

```powershell
python -m pip install -r requirements.txt
```

## Relancer le pipeline

```powershell
python scripts/train_pipeline.py
```

Le script :

- télécharge les données ouvertes Enedis utiles
- recharge les labels
- reconstruit les features
- réentraîne clustering, classification, forecasting et génération

## Lancer le dashboard

```powershell
streamlit run app.py
```

## Présentation

Version finale incluse :

- `artifacts/presentation/presentation_soutenance.pptx`

Notes d'oral :

- `artifacts/presentation/notes_orales.md`

## Données

Le dépôt inclut :

- les labels utiles dans `data/raw/`
- les artefacts traités dans `data/processed/`

Les gros fichiers intermédiaires de téléchargement ont été exclus pour garder un dépôt propre.

## Unités

Les valeurs brutes Enedis sont exprimées en puissance sur un pas de 30 minutes.

Conversion utilisée :

```text
kWh = valeur * 0.5 / 1000
```

car `30 minutes = 0.5 heure`.
