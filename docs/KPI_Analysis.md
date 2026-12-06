# Analyse des KPIs — L’Homme vs La Machine

> **Statut : analyse préliminaire.** Les résultats ci-dessous proviennent des premières requêtes exécutées sur `F1_DW`. Le KPI 1 doit être revérifié après contrôle des maxima de points par saison. Les analyses finales devront être accompagnées de graphiques Power BI.

## 1. KPI 1 — Performance du pilote par rapport à ses coéquipiers

### Résultat global préliminaire

Classement calculé avec la moyenne de `points_delta_norm`, pour les pilotes ayant au moins 50 courses comparées :

| Rang | Pilote | Courses comparées | Écart moyen normalisé |
|---:|---|---:|---:|
| 1 | Jim Clark | 66 | +35,59 % |
| 2 | Juan Fangio | 57 | +35,55 % |
| 3 | Max Verstappen | 209 | +21,71 % |
| 4 | Jackie Stewart | 89 | +19,67 % |
| 5 | Emerson Fittipaldi | 82 | +19,13 % |
| 6 | Michael Schumacher | 308 | +18,89 % |
| 7 | Alain Prost | 197 | +17,33 % |
| 8 | James Hunt | 67 | +16,72 % |
| 9 | Ayrton Senna | 155 | +15,28 % |
| 10 | Fernando Alonso | 399 | +14,28 % |

Ces valeurs sont des écarts moyens relatifs par rapport aux coéquipiers, et non des pourcentages de victoires ni une mesure directe du talent.

### Premières observations par décennie

Les premiers résultats montrent des leaders différents selon les décennies :

| Décennie | Pilote en tête | Courses comparées | Écart moyen normalisé |
|---:|---|---:|---:|
| 1950 | Juan Fangio | 57 | +35,55 % |
| 1960 | Jim Clark | 66 | +35,59 % |
| 1970 | Jackie Stewart | 46 | +29,92 % |
| 1980 | Alain Prost | 150 | +17,22 % |
| 1990 | Michael Schumacher | 128 | +25,43 % |
| 2000 | Michael Schumacher | 122 | +25,16 % |
| 2010 | Fernando Alonso | 174 | +15,08 % |
| 2020 | Max Verstappen | 107 | +35,24 % |

La décennie 2020 est partielle : elle couvre uniquement les saisons disponibles jusqu’en 2024.

### Interprétation prudente

Les résultats suggèrent que certains pilotes ont régulièrement obtenu davantage de points que leurs coéquipiers au sein du même constructeur. Toutefois, les écarts peuvent aussi être influencés par les abandons, les stratégies, les changements de coéquipiers, les différences de matériel et les systèmes de points propres à chaque époque.

**Point à valider avant publication :** la vue normalise l’écart par le maximum de points observé dans la saison. Cette référence doit être contrôlée saison par saison. Elle ne correspond pas automatiquement au maximum théorique de points qu’un pilote pouvait obtenir.

## 2. KPI 2 — Impact des arrêts aux stands

La vue `vw_pitstop_impact` est opérationnelle et fournit notamment le nombre d’arrêts, la durée moyenne, l’écart de durée par rapport à la course et les positions gagnées sur la course.

### Exemple de lignes observées

Exemple issu de la course identifiée par `race_key = 840` :

| Driver key | Arrêts | Durée moyenne (s) | Écart à la course (s) | Positions gagnées |
|---:|---:|---:|---:|---:|
| 1 | 2 | 23,213 | -1,1298 | 0 |
| 2 | 2 | 24,046 | -0,2968 | 3 |
| 3 | 1 | 23,716 | -0,6268 | 4 |
| 4 | 3 | 24,055 | -0,2878 | 5 |
| 5 | 1 | 24,865 | +0,5222 | 2 |

Ces lignes sont un exemple de contrôle, pas une conclusion générale sur l’impact des pit stops.

### Analyses à présenter

- Comparer la durée moyenne des arrêts par pilote ou constructeur.
- Étudier la relation entre l’écart de durée des arrêts et les positions gagnées.
- Comparer les courses en tenant compte du nombre d’arrêts et du nombre d’arrêts ayant une durée valide.

### Limites

Les données pit stops ne couvrent pas toute l’histoire de la F1. En outre, les positions gagnées sur une course dépendent de nombreux facteurs autres que les arrêts. Il faut donc parler d’association ou de relation observée, pas de causalité.

Avant de finaliser l’interprétation, confirmer dans le SQL de la vue la formule exacte de `pit_delta_vs_race` et de `race_positions_gained`.

## 3. KPI 3 — Fiabilité mécanique par constructeur et décennie

La vue `vw_reliability_constructor_decade` contient les départs, les abandons mécaniques, les abandons sur accident et le taux d’abandon mécanique.

### Exemples de lignes contrôlées

| Constructeur | Décennie | Départs | Abandons mécaniques | Abandons accident |
|---|---:|---:|---:|---:|
| Jordan | 1990 | 286 | 83 | 59 |
| Veritas | 1950 | 18 | 6 | 0 |
| Coloni | 1980 | 14 | 10 | 0 |
| Cooper | 1950 | 98 | 26 | 0 |
| JBW | 1950 | 8 | 1 | 0 |

Les exemples ne constituent pas un classement final. Les constructeurs avec peu de départs doivent être interprétés avec prudence.

### Analyses à présenter

- Comparer les taux d’abandon mécanique entre constructeurs.
- Observer l’évolution de la fiabilité d’une décennie à l’autre.
- Comparer les abandons mécaniques aux abandons dus aux accidents.
- Afficher systématiquement le nombre de départs avec le taux pour éviter les conclusions fondées sur de très petits échantillons.

## 4. Contrôles de qualité des données

Les contrôles effectués sur le data warehouse ont notamment confirmé :

- 26 759 lignes dans `Fact_Results`.
- 11 371 lignes dans `Fact_PitStops`.
- 1 125 courses dans `Dim_Race`.
- 861 pilotes dans `Dim_Driver`.
- 212 constructeurs dans `Dim_Constructor`.
- 77 circuits dans `Dim_Circuit`.
- 139 statuts dans `Dim_Status`.
- Aucun nom complet de pilote manquant dans le contrôle effectué.
- Aucun `constructor_key` ou `duration_ms` manquant dans les lignes de pit stops lors du contrôle effectué.
- Trois courses comportent deux vainqueurs dans les données en raison de situations de voitures partagées : Argentine 1956, France 1951 et Grande-Bretagne 1957. Le nombre de lignes de victoire ne doit donc pas être interprété comme le nombre de courses distinctes remportées.

### Statuts et abandons

La classification des statuts comprend notamment les catégories Classe, Mécanique, Accident, NonPartant et Autre. Les non-partants sont exclus des analyses qui nécessitent un départ. Les abandons mécaniques et les abandons sur accident sont distingués ; le DNF général ne doit pas être assimilé uniquement à une panne mécanique.

## 5. Conclusion provisoire

Les trois KPIs apportent trois angles complémentaires :

1. Le KPI pilote/coéquipiers compare la performance sportive relative au sein d’un constructeur.
2. Le KPI pit stops explore les durées d’arrêt et leur association avec les positions gagnées.
3. Le KPI fiabilité compare les abandons mécaniques rapportés au nombre de départs.

Ensemble, ils permettent d’étudier le rôle du pilote, de l’équipe et de la fiabilité technique. Ils ne suffisent cependant pas à prouver que les résultats dépendent uniquement du pilote ou uniquement de la voiture. Les conclusions finales doivent rester descriptives et tenir compte des limites historiques et statistiques.
