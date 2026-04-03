# Script oral ultra détaillé par slide

Ce document est une version beaucoup plus poussée du texte d'oral.  
L'objectif est de t'aider à expliquer :

- ce qu'on voit sur chaque slide
- comment lire chaque graphique
- à quoi correspondent les valeurs affichées
- ce que ces valeurs impliquent
- quel message il faut faire passer au jury

Je reprends les 11 slides de la présentation finale :
[RES2-6-9_soutenance_fr_finale.pptx](C:/Users/zerah/Documents/Playground/artifacts/presentation/RES2-6-9_soutenance_fr_finale.pptx)

## Slide 1 - Introduction : problématique, réponse courte et résultats globaux

### Ce qu'on voit

Cette slide ouvre le projet. Elle contient :

- le titre du sujet : détecter les résidences secondaires à partir des courbes de charge
- la question centrale du projet
- un encadré "Réponse courte"
- quatre blocs de résultats chiffrés
- un rappel du sous-jeu équilibré : 72 RP et 72 RS

### Ce qu'il faut dire

Sur cette première slide, je pose immédiatement la question métier du projet. L'idée est de savoir si l'on peut distinguer une résidence principale, notée RP, d'une résidence secondaire, notée RS, en utilisant uniquement les courbes de consommation électrique. Autrement dit, on n'observe pas directement les occupants, on n'a pas d'information déclarative, et on cherche à retrouver le mode d'occupation uniquement à partir du signal énergétique.

Le bloc de droite donne déjà la réponse générale du projet : oui, c'est possible, et le meilleur signal vient de l'intermittence. Le mot intermittence est fondamental. Ici, il désigne le fait qu'une résidence secondaire présente souvent des séquences d'absence plus longues, donc des périodes où la consommation est faible, discontinue ou concentrée sur certains épisodes. À l'inverse, une résidence principale a généralement une occupation plus régulière, ce qui crée un signal plus continu dans le temps.

### Lecture détaillée des valeurs affichées

Le premier bloc en bas à gauche affiche **F1 clustering = 0,904**.  
Ce nombre signifie que la méthode non supervisée arrive déjà à retrouver la structure RP/RS avec une très bonne qualité. Le F1-score combine précision et rappel. Ici, un F1 à 0,904 veut dire que le clustering ne donne pas juste une séparation "plausible" ; il est déjà très proche de la vérité de référence.

Le deuxième bloc affiche **Classification = MLP** avec **F1 = 0,941**.  
Cela signifie qu'une fois les pseudo-labels issus du clustering construits, on peut entraîner un classifieur supervisé qui fait encore mieux lorsqu'on le compare aux vrais labels. Le meilleur modèle retenu est un MLP, c'est-à-dire un petit réseau de neurones multicouche.

Le troisième bloc affiche **Forecasting = Boosting hist.** avec **RMSE = 3,211**.  
Le RMSE est une erreur quadratique moyenne en racine carrée. Ici, elle est exprimée en kWh par jour. Cela signifie que pour la prévision quotidienne, l'erreur typique du meilleur modèle est d'environ 3,2 kWh.

Le quatrième bloc affiche **Génération = 0,00079**.  
Ce nombre correspond à un écart moyen de profil, donc à une mesure de cohérence entre les profils synthétiques générés et les profils moyens réels. Plus ce nombre est petit, plus la forme générée reste proche de la forme observée. Ici, il est très faible, ce qui est bon signe.

Enfin, le bloc **72 RP / 72 RS** rappelle que tout le projet est évalué sur un sous-jeu équilibré. C'est essentiel pour éviter des métriques artificiellement gonflées par la classe majoritaire.

### Ce que ça implique

Cette slide dit en réalité quatre choses fortes d'un coup :

1. Le problème est faisable.
2. Le signal discriminant principal est comportemental, et pas seulement énergétique.
3. Le clustering seul fonctionne déjà très bien.
4. Les trois briques demandées par le sujet, classification, forecasting et génération, sont toutes réalisées et quantitativement défendables.

### Transition orale conseillée

"Maintenant que j'ai annoncé le message principal et les résultats globaux, je vais montrer sur quelles données je travaille et pourquoi j'ai fait très attention au protocole d'évaluation."

## Slide 2 - Jeu de données et protocole d'évaluation

### Ce qu'on voit

La slide contient :

- un bloc "But du projet"
- un bloc "Contraintes"
- un graphique de répartition des classes
- un encadré méthodologique sur l'équilibrage

### Ce qu'il faut dire

Cette slide sert à poser le cadre expérimental. Le jeu utilisé est le jeu **RES2-6-9** d'Enedis. "RES" signifie résidentiel. "RES2" correspond à des clients résidentiels avec chauffage électrique. "6-9 kVA" signifie que la puissance souscrite est comprise entre 6 et 9 kVA, ce qui donne un cadre technique relativement homogène.

