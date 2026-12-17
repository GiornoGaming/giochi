# Bacheca del gioco (_docs/CONVENZIONI.md, "Bacheca del gioco"): scrive <Gioco>\bacheca\index.html.
#   _tools\bacheca.ps1 -Gioco _sandbox\Faro            genera la bacheca
#   _tools\bacheca.ps1 -Gioco _sandbox\Faro -Apri      e la apre nel browser
# Il lavoro lo fa _tools\bacheca.py (serve Python; Pillow per ridurre le immagini). La lancia cancello.ps1.
param(
    [Parameter(Mandatory)][string]$Gioco,
    [switch]$Apri
)
$ErrorActionPreference = 'Stop'
$radice = Split-Path $PSScriptRoot -Parent
$cartella = if (Test-Path $Gioco) { (Resolve-Path $Gioco).Path } else { Join-Path $radice $Gioco }
& python "$PSScriptRoot\bacheca.py" $cartella
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if ($Apri) { Start-Process (Join-Path $cartella 'bacheca\index.html') }
