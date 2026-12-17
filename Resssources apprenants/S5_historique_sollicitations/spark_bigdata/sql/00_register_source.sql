-- Enregistrement de la source S5 dans Spark SQL.
-- Ce script prépare uniquement la vue ; les requêtes métier sont à écrire par la Squad.

CREATE OR REPLACE TEMP VIEW candidate_interactions
USING csv
OPTIONS (
  path '/opt/spark/data/*.csv.gz',
  header 'true',
  inferSchema 'true',
  mode 'PERMISSIVE'
);

DESCRIBE candidate_interactions;
SELECT COUNT(*) AS nb_lignes FROM candidate_interactions;