Le but du projet n'est pas juste de faire un clustering pour séparer RP et RS. Je construis une chaîne complète, avec la détection non supervisée, la classification supervisée, la prévision de consommation quotidienne et la génération de courbes synthétiques.

### Lecture détaillée des chiffres et des contraintes

Dans les artefacts du projet, on travaille au final sur :

- **144 clients**
- **52 416 lignes quotidiennes**

Ce total correspond à 144 clients suivis sur environ une année de jours observés.

Le bloc "Contraintes" rappelle trois points clés.

Premier point : les données d'origine sont au **pas de 30 minutes**. Une journée contient donc **48 pas**.

Deuxième point : les données d'origine sont exprimées comme une puissance moyenne sur 30 minutes. Pour passer en énergie, on multiplie par 0,5 heure. Dans le code, la conversion utilisée est `0.5 / 1000.0`, ce qui permet d'exprimer proprement l'énergie journalière en kWh.

Troisième point : le jeu de labels fourni est **déséquilibré**. Il y a plus de RP que de RS. Si on évaluait directement les modèles sur ce jeu brut, on risquerait de surestimer les performances.

### Lecture du graphique de répartition

Le graphique de droite montre visuellement l'équilibrage retenu. On ne garde pas toutes les observations labellisées disponibles. On sélectionne volontairement un sous-ensemble où l'on a :

- **72 RP**
- **72 RS**

Ce choix permet d'avoir une balanced accuracy vraiment interprétable, un F1-score plus honnête et une comparaison plus juste entre les deux types de clients.

### Ce que ça implique

L'implication est importante : si un modèle fait une bonne performance ici, on peut davantage lui faire confiance, car il ne profite pas simplement d'un déséquilibre de classes. À l'oral, tu peux insister sur le fait que c'est un point de sérieux méthodologique.

### Transition orale conseillée

"Une fois le cadre de données posé, la question suivante est : comment passe-t-on d'une courbe brute à un signal utile pour distinguer RP et RS ? C'est ce que je montre avec le pipeline."

## Slide 3 - Pipeline du projet

### Ce qu'on voit

La slide montre quatre grands blocs :

- Agrégation
- Signal d'activité
- Intermittence
- Modélisation

et un bandeau de synthèse en bas.

### Ce qu'il faut dire

Cette slide résume toute la chaîne de transformation des données. Le message est le suivant : je ne donne jamais directement les courbes brutes à un algorithme en espérant qu'il trouve tout seul une structure. Je construis progressivement une représentation plus exploitable.

### Bloc 1 - Agrégation

Le premier bloc dit : **courbes demi-horaires vers énergie quotidienne**.

Cela signifie que je pars des 48 pas de 30 minutes par jour et que je construis des variables journalières, notamment l'énergie totale consommée par jour. Cette étape réduit le bruit et rend la lecture comportementale plus simple.

### Bloc 2 - Signal d'activité

Le deuxième bloc dit : **jours actifs / inactifs avec seuil adaptatif**.

Dans le code, pour chaque client, je calcule un seuil basé sur le **quantile 20 %** des jours de consommation positive. Ensuite, je marque un jour comme actif si sa consommation journalière est supérieure ou égale à ce seuil. Ce choix est intéressant parce qu'il est adapté à chaque client et qu'il ne dépend pas d'un seuil arbitraire unique.

### Bloc 3 - Intermittence

Le troisième bloc dit : **runs, gaps, activité moyenne, absences longues**.

Une fois qu'on a transformé la courbe en suite de jours actifs ou non, on peut calculer :

- le nombre de séquences d'activité, `n_runs`
- la longueur moyenne des séquences d'activité, `mean_run_len`
- la longueur maximale, `max_run_len`
- la longueur moyenne des séquences d'absence, `mean_gap_len`
- la longueur maximale des absences, `max_gap_len`

C'est probablement la partie la plus importante du projet, parce qu'elle capture directement le mode d'occupation.

### Bloc 4 - Modélisation

Le dernier bloc dit : **clustering, classification, forecasting et génération**.

Cela signifie que les variables construites servent ensuite à quatre tâches différentes. Le même travail de structuration du signal alimente donc tout le projet.

### Lecture du bandeau du bas

Le message du bandeau est important : le clustering ne doit pas utiliser trop de variables. Si on injecte trop de descripteurs, on risque de perdre en interprétabilité et de capter du bruit. Ici, la stratégie retenue est volontairement sobre : pour le clustering, on privilégie des variables très lisibles liées à l'intermittence.

### Ce que ça implique

Cette slide montre que la qualité du projet vient d'abord du feature engineering. Le message fort à faire passer est que le succès ne vient pas seulement du modèle, mais surtout d'une bonne représentation du comportement résidentiel.

### Transition orale conseillée

"Je vais maintenant détailler précisément quelles variables sont construites à partir des courbes et pourquoi elles ont du sens métier."

