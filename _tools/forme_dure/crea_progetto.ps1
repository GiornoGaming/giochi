<#
Crea il progetto Unreal di un gioco dal template Third Person (Blueprint), con manichino, input e server MCP attivi.
Uso:  .\_tools\forme_dure\crea_progetto.ps1 -Gioco _sandbox\ProvaRobot
Esce: <gioco>\07_progetti\unreal\<NomeGioco>\<NomeGioco>.uproject. Se esiste gia' non tocca niente.
Il livello L_<NomeGioco> lo crea poi unreal_personaggio.py. Manichino e template sono di Epic: mai in un repository pubblico (TERZI.md).
#>
param([Parameter(Mandatory)][string]$Gioco)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\macchina.ps1"
$radice = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not [IO.Path]::IsPathRooted($Gioco)) { $Gioco = Join-Path $radice $Gioco }
if (-not (Test-Path "$Gioco\00_design")) { throw "Non e' un gioco (manca 00_design): $Gioco" }
$nome = Split-Path -Leaf $Gioco
$dest = "$Gioco\07_progetti\unreal\$nome"
if (Test-Path "$dest\*.uproject") { Write-Output "Esiste gia': $dest"; return }
$ue = (Get-Macchina).unreal
$t = "$ue\Templates\TP_ThirdPersonBP"; $r = "$ue\Templates\TemplateResources\High"
foreach ($p in $t, "$r\Characters\Content", "$r\Input\Content", "$r\LevelPrototyping\Content") { if (-not (Test-Path $p)) { throw "Manca nel motore: $p (template non installati?)" } }

New-Item -ItemType Directory -Force "$dest\Content" | Out-Null
Copy-Item "$t\Content\*" "$dest\Content" -Recurse
New-Item -ItemType Directory -Force "$dest\Config" | Out-Null
Copy-Item "$t\Config\*.ini" "$dest\Config" -Exclude 'TemplateDefs.ini', 'config.ini'
foreach ($c in 'Characters', 'Input', 'LevelPrototyping') {
    New-Item -ItemType Directory -Force "$dest\Content\$c" | Out-Null
    Copy-Item "$r\$c\Content\*" "$dest\Content\$c" -Recurse
}
$utf8 = New-Object Text.UTF8Encoding $false
$ini = "$dest\Config\DefaultEngine.ini"
$s = [IO.File]::ReadAllText($ini)
$s = $s -replace 'TP_ThirdPersonBP', $nome
$mappa = "/Game/$nome/Maps/L_$nome.L_$nome"
foreach ($k in 'EditorStartupMap', 'GameDefaultMap') {
    if ($s -match "(?m)^$k=") { $s = $s -replace "(?m)^$k=.*?(\r?)$", "$k=$mappa`$1" }
    else { $s = $s -replace '(\[/Script/EngineSettings\.GameMapsSettings\]\r?\n)', "`$1$k=$mappa`r`n" }
}
[IO.File]::WriteAllText($ini, $s, $utf8)
$versione = (Get-Content "$ue\Engine\Build\Build.version" -Raw | ConvertFrom-Json)
$p = [ordered]@{ FileVersion = 3; EngineAssociation = "$($versione.MajorVersion).$($versione.MinorVersion)"; Category = ''; Description = $nome; Plugins = @(
    [ordered]@{ Name = 'ModelingToolsEditorMode'; Enabled = $true; TargetAllowList = @('Editor') }) }
foreach ($n in 'GameplayStateTree', 'ControlRig', 'FullBodyIK', 'ModelContextProtocol', 'AllToolsets') { $p.Plugins += [ordered]@{ Name = $n; Enabled = $true } }
[IO.File]::WriteAllText("$dest\$nome.uproject", ($p | ConvertTo-Json -Depth 5), $utf8)
Write-Output "Creato: $dest\$nome.uproject"
