# Prova dei controlli stessi (CANCELLI.md: ogni controllo arriva con un caso buono e uno cattivo).
# Genera i casi di _tools\controlli\prove\, esegue mesh.py, nomi.ps1, asset_list.py e cancello.ps1 su un gioco
# finto fatto da _template in una cartella temporanea, e confronta con prove\attesi.json.
#   _tools\controlli\prova_controlli.ps1            (circa mezzo minuto; -Tieni lascia la cartella temporanea)
# Da rilanciare dopo ogni modifica a questi strumenti o alle soglie. Codice di uscita: 0 tutto come atteso, 1 no.
param([switch]$Tieni)
$ErrorActionPreference = 'Stop'
$strumenti = Split-Path $PSScriptRoot -Parent
. "$strumenti\macchina.ps1"
. "$PSScriptRoot\nomi.ps1"
$blender = (Get-Macchina).blender
$attesi = Get-Content "$PSScriptRoot\prove\attesi.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$tmp = Join-Path $env:TEMP ("giochi_prova_controlli_" + [guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory $tmp | Out-Null
$script:falliti = 0
function Esito($nome, $ok, $dettaglio = '') {
    if (-not $ok) { $script:falliti++ }
    Write-Output ("{0}  {1}{2}" -f $(if ($ok) { 'ok    ' } else { 'FALLITO' }), $nome, $(if ($dettaglio) { "  ($dettaglio)" }))
}
function Lancia($exe, $argomenti) { $ErrorActionPreference = 'Continue'; & $exe @argomenti 2>&1 | Out-Null; $ErrorActionPreference = 'Stop'; $LASTEXITCODE }

# 1. casi di mesh
$casi = Join-Path $tmp 'casi'
Lancia $blender @('-b', '--python', "$PSScriptRoot\prove\genera_casi.py", '--', $casi) | Out-Null
Esito 'casi di mesh generati' ((Test-Path "$casi\casi_mesh.blend") -and (Test-Path "$casi\SM_BuonaQuad.fbx"))
$i = 0
foreach ($c in $attesi.mesh) {
    $i++; $json = Join-Path $tmp "mesh_$i.json"
    $arg = @('-b', '--python', "$PSScriptRoot\mesh.py", '--', '--file', "$casi\$($c.file)", '--budget', $c.budget, '--uscita', $json)
    if ($c.oggetto) { $arg += '--oggetto', $c.oggetto }
    $codice = Lancia $blender $arg
    $e = if (Test-Path $json) { Get-Content $json -Raw -Encoding UTF8 | ConvertFrom-Json } else { [pscustomobject]@{ esito = 'nessun file' } }
    $nome = "mesh  $($c.file) $($c.oggetto)"
    $ok = $e.esito -eq $c.esito -and $codice -eq $(if ($c.esito -eq 'rosso') { 1 } else { 0 })
    $ok = $ok -and -not (Compare-Object @($c.bloccanti | Sort-Object) @($e.bloccanti | Sort-Object)) -and -not (Compare-Object @($c.avvisi | Sort-Object) @($e.avvisi | Sort-Object))
    $diversi = @()
    foreach ($v in $c.valori.PSObject.Properties) {
        $trovato = ($e.controlli | Where-Object { $_.nome -eq $v.Name }).valore
        if ([double]$trovato -ne [double]$v.Value) { $diversi += "$($v.Name)=$trovato, atteso $($v.Value)" }
    }
    Esito $nome ($ok -and -not $diversi.Count) "esito $($e.esito), atteso $($c.esito); bloccanti: $($e.bloccanti -join ' '); avvisi: $($e.avvisi -join ' ') $($diversi -join '; ')"
}

# 2. nomi
foreach ($n in $attesi.nomi) {
    $r = Test-NomeFile $n.nome $n.tipo
    Esito "nome  '$($n.nome)' ($($n.tipo))" ($r.Caratteri -eq $n.caratteri -and $r.Convenzione -eq $n.convenzione) "caratteri $($r.Caratteri), convenzione $($r.Convenzione)"
}

