# Apre Blender pronto per lavorare con Claude tramite MCP.
# --online-mode vale solo per questa sessione di Blender: l'add-on MCP parte da solo
# (porta 9876) senza cambiare in modo permanente la preferenza "Allow Online Access".
#
# Uso:  .\_tools\blender-mcp.ps1                  scena vuota
#       .\_tools\blender-mcp.ps1 percorso\file.blend

param([string]$File)

# Il percorso di Blender viene da _tools\macchina.json (vedi macchina.ps1 e AVVIO.md).
. "$PSScriptRoot\macchina.ps1"
$blender = (Get-Macchina).blender
if (-not (Test-Path $blender)) { throw "Blender non trovato: $blender" }

$argomenti = @('--online-mode')
if ($File) { $argomenti += (Resolve-Path $File).Path }
Start-Process $blender -ArgumentList $argomenti
Write-Output "Blender avviato. L'MCP risponde su localhost:9876 dopo qualche secondo."
