"""DAG de vérification : confirme que l'environnement est bien installé.

À lancer une fois depuis l'interface Airflow (http://localhost:8080).
Il vérifie l'accès aux ressources du projet et à la base PostgreSQL "mspr".
"""
import os
from datetime import datetime

from airflow.sdk import dag, task


@dag(
    dag_id="verification_environnement",
    schedule=None,
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["setup"],
)
def verification_environnement():
    @task
    def lister_ressources():
        data_dir = os.environ["MSPR_DATA_DIR"]
        fichiers = []
        for racine, _, noms in os.walk(data_dir):
            for nom in noms:
                fichiers.append(os.path.relpath(os.path.join(racine, nom), data_dir))
        print(f"{len(fichiers)} fichiers trouvés dans {data_dir}")
        for f in sorted(fichiers):
            print(" -", f)
        if not fichiers:
            raise FileNotFoundError(f"Aucun fichier dans {data_dir}")

    @task
    def tester_postgres():
        from airflow.providers.postgres.hooks.postgres import PostgresHook

        version = PostgresHook(postgres_conn_id="mspr_db").get_first("SELECT version()")[0]
        print("Connexion OK :", version)

    @task
    def tester_librairies():
        import bs4
        import openpyxl
        import pandas
        import requests

        print("pandas", pandas.__version__)
        print("openpyxl", openpyxl.__version__)
        print("requests", requests.__version__)
        print("beautifulsoup4", bs4.__version__)

    lister_ressources() >> tester_postgres() >> tester_librairies()


verification_environnement()
