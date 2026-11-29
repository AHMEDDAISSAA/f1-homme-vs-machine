# Rapport d'exploration et de nettoyage des données F1

## 1. Présentation générale du dataset

Le projet utilise le dataset Formula 1 World Championship couvrant les saisons de 1950 à 2024.

L'exploration porte sur 14 fichiers CSV contenant les informations relatives aux circuits, pilotes, constructeurs, courses, résultats, qualifications, arrêts aux stands et classements.

- **Nombre de fichiers :** 14
- **Nombre total d'enregistrements :** 701 433
- **Période couverte :** 1950–2024
- **Dossier des données originales :** `data/raw/`
- **Dossier des données nettoyées :** `data/clean/`

Les fichiers originaux du dossier `data/raw/` sont conservés sans modification. Les opérations de nettoyage sont effectuées sur les données chargées en mémoire, puis les résultats sont exportés dans `data/clean/`.

---

## 2. Exploration des fichiers CSV

### 2.1 circuits.csv

- Nombre de lignes : 77
- Nombre de colonnes : 9
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- circuitId : int64
- circuitRef : object
- name : object
- location : object
- country : object
- lat : float64
- lng : float64
- alt : int64
- url : object

### 2.2 constructor_results.csv

- Nombre de lignes : 12 625
- Nombre de colonnes : 5
- Doublons complets : 0

**Valeurs manquantes :**

- status : 12 608

**Types des colonnes :**

- constructorResultsId : int64
- raceId : int64
- constructorId : int64
- points : float64
- status : object

### 2.3 constructor_standings.csv

- Nombre de lignes : 13 391
- Nombre de colonnes : 7
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- constructorStandingsId : int64
- raceId : int64
- constructorId : int64
- points : float64
- position : int64
- positionText : object
- wins : int64

### 2.4 constructors.csv

- Nombre de lignes : 212
- Nombre de colonnes : 5
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- constructorId : int64
- constructorRef : object
- name : object
- nationality : object
- url : object

### 2.5 driver_standings.csv

- Nombre de lignes : 34 863
- Nombre de colonnes : 7
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- driverStandingsId : int64
- raceId : int64
- driverId : int64
- points : float64
- position : int64
- positionText : object
- wins : int64

### 2.6 drivers.csv

- Nombre de lignes : 861
- Nombre de colonnes : 9
- Doublons complets : 0

**Valeurs manquantes :**

- number : 802
- code : 757

**Types des colonnes :**

- driverId : int64
- driverRef : object
- number : float64
- code : object
- forename : object
- surname : object
- dob : object
- nationality : object
- url : object

### 2.7 lap_times.csv

- Nombre de lignes : 589 081
- Nombre de colonnes : 6
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- raceId : int64
- driverId : int64
- lap : int64
- position : int64
- time : object
- milliseconds : int64

### 2.8 pit_stops.csv

- Nombre de lignes : 11 371
- Nombre de colonnes : 7
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- raceId : int64
- driverId : int64
- stop : int64
- lap : int64
- time : object
- duration : object
- milliseconds : int64

### 2.9 qualifying.csv

- Nombre de lignes : 10 494
- Nombre de colonnes : 9
- Doublons complets : 0

**Valeurs manquantes :**

- q1 : 156
- q2 : 4 647
- q3 : 6 865

**Types des colonnes :**

- qualifyId : int64
- raceId : int64
- driverId : int64
- constructorId : int64
- number : int64
- position : int64
- q1 : object
- q2 : object
- q3 : object

### 2.10 races.csv

- Nombre de lignes : 1 125
- Nombre de colonnes : 18
- Doublons complets : 0

**Valeurs manquantes :**

- time : 731
- fp1_date : 1 035
- fp1_time : 1 057
- fp2_date : 1 035
- fp2_time : 1 057
- fp3_date : 1 053
- fp3_time : 1 072
- quali_date : 1 035
- quali_time : 1 057
- sprint_date : 1 107
- sprint_time : 1 110