## Slide 4 - Variables créées à partir des courbes

### Ce qu'on voit

La slide présente quatre familles de variables :

- Énergie et activité
- Gaps d'absence
- Runs d'occupation
- Fréquence lente

avec un bandeau de synthèse en bas.

### Ce qu'il faut dire

Cette slide sert à expliquer que je ne travaille pas directement sur la courbe brute. Je transforme la courbe en indicateurs résumés, ce qui permet de relier beaucoup plus facilement les résultats à un comportement réel d'occupation.

### Bloc 1 - Énergie et activité

On trouve ici :

- `énergie journalière`
- `jours actifs / inactifs`
- `active_day_rate`

`active_day_rate` correspond au taux de jours actifs. Si un client a 364 jours observés et 280 jours actifs, alors son `active_day_rate` vaut environ 280 / 364 = 0,77. Ce type de variable répond à une question simple : est-ce que le logement est utilisé souvent ou non ?

### Bloc 2 - Gaps d'absence

On trouve :

- `mean_gap_len`
- `max_gap_len`
- `n_gaps`

`mean_gap_len` mesure la durée moyenne d'une séquence d'absence. `max_gap_len` mesure la plus longue absence observée.

Exemple d'interprétation :

- un `max_gap_len` élevé suggère une longue période sans occupation
- un `mean_gap_len` élevé suggère que les absences ne sont pas seulement rares, mais structurelles

C'est exactement ce qu'on attend davantage d'une résidence secondaire.

### Bloc 3 - Runs d'occupation

On trouve :

- `mean_run_len`
- `max_run_len`
- `n_runs`

Un "run" est une séquence de jours actifs consécutifs. Ces variables permettent de distinguer :

- un logement souvent occupé mais par épisodes courts
- un logement occupé moins souvent, mais par blocs longs

Pour une RS, on peut avoir moins de runs au total, mais des runs plus longs, par exemple pendant les vacances ou certains week-ends prolongés.

### Bloc 4 - Fréquence lente

On trouve :

- `fft_lowfreq_ratio`
- `cycles lents`
- `saisonnalité d'usage`

Ici, on ajoute une lecture fréquentielle du signal. Dans le code, on calcule plusieurs descripteurs FFT :

- `fft_weekly_ratio`
- `fft_monthly_ratio`
- `fft_lowfreq_ratio`
- `spectral_entropy`

`fft_lowfreq_ratio` mesure la part de l'énergie spectrale portée par les basses fréquences, donc par les variations lentes dans le temps. Une valeur plus élevée signifie que le comportement du client change sur des échelles temporelles plus longues, ce qui peut être cohérent avec une occupation plus intermittente et plus saisonnière.

### Lecture du bandeau du bas

Le texte dit : on transforme une courbe brute en des indicateurs simples, stables et interprétables du mode d'occupation.

Cette phrase résume toute la philosophie du projet. Ce qu'il faut faire comprendre, c'est que l'IA ici n'est pas une boîte noire plaquée sur des courbes. On fait d'abord un vrai travail de traduction métier du signal.

### Ce que ça implique

Cette slide justifie pourquoi les résultats obtenus ensuite peuvent être expliqués. On ne se contente pas de dire "le modèle a trouvé un motif". On peut dire quel motif, dans quelle variable, et avec quelle interprétation comportementale.

### Transition orale conseillée

"Maintenant que les variables sont définies, je peux montrer pourquoi elles permettent réellement de séparer les deux types de logements."

## Slide 5 - Pourquoi le clustering fonctionne

### Ce qu'on voit

La slide contient :

- un graphe de silhouette
- une projection PCA
- une liste des variables retenues pour le clustering
- un texte d'interprétation en bas

### Lecture détaillée du graphe de silhouette

Le graphe de gauche compare la qualité de séparation des clusters pour différentes valeurs de `k`.

Les scores exacts sont :

- `k = 2` -> **0,436**
- `k = 3` -> **0,494**
- `k = 4` -> **0,497**
- `k = 5` -> **0,473**
- `k = 6` -> **0,481**
- `k = 7` -> **0,373**
- `k = 8` -> **0,391**

Une lecture importante ici est la suivante :

- d'un point de vue purement géométrique, `k = 3` ou `k = 4` donnent des scores un peu plus élevés
- pourtant, on choisit **k = 2**

Pourquoi ? Parce que le sujet métier cherche explicitement une séparation binaire entre RP et RS. Autrement dit, on préfère un découpage un peu moins "optimal" au sens de la silhouette, mais beaucoup plus cohérent avec l'objectif réel du projet.

À l'oral, c'est un très bon point de maturité à souligner : on n'optimise pas aveuglément une métrique interne, on choisit la solution la plus pertinente pour l'usage final.

### Lecture détaillée du graphe PCA

Le graphe du centre projette les clients dans le plan formé par les deux premières composantes principales.

