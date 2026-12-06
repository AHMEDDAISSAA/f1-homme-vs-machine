"""
etl_f1.py - ETL + chargement du Data Warehouse F1_DW (SQL Server)
Projet BI : F1 - L'Homme vs La Machine

Lit data/clean/*.csv, calcule les colonnes derivees et charge dans cet ordre :
    Dim_Status -> Dim_Driver -> Dim_Constructor -> Dim_Circuit -> Dim_Race
    -> Fact_Results -> Fact_PitStops

Pre-requis : la base F1_DW existe (dw/create_tables.sql deja execute dans SSMS).

Usage (depuis la racine du projet) :
    python etl/etl_f1.py --dry-run     # transforme et verifie SANS toucher a SQL Server
    python etl/etl_f1.py               # charge F1_DW (localhost\\SQLEXPRESS, auth Windows)
    python etl/etl_f1.py --server ".\\SQLEXPRESS"
    python etl/etl_f1.py --no-fast     # si le chargement plante avec fast_executemany
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"

# Doit etre identique a la liste de la regle NonPartant dans CLASSIFY_SQL
NON_PARTANT = ("Did not qualify", "Did not prequalify", "Withdrew", "107% Rule")

DEFAULT_SERVER = r"localhost\SQLEXPRESS"
DEFAULT_DATABASE = "F1_DW"
DEFAULT_DRIVER = "ODBC Driver 18 for SQL Server"

# Ordre de suppression = inverse des dependances (cles etrangeres)
CLEAR_ORDER = [
    "Fact_PitStops", "Fact_Results",
    "Dim_Race", "Dim_Circuit", "Dim_Constructor", "Dim_Driver", "Dim_Status",
]


# ----------------------------------------------------------------------------
# Utilitaires
# ----------------------------------------------------------------------------
def log(msg: str = "") -> None:
    print(msg, flush=True)


def read_clean(name: str) -> pd.DataFrame:
    """Lit un CSV de data/clean ('\\N' = valeur manquante)."""
    path = CLEAN_DIR / name
    if not path.exists():
        sys.exit(f"ERREUR : fichier introuvable : {path}")
    return pd.read_csv(path, na_values=[r"\N"], encoding="utf-8-sig")


def to_int(s: pd.Series) -> pd.Series:
    """Les CSV nettoyes contiennent des '5690616.0' : on revient a de vrais entiers
    (type Int64 : accepte les valeurs manquantes)."""
    return pd.to_numeric(s, errors="coerce").astype("Int64")


def map_keys(natural_ids: pd.Series, key_map: dict, what: str) -> pd.Series:
    """Remplace un id d'origine par la cle surrogate de la dimension.
    Stoppe si un id n'existe pas dans la dimension (cle orpheline)."""
    keys = natural_ids.map(key_map)
    missing = keys.isna() & natural_ids.notna()
    if missing.any():
        exemples = natural_ids[missing].unique()[:10].tolist()
        sys.exit(f"ERREUR : {int(missing.sum())} lignes avec un {what} absent de la "
                 f"dimension. Exemples : {exemples}")
    return keys.astype("Int64")


def is_finished(status_label: pd.Series) -> pd.Series:
    """Meme regle que le bloc de classification du script SQL :
    'Finished' et '+N Lap(s)' = classe (pas un abandon)."""
    return status_label.eq("Finished") | status_label.str.match(r"^\+\d+ Laps?$").fillna(False)


# ----------------------------------------------------------------------------
# TRANSFORM : dimensions
# ----------------------------------------------------------------------------
def build_dim_status(status: pd.DataFrame) -> pd.DataFrame:
    # status_category et is_dnf gardent leurs valeurs par defaut ('Autre', 1) :
    # ils sont renseignes ensuite par la classification des statuts (etape 4).
    return pd.DataFrame({
        "status_id": to_int(status["statusId"]),
        "status": status["status"].str.strip(),
    })


def build_dim_driver(drivers: pd.DataFrame) -> pd.DataFrame:
    forename = drivers["forename"].str.strip()
    surname = drivers["surname"].str.strip()
    return pd.DataFrame({
        "driver_id": to_int(drivers["driverId"]),
        "driver_ref": drivers["driverRef"],
        "code": drivers["code"],
        "forename": forename,
        "surname": surname,
        "full_name": forename + " " + surname,                 # colonne derivee
        "dob": pd.to_datetime(drivers["dob"], errors="coerce"),
        "nationality": drivers["nationality"],
    })