**Types des colonnes :**

- raceId : int64
- year : int64
- round : int64
- circuitId : int64
- name : object
- date : object
- time : object
- url : object
- fp1_date : object
- fp1_time : object
- fp2_date : object
- fp2_time : object
- fp3_date : object
- fp3_time : object
- quali_date : object
- quali_time : object
- sprint_date : object
- sprint_time : object

### 2.11 results.csv

- Nombre de lignes : 26 759
- Nombre de colonnes : 18
- Doublons complets : 0

**Valeurs manquantes :**

- number : 6
- position : 10 953
- time : 19 079
- milliseconds : 19 079
- fastestLap : 18 507
- rank : 18 249
- fastestLapTime : 18 507
- fastestLapSpeed : 18 507

**Types des colonnes :**

- resultId : int64
- raceId : int64
- driverId : int64
- constructorId : int64
- number : float64
- grid : int64
- position : float64
- positionText : object
- positionOrder : int64
- points : float64
- laps : int64
- time : object
- milliseconds : float64
- fastestLap : float64
- rank : float64
- fastestLapTime : object
- fastestLapSpeed : float64
- statusId : int64

### 2.12 seasons.csv

- Nombre de lignes : 75
- Nombre de colonnes : 2
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- year : int64
- url : object

### 2.13 sprint_results.csv

- Nombre de lignes : 360
- Nombre de colonnes : 16
- Doublons complets : 0

**Valeurs manquantes :**

- position : 15
- time : 20
- milliseconds : 20
- fastestLap : 9
- fastestLapTime : 9

**Types des colonnes :**

- resultId : int64
- raceId : int64
- driverId : int64
- constructorId : int64
- number : int64
- grid : int64
- position : float64
- positionText : object
- positionOrder : int64
- points : int64
- laps : int64
- time : object
- milliseconds : float64
- fastestLap : float64
- fastestLapTime : object
- statusId : int64

### 2.14 status.csv

- Nombre de lignes : 139
- Nombre de colonnes : 2
- Doublons complets : 0

**Valeurs manquantes :** Aucune.

**Types des colonnes :**

- statusId : int64
- status : object

---

## 3. Opérations de nettoyage réalisées

Le nettoyage a été effectué à l'aide de Python et de la bibliothèque Pandas.

### 3.1 Gestion des valeurs manquantes

La valeur spéciale `\N`, utilisée dans les fichiers originaux pour représenter les données manquantes, a été reconnue comme une valeur nulle avec le paramètre `na_values` de Pandas.

Exemple :

```python
pd.read_csv(file_path, na_values=[r"\N"])
```

Les valeurs manquantes ont été conservées lorsqu'elles représentent une information absente ou non applicable. Elles n'ont pas été supprimées ou remplacées automatiquement.

### 3.2 Vérification et conversion des types

Les types des colonnes ont été vérifiés et les conversions nécessaires ont été réalisées.

- **Dates :** conversion des colonnes de dates comme `dob` dans `drivers.csv` et `date`, `fp1_date`, `fp2_date`, `fp3_date`, `quali_date` et `sprint_date` dans `races.csv`.
- **Nombres :** vérification et conversion des colonnes numériques, notamment `points`, `grid`, `position`, `milliseconds` et les autres colonnes numériques sélectionnées dans le script de nettoyage.
- **Temps :** les colonnes représentant des temps ou des durées, comme `time`, `duration`, `q1`, `q2` et `q3`, ont été conservées sous forme de chaînes de caractères.

Les conversions effectuées n'ont signalé aucune valeur invalide dans les colonnes contrôlées.

**Remarque :** après l'exportation en CSV, les dates sont représentées sous forme de texte. Elles doivent être reconverties en format `datetime` lors de leur lecture avec Pandas si nécessaire.

### 3.3 Exportation des données