Ce qu'il faut expliquer :

- la PCA ne sert pas à classer
- elle sert à visualiser
- chaque point représente un client
- la position dépend d'une combinaison linéaire des variables

Ce que le graphe montre, c'est qu'il existe une structure du nuage de points. Les deux groupes ne sont pas parfaitement séparés, ce qui serait suspect, mais ils ne sont pas non plus totalement entremêlés. On voit donc qu'il y a bien une information exploitable.

Les zones de chevauchement sont également importantes à commenter : ce sont précisément elles qui expliquent les futures erreurs du clustering, notamment certaines RS atypiques qui ressemblent à des RP faiblement occupées.

### Lecture de la liste des variables retenues

Pour le clustering, on retient :

- `mean_gap_len`
- `max_gap_len`
- `active_day_rate`
- `mean_run_len`
- `n_runs`

Pourquoi ce choix est bon ?

- `mean_gap_len` et `max_gap_len` capturent les absences
- `active_day_rate` mesure la fréquence d'occupation
- `mean_run_len` et `n_runs` décrivent la structure des séquences de présence

Ce sont donc cinq variables très lisibles, toutes reliées à l'occupation réelle du logement.

### Ce que ça implique

Le clustering fonctionne parce que les RP et les RS n'ont pas seulement des niveaux de consommation différents. Elles ont surtout des rythmes d'occupation différents. Le message clé à donner est : la séparation ne vient pas d'une simple différence de volume, elle vient d'une différence de temporalité de l'usage.

### Transition orale conseillée

"Je viens de montrer pourquoi les deux groupes sont séparables. Je peux maintenant quantifier cette séparation avec la matrice de confusion et les métriques du clustering."

## Slide 6 - Résultats du clustering

### Ce qu'on voit

La slide contient :

- la matrice de confusion du clustering
- cinq métriques principales
- un petit encadré d'interprétation
- une phrase de synthèse en bas

### Lecture détaillée de la matrice de confusion

La matrice de confusion compare les labels de référence aux labels prédits par le clustering.

Les valeurs exactes sont :

- **70 RP bien classées comme RP**
- **2 RP mal classées comme RS**
- **11 RS mal classées comme RP**
- **61 RS bien classées comme RS**

En lecture ligne par ligne :

- sur les 72 RP réelles, 70 sont retrouvées correctement
- sur les 72 RS réelles, 61 sont retrouvées correctement

### Comment on retrouve les métriques affichées

L'accuracy vaut :

- `(70 + 61) / 144 = 131 / 144 = 0,9097`
- soit **0,910**

La balanced accuracy vaut aussi **0,910**, ce qui est normal ici car le jeu est équilibré.

La précision RS vaut :

- `61 / (61 + 2) = 61 / 63 = 0,968`

Cela signifie que lorsqu'on prédit "RS", on a très peu de faux positifs. Le cluster RS est donc très propre.

Le rappel RS vaut :

- `61 / (61 + 11) = 61 / 72 = 0,847`

Cela signifie qu'on retrouve environ **84,7 %** des RS, mais qu'on en manque encore une partie.

Le F1-score vaut **0,904**. Il résume le compromis entre une très forte précision RS et un rappel RS bon mais encore perfectible.

### Interprétation fine des erreurs

Le clustering est légèrement conservateur sur la classe RS.

On le voit aussi dans la taille des clusters prédits :

- cluster prédit RP : **81 clients**
- cluster prédit RS : **63 clients**

Comme la vérité contient 72 RP et 72 RS, cela signifie que le clustering a tendance à ranger certaines RS dans le groupe RP. Autrement dit :

- il préfère éviter de déclarer RS trop facilement
- ce qui augmente la précision
- mais réduit le rappel

### Lecture métier à partir des profils moyens de cluster

Les profils moyens des deux clusters aident à comprendre pourquoi.

Pour le cluster RP :

- `active_day_rate = 0,7912`
- `n_runs = 21,716`
- `mean_run_len = 14,37`
- `mean_gap_len = 3,94`
- `max_gap_len = 21,12`
- `mean_daily_kwh = 15,89`
- `cv_daily_kwh = 0,701`

Pour le cluster RS :

- `active_day_rate = 0,7350`
- `n_runs = 9,984`
- `mean_run_len = 36,74`
- `mean_gap_len = 12,71`
- `max_gap_len = 59,13`
- `mean_daily_kwh = 13,21`
- `cv_daily_kwh = 0,834`

Ces chiffres sont très parlants :

- les RP ont plus de runs, donc plus de séquences d'activité
- les RS ont moins de runs, mais des runs plus longs
- les RS ont surtout des gaps beaucoup plus longs
- les RS sont aussi plus variables, comme le montre un coefficient de variation plus élevé

### Ce que ça implique

Ce clustering est déjà suffisamment bon pour servir de base au reste du projet. Il n'est pas parfait, mais il retrouve très bien la logique métier attendue :

