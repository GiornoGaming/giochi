# Prepara un gioco appena scaricato: cosa prendere su Fab e le nostre modifiche rifatte da sole (vedi prepara.py).
# Uso:  _tools\prepara.ps1 -Gioco Faro        (oppure doppio clic su PREPARA.bat nella cartella del gioco)
#       -Stato guarda e basta; -Rifai riesegue tutte le ricette
param(
    [Parameter(Mandatory)][string]$Gioco,
    [switch]$Stato, [switch]$Rifai, [switch]$NientePagina, [string]$Motore = ''
)
$radice = Split-Path $PSScriptRoot -Parent
$cartella = if (Test-Path $Gioco) { (Resolve-Path $Gioco).Path } else { Join-Path $radice $Gioco }
$elenco = Join-Path $cartella '00_design\da_scaricare.json'
$versione = if (Test-Path $elenco) { (Get-Content $elenco -Raw -Encoding UTF8 | ConvertFrom-Json).unreal } else { '' }

# Dove sta Unreal: macchina.json, poi il registro (Launcher di Epic), poi la cartella predefinita
$posti = @($Motore)
. "$PSScriptRoot\macchina.ps1"; $posti += (Get-Macchina).unreal
$posti += (Get-ItemProperty "HKLM:\SOFTWARE\EpicGames\Unreal Engine\$versione" -ErrorAction SilentlyContinue).InstalledDirectory
$installati = "$env:ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat"
if (Test-Path $installati) {
    $posti += (Get-Content $installati -Raw | ConvertFrom-Json).InstallationList | Where-Object { $_.AppName -eq "UE_$versione" } | ForEach-Object { $_.InstallLocation }
}
$Motore = $posti | Where-Object { $_ -and (Test-Path (Join-Path $_ 'Engine\Binaries\Win64\UnrealEditor.exe')) -and ((-not $versione) -or ((Get-Content (Join-Path $_ 'Engine\Build\Build.version') -Raw | ConvertFrom-Json | ForEach-Object { "$($_.MajorVersion).$($_.MinorVersion)" }) -eq $versione)) } | Select-Object -First 1
if (-not $Motore) { Write-Host "Non trovo Unreal $versione. Installalo dal Launcher di Epic, oppure scrivi dove sta in _tools\macchina.json (voce unreal)."; exit 1 }

# Il Python e' quello che arriva con Unreal: niente da installare. GG_PYTHON per usarne un altro.
$python = $env:GG_PYTHON
if (-not $python) { $python = Get-ChildItem (Join-Path $Motore 'Engine\Binaries\ThirdParty\Python3') -Recurse -Depth 3 -Filter python.exe | Select-Object -First 1 -ExpandProperty FullName }
$argomenti = @((Join-Path $PSScriptRoot 'prepara.py'), '--gioco', $cartella, '--motore', $Motore)
if ($Stato) { $argomenti += '--stato' }
if ($Rifai) { $argomenti += '--rifai' }
if ($NientePagina) { $argomenti += '--niente-pagina' }
& $python -B @argomenti
exit $LASTEXITCODE