# 3. gioco finto dal template
$gioco = Join-Path $tmp 'GiocoProva'
Copy-Item "$(Split-Path $strumenti -Parent)\_template" $gioco -Recurse
$riga = '| {0} | prova | | prop | contorno | prova | 600 / nessuna | solo shader | prova | script | modellazione | {1} |'
Add-Content "$gioco\00_design\ASSET_LIST.md" -Encoding UTF8 -Value @(($riga -f 'SM_Buona', '**approvato**'), ($riga -f 'SM_SoloConcept', 'concept'), ($riga -f 'SM_Difetti', 'blocco'))

# 4. approvato (regola 16), con il Python di sistema
foreach ($a in $attesi.approvato) {
    $codice = Lancia 'python' @("$PSScriptRoot\asset_list.py", "$gioco\00_design\ASSET_LIST.md", $a.asset)
    Esito "approvato  $($a.asset)" (($codice -eq 0) -eq $a.atteso) "codice $codice"
}

# 5. cancello: caso buono (verde, riga in COSTI.csv) e caso cattivo (rosso, nessuna riga, giro contato)
function Metti($asset, $cartellaAsset, [datetime]$data) {
    $pub = New-Item -ItemType Directory -Force "$gioco\02_modelli\props\$cartellaAsset"
    $lav = New-Item -ItemType Directory -Force "$gioco\07_progetti\blender\props\$cartellaAsset"
    Copy-Item "$casi\SM_BuonaQuad.fbx" "$($pub.FullName)\$asset.fbx"
    Copy-Item "$casi\casi_mesh.blend" "$($lav.FullName)\${cartellaAsset}_v001.blend"
    (Get-Item "$($lav.FullName)\${cartellaAsset}_v001.blend").LastWriteTime = $data
    (Get-Item "$($pub.FullName)\$asset.fbx").LastWriteTime = $data
}
$costi = "$gioco\00_design\COSTI.csv"
$cancello = "$strumenti\cancello.ps1"
$ErrorActionPreference = 'Continue'
& $cancello -Gioco $gioco -Asset SM_Buona -Passaggio modellazione -Apri | Out-Null
Metti 'SM_Buona' 'buona' (Get-Date).AddSeconds(2)
& $cancello -Gioco $gioco -Asset SM_Buona -Passaggio modellazione -Oggetto buona_quad | Out-Null
$codice = $LASTEXITCODE
$righe = @(Get-Content $costi | Where-Object { $_ -match '^\d{4}-' })
Esito 'cancello  caso buono: verde' ($codice -eq 0) "codice $codice"
Esito 'cancello  caso buono: esito scritto' (Test-Path "$gioco\08_test\cancelli\SM_Buona_modellazione.md")
$jsonMesh = Get-Content "$gioco\08_test\cancelli\SM_Buona_modellazione_mesh_fbx.json" -Raw -Encoding UTF8
Esito 'cancello  caso buono: esito di mesh con percorsi relativi al gioco' ($jsonMesh -match '"file": "02_modelli/props/buona/SM_Buona.fbx"' -and $jsonMesh -notmatch '[A-Za-z]:\\\\') ($jsonMesh -split "`n" | Select-String '"file"' | Select-Object -First 1)
Esito 'cancello  caso buono: una riga in COSTI.csv' ($righe.Count -eq 1 -and $righe[0] -match ',SM_Buona,modellazione,\d+,1,0,,,verde,') "$righe"