- RP = usage plus fréquent, plus fragmenté, plus continu
- RS = usage plus intermittent, plus structuré en longues présences et longues absences

### Transition orale conseillée

"À partir de ces pseudo-labels, j'ai ensuite entraîné des modèles supervisés pour voir si l'on pouvait encore améliorer la reconnaissance du type de logement."

## Slide 7 - Classification supervisée

### Ce qu'on voit

La slide contient :

- un bar chart des F1-scores
- une matrice de confusion du meilleur modèle
- un bloc de lecture sur le meilleur modèle et les variables utiles
- une phrase de synthèse en bas

### Lecture détaillée du bar chart

Le graphique de gauche compare les modèles sur le **F1-score par rapport à la référence**.

Les valeurs exactes sont :

- **MLP : 0,941**
- **Extra Trees : 0,914**
- **Random Forest : 0,909**
- **Logistic Regression : 0,882**

Le modèle retenu est donc le **MLP**.

À l'oral, il faut bien expliquer ce que cela veut dire :

- la régression logistique, qui est un modèle simple et linéaire, marche déjà correctement
- les modèles d'arbres marchent mieux
- le MLP est le meilleur pour retrouver les vrais labels

Cela suggère que la frontière entre RP et RS n'est pas totalement linéaire et qu'un modèle plus souple capte mieux la structure réelle.

### Nuance très intéressante à dire à l'oral

Dans les métriques internes, si on compare les modèles aux pseudo-labels du clustering et non aux vrais labels, Extra Trees fait encore mieux.

Par exemple :

- Extra Trees a un **target F1 = 1,000**
- Logistic Regression a un **target F1 = 0,970**
- Random Forest a un **target F1 = 0,938**
- MLP a un **target F1 = 0,848**

Mais lorsqu'on les compare aux vrais labels de référence, c'est le MLP qui devient meilleur.

Cela veut dire une chose très intéressante :

- certains modèles apprennent très bien à imiter le clustering
- mais le MLP généralise mieux vers la vérité réelle

C'est un très bon point d'analyse à faire devant un jury.

### Lecture détaillée de la matrice de confusion

Le meilleur modèle, le MLP, donne sur le jeu de test équilibré :

- **18 RP bien classées**
- **0 RP mal classée en RS**
- **2 RS mal classées en RP**
- **16 RS bien classées**

Le jeu de test contient :

- **36 clients**
- soit **18 RP et 18 RS**

### Comment on retrouve les métriques

L'accuracy vaut :

- `(18 + 16) / 36 = 34 / 36 = 0,944`

La précision RS vaut :

- `16 / (16 + 0) = 1,000`

Cela signifie qu'à chaque fois que le modèle annonce "RS", il ne commet ici aucun faux positif.

Le rappel RS vaut :

- `16 / (16 + 2) = 0,889`

Le F1 vaut :

- `2 x (1,000 x 0,889) / (1,000 + 0,889) = 0,941`

### Lecture du bloc de droite

Le bloc de droite rappelle :

- le meilleur modèle : **MLP**
- le F1 vs référence : **0,941**
- les variables utiles :
  - `n_runs`
  - `max_gap_len`
  - `mean_gap_len`
  - `mean_run_len`
  - `fft_lowfreq_ratio`

Ces variables montrent que même si le modèle est supervisé et plus complexe, la logique métier reste la même :

- nombre de séquences d'occupation
- longueur des absences
- longueur des périodes actives
- structure lente du signal

### Ce que ça implique

Cette slide montre qu'on peut transformer une intuition non supervisée en un modèle de prédiction opérationnel. Le MLP ne fait pas juste mieux numériquement. Il confirme aussi que les variables construites au départ portent réellement l'information utile.

### Transition orale conseillée

"Une fois la détection du type de client traitée, je me suis intéressé à une autre tâche du sujet : prévoir la consommation future quotidienne."

## Slide 8 - Forecasting quotidien

### Ce qu'on voit

La slide contient :

- un bar chart des RMSE
- un exemple de prévision sur une série temporelle réelle
- deux cartes de synthèse
- un texte d'interprétation en bas

### Lecture détaillée du bar chart RMSE

Les valeurs exactes du graphique sont :

- **HistGradientBoosting : 3,211**
- **Extra Trees : 3,218**
- **Random Forest : 3,258**
- **Linear Regression : 3,286**
- **Seasonal Naive : 5,035**

Le meilleur modèle est donc **HistGradientBoosting**.

Ce qu'il faut bien expliquer :

- les quatre modèles apprenants sont assez proches
- mais ils sont tous nettement meilleurs que la baseline naïve saisonnière

La baseline "Seasonal Naive" correspond ici à une prédiction basée sur `lag_7`, c'est-à-dire la consommation observée sept jours plus tôt.

### Ce que l'écart avec la baseline implique

Le gain par rapport à la baseline est très important.

