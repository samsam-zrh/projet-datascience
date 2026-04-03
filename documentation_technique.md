# 🎓 Documentation Technique Ultra-Détaillée — Projet RES2-6-9

> Ce document explique **tout** — dans les moindres détails — comment fonctionne
> ce projet de data science et d'intelligence artificielle, en définissant chaque
> terme technique utilisé. Même si tu ne connais rien à l'informatique, la lecture
> complète de ce fichier te permettra de comprendre exactement ce que fait le code,
> pourquoi, et comment.

---

## 🧩 PARTIE 1 — Le contexte et les données

---

### 1.1 Qui est Enedis et pourquoi ces données ?

**Enedis** est l'entreprise française qui gère le réseau de distribution
d'électricité (les câbles, les transformateurs, les compteurs). Elle n'est pas
celle qui *vend* l'électricité (ça c'est EDF, TotalEnergies, etc.), mais celle
qui la *transporte* jusqu'chez toi.

Depuis quelques années, Enedis installe des **compteurs communicants** appelés
**Linky**. Ces compteurs mesurent ta consommation **toutes les 30 minutes** et
envoient automatiquement les données à Enedis. Avant Linky, on relevait le
compteur manuellement une fois par an — on n'avait qu'un seul chiffre total.
Maintenant, on a **48 mesures par jour**, soit environ **17 520 mesures par an
et par client**.

Enedis publie certaines de ces données en **Open Data** (données ouvertes,
accessibles gratuitement à tous). Le dataset utilisé dans ce projet s'appelle
`courbes-de-charges-fictives-res2-6-9`. Le mot "fictives" signifie que les
données ont été légèrement modifiées pour protéger l'anonymat des vrais clients,
mais elles restent réalistes.

---

### 1.2 Comprendre le nom RES2-6-9

Le nom `RES2-6-9` n'est pas un hasard. Il encode des informations sur le type
de clients dans le dataset :

- **RES** = Résidentiel → ce sont des particuliers (pas des entreprises ni des
  commerces). Un boulanger serait sous la catégorie **PRO**, une grande usine
  sous **ENT**.
