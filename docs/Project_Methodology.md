# Méthodologie du projet — L’Homme vs La Machine

## 1. Problématique

Le projet cherche à étudier la relation entre la performance humaine du pilote et les facteurs techniques liés à la voiture et au constructeur dans le championnat de Formule 1, de 1950 à 2024.

La question générale est :

**Dans quelle mesure les résultats observés en Formule 1 peuvent-ils être associés à la performance du pilote, à celle de son équipe et à la fiabilité mécanique ?**

L’analyse ne prétend pas isoler parfaitement le talent du pilote. Elle compare des indicateurs observables dans les données historiques.

## 2. Sources et préparation des données

Le projet utilise un ensemble de fichiers CSV issus d’un jeu de données historique sur la Formule 1.

Étapes générales :

1. Récupération des fichiers CSV bruts.
2. Exploration des colonnes, types et valeurs manquantes.
3. Nettoyage et harmonisation des données avec Python et Pandas.
4. Vérification de la cohérence des identifiants et des relations.
5. Préparation des tables destinées au data warehouse.
6. Chargement des données dans SQL Server.
7. Création de vues SQL pour faciliter les analyses.
8. Exploitation des résultats dans Power BI.

Les données nettoyées sont conservées séparément des données brutes afin de préserver la traçabilité du traitement.

## 3. Architecture décisionnelle

Le data warehouse utilisé est `F1_DW`.

### Dimensions

- `Dim_Driver` : informations sur les pilotes.
- `Dim_Constructor` : informations sur les constructeurs.
- `Dim_Circuit` : informations sur les circuits.
- `Dim_Race` : informations sur les courses, saisons et décennies.
- `Dim_Status` : informations et catégories de statut des résultats.

### Tables de faits

- `Fact_Results` : grain d’une ligne par résultat de pilote dans une course.
- `Fact_PitStops` : grain d’une ligne par arrêt au stand d’un pilote dans une course.

Le modèle est une constellation car il contient deux tables de faits qui partagent plusieurs dimensions.

## 4. Processus ETL

### Extraction

Les données sont lues depuis les CSV nettoyés.

### Transformation

Les transformations comprennent notamment :

- harmonisation des types et des identifiants ;
- création et alimentation des dimensions ;
- préparation des faits de résultats et de pit stops ;
- calcul de mesures dérivées utilisées par l’analyse ;
- catégorisation des statuts pour distinguer les résultats classés, les abandons mécaniques, les accidents, les non-partants et les autres statuts.

### Chargement

Les données transformées sont chargées dans les tables SQL Server du data warehouse `F1_DW`.

Les volumes chargés et les contrôles de cohérence sont documentés dans le rapport du projet.

## 5. Construction des KPIs

Trois vues SQL structurent les indicateurs :

| Vue | Utilité |
|---|---|
| `vw_driver_vs_teammate` | Comparer les points d’un pilote à la moyenne de ses coéquipiers dans la même course et pour le même constructeur. |
| `vw_pitstop_impact` | Résumer les arrêts aux stands et les mettre en relation avec les positions gagnées. |
| `vw_reliability_constructor_decade` | Comparer les abandons mécaniques par constructeur et décennie. |

Les formules, règles de calcul et précautions d’interprétation sont détaillées dans `KPI_Documentation.md`.

## 6. Règles de qualité et de traitement

- Les clés étrangères et les relations entre faits et dimensions sont contrôlées.
- Les valeurs manquantes sont traitées selon leur signification métier ; elles ne sont pas automatiquement remplacées par zéro.
- Les résultats `NonPartant` sont exclus des calculs qui supposent que le pilote a pris le départ.
- Les abandons mécaniques sont distingués des abandons dus aux accidents.
- Les comparaisons entre constructeurs ou pilotes tiennent compte du volume d’observations.
- Les résultats historiques sont interprétés avec prudence en raison de l’évolution des règlements et des systèmes de points.

## 7. Limites méthodologiques

### Comparaison des pilotes

Les pilotes d’un même constructeur ne disposent pas nécessairement d’un matériel, d’une stratégie ou de conditions identiques. L’écart de points est donc un indicateur de performance relative observée, pas une mesure pure du talent.

La normalisation par le maximum de points observé dans la saison est une approximation. Une comparaison historique plus rigoureuse demanderait de modéliser les barèmes de points applicables à chaque saison et les formats de course.

### Arrêts aux stands

Les données de pit stops disponibles couvrent une période beaucoup plus récente que l’ensemble de l’historique F1. Elles ne peuvent donc pas servir à une comparaison homogène de toutes les décennies.

La durée d’un arrêt n’explique pas à elle seule les positions gagnées ou perdues. Le trafic, la stratégie, les pneus, les incidents et les conditions de course interviennent également.

### Fiabilité mécanique

Les statuts historiques peuvent être hétérogènes ou ambigus. La classification utilisée est une simplification analytique. Les taux doivent être accompagnés du nombre de départs, particulièrement pour les constructeurs ayant peu d’observations.

### Données historiques

Les règlements sportifs et techniques, les circuits, les distances de course, les systèmes de points et les pratiques des équipes ont évolué entre 1950 et 2024. Les comparaisons entre époques doivent tenir compte de ces changements.

## 8. Outils

- Python et Pandas : préparation et transformation des données.
- SQL Server : stockage du data warehouse et requêtes analytiques.
- SQL : création des vues et calcul des indicateurs.
- Power BI : visualisation et exploration des résultats.
- Git/GitHub : gestion du code et collaboration.

## 9. Conclusion

La méthodologie combine préparation des données, modélisation dimensionnelle, ETL, analyses SQL et visualisation décisionnelle. Elle permet d’étudier plusieurs dimensions de la performance en Formule 1, tout en explicitant les limites qui empêchent de réduire les résultats à une seule cause.
