# S5 - Environnement Big Data local : Apache Spark SQL

L’historique comporte 180 000 interactions entre des besoins de sourcing et des prestations candidates, réparties dans 12 fichiers CSV.gz. Un besoin peut être associé à plusieurs interactions. Le champ `channel` désigne le canal de l’interaction avec une prestation candidate. Certaines références d’archives ne figurent plus dans les catalogues disponibles ; leur rapprochement avec S1 à S4 n’est pas exigé. S5 n’est pas à intégrer dans la base consolidée MATCH DATA.

L’échantillon `../match_s5_echantillon_10000.csv` (UTF-8, séparateur virgule, même schéma) sert uniquement à découvrir la structure ; il ne constitue pas un historique complet ni la source des requêtes attendues. Les requêtes requises portent sur les 12 partitions dans Spark.

## Prérequis
- Docker Desktop ou Docker Engine avec Docker Compose opérationnel.
- 4 Go de RAM disponibles pour l’environnement (2 Go minimum pour le worker).
- Accès initial à l’image Docker Apache Spark 3.5.1, ou image déjà disponible sur le poste.

## Démarrage
Depuis le dossier `spark_bigdata` :
```bash
docker compose up -d spark-master spark-worker spark-client
```
Interfaces : Spark Master http://localhost:8080 ; Worker http://localhost:8081.

## Interroger la source
La vue `candidate_interactions` est temporaire et doit être enregistrée dans la même session que les requêtes. Pour une exploration interactive :
```bash
docker compose exec spark-client /opt/spark/bin/spark-sql --master spark://spark-master:7077 -i /opt/spark/sql/00_register_source.sql
```
Pour une exécution reproductible, compléter le fichier `sql/01_queries_a_completer.sql` ou créer un fichier SQL dans ce dossier puis utiliser, par exemple :
```bash
docker compose exec -T spark-client /opt/spark/bin/spark-sql --master spark://spark-master:7077 -i /opt/spark/sql/00_register_source.sql -f /opt/spark/sql/01_queries_a_completer.sql
```
Le script d’initialisation enregistre la vue et contrôle son chargement ; il ne réalise pas les analyses métier. La Squad produit ses propres requêtes et un script relançable d’extraction de résultats Spark. Le README du dépôt doit expliquer comment relancer le traitement. Deux à trois requêtes métier significatives suffisent ; un traitement exclusivement sous SQLite, pandas ou Excel ne démontre pas l’interrogation du système Big Data.

## Arrêt
```bash
docker compose down
```

Il n’est pas demandé d’administrer Spark ni de concevoir un cluster de production.
