/*
    Projet : L’Homme vs La Machine — F1 1950–2024
    Base : F1_DW

    Ce fichier regroupe des requêtes d'analyse pour les trois KPIs.
    Il suppose que les vues suivantes existent :
      - dbo.vw_driver_vs_teammate
      - dbo.vw_pitstop_impact
      - dbo.vw_reliability_constructor_decade

    Exécuter les requêtes séparément dans SSMS.
*/

USE F1_DW;
GO

/* ============================================================
   KPI 1 — PERFORMANCE DU PILOTE PAR RAPPORT AUX COEQUIPIERS
   ============================================================ */

-- 1.1 Classement global des pilotes.
-- Seuil : au moins 50 courses comparées pour limiter les petits échantillons.
SELECT
    d.full_name AS driver,
    COUNT(*) AS compared_races,
    AVG(v.points_delta) AS avg_points_delta,
    AVG(v.points_delta_norm) AS avg_normalized_gap,
    AVG(v.points_delta_norm) * 100 AS avg_normalized_gap_pct
FROM dbo.vw_driver_vs_teammate AS v
JOIN dbo.Dim_Driver AS d
    ON d.driver_key = v.driver_key
GROUP BY d.full_name
HAVING COUNT(*) >= 50
ORDER BY avg_normalized_gap DESC;
GO

-- 1.2 Top 10 pilotes par décennie.
-- Seuil : au moins 10 courses comparées par pilote et décennie.
WITH DriverRanking AS (
    SELECT
        d.full_name AS driver,
        r.decade,
        COUNT(*) AS compared_races,
        AVG(v.points_delta_norm) * 100 AS avg_gap_pct
    FROM dbo.vw_driver_vs_teammate AS v
    JOIN dbo.Dim_Driver AS d
        ON d.driver_key = v.driver_key
    JOIN dbo.Dim_Race AS r
        ON r.race_key = v.race_key
    GROUP BY d.full_name, r.decade
    HAVING COUNT(*) >= 10
),
Ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY decade
            ORDER BY avg_gap_pct DESC
        ) AS ranking
    FROM DriverRanking
)
SELECT
    decade,
    ranking,
    driver,
    compared_races,
    ROUND(avg_gap_pct, 2) AS avg_performance_gap_pct
FROM Ranked
WHERE ranking <= 10
ORDER BY decade, ranking;
GO

-- 1.3 Contrôle du maximum de points effectivement observé par saison.
-- IMPORTANT : cette valeur est utilisée actuellement par la vue comme
-- dénominateur de normalisation. Elle n'est pas forcément le maximum
-- théorique autorisé par le règlement de la saison.
SELECT
    ra.season,
    MAX(fr.points) AS max_points_observed
FROM dbo.Fact_Results AS fr
JOIN dbo.Dim_Race AS ra
    ON ra.race_key = fr.race_key
GROUP BY ra.season
ORDER BY ra.season;
GO

-- 1.4 Distribution des écarts normalisés : utile pour contrôler
-- les valeurs extrêmes et la cohérence des résultats.
SELECT
    MIN(points_delta_norm) AS min_normalized_gap,
    MAX(points_delta_norm) AS max_normalized_gap,
    AVG(points_delta_norm) AS avg_normalized_gap,
    COUNT(*) AS compared_driver_race_rows
FROM dbo.vw_driver_vs_teammate;
GO


/* ============================================================
   KPI 2 — IMPACT DES ARRETS AUX STANDS
   ============================================================ */

-- 2.1 Résumé par pilote.
-- race_positions_gained est une mesure au niveau pilote-course :
-- on utilise MAX par course pour éviter de compter le même résultat
-- plusieurs fois lorsqu'un pilote a effectué plusieurs arrêts.
WITH DriverRace AS (
    SELECT
        p.race_key,
        p.driver_key,
        MAX(p.nb_stops) AS nb_stops,
        MAX(p.nb_stops_with_duration) AS nb_stops_with_duration,
        MAX(p.avg_pit_seconds) AS avg_pit_seconds,
        MAX(p.pit_delta_vs_race) AS pit_delta_vs_race,
        MAX(p.race_positions_gained) AS race_positions_gained
    FROM dbo.vw_pitstop_impact AS p
    GROUP BY p.race_key, p.driver_key
)
SELECT
    d.full_name AS driver,
    COUNT(*) AS races_with_pitstop_data,
    SUM(nb_stops) AS total_stops,
    AVG(avg_pit_seconds) AS avg_pit_seconds,
    AVG(pit_delta_vs_race) AS avg_pit_delta_vs_race,
    AVG(CAST(race_positions_gained AS FLOAT)) AS avg_positions_gained
