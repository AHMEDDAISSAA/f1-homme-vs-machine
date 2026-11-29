
import pandas as pd
from pathlib import Path

# Chemin du dossier contenant les données nettoyées
DATA_DIR = Path("data/clean")


def check_foreign_key(
    child_file,
    child_column,
    parent_file,
    parent_column
):
    """
    Vérifie que les identifiants d'une table
    existent dans la table référencée.
    """

    child_path = DATA_DIR / child_file
    parent_path = DATA_DIR / parent_file

    child_df = pd.read_csv(child_path)
    parent_df = pd.read_csv(parent_path)

    # Récupérer les identifiants
    child_ids = set(child_df[child_column].dropna())
    parent_ids = set(parent_df[parent_column].dropna())

    # Identifier les valeurs qui n'existent pas dans la table parent
    invalid_ids = child_ids - parent_ids

    print("\n-----------------------------------")
    print(f"Vérification : {child_file}")
    print(f"Colonne vérifiée : {child_column}")
    print(f"Table de référence : {parent_file}")

    if len(invalid_ids) == 0:
        print("Résultat : OK - Tous les identifiants existent.")
    else:
        print("Résultat : ERREUR - Identifiants introuvables.")
        print(f"Nombre d'identifiants invalides : {len(invalid_ids)}")
        print(f"Exemples : {list(invalid_ids)[:10]}")


def main():

    print("DEBUT DE LA VERIFICATION DE L'INTEGRITE")

    # Relations principales de results.csv
    check_foreign_key(
        "results.csv", "driverId",
        "drivers.csv", "driverId"
    )

    check_foreign_key(
        "results.csv", "constructorId",
        "constructors.csv", "constructorId"
    )

    check_foreign_key(
        "results.csv", "raceId",
        "races.csv", "raceId"
    )

    check_foreign_key(
        "results.csv", "statusId",
        "status.csv", "statusId"
    )

    # Relations supplémentaires
    check_foreign_key(
        "qualifying.csv", "driverId",
        "drivers.csv", "driverId"
    )

    check_foreign_key(
        "qualifying.csv", "raceId",
        "races.csv", "raceId"
    )

    check_foreign_key(
        "lap_times.csv", "driverId",
        "drivers.csv", "driverId"
    )

    check_foreign_key(
        "lap_times.csv", "raceId",
        "races.csv", "raceId"
    )

    check_foreign_key(
        "pit_stops.csv", "driverId",
        "drivers.csv", "driverId"
    )

    check_foreign_key(
        "pit_stops.csv", "raceId",
        "races.csv", "raceId"
    )

    print("\nVERIFICATION TERMINEE !")


if __name__ == "__main__":
    main()
