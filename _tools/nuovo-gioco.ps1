<#
Crea un nuovo gioco copiando _template.
Uso:  .\_tools\nuovo-gioco.ps1 -Nome TorreDelBottino
      .\_tools\nuovo-gioco.ps1 -Nome PipelineTest -Sandbox
#>
param(
    [Parameter(Mandatory)][string]$Nome,
    [switch]$Sandbox
)
$ErrorActionPreference = 'Stop'

if ($Nome -cnotmatch '^[A-Z][A-Za-z0-9]{2,30}$') {
    throw "Nome non valido: '$Nome'. Usa PascalCase, solo lettere e numeri, 3-31 caratteri (es. TorreDelBottino)."
}

$radice   = Split-Path -Parent $PSScriptRoot
$template = Join-Path $radice '_template'
$dest     = if ($Sandbox) { Join-Path $radice "_sandbox\$Nome" } else { Join-Path $radice $Nome }

if (Test-Path $dest) { throw "Esiste gia': $dest" }

Copy-Item $template $dest -Recurse
$data = Get-Date -Format 'yyyy-MM-dd'
Get-ChildItem $dest -Recurse -File -Include *.md,*.py,*.html,*.json | ForEach-Object {
    $t = [IO.File]::ReadAllText($_.FullName)
    $t = $t.Replace('__NOME_GIOCO__', $Nome).Replace('__DATA__', $data).Replace('__RADICE_GIOCO__', $dest)
    [IO.File]::WriteAllText($_.FullName, $t, (New-Object Text.UTF8Encoding $false))
}

$nCartelle = (Get-ChildItem $dest -Recurse -Directory).Count
Write-Output "Creato: $dest ($nCartelle cartelle)"

# Controllo della struttura (regola 13): stesse cartelle e stessi file del template, nessun segnaposto rimasto.
$attesi  = Get-ChildItem $template -Recurse | ForEach-Object { $_.FullName.Substring($template.Length) }
$trovati = Get-ChildItem $dest -Recurse | ForEach-Object { $_.FullName.Substring($dest.Length) }
$mancanti = @($attesi | Where-Object { $trovati -notcontains $_ })
$segnaposto = @(Get-ChildItem $dest -Recurse -File -Include *.md,*.py,*.html,*.json |
    Select-String -Pattern '__NOME_GIOCO__|__DATA__|__RADICE_GIOCO__' -List | ForEach-Object { $_.Path })
if ($mancanti.Count -or $segnaposto.Count) {
    if ($mancanti.Count)   { Write-Output "Mancano rispetto al template: $($mancanti -join ', ')" }
    if ($segnaposto.Count) { Write-Output "Segnaposto non sostituiti in: $($segnaposto -join ', ')" }
    Write-Error 'Struttura incompleta.'; exit 1
}
Write-Output "Struttura completa: $($attesi.Count) voci come nel template, nessun segnaposto rimasto."