- **2** = Ces clients ont du **chauffage électrique**. En France, certains
  logements se chauffent au gaz, d'autres à l'électricité. Le chiffre 2
  identifie les "résidences avec chauffage électrique". C'est important car
  cela crée une très forte consommation en hiver (le chauffage représente
  souvent 60-70% de la consommation hivernale d'un logement).
- **6-9 kVA** = La **puissance souscrite** des clients est entre 6 000 et
  9 000 watts. C'est comme un "forfait" : le client a choisi un abonnement
  qui l'autorise à consommer jusqu'à 6 000 W (ou 9 000 W) en même temps.
  Au-dessus, le disjoncteur saute. Une machine à laver consomme environ
  2 000 W, un four 2 000 W — donc avec 9 000 W, on peut faire tourner
  plusieurs appareils en même temps.

---

### 1.3 La différence entre Puissance et Énergie (les unités)

C'est l'une des parties les plus importantes à comprendre, car les données
brutes sont exprimées dans une unité, et on doit les convertir dans une autre.

**La puissance (W ou kW)** = la vitesse à laquelle on consomme l'électricité
à un instant donné. C'est comme la vitesse d'une voiture sur un compteur de
bord (km/h à l'instant t).

**L'énergie (Wh ou kWh)** = la quantité totale d'électricité consommée sur une
durée. C'est comme la distance totale parcourue par la voiture.

Relation : `Énergie (Wh) = Puissance (W) × Durée (h)`

Exemples :
- Une ampoule de 100 W allumée pendant 10 heures = 100 × 10 = **1 000 Wh = 1 kWh**
- Un grille-pain de 1 000 W allumé 3 minutes (= 0.05 h) = 1000 × 0.05 = **50 Wh**

**Dans notre dataset :**
Les mesures sont prises toutes les **30 minutes** (= 0.5 heure).
Les valeurs brutes ressemblent à des **watts** (W), pas à des kilowatts.
Donc pour obtenir des kWh (kilowattheures) sur chaque créneau de 30 min :

```
kWh = valeur_brute (W) ÷ 1000 × 0.5
```

**`POWER_TO_KWH_FACTOR = 0.5 / 1000 = 0.0005`** (défini dans `config.py`)

Par exemple : si le CSV indique `3600` pour un créneau de 30 min →
`3600 × 0.0005 = 1.8 kWh` pour ce demi-heure.

Pour une journée entière, on somme les 48 créneaux × leur énergie = `daily_kwh`.

---

### 1.4 Le fichier de labels de référence (`RES2-6-9-labels.csv`)

Ce fichier est **le fichier le plus précieux du projet**. Il contient,
pour chaque client, la vraie réponse : est-ce une RP ou une RS ?

Enedis (ou l'équipe pédagogique) a manuellement vérifié et annoté un
sous-ensemble de clients. On connait donc la "vérité terrain" pour certains.

Dans ce projet, on sélectionne **60 RP + 60 RS** → 120 clients en tout.
Ce nombre égal est **crucial** pour l'évaluation, car si on avait 100 RP
et 20 RS, un modèle qui dit "tout est RP" aurait 83% d'accuracy sans rien
apprendre — ce qui serait trompeur.

---

### 1.5 Résidence Principale vs Résidence Secondaire — la différence en consommation

Voici l'intuition centrale du projet, visualisée :

```
RÉSIDENCE PRINCIPALE (RP) — courbe sur 1 an :
kWh/j
 20 │▃▃▃▃▃▃▃▃▃▃▅▅▅▅▅▅▅▅▅▅▅▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▆▅▅▅▅▅▅▅▄▄▄▄▄▄▄▄▄▃▃▃│
  0 │──────────────────────────────────────────────────────────────│
     Jan                         Été                         Déc

→ Consommation présente TOUS les jours. Plus élevée en hiver (chauffage).
  Pas de grandes "coupures". Légère baisse l'été (moins de chauffage).

RÉSIDENCE SECONDAIRE (RS) — courbe sur 1 an :
kWh/j
 20 │           ▆▆▆▆▆▆▆▆▆▆▆                     ▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇  │
  0 │▁▁▁▁▁▁▁▁▁▁            ▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁              ▁▁▁│
     Jan       Fév-Avr    Été                  Oct             Noël

→ Longues périodes à ZÉRO (maison vide). Pics lors des vacances.
  Comportement très "saccadé" et irrégulier.
```

C'est cette différence de **régularité** vs **irrégularité** que nos
algorithmes apprennent à détecter.

---

## 🧩 PARTIE 2 — Le Feature Engineering : transformer les données brutes

---

### 2.1 C'est quoi un "Feature" ?

Un **feature** (en français : "variable explicative" ou "indicateur") est une
caractéristique numérique qu'on calcule depuis les données brutes, et qu'on
donne en entrée à un algorithme d'IA.

**Problème de départ :** Pour chaque client, on a ~17 000 mesures (48 par
jour × ~365 jours). On ne peut pas donner ces 17 000 nombres bruts à un
algorithme de clustering ou de classification — ce serait trop long, trop
bruité, et l'algorithme ne saurait pas quoi en faire.

**Solution :** On "résume" le comportement de chaque client en **19 chiffres**
soigneusement choisis, qui capturent l'essentiel de ce qui distingue une RP
d'une RS. Ce travail s'appelle le **feature engineering** (ingénierie des
variables).

C'est fait dans `src/rs_project/features.py`.

---

### 2.2 Étape préalable : l'agrégation journalière

Avant de### 2.3 Détail technique : comment le code définit un "jour actif"

Avant de parler des features elles-mêmes, il faut comprendre une décision de
code **cruciale et non-triviale** : comment sait-on qu'un client était "présent"
un jour donné ?

#### Le problème du seuil zéro

La réponse naïve serait : "si `daily_kwh > 0`, le client était là". Mais
cette approche est faillible à cause du **bruit de mesure** : les compteurs
Linky mesurent en continu une très légère consommation (veille des appareils,
horloge du four, etc.), même quand personne n'est là. On peut donc avoir
`daily_kwh = 0.12 kWh` dans une maison vide.

#### La solution : un seuil adaptif par client (lignes 52-60 de `features.py`)

```python
# Code extrait de features.py, lignes 52-60
thresholds = (
    work.loc[work["daily_kwh"] > 0]             # on ignore les vrais zéros
    .groupby("id")["daily_kwh"]
    .quantile(0.2)                               # percentile 20 de chaque client
    .rename("th_pdl")
    .reset_index()
)
work = work.merge(thresholds, on="id", how="left")
work["is_active_day"] = (work["daily_kwh"] >= work["th_pdl"]).fillna(False)
```

**Ce que ça fait exactement :**
1. On prend **uniquement les jours où la consommation est non nulle** (`work["daily_kwh"] > 0`)
2. Pour chaque client séparément (`groupby("id")`), on calcule le **percentile 20**
   de sa consommation ces jours-là
3. Ce percentile devient le **seuil personnalisé** du client (`th_pdl` = "threshold par PDL")
4. Un jour est "actif" si sa consommation **≥ ce seuil** personnalisé

**Exemple numérique :**
- Client A (RP) : ses jours non-nuls varient entre 8 et 32 kWh → P20 = 10 kWh.
  Un jour à 0.5 kWh → en dessous du seuil → **inactif** (bruit de mesure capté)
- Client B (RS) : ses jours non-nuls varient entre 2 et 25 kWh → P20 = 3 kWh.
  Un jour à 0.5 kWh → en dessous du seuil → **inactif** ✅

Le seuil est **adaptatif** : il s'ajuste automatiquement au niveau de base de
chaque client. C'est bien plus robuste qu'un seuil universel fixe.

---

### 2.4 Les 19 features ligne par ligne dans le code

Le code calcule les features en **4 blocs** successifs, chacun correspondant
à une famille de features, puis les fusionne à la fin.

---

#### BLOC 1 — Features d'activité globale (lignes 62-75)

```python
# Code extrait de features.py, lignes 62-75
activity = (
    work.groupby("id", as_index=False)
    .agg(
        n_days=("id", "size"),                                 # ← nb total de jours observés
        n_active_days=("is_active_day", "sum"),                # ← nb de jours actifs
        active_day_rate=("is_active_day", "mean"),             # ← FEATURE 1
        mean_daily_kwh=("daily_kwh", "mean"),                  # ← FEATURE 7
        p95_daily_kwh=("daily_kwh", lambda s: s.quantile(0.95)),  # ← FEATURE 8
        cv_daily_kwh=(
            "daily_kwh",
            lambda s: (s.std() / s.mean()) if s.mean() else 0.0,  # ← FEATURE 9
        ),
    )
)
```

**`groupby("id").agg(...)` = "pour chaque client, fais ces calculs".**
C'est une opération de **vectorisation** : pandas calcule tout en une seule
passe sur le tableau, sans boucle Python explicite, ce qui est beaucoup plus rapide.

**Détail de chaque lambda :**
- `"size"` → nombre de lignes (= jours) pour ce client
- `"sum"` → nombre de jours où `is_active_day == True` (les True valent 1, les False valent 0)
- `"mean"` → proportion de True dans `is_active_day` = taux d'activité
- `lambda s: s.quantile(0.95)` → le percentile 95 de la colonne daily_kwh de ce client
- `lambda s: (s.std() / s.mean()) if s.mean() else 0.0` → le coefficient de variation,
  avec un garde-fou `if s.mean() else 0.0` pour ne pas diviser par zéro
  (si un client a une consommation moyenne nulle, le CV est 0)

**Features produites dans ce bloc :** `active_day_rate`, `mean_daily_kwh`, `p95_daily_kwh`, `cv_daily_kwh`

---

#### BLOC 2 — Features de structure temporelle : runs et gaps (lignes 13-44 et 77-83)

C'est le bloc le plus complexe. Tout repose sur la fonction `_runs_and_gaps` :

```python
# Code extrait de features.py, lignes 13-44
def _runs_and_gaps(active_series: pd.Series) -> pd.Series:
    runs = []   # liste des longueurs de chaque "séquence de jours actifs"
    gaps = []   # liste des longueurs de chaque "séquence de jours inactifs"
    run = 0     # compteur courant de jours actifs consécutifs
    gap = 0     # compteur courant de jours inactifs consécutifs

    for is_active in active_series.astype(bool):  # on itère jour par jour
        if is_active:
            run += 1          # on est actif → on incrémente le run en cours
            if gap > 0:       # si on sortait d'un gap, on l'enregistre
                gaps.append(gap)
                gap = 0
        else:
            gap += 1          # on est inactif → on incrémente le gap en cours
            if run > 0:       # si on sortait d'un run, on l'enregistre
                runs.append(run)
                run = 0

    # Enregistrer le dernier run ou gap si la série se termine en cours
    if run > 0:
        runs.append(run)
    if gap > 0:
        gaps.append(gap)

    return pd.Series({
        "n_runs":       float(len(runs)),
        "mean_run_len": float(np.mean(runs)) if runs else 0.0,  # garder 0 si liste vide
        "max_run_len":  float(np.max(runs))  if runs else 0.0,
        "mean_gap_len": float(np.mean(gaps)) if gaps else 0.0,
        "max_gap_len":  float(np.max(gaps))  if gaps else 0.0,
    })
```

**Trace d'exécution sur un exemple RP :**
```
Série active_series (10 premiers jours) : [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, ...]

Itération 1 (actif) : run=1, gap=0
Itération 2 (actif) : run=2, gap=0
...
Itération 10 (actif) : run=10, gap=0
→ runs = [10], gaps = []

Résultats : n_runs=1, mean_run_len=10, max_run_len=10, mean_gap_len=0, max_gap_len=0
```

**Trace d'exécution sur un exemple RS :**
```
Série : [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]

Jours 1-3 actifs : run=3
Jour 4 inactif : runs=[3], run=0, gap=1
Jours 5-10 inactifs : gap=7
Jour 11 actif : gaps=[7], gap=0, run=1
Jours 12 actifs : run=2
Jour 13 inactif : runs=[3,2], run=0, gap=1
Jours 14-21 inactifs : gap=9
Jour 22 actif : gaps=[7,9], gap=0, run=1
Fin : runs=[3,2,1], gaps=[7,9]

Résultats : n_runs=3, max_gap_len=9 ← signal fort de RS !
```

**Ensuite, ce code l'applique à chaque client (lignes 77-83) :**

```python
runs_stats = (
    work.sort_values(["id", "date"])      # tri chronologique AVANT d'analyser les séquences
    .groupby("id")["is_active_day"]       # pour chaque client, prendre la colonne is_active_day
    .apply(_runs_and_gaps)                # appliquer notre fonction sur chaque groupe
    .unstack()                            # transformer les Series imbriquées en colonnes
    .reset_index()
)
```

⚠️ Le `.sort_values(["id", "date"])` **avant** le groupby est essentiel : si les jours
ne sont pas dans l'ordre chronologique, la fonction compterait des séquences fausses.

**Features produites dans ce bloc :** `n_runs`, `mean_run_len`, `max_run_len`, `mean_gap_len`, `max_gap_len`

---

#### BLOC 3 — Features semaine vs weekend (lignes 85-108)

```python
# Code extrait de features.py, lignes 85-108
work["dow"] = work["date"].dt.dayofweek  # 0=lundi, 1=mardi, ..., 6=dimanche
work["is_weekend"] = work["dow"] >= 5    # True si samedi(5) ou dimanche(6)

week_pattern = (
    work.groupby(["id", "is_weekend"], as_index=False)
    .agg(
        active_rate=("is_active_day", "mean"),   # taux d'activité par type de jour
        mean_kwh=("daily_kwh", "mean"),          # conso moyenne par type de jour
    )
    .pivot(index="id", columns="is_weekend")     # reshape : 1 ligne par client, 2 groupes de colonnes
)
# Résultat du pivot : colonnes = (active_rate, False), (active_rate, True),
#                                (mean_kwh, False), (mean_kwh, True)

# On renomme proprement :
week_pattern.columns = [
    f"{metric}_{'weekend' if is_weekend else 'weekday'}"
    for metric, is_weekend in week_pattern.columns
]
# → active_rate_weekday, active_rate_weekend, mean_kwh_weekday, mean_kwh_weekend
```

**L'opération `.pivot()`** transforme un tableau "long" (un pays/type de jour par ligne)
en tableau "large" (un client par ligne, avec des colonnes séparées pour semaine/weekend).
C'est une opération clé en data science appelée **pivotage** ou **reshaping**.

**Garde-fou :**
```python
for column in ["active_rate_weekday", "active_rate_weekend", "mean_kwh_weekday", "mean_kwh_weekend"]:
    if column not in week_pattern.columns:
        week_pattern[column] = 0.0
```
Si un client n'a **aucun jour de weekend** ou **aucun jour de semaine** dans ses données
(rare mais possible si la série est très courte), la colonne n'existe pas après le pivot.
Ce code la crée manuellement à 0 pour éviter une erreur lors du merge final.

**Features produites dans ce bloc :** `active_rate_weekday`, `active_rate_weekend`, `mean_kwh_weekday`, `mean_kwh_weekend`

---

#### BLOC 4 — Features saisonnières (lignes 110-144)

**Étape 4a — Assignation de chaque jour à une saison (lignes 5-10 et 110-113) :**

```python
# Code extrait de features.py, lignes 5-10
def _season_from_month(month: int) -> str:
    if month in (12, 1, 2):   # Décembre, Janvier, Février → hiver
        return "winter"
    if month in (6, 7, 8):    # Juin, Juillet, Août → été
        return "summer"
    return "mid"              # Tout le reste → mi-saison (printemps + automne)
```

```python
# Code extrait de features.py, lignes 110-113
seasonal = work.copy()
seasonal["month"] = seasonal["date"].dt.month    # extraire le mois (1-12)
seasonal["season"] = seasonal["month"].map(_season_from_month)  # appliquer la fonction
```

**Pourquoi regrouper mars-mai et sept-nov ensemble en "mid" ?**
Car ces deux périodes ont un comportement similaire : pas de chauffage intense
(ni froid hivernal, ni clim estivale). On réduit ainsi 4 saisons à 3 catégories
pour n'avoir que 3 ratios à calculer.

**Étape 4b — Calcul des ratios saisonniers (lignes 124-134) :**

```python
# Code extrait de features.py, lignes 124-134
global_mean = (
    seasonal.groupby("id", as_index=False)
    .agg(mean_daily_kwh_global=("daily_kwh", "mean"))
)
season_stats = season_stats.merge(global_mean, on="id", how="left")

eps = 1e-9   # petite valeur pour éviter la division par zéro
season_stats["r_global"] = 1.0                              # toujours 1 par définition
season_stats["r_mid"]    = season_stats["mid"]    / (season_stats["mean_daily_kwh_global"] + eps)
season_stats["r_summer"] = season_stats["summer"] / (season_stats["mean_daily_kwh_global"] + eps)
season_stats["r_winter"] = season_stats["winter"] / (season_stats["mean_daily_kwh_global"] + eps)
```

**Pourquoi des ratios plutôt que des valeurs absolues ?**
Parce que deux clients peuvent avoir des consommations très différentes mais un
profil saisonnier similaire. Exemple :
- Client A (grand appartement) : 20 kWh/j en hiver, 10 en été → r_winter = 2.0
- Client B (petit appartement) : 10 kWh/j en hiver, 5 en été → r_winter = 2.0

Ils ont le même **comportement saisonnier** (le double en hiver), même si leurs
consommations absolues diffèrent. Les ratios capturent ce comportement relatif.

**`eps = 1e-9`** = 0.000000001. C'est un **epsilon** (petite constante) ajoutée
au dénominateur pour éviter la division par zéro si un client a une consommation
moyenne nulle.

**Étape 4c — Amplitude et différence hiver/été (lignes 140-144) :**

```python
# Code extrait de features.py, lignes 140-144
features["seasonality_amp"] = (
    features[["r_mid", "r_summer", "r_winter"]].max(axis=1)   # max sur les 3 saisons
    - features[["r_mid", "r_summer", "r_winter"]].min(axis=1) # moins le min
)
features["winter_minus_summer"] = features["r_winter"] - features["r_summer"]
```

- **`seasonality_amp`** = écart entre la saison la plus forte et la plus faible.
  Une RP avec chauffage électrique = pic en hiver, creux en été → amplitude élevée.
  Une RS balnéaire = pic en été, creux en hiver → amplitude élevée aussi, mais inversée.

- **`winter_minus_summer`** : si positif → client consomme plus en hiver (RP chauffée).
  Si négatif → client consomme plus en été (RS balnéaire ?).

**Features produites dans ce bloc :** `r_global`, `r_mid`, `r_summer`, `r_winter`, `seasonality_amp`, `winter_minus_summer`

---

#### Fusion finale (lignes 136-145)

```python
# Code extrait de features.py, lignes 136-145
features = activity.merge(runs_stats, on="id", how="left")    # merge des blocs 1+2
features = features.merge(week_pattern, on="id", how="left")  # + bloc 3
features = features.merge(season_stats, on="id", how="left")  # + bloc 4
features = features.replace([np.inf, -np.inf], np.nan).fillna(0.0)
```

Les 4 tableaux sont fusionnés via leurs colonnes `id`. La dernière ligne
remplace les valeurs infinies (`np.inf`) ou manquantes (`np.nan`) par `0.0`.
Ces cas surviennent quand un client a trop peu de données pour calculer
certains ratios (ex : aucun jour d'hiver dans ses données).

---

#### Récapitulatif complet : les 19 features et leur source

| # | Nom de la feature | Bloc | Ce qu'elle mesure | Discriminant pour |
|---|---|---|---|---|
| 1 | `active_day_rate` | Bloc 1 | % de jours "actifs" | RP vs RS (régularité) |
| 2 | `n_runs` | Bloc 2 | Nombre de séquences actives | RS (multiples séjours courts) |
| 3 | `mean_run_len` | Bloc 2 | Durée moyenne d'une présence | RP (longues présences) |
| 4 | `max_run_len` | Bloc 2 | Durée max d'une présence | RP (peut être 300+ jours) |
| 5 | `mean_gap_len` | Bloc 2 | Durée moyenne d'une absence | RS (absences longues) |
| 6 | `max_gap_len` | Bloc 2 | Durée max d'une absence ← **#1 discriminant** | RS (ex: 60 jours d'absence) |
| 7 | `mean_daily_kwh` | Bloc 1 | Conso journalière moyenne | RP (plus haute) |
| 8 | `p95_daily_kwh` | Bloc 1 | Conso d'une grosse journée | RP (pics de chauffage) |
| 9 | `cv_daily_kwh` | Bloc 1 | Irrégularité de la conso | RS (très variable) |
| 10 | `active_rate_weekday` | Bloc 3 | Activité en semaine | RP (toujours là en semaine) |
| 11 | `active_rate_weekend` | Bloc 3 | Activité le weekend | RS (seulement le weekend ?) |
| 12 | `mean_kwh_weekday` | Bloc 3 | Conso moyenne en semaine | RP vs RS |
| 13 | `mean_kwh_weekend` | Bloc 3 | Conso moyenne le weekend | RS balnéaire/montagne |
| 14 | `r_global` | Bloc 4 | = 1 par définition (référence) | Référence de normalisation |
| 15 | `r_mid` | Bloc 4 | Ratio mi-saison / global | Comportement printemps/automne |
| 16 | `r_summer` | Bloc 4 | Ratio été / global | RS balnéaire (r_summer élevé) |
| 17 | `r_winter` | Bloc 4 | Ratio hiver / global | RP chauffée (r_winter élevé) |
| 18 | `seasonality_amp` | Bloc 4 | Amplitude saison max − min | Tous (intensité saisonnière) |
| 19 | `winter_minus_summer` | Bloc 4 | Différence hiver − été | RP chauffée (positif) vs RS balnéaire (négatif) |

---

## 🧩 PARTIE 3 — Le Clustering : regroupement automatique

---

### 3.1 C'est quoi le clustering ?

Le **clustering** (= regroupement non-supervisé) est un type d'algorithme
d'IA qui regroupe des données **sans avoir de réponses connues à l'avance**.

**Analogie :** Imagine qu'on te donne 120 photos de fruits sans les étiquettes.
Tu peux quand même les trier en groupes qui se ressemblent : couleur ronde rouge
ici, vert allongé là... Tu ne sais pas le nom des fruits, mais tu crées des
groupes cohérents. C'est exactement ça le clustering.

Dans notre cas : on donne à l'algorithme les 19 features de chaque client.
Il regroupe ceux qui se ressemblent, sans jamais voir les labels RP/RS.

---

### 3.2 KMeans — fonctionnement détaillé

**KMeans** est l'algorithme de clustering le plus célèbre. Le "K" désigne
le nombre de groupes (clusters) qu'on veut former. Ici K=2 (RP et RS).

#### Étape 0 : Normalisation des données (StandardScaler)

Avant de lancer KMeans, on **normalise** toutes les features. Pourquoi ?

Imagine deux features :
- `max_gap_len` varie entre 0 et 300 (jours)
- `active_day_rate` varie entre 0 et 1

Si on n'ajuste pas, l'algorithme sera dominé par `max_gap_len` (dont les
valeurs sont 300× plus grandes). On applique le **StandardScaler** :

```
valeur_normalisée = (valeur - moyenne) ÷ écart_type
```

Après normalisation, chaque feature a **moyenne = 0** et **écart-type = 1**.
Toutes les features sont sur un pied d'égalité.

#### Étape 1 : Initialisation

KMeans choisit aléatoirement K=2 points dans les données comme **centroïdes**
initiaux. Un centroïde est le "centre imaginaire" d'un groupe.

(En pratique, scikit-learn utilise une méthode améliorée appelée `KMeans++`
qui choisit des centroïdes bien espacés pour accélérer la convergence.)

#### Étape 2 : Attribution (Assignment step)

Chaque client est assigné au centroïde le plus proche.

**Comment mesure-t-on la "proximité" ?** Avec la **distance euclidienne** :
```
distance = √((f1_client - f1_centroide)² + (f2_client - f2_centroide)² + ... + (f19_client - f19_centroide)²)
```
C'est le théorème de Pythagore généralisé en 19 dimensions.

#### Étape 3 : Mise à jour (Update step)

Pour chaque cluster, on recalcule le centroïde comme la **moyenne** de tous
les clients qui lui ont été assignés.

```
nouveau_centroide = moyenne(features de tous les clients du cluster)
```

#### Étape 4 : Répétition

On répète les étapes 2 et 3 jusqu'à ce que les centroïdes ne bougent plus
(ou très peu). L'algorithme a **convergé**.

#### Ce qu'il optimise (la fonction objectif)

KMeans minimise mathématiquement l'**inertie intra-cluster** (WCSS) :
```
WCSS = Σ pour chaque cluster k Σ pour chaque client x dans k : distance(x, centroïde_k)²
```
Plus WCSS est faible, plus les clusters sont "serrés" (les clients d'un même
groupe se ressemblent vraiment).

---

### 3.3 Le Score de Silhouette — comment choisir K=2 ?

Pour valider que K=2 est le bon nombre de groupes, on calcule le **score
de silhouette** pour K = 2, 3, 4 et on compare.

**Comment ça marche ?** Pour chaque client `i` :
- On calcule `a(i)` = distance moyenne de `i` à tous les autres membres de son cluster
  (à quel point il est "proche de ses voisins")
- On calcule `b(i)` = distance moyenne minimale de `i` au cluster voisin le plus proche
  (à quel point il est "loin des autres groupes")
- Score de silhouette de `i` = `(b(i) - a(i)) ÷ max(a(i), b(i))`

Interprétation du score pour un client individuel :
- **proche de +1** → le client est bien dans son cluster, loin des autres
- **proche de 0** → le client est entre deux clusters (ambigu)
- **proche de -1** → le client est mal classé (il ressemble plus à l'autre cluster)

On fait la **moyenne** sur tous les clients pour obtenir le score global.

**Résultat obtenu :**

| K | Score de silhouette |
|---|---|
| 2 | **0.387** ← meilleur |
| 3 | ~0.31 |
| 4 | ~0.28 |

K=2 est confirmé comme le meilleur choix. Un score de 0.387 indique des
clusters "modérément bien séparés" — ce n'est pas parfait (0.5+ serait idéal),
mais c'est cohérent avec la difficulté du problème (les RS "atypiques"
brouillent les frontières).

---

### 3.4 Résultats et analyse de la matrice de confusion

Une **matrice de confusion** est un tableau qui compare les prédictions du
modèle avec les vraies réponses. Pour notre clustering :

```
                 │ Prédit RP │ Prédit RS │
─────────────────┼───────────┼───────────┤
 Vraie RS (60)   │    43     │    17     │
 Vrai RP (60)    │    60     │     0     │
─────────────────┴───────────┴───────────┘
```

**Lecture de cette matrice :**

- Case (Vrai RP, Prédit RP) = **60** → toutes les RP ont été correctement identifiées ✅
- Case (Vrai RP, Prédit RS) = **0** → aucune RP classée par erreur comme RS ✅
- Case (Vraie RS, Prédit RS) = **17** → seulement 17 RS sur 60 correctement identifiées ⚠️
- Case (Vraie RS, Prédit RP) = **43** → 43 RS classées par erreur comme RP ❌

**Calcul des métriques à partir de la matrice :**

Soit TP=17 (RS bien classées), FP=0 (RP mal classées), TN=60 (RP bien classées), FN=43 (RS manquées).

- **Accuracy** = (TP + TN) ÷ Total = (17 + 60) ÷ 120 = **64.2%**
- **Précision** = TP ÷ (TP + FP) = 17 ÷ (17 + 0) = **100%**
  (quand le modèle dit "RS", il a toujours raison — mais il le dit rarement)
- **Rappel** = TP ÷ (TP + FN) = 17 ÷ (17 + 43) = **28.3%**
  (le modèle rate 72% des vraies RS)
- **F1-score** = 2 × Précision × Rappel ÷ (Précision + Rappel) = 2 × 1.0 × 0.283 ÷ 1.283 = **0.442**

**Pourquoi le F1 est plus utile que l'accuracy ici ?**
L'accuracy de 64% peut paraître correcte, mais elle masque le problème réel :
le modèle rate 72% des RS ! Le F1-score, qui combine précision et rappel,
révèle honnêtement cette faiblesse.

**Pourquoi le clustering rate autant de RS ?**
Les RS "atypiques" (qui vont souvent dans leur résidence secondaire) ont
des features très proches des RP. KMeans trace une frontière linéaire dans
l'espace des features — il ne peut pas détecter les cas limites complexes.

---

## 🧩 PARTIE 4 — La Classification supervisée

---

### 4.1 Supervisé vs Non-supervisé

- **Non-supervisé** (comme le clustering) : l'algorithme ne voit jamais les
  vraies réponses. Il apprend seul les patterns.
- **Supervisé** : on donne à l'algorithme des exemples **avec les bonnes
  réponses**. Il apprend à reproduire ces réponses sur de nouveaux exemples.

Dans ce projet, les "bonnes réponses" utilisées pour l'entraînement sont les
**labels issus du clustering** (pas les vrais labels Enedis). C'est un choix
pragmatique, mais il introduit du bruit (car le clustering se trompait sur 43 RS).

L'évaluation finale se fait contre les **vrais labels de référence** Enedis.

---

### 4.2 Train / Test Split — why séparer les données ?

On ne peut pas évaluer un modèle sur les données qu'il a utilisées pour
apprendre — ce serait comme apprendre un cours pour un exam et avoir exactement
les mêmes questions. Le score serait élevé mais sans signification.

On divise donc les données en deux :
- **Jeu d'entraînement (train)** : le modèle apprend dessus (~80% des clients)
- **Jeu de test (test)** : on évalue le modèle dessus (~20% = 24 clients)

Le split est **stratifié** (`stratify=y`) : on s'assure qu'il y a exactement
50% RP et 50% RS dans le jeu de test (~12 RP + 12 RS).

---

### 4.3 Modèle 1 — Régression Logistique

**Malgré son nom, c'est un classifieur, pas un régresseur.**

**Idée :** On cherche une "frontière de décision" qui sépare les RP des RS
dans l'espace des 19 features. Cette frontière est un **hyperplan** (la
généralisation d'une droite en 19 dimensions).

**La formule mathématique :**
```
score(x) = w₁×f1 + w₂×f2 + ... + w₁₉×f19 + b
```
où `w₁...w₁₉` sont les **poids** (appris lors de l'entraînement) et `b` le biais.

Ensuite, on applique la **fonction sigmoïde** pour convertir le score en probabilité :
```
P(RS) = 1 ÷ (1 + e^(-score))
```
Si P(RS) > 0.5 → le client est classé RS. Sinon → RP.

**Les poids `w` = importance des features.** Un poids élevé pour `max_gap_len`
signifie que cette feature est très importante pour la décision. Et c'est
ce qu'on observe dans le graphique "Importance des variables" de l'app !

**Avantage :** Simple, interprétable, rapide à entraîner.
**Inconvénient :** Ne peut capturer que des relations linéaires entre features.

---

### 4.4 Modèle 2 — Random Forest (Forêt Aléatoire)

**Idée :** Au lieu d'un seul modèle, on en crée des dizaines (100 ici) et on
fait voter la majorité.

#### Un arbre de décision — brique de base

Un **arbre de décision** pose une série de questions binaires pour arriver
à une décision :

```
Est-ce que max_gap_len > 30 jours ?
├── OUI → C'est probablement une RS
│           Est-ce que active_day_rate < 0.5 ?
│           ├── OUI → RS avec haute confiance
│           └── NON → RS probable
└── NON → Est-ce que winter_minus_summer > 5 ?
          ├── OUI → C'est probablement une RP chauffée
          └── NON → Ambigu...
```

L'algorithme apprend **automatiquement** ces questions et les seuils
(ex: 30 jours, 0.5, 5 kWh) en cherchant les splits qui séparent le mieux
les RP des RS.

**Mesure de la "qualité d'un split"** : l'**impureté de Gini** :
```
Gini(nœud) = 1 - Σ p(classe)²
```
Un nœud pur (100% RP ou 100% RS) a Gini=0. Un nœud parfaitement mélangé a Gini=0.5.
On choisit le split qui **minimise** le Gini après séparation.

#### La "forêt" — pourquoi plusieurs arbres ?

Un seul arbre apprend très bien ses données d'entraînement mais se trompe
souvent sur de nouvelles données (**overfitting**). La forêt aléatoire
corrige ça avec deux techniques :

1. **Bootstrap sampling** : chaque arbre est entraîné sur un sous-ensemble
   aléatoire des données (tirage avec remise). Chaque arbre voit des exemples
   différents.

2. **Feature subsampling** : à chaque nœud, chaque arbre ne considère qu'un
   sous-ensemble aléatoire des features (ici √19 ≈ 4 features au choix).
   Les arbres sont donc différents les uns des autres.

Ces deux sources d'aléatoire créent une **diversité** entre les arbres.
Quand ils votent ensemble, leurs erreurs individuelles s'annulent.

**Prédiction finale :** vote majoritaire des 100 arbres.

---

### 4.5 Modèle 3 — MLP (Réseau de Neurones)

**MLP = Multi-Layer Perceptron**. C'est la forme la plus basique d'un réseau
de neurones artificiels.

#### Le neurone artificiel — inspiré du cerveau

Un **neurone biologique** reçoit des signaux électriques, les somme, et si
le total dépasse un seuil, il s'active et envoie un signal à son tour.

Un **neurone artificiel** fait pareil :
```
sortie = activation( w₁×entrée₁ + w₂×entrée₂ + ... + wₙ×entréeₙ + biais )
```

La **fonction d'activation** détermine si le neurone "s'active". Dans ce
projet, on utilise **ReLU** (Rectified Linear Unit) :
```
ReLU(x) = max(0, x)
```
Si l'entrée est négative → sortie = 0 (neurone "éteint").
Si l'entrée est positive → sortie = entrée (neurone "allumé").

#### Architecture du MLP utilisé

```
Couche d'entrée (19 neurones, 1 par feature)
         ↓
Couche cachée 1 (64 neurones, activation ReLU)
         ↓
Couche cachée 2 (32 neurones, activation ReLU)
         ↓
Couche de sortie (2 neurones : P(RP), P(RS))
         ↓
Softmax → probabilités qui somment à 1
```

#### Comment apprend-il ? La rétropropagation

L'entraînement se fait par **backpropagation** (rétropropagation du gradient) :

1. On fait passer un client par le réseau → on obtient une prédiction
2. On compare à la vraie réponse → on calcule l'erreur (loss)
3. On calcule le **gradient** de l'erreur par rapport à chaque poids
   (combien faut-il bouger ce poids pour réduire l'erreur ?)
4. On ajuste tous les poids dans la direction qui réduit l'erreur (**Adam optimizer**)
5. On répète pour tous les clients, 500 fois (**max_iter=500**)

---

### 4.6 Résultats et feature importance

| Modèle | Accuracy (vs clustering) | F1 (vs référence) |
|--------|-------------------------|------------------|
| Logistic Regression | ~1.0 | **0.636** |
| MLP | ~1.0 | **0.636** |
| Random Forest | ~0.95 | ~0.500 |

L'accuracy = 1.0 pour les deux premiers modèles indique un **overfitting**
sur les labels du clustering (ils "mémorisent" les pseudo-labels). La vraie
performance est révélée par le F1 sur les labels de référence.

**Top features (Régression Logistique) :**
```
max_gap_len         ████████████████████ 0.85  ← #1 (durée max d'absence)
p95_daily_kwh       ████████████████     0.65  ← pics de consommation
active_day_rate     ████████████████     0.62  ← régularité de présence
active_rate_weekday ████████████████     0.60  ← actif en semaine
winter_minus_summer ████████████████     0.60  ← saisonnalité hiver/été
r_winter            ████████████████     0.58  ← ratio hivernal
```

Ces résultats confirment l'intuition métier : une RS se caractérise surtout
par de **longues absences** (`max_gap_len`) et une **faible régularité**
(`active_day_rate`).

---

## 🧩 PARTIE 5 — Le Forecasting : prédire la consommation future

---

### 5.1 C'est quoi le forecasting (prévision de série temporelle) ?

Le **forecasting** consiste à prédire une valeur future à partir des valeurs
passées d'une même grandeur qui évolue dans le temps.

**Exemples de séries temporelles** : la météo, les cours de bourse, les ventes
d'un magasin, et bien sûr la consommation électrique d'un client.

**Notre objectif ici :** Prédire la consommation quotidienne `daily_kwh(t+1)`
en kWh pour le jour de demain, en utilisant uniquement l'historique passé.

**Pourquoi c'est utile ?** Enedis et les fournisseurs d'énergie ont besoin
de prévoir combien d'énergie sera consommée demain pour équilibrer le réseau
électrique (produire exactement la bonne quantité — ni trop, ni trop peu).

---

### 5.2 Le Feature Engineering temporel — les lags et les fenêtres glissantes

Pour transformer un problème de prévision de série temporelle en un problème
de régression classique, on crée des **features temporelles** pour chaque jour `t`.

#### Les lags (décalages temporels)

Un **lag k** représente la valeur de la série il y a `k` jours :

| Feature | Formule | Intuition |
|---------|---------|-----------|
| `lag_1` | `daily_kwh(t-1)` | Consommation d'hier |
| `lag_2` | `daily_kwh(t-2)` | Avant-hier |
| `lag_7` | `daily_kwh(t-7)` | La même date la semaine dernière |
| `lag_14` | `daily_kwh(t-14)` | Il y a deux semaines |

**Exemple concret :** On veut prédire la consommation du lundi 10 mars.
- `lag_1` = consommation du dimanche 9 mars
- `lag_7` = consommation du lundi 3 mars (même position dans la semaine)
- `lag_14` = consommation du lundi 24 février

`lag_7` est souvent la feature la plus utile car la consommation est
**fortement périodique** : un lundi ressemble à l'autre lundi de la semaine passée.

#### Les moyennes glissantes (rolling means)

Une **moyenne glissante sur N jours** calcule la moyenne des N derniers jours.
Elle "lisse" la courbe et capture la tendance récente :

```
rolling_mean_7(t) = moyenne(daily_kwh(t-1), ..., daily_kwh(t-7))
rolling_std_7(t)  = écart-type sur les 7 derniers jours (= mesure de variabilité)
rolling_mean_14(t) = moyenne sur 14 jours
```

#### Les features calendaires

Le jour de la semaine et le mois de l'année ont un impact fort sur la
consommation. Mais comment les encoder correctement ?

**Problème de l'encodage naïf :** Si on encode lundi=0, mardi=1, ..., dimanche=6,
le modèle croit que dimanche (6) est très "loin" de lundi (0). Or ils sont
consécutifs dans la semaine !

**Solution : l'encodage cyclique.** On projette le jour sur un cercle :
```
dow_sin = sin(2π × jour ÷ 7)
dow_cos = cos(2π × jour ÷ 7)
```

Visualisation :
```
          lundi (0)
             ↑
   dimanche ← → mardi
             ↓
        jeudi/vendredi

Avec sin/cos : dimanche et lundi sont proches en termes de valeurs !
```

De même pour le mois (encodage cyclique sur 12 mois) :
```
month_sin = sin(2π × mois ÷ 12)
month_cos = cos(2π × mois ÷ 12)
```

Et la feature binaire `is_weekend` (= 1 si samedi ou dimanche, 0 sinon).

#### Le label du cluster comme feature

On ajoute aussi `cluster_label` (0=RP, 1=RS) comme feature de forecasting.
Un client RS a une courbe de consommation plus irrégulière → le modèle
peut apprendre des règles différentes pour les RP et les RS.

---

### 5.3 Les 3 modèles de forecasting

#### Modèle 0 — Baseline Saisonnière (Seasonal Naive)

**Formule :** `ŷ(t) = daily_kwh(t − 7)`

Aucun apprentissage. La prédiction de demain = exactement ce qui s'est
passé il y a 7 jours (même jour de la semaine passée). C'est le point
de comparaison "naïf" : si nos modèles IA ne font pas mieux que ça, ils
ne servent à rien.

**Résultat : RMSE = 4.87 kWh** — c'est la barre à battre.

#### Modèle 1 — Régression Linéaire (`LinearRegression`)

**Formule :**
```
ŷ(t) = β₀ + β₁×lag1 + β₂×lag2 + β₃×lag7 + β₄×lag14
         + β₅×rolling_mean7 + β₆×rolling_std7 + β₇×rolling_mean14
         + β₈×is_weekend + β₉×dow_sin + β₁₀×dow_cos
         + β₁₁×month_sin + β₁₂×month_cos + β₁₃×cluster_label
```

Les coefficients `β` sont appris par la méthode des **moindres carrés
ordinaires (OLS)** : on cherche les valeurs de β qui minimisent la somme
des erreurs au carré sur les données d'entraînement.

**Résultat : RMSE = 3.19 kWh** → *34% mieux que la baseline*.

#### Modèle 2 — Random Forest Régresseur

Même principe que la Random Forest de classification, mais au lieu de
prédire une classe (RP/RS), il prédit un nombre réel (kWh).

**Comment un arbre régresse ?**
Dans un arbre de régression, les feuilles contiennent la **moyenne** des
valeurs d'entraînement qui y sont tombées (et non la classe majoritaire
comme en classification).

**Résultat : RMSE = 3.17 kWh** → **meilleur modèle**, 35% mieux que la baseline.

---

### 5.4 C'est quoi le RMSE ? (Root Mean Square Error)

Le **RMSE** est la mesure d'erreur principale pour la régression.

**Calcul étape par étape :**
1. Pour chaque jour prédit, calculer l'erreur : `erreur = ŷ − y_réel`
2. Élever au carré chaque erreur : `erreur²` (les gros écarts sont pénalisés plus fort)
3. Calculer la moyenne de toutes ces erreurs au carré : `MSE = mean(erreur²)`
4. Prendre la racine carrée : `RMSE = √MSE`

**Interprétation :** RMSE = 3.17 kWh signifie qu'en moyenne, la prédiction
se trompe de ±3.17 kWh par rapport à la consommation réelle.

Pour un client qui consomme ~12 kWh/jour : erreur relative ≈ 3.17/12 = **26%**
Pour un client qui consomme ~16 kWh/jour : erreur relative ≈ 3.17/16 = **20%**

**Pourquoi pas juste la moyenne des erreurs ?** Sans le carré, les erreurs
positives et négatives s'annuleraient. Le carré permet de mesurer l'amplitude
des erreurs quelle que soit leur direction.

---

### 5.5 Résultats détaillés par type de client

| Modèle | Type | RMSE | MAE |
|--------|------|------|-----|
| Seasonal naive | RP | 3.31 | 4.80 |
| Seasonal naive | RS | 3.43 | 5.24 |
| Linear regression | RP | ~3.1 | ~2.4 |
| Linear regression | RS | ~3.2 | ~2.5 |
| Random forest | RP | **3.13** | ~2.4 |
| Random forest | RS | **3.38** | ~2.6 |

Le **MAE** (Mean Absolute Error) = moyenne des valeurs absolues des erreurs.
Il est plus facile à interpréter (pas de carré), mais moins sensible
aux grosses erreurs ponctuelles.

**Observation :** Les RS sont légèrement plus difficiles à prédire (RMSE RS > RMSE RP)
à cause de leur comportement irrégulier (longs trous suivis de pics).

**Visualisation dans l'app :** Dans l'onglet Forecasting, on peut voir pour
chaque client les 4 courbes superposées (réel en bleu, seasonal naive en bleu
clair, régression linéaire en rouge, random forest en rose). La baseline est
clairement la plus éloignée de la courbe réelle.

---

## 🧩 PARTIE 6 — La Génération conditionnelle de courbes

---

### 6.1 C'est quoi un "générateur conditionnel" ?

Un **générateur** est un modèle qui crée de nouvelles données synthétiques
(inventées) qui ressemblent à de vraies données.

**Conditionnel** signifie que la génération dépend d'une condition :
ici, on peut choisir de générer une courbe de type **RP** ou de type **RS**.

**Applications :**
- Simuler des scénarios futurs ("on a 200 nouvelles RS qui s'installent")
- Augmenter les données d'entraînement (data augmentation)
- Tester des systèmes sans exposer de vraies données privées

---

### 6.2 Comment fonctionne le générateur de ce projet ?

L'approche choisie est **simple et pédagogique** (pas un réseau de neurones
ici, mais une méthode statistique). Elle se déroule en 3 étapes :

#### Étape 1 — Apprendre le profil demi-horaire moyen par type

Pour chaque type (RP=0 ou RS=1) et chaque créneau de 30 min (0 à 47 → minuit à 23h30),
on calcule la consommation moyenne sur tous les vrais clients de ce type :

```
profile_template[type=RP, créneau=0]  = mean(consommation 00h00 de tous les RP)
profile_template[type=RP, créneau=1]  = mean(consommation 00h30 de tous les RP)
...
profile_template[type=RP, créneau=34] = mean(consommation 17h00 de tous les RP)
→ c'est ici que le pic du soir commence (retour du travail)
...
profile_template[type=RP, créneau=47] = mean(consommation 23h30 de tous les RP)
```

Ce profil de 48 points représente la "journée type" d'une RP. Il montre
les deux pics classiques : le matin (réveil, douche, café) et le soir
(retour du travail, cuisson, télévision).

#### Étape 2 — Échantillonner l'énergie journalière

Au lieu d'inventer une énergie journalière totale de toutes pièces, on **tire
aléatoirement** une valeur depuis la distribution des vraies consommations
journalières historiques.

**Exemple :** Si les vrais RP consomment entre 5 et 35 kWh/jour, avec une
concentration autour de 12-20 kWh, on tire aléatoirement une valeur cohérente
avec cette distribution.

C'est du **resampling empirique** : on puise directement dans l'historique
réel pour générer des valeurs réalistes.

#### Étape 3 — Scaler le profil + ajouter du bruit

On multiplie le profil normalisé (somme = 1) par l'énergie journalière tirée,
puis on ajoute un léger **bruit gaussien** :

```python
courbe_finale = profil_normalisé × energy_du_jour + bruit_gaussien
```

Le bruit garantit que chaque journée générée est légèrement différente des
autres — sinon toutes les courbes seraient identiques, ce qui n'est pas réaliste.

---

### 6.3 Évaluation du générateur

On compare les statistiques des courbes générées aux courbes réelles :

| Segment | Réel (kWh/j) | Généré (kWh/j) | Biais |
|---------|-------------|----------------|-------|
| RP semaine | 16.11 | 17.40 | **+8%** ✅ acceptable |
| RP weekend | 17.30 | 21.15 | **+22%** ⚠️ sur-estimation |
| RS semaine | 12.54 | 12.05 | **-4%** ✅ excellent |
| RS weekend | 13.32 | 12.08 | **-9%** ✅ bon |

**Interprétation :**
Le générateur est très bon pour les RS (écart < 10%).
Il sur-estime un peu les RP le weekend (+22%). La raison : lors du resampling,
on ne fait pas de différence entre semaine et weekend. Une amélioration simple
serait de sampler séparément les jours de semaine et les weekends.

**Cohérence physique :**
Le profil demi-horaire moyen généré montre bien les deux pics attendus
(matin ~8h = créneau 16, soir ~19h = créneau 38), ce qui est physiquement
cohérent avec le comportement d'un ménage français.

---

## 🧩 PARTIE 7 — L'Architecture du code

---

### 7.1 Le fichier `config.py` — le panneau de contrôle

Ce fichier centralise tous les paramètres et chemins du projet.

**Avantage :** Si on veut changer un chemin ou un paramètre, on le change
une seule fois ici, pas dans chaque fichier.

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
# Remonte de 2 niveaux depuis config.py (src/rs_project/) → playground/
```

Toutes les autres constantes importantes :
- `POWER_TO_KWH_FACTOR = 0.0005` : facteur de conversion d'unités
- `RANDOM_STATE = 42` : graine aléatoire → résultats reproductibles
- `CHUNK_SIZE = 400_000` : nombre de lignes téléchargées par lot depuis l'API
- `LABEL_NAME_MAP = {0: "RP", 1: "RS"}` : correspondance numéro → nom

---

### 7.2 Le fichier `data.py` — l'ingestion des données

Ce module gère tout ce qui concerne le chargement et la préparation des données :

1. **Copie du fichier de labels** depuis `Downloads/` vers `data/raw/`
2. **Sélection équilibrée** : 60 RP + 60 RS depuis le CSV de labels
3. **Téléchargement** par lots depuis l'API Enedis (par paquets de 400 000 lignes
   car le fichier complet est trop grand pour être téléchargé d'un coup)
4. **Validation** : vérification que les colonnes attendues existent,
   que les valeurs ne sont pas toutes nulles, etc.

---

### 7.3 Le fichier `pipeline.py` — le chef d'orchestre

Ce fichier appelle tous les autres dans le bon ordre :

```
1. data.py → charger et préparer les données
2. features.py → calculer les 19 features
3. models.py → clustering KMeans
4. models.py → classification (3 modèles)
5. models.py → forecasting (3 modèles)
6. generation.py → entraîner le générateur
7. Sauvegarder tous les résultats dans data/processed/ et artifacts/
```

---

### 7.4 Le fichier `app.py` — le dashboard Streamlit

**Streamlit** est une bibliothèque Python qui transforme un script Python
en une application web interactive en très peu de lignes de code.

```python
st.set_page_config(...)    # Configure la page (titre, icône, layout)
st.title("...")             # Affiche un titre H1
st.dataframe(df)           # Affiche un tableau interactif
st.plotly_chart(fig)       # Affiche un graphique Plotly interactif
st.selectbox(...)          # Menu déroulant interactif
st.slider(...)             # Curseur pour choisir une valeur
```

La navigation entre les onglets est gérée par :
```python
page = st.sidebar.radio("Rubrique", ["Accueil", "Clustering", ...])
if page == "Clustering":
    # Afficher les graphiques du clustering
```

**Le cache `@st.cache_data`** : le décorateur `@st.cache_data` fait que
les données ne sont chargées qu'une seule fois, même si on navigue entre
les onglets. Sans ça, le CSV serait relu à chaque interaction.

---

## 🧩 PARTIE 8 — Analyse critique et pistes d'amélioration

---

### 8.1 Pourquoi le clustering F1=0.44 n'est pas un échec

Un F1 de 0.44 sur un problème de clustering non-supervisé difficile est
en réalité un résultat honnête, pour plusieurs raisons :

1. **Le clustering n'a jamais vu les vrais labels** : il n'a reçu que
   les 19 features, sans aucune indication sur ce qu'est une RS ou une RP.
   Le fait qu'il s'en approche à 64% d'accuracy est déjà remarquable.

2. **Les RS "atypiques" sont objectivement difficiles** : une RS visitée
   toutes les 3 semaines ressemble énormément à une RP fluctuante.
   Même un expert humain aurait du mal à les distinguer sur les seules courbes.

3. **KMeans est un algorithme simple** : il suppose des clusters sphériques
   et de taille similaire. La réalité est plus complexe.

**Ce qu'il faudrait pour aller plus loin :**

- **DBSCAN** (Density-Based Spatial Clustering) : identifie des clusters de
  forme quelconque et peut marquer les points aberrants comme "bruit".
- **GMM** (Gaussian Mixture Models) : suppose que les données viennent d'un
  mélange de gaussiennes, plus flexible que KMeans.
- **Features de Fourier** : la décomposition de Fourier d'une série temporelle
  extrait les composantes périodiques (hebdomadaire, annuelle). Une RS a une
  forte composante annuelle (vacances d'été + hiver), une RP a une forte
  composante hebdomadaire (semaine vs weekend).
- **PCA préalable** : réduire les 19 features en 5-6 composantes principales
  avant de clusterer. Cela réduit le bruit et améliore souvent les résultats.

---

### 8.2 Pourquoi la classification F1=0.636 est limitée par le clustering

**Le problème en cascade (label noise) :**

```
Clustering (F1=0.44)
        ↓ produit des pseudo-labels avec 36% d'erreurs
Classification (apprend depuis ces pseudo-labels)
        ↓ reproduce en partie les erreurs du clustering
F1 réel = 0.636 (limité)
```

Si on entraînait la classification directement sur les vrais labels Enedis
(les 120 labels connus), le F1 serait probablement bien meilleur.

**Solutions :**
- Utiliser les vrais labels comme données d'entraînement supervisé
- Utiliser la confiance du clustering (distance au centroïde) pour filtrer
  les exemples douteux et n'entraîner la classification que sur les cas "sûrs"

---

### 8.3 Ce qui est bien fait dans le projet

✅ **Équilibrage du jeu de test** → obligatoire et bien appliqué (60/60)
✅ **Comparaison à une baseline** → indispensable pour contextualiser les scores
✅ **Métriques multiples** → F1 + accuracy + RMSE + MAE, pas qu'un seul chiffre
✅ **Feature engineering métier** → les features reflètent une vraie compréhension du problème
✅ **Conversion d'unités justifiée** → le facteur 0.0005 est documenté et cohérent
✅ **Reproductibilité** → `random_state=42` partout
✅ **Dashboard interactif** → permet d'explorer les résultats par client
✅ **Pipeline modulaire** → chaque module a un rôle clair

---

### 8.4 Points clés à retenir pour la soutenance

Quand tu présentes ce projet, retiens ces 5 messages essentiels :

1. **"Les données demi-horaires contiennent une signature comportementale"**
   → Une RS a de longues périodes à zéro = c'est mesurable et exploitable.

2. **"Le feature engineering est at least aussi important que le choix de l'algorithme"**
   → `max_gap_len` est le feature #1 : c'est une connaissance métier, pas un accident.

3. **"Le clustering est un problème difficile par nature"**
   → Sans les vrais labels, un F1=0.44 reflète honnêtement la complexité du problème.

4. **"Le forecasting prouve la valeur ajoutée de l'IA"**
   → 35% de réduction d'erreur vs la baseline = résultat concret et mesurable.

5. **"La chaîne complète (données → features → modèle → dashboard) est fonctionnelle"**
   → Ce n'est pas qu'un notebook Jupyter : c'est un pipeline bout-en-bout déployable.