FROM DriverRace AS x
JOIN dbo.Dim_Driver AS d
    ON d.driver_key = x.driver_key
GROUP BY d.full_name
HAVING COUNT(*) >= 5
ORDER BY avg_pit_delta_vs_race;
GO

-- 2.2 Comparaison par constructeur.
-- Cette requête relie les pilotes aux résultats pour retrouver
-- le constructeur associé au pilote dans la course.
-- Si un pilote a plusieurs lignes de résultat pour une même course,
-- contrôler le grain avant d'interpréter les agrégats.
WITH DriverRace AS (
    SELECT
        p.race_key,
        p.driver_key,
        MAX(p.nb_stops) AS nb_stops,
        MAX(p.avg_pit_seconds) AS avg_pit_seconds,
        MAX(p.pit_delta_vs_race) AS pit_delta_vs_race,
        MAX(p.race_positions_gained) AS race_positions_gained
    FROM dbo.vw_pitstop_impact AS p
    GROUP BY p.race_key, p.driver_key
),
ResultConstructor AS (
    SELECT DISTINCT
        race_key,
        driver_key,
        constructor_key
    FROM dbo.Fact_Results
)
SELECT
    c.name AS constructor,
    COUNT(*) AS driver_race_observations,
    AVG(x.avg_pit_seconds) AS avg_pit_seconds,
    AVG(x.pit_delta_vs_race) AS avg_pit_delta_vs_race,
    AVG(CAST(x.race_positions_gained AS FLOAT)) AS avg_positions_gained
FROM DriverRace AS x
JOIN ResultConstructor AS rc
    ON rc.race_key = x.race_key
   AND rc.driver_key = x.driver_key
JOIN dbo.Dim_Constructor AS c
    ON c.constructor_key = rc.constructor_key
GROUP BY c.name
HAVING COUNT(*) >= 5
ORDER BY avg_pit_seconds;
GO

-- 2.3 Contrôle de la couverture temporelle des pit stops.
SELECT
    MIN(r.season) AS first_season_with_pitstop_data,
    MAX(r.season) AS last_season_with_pitstop_data,
    COUNT(DISTINCT p.race_key) AS races_with_pitstop_data
FROM dbo.vw_pitstop_impact AS p
JOIN dbo.Dim_Race AS r
    ON r.race_key = p.race_key;
GO


/* ============================================================
   KPI 3 — FIABILITE MECANIQUE PAR CONSTRUCTEUR ET DECENNIE
   ============================================================ */

-- 3.1 Classement des constructeurs par taux d'abandon mécanique.
-- Seuil : au moins 30 départs pour éviter les taux calculés
-- sur des échantillons trop faibles.
SELECT
    constructor,
    decade,
    starts,
    dnf_mecanique,
    dnf_accident,
    pct_dnf_mecanique
FROM dbo.vw_reliability_constructor_decade
WHERE starts >= 30
ORDER BY pct_dnf_mecanique DESC;
GO

-- 3.2 Meilleurs et moins bons taux par décennie.
-- Le seuil de 30 départs est appliqué à chaque constructeur-décennie.
WITH ReliabilityRanking AS (
    SELECT
        constructor,
        decade,
        starts,
        dnf_mecanique,
        dnf_accident,
        pct_dnf_mecanique,
        ROW_NUMBER() OVER (
            PARTITION BY decade
            ORDER BY pct_dnf_mecanique ASC
        ) AS best_rank,
        ROW_NUMBER() OVER (
            PARTITION BY decade
            ORDER BY pct_dnf_mecanique DESC
        ) AS worst_rank
    FROM dbo.vw_reliability_constructor_decade
    WHERE starts >= 30
)
SELECT
    decade,
    constructor,
    starts,
    dnf_mecanique,
    dnf_accident,
    pct_dnf_mecanique,
    CASE
        WHEN best_rank = 1 THEN 'Meilleur taux observé'
        WHEN worst_rank = 1 THEN 'Taux le plus élevé observé'
    END AS interpretation
FROM ReliabilityRanking
WHERE best_rank = 1 OR worst_rank = 1
ORDER BY decade, pct_dnf_mecanique;
GO

-- 3.3 Evolution globale du taux d'abandon mécanique par décennie.
-- Les taux sont recalculés à partir des volumes pour obtenir
-- une moyenne pondérée par le nombre de départs.
SELECT
    decade,
    SUM(starts) AS total_starts,
    SUM(dnf_mecanique) AS total_mechanical_dnfs,
    CAST(
        100.0 * SUM(dnf_mecanique) / NULLIF(SUM(starts), 0)
        AS DECIMAL(10, 2)
    ) AS mechanical_dnf_rate_pct
FROM dbo.vw_reliability_constructor_decade
GROUP BY decade
ORDER BY decade;
GO
