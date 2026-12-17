# Build pacchettizzata di un gioco con Unreal Automation Tool (BuildCookRun).
# Serve al collaudo sulla build (metodo/12_collaudo.md, passo 5b): frame rate e livello si misurano
# anche sul gioco pacchettizzato, non solo nel PIE o nella finestra di prova-gioco.ps1.
# Uso:
#   _tools\build-gioco.ps1 -Gioco _sandbox\Faro
#   _tools\build-gioco.ps1 -Gioco Faro -Config Shipping
#   _tools\build-gioco.ps1 -Gioco _sandbox\Faro -Avvia          (apre il gioco pacchettizzato a build finita)
# Uscita: <gioco>\09_delivery\build\<Config>\Windows\<Progetto>.exe (fuori da git).
# Registro: <gioco>\08_test\build\build_<data>.log. Codici: 0 riuscita, 1 errore prima di partire, 2 build fallita.
param(
    [Parameter(Mandatory)][string]$Gioco,
    [ValidateSet('Development', 'Shipping')][string]$Config = 'Development',
    [switch]$Avvia,
    [string]$Risoluzione = '1600x900',
    [string]$Motore = ''
)
# Senza -Motore il percorso di Unreal viene da _tools\macchina.json (vedi macchina.ps1 e AVVIO.md).
if (-not $Motore) { . "$PSScriptRoot\macchina.ps1"; $Motore = (Get-Macchina).unreal }

$radice = Split-Path $PSScriptRoot -Parent
$cartella = if (Test-Path $Gioco) { (Resolve-Path $Gioco).Path } else { Join-Path $radice $Gioco }
$progetto = Get-ChildItem (Join-Path $cartella '07_progetti\unreal') -Recurse -Filter *.uproject -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $progetto) { Write-Error "Nessun progetto Unreal in $cartella\07_progetti\unreal"; exit 1 }

$uat = Join-Path $Motore 'Engine\Build\BatchFiles\RunUAT.bat'
if (-not (Test-Path $uat)) { Write-Error "RunUAT.bat non trovato in $Motore"; exit 1 }

# Una finestra di gioco aperta tiene bloccati i file: la cottura fallirebbe o leggerebbe file vecchi.
$aperti = @(Get-CimInstance Win32_Process -Filter "Name like 'UnrealEditor%'" |
    Where-Object { $_.CommandLine -and $_.CommandLine.ToLower().Contains($progetto.FullName.ToLower()) })
if (@($aperti | Where-Object { $_.CommandLine -match '\s-game(\s|$)' }).Count) {
    Write-Error "C'e' una finestra di gioco aperta su $($progetto.BaseName): chiuderla prima della build."; exit 1
}
if ($aperti.Count) {
    Write-Warning "Editor aperto su $($progetto.BaseName): la build cuoce i file su disco, non quelli in memoria. Salvare tutto prima (con la finestra di gioco chiusa)."
}

$uscita = Join-Path $cartella "09_delivery\build\$Config"
$registri = Join-Path $cartella '08_test\build'
New-Item -ItemType Directory -Force $uscita, $registri | Out-Null
$registro = Join-Path $registri ("build_{0}_{1}.log" -f $Config, (Get-Date -Format 'yyyy-MM-dd_HHmm'))

$argomenti = @(
    'BuildCookRun', "-project=`"$($progetto.FullName)`"", '-platform=Win64', "-clientconfig=$Config",
    '-cook', '-stage', '-pak', '-archive', "-archivedirectory=`"$uscita`"",
    '-noP4', '-utf8output', '-unattended', '-build'
)
# -build sempre: anche un progetto solo Blueprint diventa "con codice" se ha plugin come MetaHumanCharacter
# (UAT crea Target.cs temporanei e compila editor e gioco; serve Visual Studio). Senza codice la compilazione e' breve.
# Provato sul Faro il 2026-12-16: con -skipbuild e -nocompileeditor la build si fermava su FaroEditor.target mancante.
if ($Config -eq 'Shipping') { $argomenti += '-nodebuginfo' }

Write-Output "Build $Config di $($progetto.BaseName): registro in $registro"
$inizio = Get-Date
& cmd /c "`"$uat`" $($argomenti -join ' ')" *> $registro
$codice = $LASTEXITCODE
$durata = [int]((Get-Date) - $inizio).TotalMinutes

$exe = Get-ChildItem $uscita -Recurse -Filter "$($progetto.BaseName).exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($codice -ne 0 -or -not $exe) {
    Write-Output (Get-Content $registro -Tail 25)
    Write-Error "Build fallita (codice $codice, $durata min). Registro completo: $registro"; exit 2
}
$dimensione = [math]::Round(((Get-ChildItem $exe.DirectoryName -Recurse | Measure-Object Length -Sum).Sum / 1GB), 2)
Write-Output "Build riuscita in $durata min: $($exe.FullName) ($dimensione GB)"

# -Avvia: apre il gioco pacchettizzato in finestra. Prova annunciata e a schermo (metodo/12_collaudo.md, passo 4).
# Per il tempo di fotogramma: tasto della console e "stat fps" / "stat unit" (console attiva solo in Development).
if ($Avvia) {
    $rx, $ry = $Risoluzione -split 'x'
    $p = Start-Process $exe.FullName -ArgumentList '-windowed', "-ResX=$rx", "-ResY=$ry" -PassThru
    Write-Output "Gioco pacchettizzato avviato (processo $($p.Id)). Uscita: Alt+F4."
}
exit 0
