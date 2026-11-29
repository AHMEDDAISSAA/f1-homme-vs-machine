
import pandas as pd
from pathlib import Path

# Chemins du projet
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)


# Colonnes de dates à convertir
DATE_COLUMNS = {
    "drivers.csv": ["dob"],
    "races.csv": [
        "date",
        "fp1_date",
        "fp2_date",
        "fp3_date",
        "quali_date",
        "sprint_date"
    ]
}

# Colonnes numériques à vérifier
NUMERIC_COLUMNS = {
    "constructor_results.csv": ["points"],
    "constructor_standings.csv": ["points"],
    "driver_standings.csv": ["points"],
    "results.csv": [
        "number", "grid", "position", "points",
        "milliseconds", "fastestLap", "rank",
        "fastestLapSpeed"
    ],
    "sprint_results.csv": [
        "number", "grid", "position", "points",
        "milliseconds", "fastestLap"
    ]
}


def clean_file(file_path):

    print("\nTraitement :", file_path.name)

    # Lecture du fichier brut
    df = pd.read_csv(file_path, na_values=[r"\N"])

    # 1. Conversion des dates
    date_columns = DATE_COLUMNS.get(file_path.name, [])

    for col in date_columns:
        if col in df.columns:
            before = df[col].notna().sum()

            df[col] = pd.to_datetime(
                df[col],
                errors="coerce",
                format="mixed"
            )

            invalid = before - df[col].notna().sum()

            print(f"{col} : {invalid} dates invalides")

    # 2. Conversion des colonnes numériques
    numeric_columns = NUMERIC_COLUMNS.get(file_path.name, [])

    for col in numeric_columns:
        if col in df.columns:

            before = df[col].notna().sum()

            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

            invalid = before - df[col].notna().sum()

            print(f"{col} : {invalid} valeurs invalides")

    # 3. Export dans data/clean
    output_path = CLEAN_DIR / file_path.name

    df.to_csv(output_path, index=False)

    print("Fichier exporté :", output_path)

    return df


def main():

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    print("Nombre de fichiers à traiter :", len(csv_files))

    for file_path in csv_files:
        clean_file(file_path)

    print("\nNettoyage des types terminé !")


if __name__ == "__main__":
    main()