Metti 'SM_Difetti' 'difetti' (Get-Date).AddDays(-1)
& $cancello -Gioco $gioco -Asset SM_Difetti -Passaggio modellazione -Apri | Out-Null
& $cancello -Gioco $gioco -Asset SM_Difetti -Passaggio modellazione -Oggetto con_difetti | Out-Null
$codice = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
$esito = Get-Content "$gioco\08_test\cancelli\SM_Difetti_modellazione.md" -Raw -Encoding UTF8
$stato = Get-Content "$gioco\08_test\cancelli\SM_Difetti_modellazione_aperto.json" -Raw | ConvertFrom-Json
Esito 'cancello  caso cattivo: rosso' ($codice -eq 1 -and $esito -match '\*\*Esito\*\* \| rosso') "codice $codice"
Esito 'cancello  caso cattivo: difetti di mesh segnalati' ($esito -match 'Facce doppie \(difetti_v001\.blend\).*\*\*no\*\*')
Esito 'cancello  caso cattivo: file piu'' vecchi dell''apertura segnalati' ($esito -match 'Salvato dopo l''apertura.*SM_Difetti\.fbx.*\*\*no\*\*')
Esito 'cancello  caso cattivo: nessuna riga in COSTI.csv, giro contato' (@(Get-Content $costi | Where-Object { $_ -match '^\d{4}-' }).Count -eq 1 -and $stato.giri -eq 1)

# 5. strumenti di collaudo e geometria: ognuno porta con se' il suo caso buono e il suo caso cattivo (--prova)
$codice = Lancia $blender @('-b', '--python', "$strumenti\geometria\imperfezioni.py", '--', '--prova', (Join-Path $tmp 'imperfezioni'))
Esito 'imperfezioni  muro perfetto segnalato, muro con imperfezioni e vano dall''asset passano' ($codice -eq 0) "codice $codice"
$codice = Lancia 'python' @("$strumenti\collaudo\collaudo_azione.py", '--prova')
Esito 'collaudo_azione  log buono passa su tutti i criteri, log cattivo bocciato su tutti' ($codice -eq 0) "codice $codice"
$codice = Lancia 'python' @("$strumenti\bacheca.py", '--prova')
Esito 'bacheca  asset a posto con iterazioni ed esito, liste discordi segnalate, niente percorsi assoluti; pubblica senza costi ne'' report, solo da web/' ($codice -eq 0) "codice $codice"

$codice = Lancia 'python' @("$strumenti\percorsi.py", '--prova')
Esito 'percorsi  esiti con percorsi relativi al gioco, a <RADICE> o al solo nome' ($codice -eq 0) "codice $codice"

$codice = Lancia 'python' @("$strumenti\pulisci_binari.py", '--prova')
Esito 'pulisci_binari  percorsi e nome utente tolti a lunghezza uguale, anche nei .blend compressi' ($codice -eq 0) "codice $codice"
$codice = Lancia 'python' @("$strumenti\prepara.py", '--prova')
Esito 'prepara  copie dal motore, pacchetti mancanti o in altra qualita, ricette pronte o in attesa' ($codice -eq 0) "codice $codice"

# 6. controlli dei repository pubblici (_docs/PUBBLICAZIONE.md, 5): ognuno con il suo caso buono e cattivo (--prova)
foreach ($c in @(
        @('proposta', 'nomi, firma dei commit e tutti i controlli insieme, con riassunto'),
        @('segreti', 'file privati, chiavi, email e percorsi di macchina bloccati; anche dentro i binari'),
        @('licenze', 'licenze e TERZI.md presenti, contenuti di terzi nel repository bloccati'),
        @('lfs_peso', 'binari fuori da LFS, web in LFS, file oltre i limiti e repository oltre 3 GB bloccati'))) {
    $codice = Lancia 'python' @("$PSScriptRoot\$($c[0]).py", '--prova')
    Esito "$($c[0])  $($c[1])" ($codice -eq 0) "codice $codice"
}
# scena_controllo.py gira solo dentro l'editor di Unreal: la sua prova e' "await prova()" via MCP (vedi il file)

if ($Tieni) { Write-Output "Cartella tenuta: $tmp" } else { Remove-Item $tmp -Recurse -Force }
Write-Output $(if ($script:falliti) { "PROVA DEI CONTROLLI: $($script:falliti) FALLITI" } else { 'PROVA DEI CONTROLLI: tutto come atteso' })
exit $(if ($script:falliti) { 1 } else { 0 })
