# Deja todo listo para grabar: datos de ejemplo, pestanas abiertas y la app corriendo (Ctrl+C para apagarla).
param([string]$Jira = "https://fiao-scrum-grupo.atlassian.net/jira/software/projects/BIB/boards/35/backlog")
Set-Location $PSScriptRoot
python docs/datos_demo.py
$repo = "https://github.com/ArianRomeroPiron/Proyecto-final"
Start-Process "http://127.0.0.1:5000/login"
Start-Process $Jira
Start-Process $repo
Start-Process "$repo/actions"
python app.py
