<#
Giro fisso di un personaggio nella finestra di gioco: fermo, camminata, corsa (Shift), salto, e vista da sotto camminando. Circa 40 secondi.
Uso, con la finestra gia' aperta da prova-gioco.ps1 e il livello caricato:
   .\_tools\forme_dure\collaudo_movimento.ps1 -Gioco _sandbox\ProvaRobot -Asset robot_manutenzione
Foto e foglio_movimento.png in 08_test\collaudo_<asset>\. Codici di uscita di gioca-finestra.ps1: 0 = prova valida.
#>
param([Parameter(Mandatory)][string]$Gioco, [Parameter(Mandatory)][string]$Asset)
$radice = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$g = if ([IO.Path]::IsPathRooted($Gioco)) { $Gioco } else { Join-Path $radice $Gioco }
$dove = "$g\08_test\collaudo_$Asset"; New-Item -ItemType Directory -Force $dove | Out-Null
$passi = 'attesa:800', 'foto:fermo.png',
    'giu:w', 'attesa:900', 'foto:camm1.png', 'attesa:170', 'foto:camm2.png', 'attesa:170', 'foto:camm3.png', 'su:w',
    'giu:a', 'attesa:700', 'foto:camm_lato.png', 'su:a', 'attesa:400',
    'giu:shift', 'giu:d', 'attesa:900', 'foto:corsa1.png', 'attesa:120', 'foto:corsa2.png', 'su:d', 'su:shift', 'attesa:500',
    'spazio', 'attesa:180', 'foto:salto1.png', 'attesa:250', 'foto:salto2.png', 'attesa:900', 'foto:atterrato.png',
    'mousev:-350', 'attesa:400', 'giu:s', 'attesa:700', 'foto:sotto1.png', 'attesa:200', 'foto:sotto2.png', 'su:s'
& "$PSScriptRoot\..\gioca-finestra.ps1" -Azioni $passi -Cartella $dove -Gioco $g
$esito = $LASTEXITCODE
if ($esito) { Write-Output "Prova non valida, codice $esito"; exit $esito }
$nomi = $passi | Where-Object { $_ -like 'foto:*' } | ForEach-Object { $_ -replace '^foto:|\.png$', '' }
uv run --no-project --with pillow python "$PSScriptRoot\foglio_gioco.py" $dove foglio_movimento.png @nomi
