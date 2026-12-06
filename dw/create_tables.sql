/* =====================================================================
   Projet BI : F1 - L'Homme vs La Machine
   Fichier : dw/create_tables.sql
   SGBD    : SQL Server (T-SQL)
   Modele  : constellation de faits (2 etoiles : Fact_Results et Fact_PitStops)
   Grain Fact_Results  : 1 ligne = 1 pilote dans 1 course
   Grain Fact_PitStops : 1 ligne = 1 arret au stand d'un pilote dans 1 course
   ===================================================================== */

IF DB_ID('F1_DW') IS NULL CREATE DATABASE F1_DW;
GO
USE F1_DW;
GO

/* ---------- Nettoyage (ordre inverse des dependances) ---------- */
DROP VIEW  IF EXISTS vw_driver_vs_teammate;
DROP VIEW  IF EXISTS vw_reliability_constructor_decade;
DROP VIEW  IF EXISTS vw_pitstop_impact;
DROP TABLE IF EXISTS Fact_PitStops;
DROP TABLE IF EXISTS Fact_Results;
DROP TABLE IF EXISTS Dim_Status;
DROP TABLE IF EXISTS Dim_Race;
DROP TABLE IF EXISTS Dim_Circuit;
DROP TABLE IF EXISTS Dim_Constructor;
DROP TABLE IF EXISTS Dim_Driver;
GO

/* ===================== DIMENSIONS ===================== */

CREATE TABLE Dim_Driver (
    driver_key    INT IDENTITY(1,1) PRIMARY KEY,
    driver_id     INT           NOT NULL UNIQUE,   -- drivers.driverId
    driver_ref    VARCHAR(50)   NOT NULL,
    code          VARCHAR(5)    NULL,
    forename      NVARCHAR(100) NOT NULL,
    surname       NVARCHAR(100) NOT NULL,
    full_name     NVARCHAR(200) NOT NULL,
    dob           DATE          NULL,
    nationality   NVARCHAR(50)  NULL
);

CREATE TABLE Dim_Constructor (
    constructor_key INT IDENTITY(1,1) PRIMARY KEY,
    constructor_id  INT           NOT NULL UNIQUE, -- constructors.constructorId
    constructor_ref VARCHAR(50)   NOT NULL,
    name            NVARCHAR(100) NOT NULL,
    nationality     NVARCHAR(50)  NULL
);

CREATE TABLE Dim_Circuit (
    circuit_key INT IDENTITY(1,1) PRIMARY KEY,
    circuit_id  INT           NOT NULL UNIQUE,     -- circuits.circuitId
    circuit_ref VARCHAR(50)   NOT NULL,
    name        NVARCHAR(150) NOT NULL,
    location    NVARCHAR(100) NULL,
    country     NVARCHAR(100) NULL,
    lat         DECIMAL(9,6)  NULL,
    lng         DECIMAL(9,6)  NULL,
    alt         INT           NULL
);

CREATE TABLE Dim_Race (
    race_key   INT IDENTITY(1,1) PRIMARY KEY,
    race_id    INT           NOT NULL UNIQUE,      -- races.raceId
    season     INT           NOT NULL,             -- races.year
    round      INT           NOT NULL,
    race_name  NVARCHAR(150) NOT NULL,
    race_date  DATE          NULL,
    decade     INT           NOT NULL              -- ex: 1950, 1960, ... 2020
);

CREATE TABLE Dim_Status (
    status_key      INT IDENTITY(1,1) PRIMARY KEY,
    status_id       INT           NOT NULL UNIQUE, -- status.statusId
    status          NVARCHAR(100) NOT NULL,
    status_category VARCHAR(20)   NOT NULL DEFAULT 'Autre'
        CHECK (status_category IN ('Classe','Mecanique','Accident','Autre','NonPartant')),
    is_dnf          BIT           NOT NULL DEFAULT 1
);

/* ======================= FAITS ======================== */

