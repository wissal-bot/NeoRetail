# NeoRetail — candidat au rendu
Plateforme data omnicanale M2 Data Engineer. Données synthétiques reproductibles. Voir `docs/Architecture.pdf` et `docs/VALIDATION_FINALE.md`.

## Windows : démarrage
Conserver le stack Docker original démarré. Double-cliquer `START.cmd` (chemin original préconfiguré). Ou ouvrir PowerShell à la racine :
```powershell
Set-ExecutionPolicy -Scope Process RemoteSigned -Force
Unblock-File scripts/run_all.ps1
.\scripts\run_all.ps1 -ExistingEnv 'C:\Users\Steeve\Desktop\NeoRetail\NeoRetail\infra\.env'
```
Sur installation neuve, utiliser `-StartCore` sans ExistingEnv. Attendre la disponibilité des services avant de relancer si nécessaire. Ne pas supprimer les volumes. Le script installe les dépendances, génère les données, exécute les tests et traitements, publie Delta et Gold PostgreSQL et démarre les services de monitoring/BI. Superset nécessite une configuration des graphiques ; Airflow nécessite une recette distincte. Les secrets sont générés localement.

## Interfaces
Airflow 8082, MinIO 9001, Spark 8080, Superset 8088, Prometheus 9090, Grafana 3000. MLflow et Streamlit peuvent être lancés à la demande (voir recette). Les données ne doivent pas être exposées publiquement.

## État
Base V2 testée par l'équipe (19 tests Python, 16 résultats dbt, ingestion et BI locale). Extensions de cette archive : compilation et syntaxe YAML vérifiées uniquement. Voir recette pour les tests à réaliser et les limites. Aucun résultat de performance inventé.
