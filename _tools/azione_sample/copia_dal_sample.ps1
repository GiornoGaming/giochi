# Copia nel gioco le clip di un'azione presa da un progetto di esempio di Epic, con tutte le loro dipendenze.
# I file gia' presenti nel gioco non si toccano. Chiudere la finestra di gioco prima (i .uasset aperti sono bloccati).
#   _tools\azione_sample\copia_dal_sample.ps1 -Config <gioco>\07_progetti\unreal\azioni\<azione>.json
# Il JSON indica "progetto_sample" (il .uproject di esempio) e "progetto_gioco" (il .uproject del gioco).
param([Parameter(Mandatory)][string]$Config)
$c = Get-Content $Config -Raw -Encoding UTF8 | ConvertFrom-Json
# Il percorso di Unreal viene da _tools\macchina.json (vedi macchina.ps1 e AVVIO.md).
. "$PSScriptRoot\..\macchina.ps1"
$ue = Join-Path (Get-Macchina).unreal 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:AZIONE_CFG = (Resolve-Path $Config).Path
$env:AZIONE_DIP = [IO.Path]::ChangeExtension($env:AZIONE_CFG, '.dipendenze.json')
& $ue $c.progetto_sample -run=pythonscript -script="$PSScriptRoot\dipendenze.py" -unattended -nosplash | Select-String 'DIPENDENZE|Error' | Select-Object -Last 3
$da = Join-Path (Split-Path $c.progetto_sample) 'Content'
$a  = Join-Path (Split-Path $c.progetto_gioco) 'Content'
$nuovi = 0; $presenti = 0
foreach ($p in (Get-Content $env:AZIONE_DIP -Raw | ConvertFrom-Json)) {
    $rel = $p.Substring(6).Replace('/', '\')
    foreach ($est in '.uasset', '.uexp', '.ubulk', '.umap') {
        $src = Join-Path $da ($rel + $est)
        if (-not (Test-Path $src)) { continue }
        $dst = Join-Path $a ($rel + $est)
        if (Test-Path $dst) { $presenti++; continue }
        New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
        Copy-Item $src $dst; $nuovi++
    }
}
"Copiati $nuovi file, gia' presenti $presenti. Nell'editor aperto i nuovi file compaiono da soli nel Content Browser."
