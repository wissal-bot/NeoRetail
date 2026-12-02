# Décisions d'architecture
1. MinIO + Delta-rs : stockage objet portable et journal transactionnel ; écriture mono-processus, pas de concurrence garantie.
2. Kafka + Python : reprise par offsets, simplicité de démonstration ; Spark reste disponible pour évolution.
3. dbt + DuckDB : transformations SQL locales reproductibles ; publication Delta distincte, pas de moteur distribué.
4. PostgreSQL : catalogue local et couche de service BI ; pas de Hive Metastore, séparation logique des schémas et lecteur dédié.
5. XGBoost + MLflow SQLite : suivi et registry local ; découpage chronologique, comparaison naïve, horizon 14 jours, pas de garantie de précision.
