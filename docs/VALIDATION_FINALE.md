# Recette finale — NeoRetail

## Lancement
Sur Windows, conserver l'infrastructure originale en cours d'exécution. Double-cliquer START.cmd (chemin original préconfiguré). Sur une autre machine, utiliser PowerShell depuis la racine : `Unblock-File scripts/run_all.ps1` puis `./scripts/run_all.ps1 -StartCore`. Ne pas démarrer une deuxième infrastructure sur les mêmes ports. Le script s'arrête sur erreur ; conserver le message exact. Les secrets sont dans infra/.env, jamais dans Git.

## Vérifications à réaliser
- Docker : `docker ps`, services sains ; MinIO console localhost:9001, vérifier les journaux `_delta_log` dans les trois buckets.
- Airflow : l'ancien stack monte l'ancien dossier. Pour tester les DAG finaux, arrêter l'ancien stack avec `docker compose stop` depuis son dossier infra, puis relancer le compose final avec `-StartCore` (sans supprimer les volumes). Dans localhost:8082, déclencher `neoretail_batch`, vérifier les cinq tâches et relancer. Le pipeline local automatisé n'est pas une exécution Airflow complète.
- Kafka : vérifier le lag du groupe bronze-v1, puis injecter un message JSON invalide et vérifier clickstream-dlq. Rejouer après interruption ; les fichiers sont nommés par partition/offset.
- dbt : vérifier les snapshots après modification d'un produit et d'un client, relancer le batch puis dbt build. Consulter dbt/target/index.html via `dbt docs serve` depuis dbt.
- GE : consulter data/ge_results.json et les Data Docs dans data/ge/gx/uncommitted/data_docs/local_site/index.html (emplacement selon version). Contrôler une anomalie volontaire sur une copie de données.
- MLflow : `.venv/Scripts/mlflow.exe ui --backend-store-uri sqlite:///data/mlflow.db --port 5000`. Vérifier runs, modèle enregistré, MAPE et baseline. Aucun objectif MAPE n'est garanti.
- Superset : localhost:8088, admin, mot de passe SUPERSET_ADMIN_PASSWORD dans infra/.env. Ajouter une base PostgreSQL avec URI `postgresql+psycopg2://neoretail_reader:<BI_READER_PASSWORD>@host.docker.internal:5432/<POSTGRES_DB>`. Créer les datasets neoretail_gold.gold_kpis, gold_daily, gold_forecast, fct_stock. Créer 5 graphiques (CA, unités, ratio événements achat, rupture, prévision) et les réunir dans un dashboard. Le ratio événements achat n'est pas un taux de conversion de sessions. La configuration des graphiques est manuelle.
- Grafana : localhost:3000, admin, GRAFANA_PASSWORD. Dashboard NeoRetail — SLO. Prometheus localhost:9090, vérifier targets et alertes. Arrêter l'exporter pour simuler ExporterUnavailable, attendre une minute, relancer `python -m scripts.metrics`.
- RBAC : connecter le lecteur PostgreSQL et vérifier SELECT autorisé dans neoretail_gold, INSERT refusé. Journal applicatif de publication dans neoretail_catalog.audit ; audit exhaustif des lectures non implémenté.
- Git : `git status --short`, vérifier absence de .env, données et artefacts ML avant commit. CI doit être verte après push.

## Limites
Le catalogue PostgreSQL est un metastore local simplifié, pas Hive. Delta est publié après transformations DuckDB, pas lu directement par dbt. Les données sont synthétiques. Le stockage batch est un snapshot de fichier complet, pas une ingestion incrémentale quotidienne robuste. Les services supplémentaires, GE, Delta, XGBoost et CI n'ont pas été exécutés dans l'environnement de création de cette archive. Ne pas présenter ces éléments comme validés avant recette. Spark est disponible mais le consumer Python est utilisé. Les KPI BI sont à configurer dans Superset. Les alertes Prometheus sont locales, sans notification externe. Les rôles ne couvrent pas encore tous les services.
