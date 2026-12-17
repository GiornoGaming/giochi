# Installa il plugin VibeUE in un gioco, alla versione letta e provata (_docs/STRUMENTI.md, "Confronto").
# VibeUE estende il server MCP di Epic con cio' che manca: timeline in loop o a colori, Landscape e foliage,
# terreno da dati reali, SoundCue, StateTree e Behavior Tree. Si installa in un gioco solo con l'ok dell'utente.
# Uso:
#   _tools\installa-vibeue.ps1 -Gioco _sandbox\Faro
#   _tools\installa-vibeue.ps1 -Gioco Faro -Reinstalla     (sostituisce una copia di altra versione o senza marca)
# Fa: scarica VibeUE al commit fissato sotto (cache in <strumenti_esterni>\_scaricati\VibeUE_<commit>),
# copia nel Plugins\VibeUE del progetto solo i pezzi del plugin (niente .git, scripts, test_prompts),
# compila l'editor del progetto. Registro in <gioco>\08_test\build\vibeue_<data>.log.
# Codici: 0 riuscito o gia' installato, 1 errore prima di compilare, 2 compilazione fallita.
#
# Aggiornare VibeUE: leggere il codice della versione nuova (rete, processi, file cancellati, avvio del modulo),
# poi cambiare $Commit e $Ramo qui sotto e la riga in _docs/STRUMENTI.md. Mai una versione non letta.
param(
    [Parameter(Mandatory)][string]$Gioco,
    [switch]$Reinstalla,
    [string]$Motore = ''
)
$Commit = 'e29c705'          # ramo 5-9 del 2026-12-15, letto e provato sul Faro il 2026-12-16
$Ramo = '5-9'                # ramo per Unreal 5.9
$Sorgente = 'https://github.com/kevinpbuckley/VibeUE.git'
$Pezzi = 'Source', 'Content', 'Resources', 'Skills', 'Config', 'VibeUE.uplugin', 'LICENSE', 'README.md'

. "$PSScriptRoot\macchina.ps1"
$macchina = Get-Macchina
if (-not $Motore) { $Motore = $macchina.unreal }

$radice = Split-Path $PSScriptRoot -Parent
$cartella = if (Test-Path $Gioco) { (Resolve-Path $Gioco).Path } else { Join-Path $radice $Gioco }
$progetto = Get-ChildItem (Join-Path $cartella '07_progetti\unreal') -Recurse -Filter *.uproject -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $progetto) { Write-Error "Nessun progetto Unreal in $cartella\07_progetti\unreal"; exit 1 }
$buildBat = Join-Path $Motore 'Engine\Build\BatchFiles\Build.bat'
if (-not (Test-Path $buildBat)) { Write-Error "Build.bat non trovato in $Motore"; exit 1 }

$destinazione = Join-Path $progetto.DirectoryName 'Plugins\VibeUE'
$marca = Join-Path $destinazione 'VIBEUE_COMMIT.txt'
if ((Test-Path $marca) -and ((Get-Content $marca -TotalCount 1).Trim() -eq $Commit) -and -not $Reinstalla) {
    Write-Output "VibeUE $Commit e' gia' installato in $($progetto.BaseName). Niente da fare."; exit 0
}
if ((Test-Path $destinazione) -and -not $Reinstalla) {
    Write-Error "In $destinazione c'e' gia' un VibeUE di altra versione o senza marca: rilanciare con -Reinstalla per sostituirlo."; exit 1
}

# La compilazione sostituisce la DLL del plugin: con l'editor aperto e' bloccata (e il non salvato andrebbe perso).
$aperti = @(Get-CimInstance Win32_Process -Filter "Name like 'UnrealEditor%'" |
    Where-Object { $_.CommandLine -and $_.CommandLine.ToLower().Contains($progetto.FullName.ToLower()) })
if ($aperti.Count) { Write-Error "Unreal e' aperto su $($progetto.BaseName): salvare, chiudere l'editor e rilanciare."; exit 1 }

# Scarico al commit fissato, una volta per macchina. Si verifica che la copia sia proprio quel commit.
$cache = Join-Path $macchina.strumenti_esterni "_scaricati\VibeUE_$Commit"
if (-not (Test-Path (Join-Path $cache 'VibeUE.uplugin'))) {
    Write-Output "Scarico VibeUE ($Ramo, $Commit) in $cache"
    New-Item -ItemType Directory -Force $cache | Out-Null
    git -C $cache init -q
    git -C $cache fetch -q --depth 200 $Sorgente $Ramo
    git -C $cache -c advice.detachedHead=false checkout -q $Commit
    if ($LASTEXITCODE -ne 0) { Write-Error "Commit $Commit non trovato nel ramo $Ramo di $Sorgente"; exit 1 }
}
$testa = (git -C $cache rev-parse HEAD).Trim()
if (-not $testa.StartsWith($Commit)) { Write-Error "La copia in $cache e' a $testa, non a ${Commit}: cancellarla e rilanciare."; exit 1 }

if (Test-Path $destinazione) { Remove-Item -Recurse -Force $destinazione }
New-Item -ItemType Directory -Force $destinazione | Out-Null
foreach ($pezzo in $Pezzi) { Copy-Item -Recurse (Join-Path $cache $pezzo) $destinazione }
Set-Content -Encoding utf8 $marca "$Commit`r`nramo $Ramo, installato il $(Get-Date -Format 'yyyy-MM-dd') da _tools\installa-vibeue.ps1"

$registri = Join-Path $cartella '08_test\build'
New-Item -ItemType Directory -Force $registri | Out-Null
$registro = Join-Path $registri ("vibeue_{0}.log" -f (Get-Date -Format 'yyyy-MM-dd_HHmm'))
Write-Output "Compilo $($progetto.BaseName)Editor con VibeUE: registro in $registro"
$inizio = Get-Date
& cmd /c "`"$buildBat`" $($progetto.BaseName)Editor Win64 Development -Project=`"$($progetto.FullName)`" -WaitMutex" *> $registro
$codice = $LASTEXITCODE
$durata = [int]((Get-Date) - $inizio).TotalSeconds
if ($codice -ne 0) {
    Write-Output (Get-Content $registro -Tail 25)
    Write-Error "Compilazione fallita (codice $codice, $durata s). Registro: $registro"; exit 2
}
Write-Output "VibeUE $Commit installato e compilato in $durata s. All'apertura dell'editor i toolset VibeUE.* compaiono nell'MCP."
exit 0