def build_dim_constructor(constructors: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "constructor_id": to_int(constructors["constructorId"]),
        "constructor_ref": constructors["constructorRef"],
        "name": constructors["name"].str.strip(),
        "nationality": constructors["nationality"],
    })


def build_dim_circuit(circuits: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "circuit_id": to_int(circuits["circuitId"]),
        "circuit_ref": circuits["circuitRef"],
        "name": circuits["name"].str.strip(),
        "location": circuits["location"],
        "country": circuits["country"],
        "lat": pd.to_numeric(circuits["lat"], errors="coerce"),
        "lng": pd.to_numeric(circuits["lng"], errors="coerce"),
        "alt": to_int(circuits["alt"]),
    })


def build_dim_race(races: pd.DataFrame) -> pd.DataFrame:
    season = to_int(races["year"])
    return pd.DataFrame({
        "race_id": to_int(races["raceId"]),
        "season": season,
        "round": to_int(races["round"]),
        "race_name": races["name"].str.strip(),
        "race_date": pd.to_datetime(races["date"], errors="coerce"),
        "decade": (season // 10) * 10,                          # colonne derivee
    })


# ----------------------------------------------------------------------------
# TRANSFORM : faits
# ----------------------------------------------------------------------------
def build_fact_results(results, races, status, keys) -> pd.DataFrame:
    r = results.copy()

    # circuit de la course (results n'a pas de circuitId : on passe par races)
    circuit_of_race = races.set_index("raceId")["circuitId"]
    r["circuitId"] = r["raceId"].map(circuit_of_race)

    # libelle du statut -> is_dnf (meme regle que la classification SQL)
    status_label = r["statusId"].map(status.set_index("statusId")["status"])
    dnf = (~is_finished(status_label) & ~status_label.isin(NON_PARTANT)).astype(int)

    grid = to_int(r["grid"])
    position_final = to_int(r["position"])          # NULL si non classe
    position_order = to_int(r["positionOrder"])

    # positions_gained = grid - position_order ; NULL si depart des stands (grid = 0)
    positions_gained = (grid - position_order).where(grid > 0, pd.NA)

    return pd.DataFrame({
        "result_id": to_int(r["resultId"]),
        "race_key": map_keys(r["raceId"], keys["race"], "raceId"),
        "driver_key": map_keys(r["driverId"], keys["driver"], "driverId"),
        "constructor_key": map_keys(r["constructorId"], keys["constructor"], "constructorId"),
        "circuit_key": map_keys(r["circuitId"], keys["circuit"], "circuitId"),
        "status_key": map_keys(r["statusId"], keys["status"], "statusId"),
        "grid": grid,
        "position_final": position_final,
        "position_order": position_order,
        "points": pd.to_numeric(r["points"], errors="coerce").fillna(0),
        "laps": to_int(r["laps"]),
        "race_time_ms": to_int(r["milliseconds"]),
        "fastest_lap": to_int(r["fastestLap"]),
        "fastest_rank": to_int(r["rank"]),
        "positions_gained": positions_gained.astype("Int64"),   # derivee
        # victoire / podium = classement officiel (position), pas positionOrder :
        # positionOrder numerote aussi les non-classes, donc 'position' est plus fiable.
        "is_win": position_final.eq(1).fillna(False).astype(int),                 # derivee
        "is_podium": position_final.between(1, 3).fillna(False).astype(int),      # derivee
        "is_dnf": dnf,                                                            # derivee
    })


def build_fact_pitstops(pit_stops, results, keys) -> pd.DataFrame:
    p = pit_stops.copy()

    # constructeur du pilote dans la course, retrouve via results
    constructor_of = (results.drop_duplicates(["raceId", "driverId"])
                      .set_index(["raceId", "driverId"])["constructorId"])
    idx = pd.MultiIndex.from_frame(p[["raceId", "driverId"]])
    p["constructorId"] = constructor_of.reindex(idx).to_numpy()

    constructor_key = p["constructorId"].map(keys["constructor"]).astype("Int64")  # NULL si inconnu

    out = pd.DataFrame({
        "race_key": map_keys(p["raceId"], keys["race"], "raceId"),
        "driver_key": map_keys(p["driverId"], keys["driver"], "driverId"),
        "constructor_key": constructor_key,
        "stop_number": to_int(p["stop"]),
        "lap": to_int(p["lap"]),
        "duration_ms": to_int(p["milliseconds"]),
    })

    dup = out.duplicated(["race_key", "driver_key", "stop_number"], keep=False)
    if dup.any():
        sys.exit(f"ERREUR : {int(dup.sum())} arrets au stand en double "
                 "(race, pilote, numero d'arret) : contrainte UQ_PitStop impossible.")
    return out


# ----------------------------------------------------------------------------
# LOAD : SQL Server
# ----------------------------------------------------------------------------
def make_engine(server: str, database: str, driver: str, fast: bool):
    from sqlalchemy import create_engine   # import ici : inutile en --dry-run
    odbc = (f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};"
            "Trusted_Connection=yes;TrustServerCertificate=yes;")
    return create_engine("mssql+pyodbc:///?odbc_connect=" + quote_plus(odbc),
                         fast_executemany=fast)


