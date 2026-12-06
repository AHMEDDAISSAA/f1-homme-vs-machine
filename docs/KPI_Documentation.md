# Documentation des KPIs — L’Homme vs La Machine

## 1. Contexte du projet

Le projet **L’Homme vs La Machine** étudie les résultats du championnat de Formule 1 entre 1950 et 2024. L’objectif est d’explorer les relations entre la performance du pilote, la performance de son équipe/constructeur, les arrêts aux stands et la fiabilité mécanique.

Le modèle décisionnel est organisé en constellation autour de deux tables de faits :

- `Fact_Results` : un enregistrement par résultat d’un pilote dans une course.
- `Fact_PitStops` : un enregistrement par arrêt au stand d’un pilote dans une course.

Les dimensions utilisées comprennent notamment `Dim_Driver`, `Dim_Constructor`, `Dim_Race`, `Dim_Circuit` et `Dim_Status`.

## 2. KPI 1 — Écart de performance entre un pilote et ses coéquipiers

### Objectif

Comparer les points obtenus par un pilote avec la moyenne des points obtenus, dans la même course et pour le même constructeur, par ses coéquipiers présents dans les données.

Cet indicateur sert à étudier la performance relative d’un pilote au sein de son équipe. Il ne mesure pas directement le talent pur.

### Niveau de détail

Une ligne de la vue `vw_driver_vs_teammate` représente un pilote comparé à la moyenne de ses coéquipiers pour une course donnée.

### Mesures

- `points` : points obtenus par le pilote dans la course.
- `teammate_points` : moyenne des points des autres pilotes associés au même constructeur dans cette course.
- `points_delta` : différence entre les points du pilote et la moyenne de ses coéquipiers.
- `points_delta_norm` : différence normalisée par le maximum de points observé dans la saison.

### Formules

```text
Écart de points = Points du pilote − Moyenne des points des coéquipiers

Écart normalisé = Écart de points / Maximum de points observé dans la saison

Écart normalisé (%) = Écart normalisé × 100
```

### Interprétation

- Valeur positive : le pilote a marqué plus de points que la moyenne de ses coéquipiers.
- Valeur négative : le pilote a marqué moins de points que la moyenne de ses coéquipiers.
- Valeur proche de zéro : les résultats en points sont proches de la moyenne des coéquipiers.

### Règles et précautions

- Les pilotes sont comparés au sein du même constructeur et de la même course.
- Les résultats classés comme `NonPartant` sont exclus de la comparaison.
- Un pilote qui a pris le départ mais n’a marqué aucun point conserve son résultat à zéro : cela représente le résultat sportif réel de la course.
- Un même constructeur ne garantit pas que les pilotes disposaient exactement de la même voiture, des mêmes réglages ou de la même stratégie.
- La normalisation actuelle utilise le **maximum de points effectivement observé** dans chaque saison. Ce n’est pas nécessairement le maximum théorique prévu par le règlement. Il faut donc présenter cette mesure comme un indicateur relatif approximatif et vérifier les maxima saisonniers avant la version finale.
- Les saisons n’ont pas toutes le même système de points. Les bonus, les courses sprint et les éventuelles demi-attributions peuvent limiter la comparabilité historique.

## 3. KPI 2 — Impact des arrêts aux stands

### Objectif

Étudier la durée moyenne des arrêts aux stands et la mettre en relation avec l’évolution de la position du pilote pendant la course.

### Niveau de détail

La vue `vw_pitstop_impact` fournit des mesures au niveau pilote-course, à partir des arrêts enregistrés pour ce pilote pendant cette course.

### Mesures disponibles

- `nb_stops` : nombre d’arrêts aux stands enregistrés.
- `nb_stops_with_duration` : nombre d’arrêts disposant d’une durée exploitable.
- `avg_pit_seconds` : durée moyenne des arrêts, en secondes.
- `pit_delta_vs_race` : écart entre la durée moyenne du pilote et la référence moyenne de la course, selon la définition de la vue SQL.
- `race_positions_gained` : évolution de position sur l’ensemble de la course, selon la définition de la vue SQL.