Les 14 fichiers CSV nettoyés ont été exportés dans le dossier :

```text
data/clean/
```

Les fichiers originaux présents dans `data/raw/` ont été conservés sans modification.

---

## 4. Vérification de l'intégrité référentielle

Une vérification des identifiants a été réalisée afin de s'assurer que les références utilisées dans les tables existent dans les tables correspondantes.

Les relations suivantes ont été contrôlées :

| Table source | Colonne source | Table de référence | Colonne de référence |
|---|---|---|---|
| results.csv | driverId | drivers.csv | driverId |
| results.csv | constructorId | constructors.csv | constructorId |
| results.csv | raceId | races.csv | raceId |
| results.csv | statusId | status.csv | statusId |
| qualifying.csv | driverId | drivers.csv | driverId |
| qualifying.csv | raceId | races.csv | raceId |
| lap_times.csv | driverId | drivers.csv | driverId |
| lap_times.csv | raceId | races.csv | raceId |
| pit_stops.csv | driverId | drivers.csv | driverId |
| pit_stops.csv | raceId | races.csv | raceId |

**Résultat :**

- Nombre de relations vérifiées : 10
- Relations cohérentes : 10
- Identifiants introuvables : 0

Toutes les relations testées sont cohérentes. Aucun identifiant orphelin n'a été détecté dans les colonnes vérifiées.

---

## 5. Limites et particularités du dataset

### 5.1 Couverture des données

- Le dataset couvre les saisons de Formule 1 de 1950 à 2024.
- Les données de Pit Stops sont disponibles à partir de 2011 dans ce dataset.
- Les courses Sprint sont conservées séparément dans `sprint_results.csv`.
- Il est donc nécessaire de distinguer les résultats des courses classiques (`results.csv`) des résultats Sprint (`sprint_results.csv`).

### 5.2 Valeurs particulières

- Certaines valeurs sont manquantes parce que les informations n'existaient pas historiquement ou ne s'appliquaient pas à certaines courses.
- Les colonnes `q1`, `q2` et `q3` de `qualifying.csv` peuvent être vides lorsqu'un pilote n'a pas participé à une session de qualification.
- Les temps de course peuvent être absents lorsqu'un pilote abandonne ou ne termine pas la course.
- La valeur `grid = 0` dans les résultats est une valeur particulière à conserver et à interpréter, et non une valeur à supprimer automatiquement.
- Les numéros et codes des pilotes peuvent être manquants, notamment pour les anciennes saisons.

### 5.3 Limites pour l'analyse

- Les données ne sont pas toutes disponibles sur l'ensemble des saisons.
- Les courses Sprint doivent être analysées séparément des courses classiques.
- Les données de Pit Stops ne permettent pas une comparaison historique sur toutes les saisons.
- Les valeurs manquantes doivent être interprétées selon leur signification métier avant tout remplacement ou suppression.
- Les comparaisons historiques doivent tenir compte de l'évolution des règlements, des formats de course et des conditions de compétition.

---

## 6. Conclusion

L'exploration a porté sur les 14 fichiers CSV du dataset Formula 1 couvrant les saisons de 1950 à 2024, avec un total de 701 433 enregistrements.

Les données ont été explorées afin d'identifier leurs dimensions, leurs types, les valeurs manquantes et les doublons.

Le processus de nettoyage a permis de reconnaître les valeurs manquantes représentées par `\N`, de vérifier et convertir les types de données, puis d'exporter les 14 fichiers dans `data/clean/`.

La vérification de l'intégrité référentielle a également été réalisée. Les 10 relations testées entre les identifiants des tables sont cohérentes et aucun identifiant orphelin n'a été détecté.

Les données nettoyées sont ainsi préparées pour la prochaine étape : leur intégration dans le Data Warehouse.

---

**Livrables :**

- `data/clean/*.csv`
- `docs/exploration.md`

**Outils utilisés :** Python 3, Pandas et PowerShell.