def clear_tables(engine) -> None:
    """Vide toutes les tables (ordre inverse des FK) pour pouvoir relancer l'ETL."""
    from sqlalchemy import text
    with engine.begin() as conn:
        for table in CLEAR_ORDER:
            conn.execute(text(f"DELETE FROM {table}"))


def load_table(engine, df: pd.DataFrame, table: str) -> None:
    t0 = time.time()
    df.to_sql(table, engine, if_exists="append", index=False, chunksize=1000)
    log(f"  {table:<16} {len(df):>7} lignes chargees ({time.time() - t0:.1f}s)")


def fetch_keys(engine, table: str, natural: str, key: str) -> dict:
    """Relit {id d'origine : cle surrogate} depuis la dimension chargee."""
    from sqlalchemy import text
    with engine.connect() as conn:
        df = pd.read_sql(text(f"SELECT {key}, {natural} FROM {table}"), conn)
    return dict(zip(df[natural], df[key]))

# Une seule source de verite : la constante NON_PARTANT definie en haut du fichier
_NP_SQL = ",".join(f"'{s}'" for s in NON_PARTANT)

# Classification des statuts : source de verite du projet (le script SQL n'en contient plus)
CLASSIFY_SQL = [
    "UPDATE Dim_Status SET status_category = 'Autre', is_dnf = 1",
    "UPDATE Dim_Status SET status_category = 'Classe', is_dnf = 0 "
    "WHERE status = 'Finished' OR status LIKE '+% Lap%'",
    "UPDATE Dim_Status SET status_category = 'Accident' "
    "WHERE status IN ('Accident','Collision','Spun off','Collision damage','Fatal accident')",
    "UPDATE Dim_Status SET status_category = 'Mecanique' "
    "WHERE status IN ('Engine','Gearbox','Transmission','Clutch','Hydraulics','Electrical',"
    "'Brakes','Suspension','Overheating','Oil leak','Oil pressure','Water leak',"
    "'Fuel system','Turbo','Radiator','Wheel','Puncture','Power Unit',"
    "'Mechanical','Differential','Driveshaft','Exhaust','Throttle')",
    # Complement apres verification manuelle des statuts restes en 'Autre' :
    # pannes techniques evidentes uniquement.
    "UPDATE Dim_Status SET status_category = 'Mecanique' "
    "WHERE status IN ('Alternator','Axle','Battery','Brake duct','Chassis','Cooling system',"
    "'Crankshaft','CV joint','Distributor','Drivetrain','Electronics','Engine fire',"
    "'Engine misfire','ERS','Fuel','Fuel leak','Fuel pipe','Fuel pressure','Fuel pump',"
    "'Fuel rig','Halfshaft','Heat shield fire','Ignition','Injection','Launch control',"
    "'Magneto','Oil line','Oil pipe','Oil pump','Out of fuel','Pneumatics','Power loss',"
    "'Spark plugs','Steering','Supercharger','Technical','Track rod','Tyre','Tyre puncture',"
    "'Vibrations','Water pipe','Water pressure','Water pump','Wheel bearing','Wheel nut',"
    "'Wheel rim')",
     # Non-partants : n'ont jamais pris le depart, ce ne sont pas des abandons
    "UPDATE Dim_Status SET status_category = 'NonPartant', is_dnf = 0 "
    f"WHERE status IN ({_NP_SQL})",
]


