# MSPR-1

Projet MSPR : collecte, nettoyage et chargement de données issues de 5 sources (S1 à S5), orchestrés avec Airflow.

Ce README permet à **tout le monde d'avoir exactement le même environnement**, sous Windows, macOS ou Linux.

---

## Sommaire

1. [Ce dont tu as besoin](#1-ce-dont-tu-as-besoin)
2. [Récupérer le projet](#2-récupérer-le-projet)
3. [Environnement Python local](#3-environnement-python-local)
4. [Lancer Airflow et PostgreSQL avec Docker](#4-lancer-airflow-et-postgresql-avec-docker)
5. [Vérifier que tout marche](#5-vérifier-que-tout-marche)
6. [Utilisation au quotidien](#6-utilisation-au-quotidien)
7. [Organisation du projet](#7-organisation-du-projet)
8. [Problèmes fréquents](#8-problèmes-fréquents)

---

## 1. Ce dont tu as besoin

| Outil | Version | Vérifier avec |
|---|---|---|
| Git | toute version récente | `git --version` |
| Python | **3.11 minimum** (3.13 recommandé) | Windows : `python --version` · Mac/Linux : `python3 --version` |
| Docker + Docker Compose | Docker Compose v2 | `docker compose version` |

- **Windows / Mac** : installer [Docker Desktop](https://www.docker.com/products/docker-desktop/).
- **Linux** : installer Docker Engine et le plugin Compose ([doc officielle](https://docs.docker.com/engine/install/)).

> ⚠️ **Mémoire : Airflow a besoin d'au moins 4 Go de RAM alloués à Docker** (8 Go conseillés).
> En dessous, les conteneurs sont tués en boucle (voir [Problèmes fréquents](#8-problèmes-fréquents)).
> Vérifier avec : `docker info --format "{{.MemTotal}}"` (doit afficher au moins `4000000000`).

Pour changer la RAM, aller dans `Docker Desktop`, `Settings` et augmenter dans la section `VM resources` --> `Memory limit` à minimum 4 Go. 

---

## 2. Récupérer le projet

```bash
git clone https://github.com/Swonath/MSPR-1.git
cd MSPR-1
```

---

## 3. Environnement Python local

Sert à lancer des scripts et des notebooks **en dehors d'Airflow** (exploration des données, tests).
Chacun crée son propre `.venv` : il n'est **pas** envoyé sur GitHub.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> Si PowerShell refuse d'exécuter `Activate.ps1`, lancer une fois :
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Une fois le venv activé, `(.venv)` apparaît au début de la ligne de commande. Pour le quitter : `deactivate`.

### Ajouter une librairie

1. `pip install nom-du-paquet`
2. Mettre à jour `requirements.txt` :
   - Mac/Linux : `pip freeze > requirements.txt`
   - Windows : `pip freeze | Out-File -Encoding ascii requirements.txt`
     (⚠️ ne pas utiliser `>` dans PowerShell : il crée un fichier en UTF-16 illisible sur Mac/Linux)
3. Si la librairie sert aussi dans un DAG Airflow, l'ajouter dans `requirements-airflow.txt` puis reconstruire l'image (`docker compose build`).
4. Commit + push, et prévenir l'équipe de relancer `pip install -r requirements.txt`.

---

## 4. Lancer Airflow et PostgreSQL avec Docker

Docker garantit que tout le monde a les mêmes versions d'Airflow et de PostgreSQL, quel que soit son système.

### Ce qui est lancé

| Service | Rôle | Accès depuis ta machine |
|---|---|---|
| `airflow-apiserver` | Interface web d'Airflow | http://localhost:8080 (login `airflow` / mdp `airflow`) |
| `airflow-scheduler` | Lance les tâches des DAGs | — |
| `airflow-dag-processor` | Lit les fichiers du dossier `dags/` | — |
| `airflow-triggerer` | Gère les tâches en attente | — |
| `postgres` | Base interne d'Airflow (ne pas y toucher) | — |
| `postgres-data` | **Base du projet**, où charger les données | `localhost:5433`, user `mspr`, mdp `mspr`, base `mspr` |

### Première installation (une seule fois)

**1. Créer le fichier `.env`** à partir du modèle :

- Windows (PowerShell) : `Copy-Item .env.example .env`
- Mac : `cp .env.example .env`
- Linux : `cp .env.example .env` puis remplacer `50000` par ton identifiant, avec :
  ```bash
  sed -i "s/AIRFLOW_UID=50000/AIRFLOW_UID=$(id -u)/" .env
  ```
  (sinon les fichiers créés dans `logs/` appartiendront à root)

**2. Construire l'image et initialiser Airflow** (quelques minutes la première fois) :

```bash
docker compose build
docker compose up airflow-init
```

Attendre la fin : la dernière ligne doit être `airflow-init-1 exited with code 0`.

**3. Démarrer tous les services :**

```bash
docker compose up -d
```

Attendre 1 à 2 minutes, puis vérifier que tout est `healthy` :

```bash
docker compose ps
```

**4. Ouvrir** http://localhost:8080 et se connecter avec `airflow` / `airflow`.

---

## 5. Vérifier que tout marche

Un DAG de test est fourni : `verification_environnement`.

1. Dans l'interface Airflow, activer le DAG `verification_environnement` (interrupteur à gauche).
2. Cliquer sur ▶ (Trigger).
3. Les 3 tâches doivent passer au vert :
   - `lister_ressources` : les fichiers de `Resssources apprenants/` sont visibles depuis Airflow ;
   - `tester_postgres` : la connexion à la base du projet fonctionne ;
   - `tester_librairies` : pandas, openpyxl, requests et beautifulsoup4 sont installés.

En ligne de commande, la même vérification :

```bash
docker compose exec airflow-scheduler airflow dags test verification_environnement
```

---

## 6. Utilisation au quotidien

| Action | Commande |
|---|---|
| Démarrer | `docker compose up -d` |
| Arrêter (les données sont conservées) | `docker compose down` |
| Voir l'état des services | `docker compose ps` |
| Voir les logs d'un service | `docker compose logs -f airflow-scheduler` |
| Reconstruire après modif de `requirements-airflow.txt` ou du `Dockerfile` | `docker compose build` puis `docker compose up -d` |
| Lancer une commande Airflow | `docker compose exec airflow-scheduler airflow <commande>` |
| Ouvrir un terminal SQL sur la base du projet | `docker compose exec postgres-data psql -U mspr -d mspr` |
| **Tout réinitialiser** (⚠️ efface les bases) | `docker compose down -v` |

### Écrire un DAG

- Mettre les fichiers `.py` dans `dags/` : Airflow les détecte automatiquement (environ 30 s).
- Les ressources du projet sont disponibles dans le conteneur, **en lecture seule**, dans `/opt/airflow/data`
  (variable d'environnement `MSPR_DATA_DIR`). Exemple :
  `/opt/airflow/data/S2_catalogues_prestations/match_s2_catalogue_prestations_2025.csv`
- Pour écrire dans la base du projet, utiliser la connexion `mspr_db` (déjà configurée) :

```python
from airflow.providers.postgres.hooks.postgres import PostgresHook

hook = PostgresHook(postgres_conn_id="mspr_db")
engine = hook.get_sqlalchemy_engine()
df.to_sql("ma_table", engine, if_exists="replace", index=False)
```

### Se connecter à la base du projet depuis ta machine

Depuis DBeaver, pgAdmin, VS Code ou un script Python du `.venv` :

```
hôte : localhost    port : 5433    base : mspr    utilisateur : mspr    mot de passe : mspr
```

```python
import psycopg2
conn = psycopg2.connect(host="localhost", port=5433, dbname="mspr", user="mspr", password="mspr")
```

---

## 7. Organisation du projet

```
MSPR-1/
├── Resssources apprenants/     # Données sources S1 à S5 (fournies, ne pas modifier)
├── dags/                       # DAGs Airflow (notre code)
├── plugins/                    # Plugins Airflow (optionnel)
├── config/                     # Config Airflow (optionnel)
├── logs/                       # Logs Airflow (ignoré par Git)
├── docker-compose.yaml         # Airflow + PostgreSQL
├── Dockerfile                  # Image Airflow + nos librairies
├── requirements.txt            # Librairies du .venv local (versions figées)
├── requirements-airflow.txt    # Librairies ajoutées dans l'image Airflow
├── .env.example                # Modèle du fichier .env (à copier)
└── .gitignore
```

**Versions figées pour tout le monde :** Airflow 3.4.1, PostgreSQL 16, Python 3.13 dans l'image Airflow, et les versions de `requirements.txt` pour le `.venv`.

### Les 5 sources de données

| Source | Contenu | Format |
|---|---|---|
| S1 | Référentiel partenaires | SQLite |
| S2 | Catalogues de prestations 2024 / 2025 / ajouts 2026 | XLSX, CSV |
| S3 | Portail partenaires (API REST simulée) | JSON, NDJSON — voir `README_SERVICE_REST.md` |
| S4 | Pages publiques (scraping HTTP) | HTML zippé — voir `README_SCRAPING_HTTP.md` |
| S5 | Historique des sollicitations (Big Data / Spark) | CSV, CSV.GZ — voir `README_SPARK_SQL.md` |

---

## 8. Problèmes fréquents

### Les conteneurs redémarrent en boucle / une tâche s'arrête avec le code 137

Docker n'a pas assez de mémoire : le système tue les processus Airflow. Il faut **au moins 4 Go** pour Docker.

- **Docker Desktop (Windows / Mac)** : *Settings → Resources → Memory* → 4 Go ou plus → *Apply & restart*.
- **Windows avec WSL 2** (si le réglage n'apparaît pas dans Docker Desktop) : créer ou modifier le fichier
  `C:\Users\<ton_nom>\.wslconfig` :
  ```ini
  [wsl2]
  memory=6GB
  ```
  puis dans PowerShell : `wsl --shutdown` et relancer Docker Desktop.
- Arrêter les autres projets Docker qui tournent en même temps (`docker ps` pour les voir).

### `Bind for 0.0.0.0:8080 failed: port is already allocated`

Le port est déjà utilisé (par exemple par un autre Airflow). Changer le port dans `.env` :

```
AIRFLOW_PORT=8081
```

puis `docker compose up -d` et ouvrir http://localhost:8081. Même principe pour la base avec `DATA_DB_PORT`.

### Le DAG n'apparaît pas dans l'interface

- Attendre 30 secondes à 1 minute.
- Voir les erreurs d'import : `docker compose exec airflow-scheduler airflow dags list-import-errors`

### `-m : Le terme «-m» n'est pas reconnu` (Windows)

Il manque `python` devant : écrire `python -m pip ...`.

### `ERROR: To modify pip, please run ...` (Windows)

Mettre pip à jour avec `python -m pip install --upgrade pip` (et non `pip install --upgrade pip`).

### Linux : `Permission denied` sur `logs/`

`AIRFLOW_UID` n'est pas configuré dans `.env` : refaire l'étape 1 de la [première installation](#première-installation-une-seule-fois), puis `docker compose down` et `docker compose up airflow-init`.