### Interprétation à vérifier avec la définition SQL

Si `pit_delta_vs_race` est calculé comme « moyenne du pilote − moyenne de la course » :

- Valeur négative : arrêts plus rapides que la moyenne de la course.
- Valeur positive : arrêts plus lents que la moyenne de la course.

Pour `race_positions_gained`, une valeur positive indique un gain de positions si la vue utilise bien la convention « position de départ − position finale ».

### Précautions

- Les données d’arrêts aux stands disponibles concernent principalement l’ère moderne (à partir de 2011 dans le jeu de données utilisé) ; elles ne couvrent donc pas toute la période 1950–2024.
- Une corrélation entre durée des arrêts et positions gagnées ne prouve pas que les arrêts ont causé le gain ou la perte de positions.
- La stratégie, le trafic, les pneus, les incidents, les pénalités et les conditions de course influencent également le résultat.
- `race_positions_gained` est une mesure de la course entière répétée dans les lignes agrégées d’arrêts : il ne faut pas la sommer par arrêt. Utiliser une seule valeur par pilote-course, par exemple `MAX`.
- Vérifier dans le SQL de la vue la formule exacte de `pit_delta_vs_race` et de `race_positions_gained` avant de figer leur interprétation dans le rapport.

## 4. KPI 3 — Fiabilité mécanique des constructeurs par décennie

### Objectif

Comparer la fréquence des abandons attribués à des problèmes mécaniques entre constructeurs et décennies.

### Niveau de détail

La vue `vw_reliability_constructor_decade` agrège les résultats par constructeur et décennie.

### Mesures

- `starts` : nombre de départs pris.
- `dnf_mecanique` : nombre de résultats classés comme abandon mécanique.
- `dnf_accident` : nombre de résultats classés comme abandon dû à un accident.
- `pct_dnf_mecanique` : proportion des départs associés à un abandon mécanique.

### Formule

```text
Taux d’abandon mécanique (%) =
    (Nombre d’abandons mécaniques / Nombre de départs) × 100
```

### Interprétation

- Un taux élevé indique une proportion plus importante d’abandons mécaniques parmi les départs du constructeur pour la décennie.
- Un taux faible indique une meilleure fiabilité mécanique apparente dans les données.

### Règles et précautions

- Les non-partants sont exclus du dénominateur : ils n’ont pas pris le départ.
- Les abandons dus aux accidents sont comptabilisés séparément et ne sont pas inclus dans le numérateur mécanique.
- Les catégories de statut sont issues d’une classification des statuts du jeu de données. Certains statuts ambigus peuvent être classés dans `Autre` et ne sont pas automatiquement considérés comme mécaniques.
- Les constructeurs ayant très peu de départs peuvent afficher des taux extrêmes. Pour les classements, appliquer un seuil minimal de départs et afficher le volume à côté du pourcentage.
- Les circuits, distances, règlements techniques et conditions de course ont changé au fil des décennies.

## 5. Vues SQL utilisées

- `vw_driver_vs_teammate`
- `vw_pitstop_impact`
- `vw_reliability_constructor_decade`

## 6. Sources et périmètre

Les indicateurs sont calculés à partir des tables du data warehouse `F1_DW`, alimentées par les fichiers CSV nettoyés du projet. Le périmètre général des résultats couvre les saisons 1950 à 2024. La couverture des pit stops est plus récente et doit être signalée séparément dans les analyses.

## 7. Limite générale d’interprétation

Ces KPIs sont des indicateurs descriptifs. Ils permettent de comparer des résultats observés et de formuler des hypothèses, mais ne permettent pas à eux seuls d’isoler l’effet causal du talent du pilote ou de la performance de la voiture.