def classify_statuses(engine) -> None:
    from sqlalchemy import text
    with engine.begin() as conn:
        for stmt in CLASSIFY_SQL:
            conn.execute(text(stmt))
    with engine.connect() as conn:
        counts = pd.read_sql(text("SELECT status_category, COUNT(*) AS nb FROM Dim_Status "
                                  "GROUP BY status_category ORDER BY status_category"), conn)
        autres = pd.read_sql(text("SELECT status FROM Dim_Status WHERE status_category = 'Autre' "
                                  "ORDER BY status"), conn)
    log("  Repartition des categories :")
    for _, row in counts.iterrows():
        log(f"    {row['status_category']:<10} {row['nb']:>4}")
    log(f"  A VERIFIER A LA MAIN : {len(autres)} statuts restes en 'Autre' :")
    log("    " + " | ".join(autres["status"].tolist()))


# ----------------------------------------------------------------------------
# CONTROLE QUALITE
# ----------------------------------------------------------------------------
def quality_checks(engine, expected: dict) -> bool:
    from sqlalchemy import text
    ok = True
    with engine.connect() as conn:
        log("\n  1) Nombre de lignes : source (CSV) vs entrepot")
        for table, n_src in expected.items():
            n_dw = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            flag = "OK " if n_dw == n_src else "ERR"
            ok &= (n_dw == n_src)
            log(f"    [{flag}] {table:<16} source={n_src:>7}  DW={n_dw:>7}")

        log("\n  2) Cles etrangeres orphelines (attendu : 0)")
        fks = [
            ("Fact_Results", "race_key", "Dim_Race"),
            ("Fact_Results", "driver_key", "Dim_Driver"),
            ("Fact_Results", "constructor_key", "Dim_Constructor"),
            ("Fact_Results", "circuit_key", "Dim_Circuit"),
            ("Fact_Results", "status_key", "Dim_Status"),
            ("Fact_PitStops", "race_key", "Dim_Race"),
            ("Fact_PitStops", "driver_key", "Dim_Driver"),
            ("Fact_PitStops", "constructor_key", "Dim_Constructor"),
        ]
        for child, col, parent in fks:
            pk = col  # meme nom de cle dans la dimension
            n = conn.execute(text(
                f"SELECT COUNT(*) FROM {child} c LEFT JOIN {parent} p ON p.{pk} = c.{col} "
                f"WHERE c.{col} IS NOT NULL AND p.{pk} IS NULL")).scalar()
            flag = "OK " if n == 0 else "ERR"
            ok &= (n == 0)
            log(f"    [{flag}] {child}.{col} -> {parent} : {n} orphelines")

        log("\n  3) Coherence des colonnes derivees")
        n = conn.execute(text(
            "SELECT COUNT(*) FROM Fact_Results f JOIN Dim_Status s ON s.status_key = f.status_key "
            "WHERE f.is_dnf <> s.is_dnf")).scalar()
        flag = "OK " if n == 0 else "ERR"
        ok &= (n == 0)
        log(f"    [{flag}] is_dnf different de Dim_Status.is_dnf : {n} lignes")

        n = conn.execute(text(
            "SELECT COUNT(*) FROM Fact_Results WHERE grid = 0 AND positions_gained IS NOT NULL")).scalar()
        flag = "OK " if n == 0 else "ERR"
        ok &= (n == 0)
        log(f"    [{flag}] positions_gained non NULL alors que grid = 0 : {n} lignes")

        n = conn.execute(text(
            "SELECT COUNT(*) FROM (SELECT race_key FROM Fact_Results GROUP BY race_key "
            "HAVING SUM(CAST(is_win AS INT)) <> 1) x")).scalar()
        log(f"    [info] courses sans exactement 1 vainqueur : {n}")
    return ok