Pour le RMSE :

- baseline : **5,035**
- meilleur modèle : **3,211**

L'amélioration relative est d'environ :

- `(5,035 - 3,211) / 5,035 ≈ 36 %`

Cela veut dire que le modèle fait bien plus que répéter un motif hebdomadaire. Il apprend réellement une dynamique utile.

### Nuance sur le MAE

Si on regarde aussi le MAE, qui n'est pas affiché sur la slide mais fait partie des résultats :

- HistGradientBoosting : **2,108**
- Extra Trees : **2,107**
- Random Forest : **2,127**
- Linear Regression : **2,296**
- Seasonal Naive : **3,421**

On remarque une nuance intéressante :

- Extra Trees a un MAE très légèrement meilleur
- mais HistGradientBoosting a le meilleur RMSE

Comme le RMSE pénalise davantage les grosses erreurs, cela signifie que HistGradientBoosting gère un peu mieux les écarts importants.

### Lecture de l'exemple de forecast

Le grand graphique de droite montre un exemple concret pour un client. On y voit :

- la courbe réelle
- la prédiction du modèle retenu
- la baseline saisonnière

Ce qu'il faut expliquer, ce n'est pas seulement que les courbes sont proches, mais où elles sont proches :

- sur plusieurs variations intermédiaires
- sur certains pics et replis
- sur la tendance globale du segment

La baseline, elle, suit moins bien les changements récents et tend davantage à répéter mécaniquement un motif précédent.

### Lecture des cartes en bas

La première carte rappelle :

- le meilleur modèle : **Boosting hist.**

La deuxième carte rappelle :

- le **RMSE = 3,211 kWh**

Le texte de droite explique pourquoi le forecasting fonctionne :

- grâce aux variables de retard `lag_1`, `lag_2`, `lag_3`, `lag_7`, `lag_14`, `lag_21`, `lag_28`
- grâce aux moyennes glissantes `rolling_mean_3`, `rolling_mean_7`, `rolling_mean_14`, `rolling_mean_28`
- grâce à l'information calendaire cyclique : jour de semaine, mois, jour de l'année encodés en sinus/cosinus
- grâce à quelques variables statiques client : `cluster_label`, `mean_daily_kwh_customer`, `cv_daily_kwh_customer`, `active_day_rate_customer`, `mean_gap_len_customer`, `max_gap_len_customer`

### Détail utile à dire si on te pose une question

Le split est **temporel** et non aléatoire.

Le cutoff de séparation train/test est :

- **2024-08-23**

et le test contient :

- **9 648 lignes quotidiennes**

Autrement dit, on respecte bien une logique réaliste de prévision vers le futur.

### Détail par type de client

Toujours pour HistGradientBoosting :

- **RP : RMSE = 3,168 ; MAE = 2,216**
- **RS : RMSE = 3,254 ; MAE = 1,999**

On peut en déduire que :

- les RS ont une erreur quadratique un peu plus forte, donc quelques erreurs plus marquées
- mais un MAE plus faible, ce qui suggère qu'en moyenne les erreurs absolues restent contenues

Cela est cohérent avec des RS plus irrégulières, donc parfois plus difficiles à prévoir.

### Ce que ça implique

Cette slide montre que le projet ne sert pas seulement à détecter un type de logement. Les mêmes informations comportementales peuvent aussi aider à la prévision énergétique, ce qui donne une vraie valeur applicative au pipeline.

### Transition orale conseillée

"La dernière brique demandée par le sujet est la génération de courbes. Je vais montrer comment j'ai construit un générateur simple, conditionnel et cohérent."

## Slide 9 - Génération conditionnelle

### Ce qu'on voit

La slide contient :

- un panneau graphique avec de l'énergie synthétique sur 14 jours
- un profil demi-horaire moyen
- un bloc "Principe"
- un indicateur `Profile RMSE`
- un bloc d'objectif
- une phrase de synthèse

### Ce qu'il faut dire

L'idée de cette brique n'est pas de construire un générateur ultra-complexe comme un modèle génératif profond. L'objectif est de produire des courbes synthétiques plausibles, conditionnées par :

- le type de client
- la saison
- le fait que l'on soit en semaine ou en week-end

### Comment fonctionne le générateur

Le principe est en trois étapes :

1. On tire une énergie journalière plausible à partir de la distribution observée pour une combinaison donnée de type, saison et week-end.
2. On récupère un profil demi-horaire moyen correspondant à cette même combinaison.
3. On ajoute un peu de bruit contrôlé sur les parts demi-horaires, puis on reconstruit les 48 pas de la journée.

Autrement dit, on ne génère pas au hasard. On génère à partir de gabarits réels appris sur les données.

### Lecture du panneau de gauche

Le premier sous-graphe montre une énergie synthétique sur 14 jours. Ce qu'il faut expliquer, c'est que la séquence n'est pas constante :

