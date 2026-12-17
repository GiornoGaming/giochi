# Controlla che questa macchina sia pronta per lavorare sul repository. Non installa niente:
# dice cosa c'e' e cosa manca. L'unica cosa che scrive e' l'hook di git (copia di _tools\hooks\pre-commit).
# Uso:  .\_tools\avvio.ps1          (vedi AVVIO.md)
$radice = Split-Path -Parent $PSScriptRoot
. "$PSScriptRoot\macchina.ps1"
$m = Get-Macchina
$righe = New-Object System.Collections.Generic.List[object]
function Voce([string]$Nome, [bool]$Ok, [string]$Nota, [bool]$Obbligatorio = $true) {
    $esito = if ($Ok) { 'OK' } elseif ($Obbligatorio) { 'MANCA' } else { 'facoltativo' }
    $script:righe.Add([pscustomobject]@{ Voce = $Nome; Esito = $esito; Nota = $Nota })
}
function Comando([string]$nome) { [bool](Get-Command $nome -ErrorAction SilentlyContinue) }

Voce 'git' (Comando git) 'serve per tutto'
$lfs = $false; if (Comando git) { git lfs version *> $null; $lfs = ($LASTEXITCODE -eq 0) }
Voce 'Git LFS' $lfs 'file binari pesanti (.gitattributes)'
Voce 'File di macchina' (Test-Path "$PSScriptRoot\macchina.json") 'copia _tools\macchina.esempio.json in _tools\macchina.json e correggi i percorsi'
Voce 'Unreal' (Test-Path (Join-Path $m.unreal 'Engine\Binaries\Win64\UnrealEditor.exe')) $m.unreal
Voce 'Blender' (Test-Path $m.blender) $m.blender
$py = Comando python
Voce 'Python' $py 'script di misura, concept, audio'
$pacchetti = $false
if ($py) { python -c "import PIL, numpy" *> $null; $pacchetti = ($LASTEXITCODE -eq 0) }
Voce 'Pacchetti Python' $pacchetti 'pip install -r requirements.txt'
Voce 'ffmpeg' (Comando ffmpeg) 'strumenti audio'
Voce 'uv' (Comando uv) 'server MCP di Blender' $false
Voce '.mcp.json' (Test-Path "$radice\.mcp.json") 'copia .mcp.esempio.json in .mcp.json e correggi il percorso'
$chiave = [bool]$env:GEMINI_API_KEY -or ($m.file_chiave_gemini -and (Test-Path $m.file_chiave_gemini))
Voce 'Chiave Gemini' $chiave 'variabile GEMINI_API_KEY, oppure file fuori dal repository indicato in macchina.json; serve solo per i concept' $false
Voce 'Campioni di Unreal' (Test-Path $m.campioni_unreal) "$($m.campioni_unreal) (progetti di esempio, vedi _docs\FAB-PUNTI-DI-PARTENZA.md)" $false
Voce 'CLAUDE.local.md' (Test-Path "$radice\CLAUDE.local.md") 'copia CLAUDE.local.esempio.md e riempilo' $false

$hook = Join-Path $radice '.git\hooks\pre-commit'
if (Test-Path (Join-Path $radice '.git\hooks')) {
    Copy-Item "$PSScriptRoot\hooks\pre-commit" $hook -Force
    Voce 'Hook di git' (Test-Path $hook) 'controllo di nomi e chiavi prima di ogni commit'
} else {
    Voce 'Hook di git' $false 'la cartella non e'' un repository git'
}

$righe | Format-Table -AutoSize -Wrap
$mancano = @($righe | Where-Object Esito -eq 'MANCA')
if ($mancano.Count) { Write-Output "Mancano $($mancano.Count) voci obbligatorie."; exit 1 }
Write-Output 'Tutte le voci obbligatorie sono a posto.'
