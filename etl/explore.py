
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
DOCS_DIR = BASE_DIR / "docs"

DOCS_DIR.mkdir(parents=True, exist_ok=True)


def explore_csv(file_path):

    df = pd.read_csv(file_path, na_values=[r"\N"])

    report = []

    report.append(f"## {file_path.name}\n")
    report.append(f"- Nombre de lignes : {df.shape[0]}")
    report.append(f"- Nombre de colonnes : {df.shape[1]}")
    report.append(f"- Doublons complets : {df.duplicated().sum()}")

    report.append("\n### Valeurs manquantes\n")

    missing = df.isnull().sum()
    for column, count in missing.items():
        if count > 0:
            report.append(f"- {column} : {count}")

    report.append("\n### Types des colonnes\n")

    for column, dtype in df.dtypes.items():
        report.append(f"- {column} : {dtype}")

    report.append("\n---\n")

    print(f"Exploration terminée : {file_path.name}")

    return report


def main():

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    all_reports = [
        "# Rapport d'exploration des données F1\n",
        f"Nombre de fichiers : {len(csv_files)}\n"
    ]

    total_rows = 0

    for file_path in csv_files:

        df = pd.read_csv(file_path, na_values=[r"\N"])

        total_rows += len(df)

        all_reports.extend(explore_csv(file_path))

    all_reports.insert(
        2,
        f"Nombre total d'enregistrements : {total_rows}\n"
    )

    report_path = DOCS_DIR / "exploration.md"

    report_path.write_text(
        "\n".join(all_reports),
        encoding="utf-8"
    )

    print("\nExploration terminée !")
    print("Rapport créé :", report_path)


if __name__ == "__main__":
    main()