CREATE TABLE Fact_Results (
    result_key       INT IDENTITY(1,1) PRIMARY KEY,
    result_id        INT NOT NULL UNIQUE,          -- results.resultId
    race_key         INT NOT NULL REFERENCES Dim_Race(race_key),
    driver_key       INT NOT NULL REFERENCES Dim_Driver(driver_key),
    constructor_key  INT NOT NULL REFERENCES Dim_Constructor(constructor_key),
    circuit_key      INT NOT NULL REFERENCES Dim_Circuit(circuit_key),
    status_key       INT NOT NULL REFERENCES Dim_Status(status_key),
    grid             INT NULL,                     -- 0 = depart des stands
    position_final   INT NULL,                     -- results.position (NULL si non classe)
    position_order   INT NOT NULL,                 -- results.positionOrder
    points           DECIMAL(5,2) NOT NULL DEFAULT 0,
    laps             INT NULL,
    race_time_ms     BIGINT NULL,                  -- results.milliseconds
    fastest_lap      INT NULL,
    fastest_rank     INT NULL,                     -- results.rank
    positions_gained INT NULL,                     -- grid - position_order (NULL si grid = 0)
    is_win           BIT NOT NULL DEFAULT 0,
    is_podium        BIT NOT NULL DEFAULT 0,
    is_dnf           BIT NOT NULL DEFAULT 0
);

CREATE TABLE Fact_PitStops (
    pit_key         INT IDENTITY(1,1) PRIMARY KEY,
    race_key        INT NOT NULL REFERENCES Dim_Race(race_key),
    driver_key      INT NOT NULL REFERENCES Dim_Driver(driver_key),
    constructor_key INT NULL REFERENCES Dim_Constructor(constructor_key), -- via results
    stop_number     INT NOT NULL,
    lap             INT NOT NULL,
    duration_ms     INT NULL,                      -- pit_stops.milliseconds
    CONSTRAINT UQ_PitStop UNIQUE (race_key, driver_key, stop_number)
);

CREATE INDEX IX_FR_race        ON Fact_Results(race_key);
CREATE INDEX IX_FR_driver      ON Fact_Results(driver_key);
CREATE INDEX IX_FR_constructor ON Fact_Results(constructor_key);
CREATE INDEX IX_FP_race_driver ON Fact_PitStops(race_key, driver_key);
GO

/* ================== VUES ANALYTIQUES (KPIs) ================== */

/* KPI 1 : Surperformance pilote vs coequipier(s) de la MEME ECURIE
   (meme ecurie, pas forcement une voiture strictement identique).
   - points_delta       : ecart brut de points dans la course
   - points_delta_norm  : ecart divise par le maximum de points d'une course de la saison
                          (compense le bareme : 8/9/10/25 points selon les epoques).
                          Approximation : depuis 2019 le maximum observe peut valoir 26
                          (victoire + meilleur tour), la constante reste identique dans
                          une saison donnee.
   - Les abandons (accident, mecanique, autre) restent des courses a 0 point : on compare
     les points REELLEMENT obtenus. Les non-partants sont exclus.
   - Agreger ensuite par pilote ET par saison, avec un minimum de courses comparees. */
CREATE VIEW vw_driver_vs_teammate AS
WITH season_max AS (
    SELECT ra.season, MAX(fr.points) AS win_points
    FROM Fact_Results fr
    JOIN Dim_Race ra ON ra.race_key = fr.race_key
    GROUP BY ra.season
)
SELECT  r.race_key, ra.season, r.driver_key, r.constructor_key, r.points,
        AVG(t.points)            AS teammate_points,
        r.points - AVG(t.points) AS points_delta,
        CAST(r.points - AVG(t.points) AS FLOAT) / NULLIF(m.win_points, 0) AS points_delta_norm