# ----------------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="ETL F1 -> F1_DW (SQL Server)")
    ap.add_argument("--server", default=DEFAULT_SERVER, help=f"instance SQL Server (defaut : {DEFAULT_SERVER})")
    ap.add_argument("--database", default=DEFAULT_DATABASE)
    ap.add_argument("--driver", default=DEFAULT_DRIVER)
    ap.add_argument("--dry-run", action="store_true", help="transforme et verifie sans toucher a SQL Server")
    ap.add_argument("--no-fast", action="store_true", help="desactive fast_executemany (plus lent, plus sur)")
    args = ap.parse_args()

    t_start = time.time()
    log("=== ETL F1 -> F1_DW ===")
    log(f"Donnees : {CLEAN_DIR}")

    # ---- EXTRACT ----
    log("\n[1/4] Lecture des CSV nettoyes")
    status = read_clean("status.csv")
    drivers = read_clean("drivers.csv")
    constructors = read_clean("constructors.csv")
    circuits = read_clean("circuits.csv")
    races = read_clean("races.csv")
    results = read_clean("results.csv")
    pit_stops = read_clean("pit_stops.csv")

    # ---- TRANSFORM (dimensions) ----
    log("[2/4] Transformation des dimensions")
    dims = {
        "Dim_Status": build_dim_status(status),
        "Dim_Driver": build_dim_driver(drivers),
        "Dim_Constructor": build_dim_constructor(constructors),
        "Dim_Circuit": build_dim_circuit(circuits),
        "Dim_Race": build_dim_race(races),
    }
    # (table, colonne id d'origine, colonne cle surrogate, nom dans le dict des cles)
    key_specs = {
        "Dim_Status": ("status_id", "status_key", "status"),
        "Dim_Driver": ("driver_id", "driver_key", "driver"),
        "Dim_Constructor": ("constructor_id", "constructor_key", "constructor"),
        "Dim_Circuit": ("circuit_id", "circuit_key", "circuit"),
        "Dim_Race": ("race_id", "race_key", "race"),
    }
    expected = {t: len(df) for t, df in dims.items()}
    expected["Fact_Results"] = len(results)
    expected["Fact_PitStops"] = len(pit_stops)

    if args.dry_run:
        log("\n[3/4] DRY-RUN : pas de connexion SQL Server (cles surrogate simulees)")
        keys = {name: {nid: i + 1 for i, nid in enumerate(dims[t][nat])}
                for t, (nat, _, name) in key_specs.items()}
    else:
        log(f"\n[3/4] Chargement des dimensions dans {args.database} sur {args.server}")
        engine = make_engine(args.server, args.database, args.driver, fast=not args.no_fast)
        clear_tables(engine)
        keys = {}
        for table in ["Dim_Status", "Dim_Driver", "Dim_Constructor", "Dim_Circuit", "Dim_Race"]:
            load_table(engine, dims[table], table)
            nat, key, name = key_specs[table]
            keys[name] = fetch_keys(engine, table, nat, key)
            if table == "Dim_Status":
                log("  Classification des statuts (etape 4 de la feuille de route) :")
                classify_statuses(engine)

    # ---- TRANSFORM (faits) ----
    fact_results = build_fact_results(results, races, status, keys)
    fact_pitstops = build_fact_pitstops(pit_stops, results, keys)

    if args.dry_run:
        log("\n[4/4] DRY-RUN : resume des tables qui seraient chargees")
        for name, df in {**dims, "Fact_Results": fact_results, "Fact_PitStops": fact_pitstops}.items():
            log(f"  {name:<16} {len(df):>7} lignes, {df.shape[1]} colonnes")
        fr = fact_results
        log("\n  Controles sur les colonnes derivees :")
        log(f"    victoires = {int(fr['is_win'].sum())}, podiums = {int(fr['is_podium'].sum())}, "
            f"abandons = {int(fr['is_dnf'].sum())}")
        log(f"    positions_gained renseigne : {int(fr['positions_gained'].notna().sum())} lignes "
            f"(NULL si grid = 0 : {int((fr['grid'] == 0).sum())} lignes)")
        log(f"    pilotes sans nom complet : {int(dims['Dim_Driver']['full_name'].isna().sum())}")
        log(f"    decades : {sorted(dims['Dim_Race']['decade'].dropna().unique().tolist())}")
        log(f"\nDry-run termine en {time.time() - t_start:.1f}s - rien n'a ete ecrit.")
        return

    log("\n[4/4] Chargement des tables de faits")
    load_table(engine, fact_results, "Fact_Results")
    load_table(engine, fact_pitstops, "Fact_PitStops")

    log("\n=== Controle qualite ===")
    ok = quality_checks(engine, expected)
    log(f"\n{'ETL TERMINE SANS ERREUR' if ok else 'ETL TERMINE AVEC DES ERREURS (voir [ERR] ci-dessus)'}"
        f" en {time.time() - t_start:.1f}s")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
