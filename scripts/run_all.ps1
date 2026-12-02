param([string]$ExistingEnv = '', [switch]$SkipInstall, [switch]$StartCore)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
function Run { & $script:Python @args; if ($LASTEXITCODE -ne 0) { throw "Echec Python : $args" } }
if (!(Test-Path .venv/Scripts/python.exe)) { py -3.12 -m venv .venv; if ($LASTEXITCODE -ne 0) { throw 'venv' } }
$script:Python = (Resolve-Path .venv/Scripts/python.exe).Path
if (!$SkipInstall) { Run -m pip install -r requirements.txt }
Run -m pip check
if ($ExistingEnv) { Copy-Item $ExistingEnv infra/.env -Force }
Run scripts/bootstrap.py
Run scripts/demo_data.py
Run -m data_generator.generate_stock
if ($StartCore) { docker compose --env-file infra/.env -f infra/docker-compose.yml up -d --build; if ($LASTEXITCODE -ne 0) { throw "Docker core" } }
Run -m pytest tests -q
Get-Content infra/.env | ForEach-Object { if ($_ -match '^([^#=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($Matches[1],$Matches[2],'Process') } }
$env:MINIO_ENDPOINT='http://localhost:9000'
$env:RAW_PATH=(Resolve-Path data/raw).Path
$env:KAFKA_BOOTSTRAP='localhost:9092'
$started = Get-Date
Run -m scripts.run_batch
Run -m streaming.producer
Run -m streaming.consumer
Run -m scripts.export_bronze
Run -m quality.check
Push-Location dbt
try { & ../.venv/Scripts/dbt.exe build --profiles-dir .; if ($LASTEXITCODE -ne 0) { throw 'dbt build' }; & ../.venv/Scripts/dbt.exe docs generate --profiles-dir .; if ($LASTEXITCODE -ne 0) { throw 'dbt docs' } } finally { Pop-Location }
Run -m ml.train
Run -m ml.inference
Run -m quality.ge_check
Run -m scripts.publish
Run -m scripts.serve_gold
((Get-Date)-$started).TotalSeconds.ToString([Globalization.CultureInfo]::InvariantCulture) | Set-Content data/pipeline_seconds.txt
 docker compose -p neoretail-ops --env-file infra/.env -f infra/compose.ops.yml up -d --build
if ($LASTEXITCODE -ne 0) { throw 'Docker ops' }
Start-Process -FilePath $script:Python -ArgumentList '-m','scripts.metrics' -WorkingDirectory (Get-Location).Path
Write-Host 'Pipeline termine. Voir docs/VALIDATION_FINALE.md pour Airflow et Superset.' 