FROM Fact_Results r
JOIN Dim_Race ra     ON ra.race_key = r.race_key
JOIN season_max m    ON m.season    = ra.season
JOIN Dim_Status sr   ON sr.status_key = r.status_key AND sr.status_category <> 'NonPartant'
JOIN Fact_Results t
  ON  t.race_key        = r.race_key
  AND t.constructor_key = r.constructor_key
  AND t.driver_key     <> r.driver_key
JOIN Dim_Status st   ON st.status_key = t.status_key AND st.status_category <> 'NonPartant'
GROUP BY r.race_key, ra.season, r.driver_key, r.constructor_key, r.points, m.win_points;
GO

/* KPI 2 : Pit-stops (grain : 1 ligne = 1 pilote dans 1 course)
   - avg_pit_seconds : duree telle que fournie par la source (a notre connaissance, temps
     passe dans la voie des stands, pas le temps d'immobilisation : a verifier et a citer
     dans le rapport).
   - nb_stops vs nb_stops_with_duration : COUNT(*) compte tous les arrets, COUNT(colonne)
     seulement ceux dont la duree est exploitable (AVG ignore les NULL).
   - race_positions_gained : gain de la COURSE (grille - arrivee), repete sur chaque arret ;
     ce n'est PAS le gain d'un arret. Limite aux pilotes classes : pour un abandon, les
     "places perdues" viennent de l'abandon et pas du pit-stop. */
CREATE VIEW vw_pitstop_impact AS
WITH race_avg AS (
    SELECT race_key,
           AVG(CAST(duration_ms AS FLOAT)) / 1000.0 AS race_avg_pit_seconds
    FROM Fact_PitStops
    GROUP BY race_key
)
SELECT  p.race_key, p.driver_key,
        COUNT(*)                                   AS nb_stops,
        COUNT(p.duration_ms)                       AS nb_stops_with_duration,
        AVG(CAST(p.duration_ms AS FLOAT)) / 1000.0 AS avg_pit_seconds,
        AVG(CAST(p.duration_ms AS FLOAT)) / 1000.0
          - ra.race_avg_pit_seconds                AS pit_delta_vs_race,
        MAX(CASE WHEN r.position_final IS NOT NULL
                 THEN r.positions_gained END)      AS race_positions_gained
FROM Fact_PitStops p
JOIN Fact_Results r ON r.race_key = p.race_key AND r.driver_key = p.driver_key
JOIN race_avg ra    ON ra.race_key = p.race_key
GROUP BY p.race_key, p.driver_key, ra.race_avg_pit_seconds;
GO

/* KPI 3 : Fiabilite mecanique par ecurie et par decennie
   - constructor_key ajoute : on ne s'appuie plus uniquement sur le nom.
   - Denominateur = departs effectifs (non-partants exclus). */
CREATE VIEW vw_reliability_constructor_decade AS
SELECT  c.constructor_key, c.name AS constructor, ra.decade,
        COUNT(*)                                                        AS starts,
        SUM(CASE WHEN s.status_category = 'Mecanique' THEN 1 ELSE 0 END) AS dnf_mecanique,
        SUM(CASE WHEN s.status_category = 'Accident'  THEN 1 ELSE 0 END) AS dnf_accident,
        CAST(100.0 * SUM(CASE WHEN s.status_category = 'Mecanique' THEN 1 ELSE 0 END)
             / COUNT(*) AS DECIMAL(5,2))                                 AS pct_dnf_mecanique
FROM Fact_Results r
JOIN Dim_Constructor c ON c.constructor_key = r.constructor_key
JOIN Dim_Race ra       ON ra.race_key       = r.race_key
JOIN Dim_Status s      ON s.status_key      = r.status_key
WHERE s.status_category <> 'NonPartant'
GROUP BY c.constructor_key, c.name, ra.decade;
GO

/* La classification des statuts (Classe / Mecanique / Accident / NonPartant / Autre)
   est faite par etl/etl_f1.py (CLASSIFY_SQL), qui fait reference. */