- les journées n'ont pas toutes le même niveau
- les amplitudes restent réalistes
- on conserve de la variabilité d'un jour à l'autre

Le second sous-graphe montre le profil demi-horaire moyen. Il représente la manière dont l'énergie d'une journée est répartie sur les 48 créneaux de 30 minutes. Cela permet de vérifier que le générateur ne se contente pas de bien reproduire un total journalier, mais aussi une forme intra-journalière cohérente.

### Lecture de l'indicateur `Profile RMSE`

La slide affiche :

- **Profile RMSE = 0,00079**

Ce nombre correspond à la moyenne des erreurs de forme entre le profil synthétique moyen généré et le profil moyen observé, après normalisation.

C'est une valeur très faible, ce qui indique que :

- la forme moyenne reconstruite est très proche du profil de référence
- le générateur respecte bien la structure demi-horaire

### Détail très utile à dire avec les résultats chiffrés

Le détail par type, saison et week-end confirme cette cohérence.

Quelques exemples :

Pour les **RP en hiver hors week-end** :

- moyenne réelle : **26,07 kWh/j**
- moyenne synthétique : **26,23 kWh/j**
- écart-type réel : **14,43**
- écart-type synthétique : **18,01**
- `profile_rmse = 0,000537`

Pour les **RP en été hors week-end** :

- moyenne réelle : **10,07**
- moyenne synthétique : **10,54**
- `profile_rmse = 0,000745`

Pour les **RP en hiver week-end** :

- moyenne réelle : **28,43**
- moyenne synthétique : **29,96**
- `profile_rmse = 0,000425`

Pour les **RS en milieu de saison hors week-end** :

- moyenne réelle : **12,27**
- moyenne synthétique : **14,75**
- `profile_rmse = 0,000718`

Pour les **RS en hiver hors week-end** :

- moyenne réelle : **16,22**
- moyenne synthétique : **12,36**
- `profile_rmse = 0,000956`

Pour les **RS en milieu de saison week-end** :

- moyenne réelle : **12,92**
- moyenne synthétique : **10,32**
- `profile_rmse = 0,001152`

La plage des erreurs de profil va donc d'environ :

- **0,000425** au meilleur cas
- à **0,001152** au cas le moins bon

Ce sont malgré tout des valeurs très faibles.

### Comment interpréter ces chiffres

Ils montrent que :

- la forme du profil est globalement très bien reproduite
- le niveau énergétique est un peu plus difficile à caler exactement dans certains segments, surtout pour les RS

Ce n'est pas surprenant, car les RS sont plus irrégulières et plus sensibles à des usages ponctuels.

### Lecture du bloc "Objectif"

Le bloc dit : produire des profils cohérents pour la démonstration.

Il faut assumer ce positionnement à l'oral. Le générateur n'a pas vocation ici à être un simulateur probabiliste de très haut niveau. Son rôle est :

- d'être lisible
- d'être cohérent
- d'être explicable
- d'être démontrable dans le dashboard

### Ce que ça implique

Cette slide montre que la génération est réussie dans le cadre du projet :

- elle est conditionnelle
- elle est cohérente
- elle réutilise des patterns réels
- elle reste complètement interprétable

### Transition orale conseillée

"Après les quatre briques IA, je termine par les livrables concrets du projet, c'est-à-dire ce qui est réellement prêt pour un rendu et une démonstration."

## Slide 10 - Dashboard et livrables

### Ce qu'on voit

La slide affiche quatre livrables :

- Dashboard Streamlit
- Pipeline Python
- Artefacts de métriques
- Présentation

et une phrase de conclusion sur l'état du projet.

### Ce qu'il faut dire

Cette slide est très importante pour valoriser le travail en tant que projet complet et pas seulement comme une suite d'expériences.

### Bloc 1 - Dashboard Streamlit

Le dashboard Streamlit sert à visualiser les quatre briques :

- clustering
- classification
- forecasting
- génération

Son intérêt est double :

- il permet une démonstration claire à l'oral
- il rend les résultats accessibles à un public non spécialiste

### Bloc 2 - Pipeline Python

Le pipeline Python correspond à l'implémentation reproductible du projet :

- préparation des données
- création des variables
- entraînement des modèles
- sauvegarde des artefacts

Cela montre que le travail n'est pas un simple notebook expérimental, mais une chaîne réexécutable.

### Bloc 3 - Artefacts de métriques

On a généré plusieurs fichiers exploitables :

- `classification_metrics.csv`
- `forecast_metrics.csv`
- `forecast_metrics_by_type.csv`
- `generation_metrics.csv`
- `summary_metrics.json`
- `cluster_profiles.csv`
- `pca_projection.csv`
- `silhouette_scores.csv`

Cela permet :

- de documenter les résultats
- de les réutiliser dans le dashboard
- de les montrer dans le PowerPoint

### Bloc 4 - Présentation

