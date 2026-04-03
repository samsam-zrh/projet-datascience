# 📖 Comprendre le projet RES2-6-9 — Explications pour débutant complet

> **Ce fichier t'explique TOUT le projet comme si tu n'avais jamais fait
> de programmation, de mathématiques ou d'intelligence artificielle.
> Lis-le tranquillement, du début à la fin.**

---

## 🌍 Le contexte : pourquoi ce projet existe ?

En France, le réseau électrique est géré par **Enedis**. Cette entreprise
sait exactement combien d'électricité chaque maison ou appartement consomme,
et à quelle heure.

Enedis a un problème concret : elle veut savoir si un compteur électrique
appartient à une **Résidence Principale (RP)** ou une **Résidence Secondaire (RS)**.

- Une **Résidence Principale** = là où quelqu'un vit vraiment tout le temps
  (son appartement à Paris, par exemple).
- Une **Résidence Secondaire** = une maison de vacances, un chalet qu'on
  n'utilise qu'en été ou en hiver.

**Pourquoi c'est important ?**
- Ça aide à mieux planifier le réseau électrique (si tout le monde débarque
  à la montagne en février, il faut prévoir plus d'électricité là-bas).
- Ça peut servir à proposer des tarifs adaptés, des aides énergétiques, etc.

**Le truc c'est que** : Enedis n'a pas toujours cette info dans ses fichiers.
Donc on va utiliser l'intelligence artificielle pour le deviner, rien qu'en
regardant comment la maison consomme l'électricité.

---

## ⚡ Les données : qu'est-ce qu'on a comme information ?

Le fichier de départ s'appelle `RES2-6-9`. Ce sont des données réelles
anonymisées d'Enedis.

**Ce qu'on sait sur chaque client :**
- Son identifiant (un numéro anonyme)
- Sa consommation électrique **toutes les 30 minutes**, pendant plusieurs mois

Imagine un tableau Excel avec des milliers de lignes. Chaque ligne dit :
> "Le client n°12345, à 14h30 le 15 mars, a consommé X watts."

**RES2-6-9, ça veut dire quoi ?**
- **RES** = Résidentiel (des particuliers, pas des entreprises)
- **2** = avec chauffage électrique
- **6-9 kVA** = abonnement entre 6 000 et 9 000 watts maximum
  (comme avoir un abonnement téléphone avec un forfait limité, mais pour l'électricité)

---

## 🔍 L'idée de base : comment on fait la différence ?

Voici l'intuition clé du projet :

**Une RP consomme de façon régulière toute l'année.**
Les gens se lèvent le matin, font du café, regardent la télé le soir…
Tous les jours, l'été comme l'hiver.

**Une RS consomme de façon irrégulière.**
La maison est vide pendant des semaines (→ consommation = presque zéro),
puis tout d'un coup les propriétaires débarquent pour les vacances
(→ consommation qui explose).

Donc si on regarde la courbe de consommation sur une année :
- RP → une ligne qui oscille mais reste présente tout le temps 📈
- RS → longues périodes à zéro, puis des pics 📉📈📉

Avec cette idée, on peut construire des indicateurs, et laisser une IA
repérer automatiquement qui est qui.

---

## 🗂️ La structure du projet (les dossiers)

Ton projet est rangé en plusieurs dossiers, comme des tiroirs :

```
playground/
│
├── app.py                  → L'interface visuelle (le dashboard)
├── requirements.txt        → La liste des outils Python nécessaires
├── README.md               → Le résumé du projet (en français technique)
│
├── scripts/
│   └── train_pipeline.py   → Le script qui fait tourner tout le travail
│                             d'apprentissage (à lancer une seule fois)
│
├── src/rs_project/         → Le "cerveau" : le vrai code intelligent
│   ├── config.py           → Les réglages et les chemins de fichiers
│   ├── data.py             → Comment charger et nettoyer les données
│   ├── features.py         → Comment créer les indicateurs utiles
│   ├── models.py           → Les modèles d'IA (clustering, classification, etc.)
│   ├── generation.py       → Le générateur de courbes inventées
│   └── pipeline.py         → Le chef d'orchestre qui appelle tout ça
│
├── data/
│   ├── raw/                → Les données brutes (telles qu'elles viennent)
│   └── processed/          → Les données après traitement (prêtes à utiliser)
│
└── artifacts/              → Les modèles sauvegardés + les résultats finaux
```

---

## 🧠 Les 4 grandes étapes du projet

Le projet est divisé en **4 grandes parties**, qu'on appelle des "briques".
Elles s'enchaînent logiquement.

---

### 🔵 Étape 1 : Le Clustering (= regroupement automatique)

**En langage humain :**
On donne à l'ordinateur les courbes de consommation de 120 clients.
On lui dit : "Trie-les en 2 groupes, selon leurs habitudes."
L'ordinateur ne sait pas ce que sont les RP ou RS — il regroupe juste
les clients qui se ressemblent.

C'est comme trier une boîte de bonbons sans lire les étiquettes :
tu peux très bien les séparer par couleur, par forme, par goût…

**Comment l'ordinateur fait le tri ?**
Avant de trier, on crée des "indicateurs" pour résumer le comportement de chaque client.
Par exemple :
- 🔢 **Taux de jours actifs** : sur 365 jours, combien de fois la consommation
  était non nulle ? (100 % = présent tous les jours → probablement RP)
- 📏 **Durée max d'inactivité** : combien de jours consécutifs sans électricité ?
  (60 jours de suite → absence longue → probablement RS)
- ☃️❄️ **Différence hiver/été** : consomme-t-on beaucoup plus en hiver ?
  (chauffage électrique = RP souvent)
- 📅 **Comportement semaine vs weekend** : y a-t-il une différence notable ?

L'ordinateur crée ensuite des "groupes" en cherchant quels clients se ressemblent
le plus sur ces indicateurs. On lui dit de faire **2 groupes** (groupe 0 = RP,
groupe 1 = RS).

**Les résultats obtenus :**
- ✅ Les 60 RP → toutes bien identifiées (100% de réussite !)
- ⚠️ Les 60 RS → seulement 17 bien identifiées (28% seulement…)
  43 RS ont été classées comme RP.

**Pourquoi c'est difficile pour les RS ?**
Certaines personnes vont très souvent dans leur résidence secondaire. La maison
n'est jamais vraiment "vide" très longtemps. Du coup l'ordinateur ne voit pas
bien la différence avec une RP.

---

### 🟢 Étape 2 : La Classification (= apprendre à reconnaître)

**En langage humain :**
Maintenant qu'on a des "étiquettes" (RP ou RS) grâce au clustering, on va
entraîner un modèle qui apprend les règles pour distinguer les deux types.

C'est comme entraîner un stagiaire : tu lui montres des centaines d'exemples
déjà annotés, et il apprend les règles tout seul. Ensuite, tu lui montres
de nouveaux clients et il dit "RP" ou "RS" sans que tu aies à lui dire.

**3 modèles sont testés et comparés :**

1. **Régression Logistique** → le plus simple. Il trouve une droite qui sépare
   les RP des RS dans l'espace des indicateurs. Simple mais efficace.

2. **Random Forest (forêt aléatoire)** → il crée plein de petits arbres de
   décision (genre : "si la durée d'absence > 30 jours ET consommation weekend
   faible → alors c'est une RS"). Chaque arbre vote, et on prend la majorité.

3. **MLP (réseau de neurones simple)** → inspiré du cerveau humain. Des
   "neurones" artificiels s'organisent en couches et apprennent des règles
   très complexes.

**Ce qu'on a appris :**
- La variable la PLUS importante pour reconnaître une RS :
  **`max_gap_len`** = la durée maximum d'absence (en jours).
  Si la maison est vide pendant très longtemps → RS probable.
- Ensuite : les pics de consommation (`p95_daily_kwh`), le taux de jours actifs,
  la différence hiver/été…

**Limitation importante :**
Les modèles apprennent depuis les étiquettes du clustering… qui se trompait
sur 43 RS. Donc les modèles apprennent aussi (en partie) des erreurs.
C'est un "problème en cascade" classique en data science.

---

### 🟡 Étape 3 : Le Forecasting (= prédire l'avenir)

**En langage humain :**
On veut prédire combien d'électricité un client va consommer demain,
en regardant ce qu'il a consommé ces dernières semaines.

C'est exactement comme Météo France : ils regardent les données des jours
passés pour prédire ce qui vient.

**Comment on fait les prédictions ?**
On utilise des "retards" (en anglais : lags). Par exemple :
- Lag 1 = consommation d'hier
- Lag 7 = consommation il y a exactement 7 jours (la semaine passée)
- Lag 14 = il y a exactement 14 jours

L'idée : si hier j'ai consommé beaucoup, je consommerai probablement aussi
beaucoup aujourd'hui. Et si la semaine passée on était un lundi de forte
consommation, ce lundi-ci le sera aussi probablement.

**3 approches testées :**

1. **Baseline saisonnière** → "demain = exactement comme il y a 7 jours".
   Pas d'IA, juste copier/coller. C'est le point de référence "bête mais
   honnête". RMSE = 4.87 (moins bon)

2. **Régression Linéaire** → une formule mathématique simple qui combine
   les lags et calendriers. RMSE = 3.19

3. **Random Forest** → le meilleur ! RMSE = 3.17 ✅

**C'est quoi le RMSE ?**
C'est "Root Mean Square Error" — l'erreur typique de ta prédiction.
Si le RMSE = 3.17 kWh, ça veut dire : en moyenne, ta prédiction se trompe
de 3.17 kWh par jour. Pour une consommation quotidienne de 10-16 kWh, c'est
une erreur d'environ 20-30%, ce qui est raisonnable.

**Visuellement :** Les courbes prédites suivent bien les courbes réelles.
Les modèles IA sont **35% plus précis** que la méthode "copier la semaine passée".

---

### 🟣 Étape 4 : La Génération (= inventer des données réalistes)

**En langage humain :**
On veut être capable d'*inventer* des courbes de consommation qui ressemblent
à de vraies courbes — sans que ce soient de vraies données de vrais clients.

À quoi ça sert ?
- Tester des systèmes sans utiliser de vraies données privées
- Créer des scénarios hypothétiques ("et si j'avais 1000 RS de plus ?")
- Évaluer si on a bien compris le comportement des clients

**Comment ça marche ?**
1. On calcule un **profil type** pour les RP et pour les RS :
   la courbe demi-horaire moyenne (de minuit à minuit, en 48 créneaux de 30 min).
2. On tire aléatoirement une **quantité d'énergie** du jour (selon l'historique réel)
3. On applique une légère **variation aléatoire** pour que chaque courbe générée
   soit un peu différente (sinon toutes les courbes seraient identiques)

**Résultats :**
- Les courbes générées ressemblent vraiment à de vraies courbes (deux pics :
  le matin et le soir — comme dans la vraie vie !)
- Les chiffres sont proches du réel : RP → ~17 kWh/j généré vs 16 kWh/j réel ✅
- Légère sur-estimation le weekend pour les RP (+22%) → piste d'amélioration

---

## 🖥️ Le Dashboard (l'interface visuelle)

Le fichier `app.py` crée un site web local avec **Streamlit**.
Il a 5 onglets :

| Onglet | Ce qu'il montre |
|--------|-----------------|
| 🏠 Accueil | Résumé du projet : nb clients, F1 global, meilleur RMSE |
| 📊 Clustering | Graphique PCA, score de silhouette, matrice de confusion |
| 🏷️ Classification | Tableau des modèles, variables importantes |
| 📈 Forecasting | Métriques, courbes réel vs prédit pour chaque client |
| 🎲 Generation | Génère des courbes synthétiques à la demande |

Pour lancer le dashboard :
```powershell
streamlit run app.py
```
Puis ouvre http://localhost:8501 dans ton navigateur.

---

## 📦 Les bibliothèques utilisées (les outils)

Dans `requirements.txt`, tu vois les outils installés :

| Outil | Rôle |
|-------|------|
| **pandas** | Manipuler les tableaux de données (comme Excel, mais en Python) |
| **numpy** | Calculs mathématiques rapides |
| **scikit-learn** | Les algorithmes d'IA (KMeans, Random Forest, etc.) |
| **plotly** | Créer des graphiques interactifs |
| **streamlit** | Créer le site web du dashboard |
| **joblib** | Sauvegarder et recharger les modèles entraînés |
| **requests** | Télécharger des données depuis internet |

---

## 🚦 Comment faire tourner le projet (étape par étape)

### Étape 1 — Installer les outils
```powershell
cd C:\Users\zerah\Documents\playground
python -m pip install -r requirements.txt
```

### Étape 2 — Entraîner les modèles
```powershell
python scripts/train_pipeline.py
```
Ce script :
1. Copie le fichier de labels depuis ton dossier Téléchargements
2. Télécharge les données Enedis depuis internet
3. Construit les indicateurs (features)
4. Entraîne les modèles
5. Sauvegarde les résultats dans `data/processed/` et `artifacts/`

### Étape 3 — Lancer le dashboard
```powershell
streamlit run app.py
```
Puis va sur http://localhost:8501

---

## 📊 Résumé des résultats (en langage simple)

| Partie | Score | C'est bien ? |
|--------|-------|--------------|
| Clustering | F1 = 0.44 | Moyen — normal pour un premier essai |
| Classification | F1 ≈ 0.64 | Correct — ledit de progresser |
| Forecasting (RMSE) | 3.17 kWh | ✅ Très bien — 35% mieux que la baseline |
| Génération (écart réel) | ~8% | ✅ Très bien — curves crédibles |

---

## 💡 Ce qu'on pourrait améliorer (pistes)

1. **Clustering** → Ajouter plus d'indicateurs : la décomposition de Fourier
   (analyser les rythmes hebdomadaires/annuels), la PCA (réduire la complexité).
   Objectif : monter le F1 à 0.6+

2. **Classification** → Utiliser les vrais labels de référence (fournis dans
   le CSV `RES2-6-9-labels.csv`) pour entraîner directement, sans passer par
   le clustering.

3. **Génération** → Corriger la sur-estimation du weekend pour les RP.

4. **Dashboard** → Meilleur design, plus de graphiques interactifs.
