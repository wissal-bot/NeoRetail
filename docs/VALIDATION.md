# Validation V3
La V2 a été exécutée sur Windows : 19 tests Python, 5 tests dbt, 11 modèles, 4 contrôles qualité, ingestion MinIO, offsets Kafka rattrapés, entraînement MLflow SQLite et affichage Streamlit. Ces résultats ne valent pas validation de la V3.

La V3 ajoute des snapshots dbt, des modèles web, un export Delta transactionnel (mono-écrivain), un inventaire JSON, des règles GE et une prévision à 14 jours. Le catalogue JSON n'est pas un Hive Metastore. Les tables Delta sont des publications des traitements DuckDB, pas le moteur de transformation. Les snapshots doivent être testés sur deux versions de référentiels. Les événements web sont agrégés par client/jour, pas par session réelle. Le modèle reste linéaire, autorisé par le sujet ; le MAPE est mesuré sans objectif garanti.

À terminer : metastore, Superset/Metabase, Data Docs GE, RBAC et audit effectifs, métriques/alertes, faits stocks, test DLQ/reprise, orchestration V3 et CI complète. Ne pas présenter ces éléments comme livrés.