La présentation elle-même devient un livrable :

- en français
- lisible
- structurée
- directement utilisable pour la soutenance

### Lecture de la phrase finale

Le projet est prêt pour :

- un rendu GitHub
- une démonstration locale
- une soutenance

Ce qu'il faut faire passer ici, c'est que le projet est terminé et communicable, pas juste techniquement faisable.

### Ce que ça implique

Cette slide rassure le jury sur la qualité du rendu. Elle montre qu'on a pensé :

- à l'industrialisation minimale
- à la visualisation
- à la documentation
- à la présentation

### Transition orale conseillée

"Je termine avec les limites du travail, parce qu'un bon projet n'est pas seulement un projet qui a de bons chiffres, c'est aussi un projet dont on connaît clairement les limites et les prolongements possibles."

## Slide 11 - Limites et prolongements

### Ce qu'on voit

La slide contient :

- un bloc "Limites actuelles"
- un bloc "Pistes d'amélioration"
- un message final de conclusion

### Lecture détaillée du bloc de gauche

Première limite : **le sous-jeu final reste relativement petit**.

On travaille avec :

- **144 clients**
- **72 RP**
- **72 RS**

Ce choix est méthodologiquement propre pour l'évaluation, mais cela reste un effectif limité pour prétendre à une généralisation exhaustive.

Deuxième limite : **la génération reste empirique**.

Le générateur produit des profils cohérents, mais il ne s'agit pas d'un modèle probabiliste riche capable d'explorer toute la diversité possible des comportements.

Troisième limite : **le forecasting est quotidien et non demi-horaire**.

C'est un choix raisonnable dans le cadre du projet, car il simplifie le problème et stabilise les résultats, mais cela laisse une marge de progression vers une prévision plus fine.

### Lecture détaillée du bloc de droite

Première piste : **tester d'autres jeux RES Enedis**.

Cela permettrait de vérifier si les signatures d'intermittence observées ici se retrouvent aussi sur d'autres segments résidentiels.

Deuxième piste : **faire une validation croisée temporelle plus riche**.

Aujourd'hui, on a un split temporel propre, mais on pourrait renforcer l'analyse avec plusieurs fenêtres de validation pour tester la robustesse saisonnière.

Troisième piste : **aller vers une génération probabiliste plus avancée**.

On pourrait envisager des approches plus riches :

- modèles probabilistes explicites
- VAEs
- modèles séquentiels plus sophistiqués

Quatrième piste : **déployer le dashboard publiquement**.

Cela donnerait au projet une vraie dimension de diffusion et de démonstration au-delà de l'environnement local.

### Lecture du message final

Le message affiché est : "Le projet répond au sujet tout en restant interprétable."

C'est vraiment la meilleure phrase de conclusion. Pourquoi ? Parce qu'elle résume les deux qualités principales du travail :

- il couvre bien les attendus techniques du sujet
- il reste lisible et explicable

### Ce que ça implique

À l'oral, cette slide te permet de finir proprement :

- sans survendre
- sans affaiblir le projet
- en montrant une vraie prise de recul

Un jury apprécie généralement beaucoup ce type de fin, car elle montre de la maturité scientifique et méthodologique.

### Conclusion orale possible

"Pour conclure, ce projet montre qu'en partant uniquement des courbes de charge, on peut construire une chaîne IA complète pour détecter, classifier, prévoir et générer des profils résidentiels. Le point fort principal est que les résultats sont bons, mais surtout qu'ils restent interprétables : on comprend ce que les modèles apprennent, et on peut le relier à une vraie logique d'occupation des logements."

## Mini mémo de réponses rapides si on te pose une question

### Pourquoi avoir choisi k = 2 alors que la silhouette est meilleure pour k = 3 ou 4 ?

Parce que l'objectif métier est binaire : RP contre RS. Choisir `k = 3` ou `k = 4` améliorerait légèrement une métrique interne, mais compliquerait inutilement l'interprétation et l'usage final.

### Pourquoi équilibrer le jeu ?

Pour éviter qu'un modèle paraisse bon simplement en privilégiant la classe majoritaire. Avec 72 RP et 72 RS, les métriques deviennent beaucoup plus honnêtes.

### Pourquoi le MLP est-il meilleur que les arbres sur la référence ?

Parce qu'il semble mieux généraliser la structure réelle RP/RS, alors que certains modèles d'arbres imitent très bien les pseudo-labels du clustering sans être les meilleurs sur la vérité terrain.

### Pourquoi HistGradientBoosting plutôt qu'Extra Trees ?

Parce qu'Extra Trees a un MAE quasi identique, même légèrement meilleur, mais HistGradientBoosting a le meilleur RMSE, donc gère mieux les grosses erreurs.

### Pourquoi la génération est-elle simple ?

Parce que le but ici est de construire un générateur cohérent et démontrable, pas un système génératif lourd difficile à expliquer à l'oral.
