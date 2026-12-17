# Cancello di un passaggio (audit 2026-12, proposte 19 e 26; riepilogo in _docs\harness\CANCELLI.md).
# Esegue i controlli automatici che esistono, scrive l'esito in 08_test\cancelli\ del gioco e, quando il cancello
# e' verde, aggiunge la riga a 00_design\COSTI.csv.
#
#   _tools\cancello.ps1 -Gioco _sandbox\Faro -Asset SM_Sedia -Passaggio modellazione -Apri     apre il passaggio (segna l'ora)
#   _tools\cancello.ps1 -Gioco _sandbox\Faro -Asset SM_Sedia -Passaggio modellazione           esegue il cancello
#
# Controlli automatici oggi:
#   tutti i passaggi  asset presente in ASSET_LIST.md; nomi dei file (regola 2 e CONVENZIONI.md);
#                     file attesi salvati su disco, non vuoti e piu' recenti dell'apertura del passaggio
#   modellazione      in piu' _tools\controlli\mesh.py sul file di lavoro .blend e sull'FBX pubblicato
# File attesi: per la modellazione li trova da solo (02_modelli\...\<Asset>.fbx e l'ultimo .blend di
# 07_progetti\blender\...\<cartella dell'asset>\); per gli altri passaggi si passano con -File.
# I controlli della scheda che non hanno ancora uno script si registrano con -AMano 'Controllo|valore|si' (o no);
# quelli non registrati finiscono in "Non verificato". Verde = nessun blocco e nessun controllo a mano bocciato.
# Ogni esecuzione conta un giro. -Bocciature N registra le bocciature dell'utente (si sommano fino alla chiusura).
# Alla fine rigenera la bacheca del gioco (_tools\bacheca.py); se il cancello e' verde scrive anche le versioni web
# delle immagini in <gioco>\web\ (bacheca pubblica, _docs\PUBBLICAZIONE.md). Se non riesce lo dice e l'esito non cambia.
# Codice di uscita: 0 verde, 1 rosso, 2 errore.
param(
    [Parameter(Mandatory)][string]$Gioco,
    [Parameter(Mandatory)][string]$Asset,
    [Parameter(Mandatory)][ValidateSet('modellazione', 'uv_texture', 'rig', 'animazione', 'import', 'interazione', 'scena', 'collaudo')][string]$Passaggio,
    [switch]$Apri,
    [string[]]$File = @(),
    [string[]]$AMano = @(),
    [string[]]$Oggetto = @(),
    [ValidateSet('base', 'centro', 'libera')][string]$Origine = 'base',
    [int]$Budget = -1,
    [int]$Bocciature = 0,
    [string]$Crediti = '',
    [string]$SpesaUsd = '',
    [string]$Note = ''
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\macchina.ps1"
. "$PSScriptRoot\controlli\nomi.ps1"
$si = 's' + [char]236; $inv = [Globalization.CultureInfo]::InvariantCulture
$utf8 = New-Object Text.UTF8Encoding $false

$radice = Split-Path $PSScriptRoot -Parent
$cartella = if (Test-Path $Gioco) { (Resolve-Path $Gioco).Path } else { Join-Path $radice $Gioco }
if (-not (Test-Path (Join-Path $cartella '00_design'))) { Write-Error "Non e' la cartella di un gioco: $cartella"; exit 2 }
if ($Asset -cnotmatch '^[A-Za-z0-9_-]+$') { Write-Error "Nome di asset con spazi, accenti o caratteri speciali: '$Asset' (regola 2)"; exit 2 }
$cancelli = Join-Path $cartella '08_test\cancelli'
New-Item -ItemType Directory -Force $cancelli | Out-Null
$fileStato = Join-Path $cancelli "${Asset}_${Passaggio}_aperto.json"
$relativo = { param($p) if ($p.StartsWith($cartella, [StringComparison]::OrdinalIgnoreCase)) { $p.Substring($cartella.Length).TrimStart('\') -replace '\\', '/' } else { $p } }

# --- apertura del passaggio ---
$stato = if (Test-Path $fileStato) { Get-Content $fileStato -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }
if ($Apri) {
    if ($stato) { Write-Output "Passaggio gia' aperto il $($stato.inizio): l'ora resta quella."; exit 0 }
    $stato = [ordered]@{ asset = $Asset; passaggio = $Passaggio; inizio = (Get-Date).ToString('s'); giri = 0; bocciature = 0 }
    [IO.File]::WriteAllText($fileStato, ($stato | ConvertTo-Json), $utf8)
    Write-Output "Passaggio aperto: $Asset, $Passaggio, $($stato.inizio). Alla fine: cancello.ps1 senza -Apri."
    exit 0
}
$inizio = if ($stato -and $stato.inizio) { [datetime]::Parse($stato.inizio, $inv) } else { $null }
$giri = 1 + $(if ($stato) { [int]$stato.giri } else { 0 })
$bocciatureTot = $Bocciature + $(if ($stato) { [int]$stato.bocciature } else { 0 })

$righe = New-Object Collections.Generic.List[object]      # controlli: nome, come, valore, passa (si/no/-), livello
$nonVerificato = New-Object Collections.Generic.List[string]
$allegati = New-Object Collections.Generic.List[string]
function Riga($nome, $come, $valore, $passa, $livello = 'blocco') {
    $righe.Add([pscustomobject]@{ Nome = $nome; Come = $come; Valore = [string]$valore; Passa = $passa; Livello = $livello })
}

# --- asset in ASSET_LIST.md ---
$lista = Join-Path $cartella '00_design\ASSET_LIST.md'
$voce = $null
if (Test-Path $lista) {
    $tabella = Get-Content $lista -Encoding UTF8 | Where-Object { $_ -match '^\s*\|' }
    $intestazione = @()
    foreach ($r in $tabella) {
        $celle = @($r.Trim().Trim('|') -split '\|' | ForEach-Object { $_.Trim() })
        if (-not $intestazione.Count) { $intestazione = $celle; continue }
        if ($celle[0] -eq $Asset) { $voce = @{}; for ($i = 0; $i -lt $intestazione.Count -and $i -lt $celle.Count; $i++) { $voce[$intestazione[$i]] = $celle[$i] } }
    }
}
Riga 'Asset presente in ASSET_LIST.md' 'script (cancello.ps1)' $(if ($voce) { 'presente' } else { 'assente' }) ([bool]$voce) 'avviso'
if ($voce -and $Budget -lt 0) {
    $chiave = $voce.Keys | Where-Object { $_ -like 'Budget*' } | Select-Object -First 1
    if ($chiave) { $numero = (($voce[$chiave] -split '/')[0] -replace '[^\d]', ''); if ($numero) { $Budget = [int]$numero } }
}

# --- file attesi ---
$attesi = New-Object Collections.Generic.List[object]     # percorso, tipo (pubblicato / lavoro)
foreach ($f in $File) {
    $p = if ([IO.Path]::IsPathRooted($f)) { $f } else { Join-Path $cartella $f }
    $tipo = if ($p -match '\\07_progetti\\') { 'lavoro' } else { 'pubblicato' }
    $attesi.Add([pscustomobject]@{ Percorso = $p; Tipo = $tipo })
}
$fbx = $null; $blend = $null
if ($Passaggio -eq 'modellazione' -and -not $File.Count) {
    $fbx = Get-ChildItem (Join-Path $cartella '02_modelli') -Recurse -Filter "$Asset.fbx" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($fbx) {
        $attesi.Add([pscustomobject]@{ Percorso = $fbx.FullName; Tipo = 'pubblicato' })
        $nomeCartella = $fbx.Directory.Name
        $lavoro = Get-ChildItem (Join-Path $cartella '07_progetti\blender') -Recurse -Directory -Filter $nomeCartella -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($lavoro) {
            $tutti = @(Get-ChildItem $lavoro.FullName -Filter *.blend -File)
            $blend = @($tutti | Where-Object { $_.Name -match '_v\d{3}\.blend$' } | Sort-Object Name | Select-Object -Last 1)[0]
            if (-not $blend) { $blend = @($tutti | Sort-Object LastWriteTime | Select-Object -Last 1)[0] }
        }
        if ($blend) { $attesi.Add([pscustomobject]@{ Percorso = $blend.FullName; Tipo = 'lavoro' }) }
        else { Riga "File di lavoro .blend in 07_progetti/blender/.../$nomeCartella/" 'script (cancello.ps1)' 'non trovato' $false }
    } else { Riga "File pubblicato 02_modelli/.../$Asset.fbx" 'script (cancello.ps1)' 'non trovato' $false }
} elseif ($File.Count) {
    $fbx = $attesi | Where-Object { $_.Percorso -match '\.fbx$' } | Select-Object -First 1 | ForEach-Object { Get-Item $_.Percorso -ErrorAction SilentlyContinue }
    $blend = $attesi | Where-Object { $_.Percorso -match '\.blend$' } | Select-Object -First 1 | ForEach-Object { Get-Item $_.Percorso -ErrorAction SilentlyContinue }
}
if (-not $attesi.Count -and $Passaggio -ne 'modellazione') { $nonVerificato.Add("File attesi del passaggio: nessuno indicato con -File, quindi nomi, salvataggio e date non sono stati controllati.") }

foreach ($a in $attesi) {
    $rel = & $relativo $a.Percorso
    $nome = Split-Path $a.Percorso -Leaf
    $n = Test-NomeFile $nome $a.Tipo
    Riga "Nome senza spazi, accenti, caratteri speciali: $nome" 'script (controlli/nomi.ps1)' $(if ($n.Caratteri) { 'a posto' } else { 'caratteri non ammessi' }) $n.Caratteri
    Riga "Nome secondo CONVENZIONI.md ($($a.Tipo)): $nome" 'script (controlli/nomi.ps1)' $(if ($n.Convenzione) { 'a posto' } else { 'fuori convenzione' }) $n.Convenzione 'avviso'
    $info = Get-Item $a.Percorso -ErrorAction SilentlyContinue
    if (-not $info -or $info.Length -eq 0) { Riga "File su disco: $rel" 'script (cancello.ps1)' $(if ($info) { 'vuoto' } else { 'manca' }) $false; continue }
    Riga "File su disco: $rel" 'script (cancello.ps1)' "$($info.Length) byte, $($info.LastWriteTime.ToString('yyyy-MM-dd HH:mm'))" $true
    if ($inizio) { Riga "Salvato dopo l'apertura del passaggio ($($inizio.ToString('yyyy-MM-dd HH:mm'))): $nome" 'script (cancello.ps1)' $info.LastWriteTime.ToString('yyyy-MM-dd HH:mm') ($info.LastWriteTime -ge $inizio) }
}
if (-not $inizio -and $attesi.Count) { $nonVerificato.Add("File piu' recenti dell'inizio del passaggio: il passaggio non e' mai stato aperto con -Apri, manca l'ora di confronto. Per lo stesso motivo mancano i minuti.") }
if ($fbx -and $blend) { Riga 'Pubblicato non piu'' vecchio del file di lavoro' 'script (cancello.ps1)' "fbx $($fbx.LastWriteTime.ToString('yyyy-MM-dd HH:mm')), blend $($blend.LastWriteTime.ToString('yyyy-MM-dd HH:mm'))" ($fbx.LastWriteTime -ge $blend.LastWriteTime.AddMinutes(-1)) 'avviso' }

# --- mesh (solo modellazione) ---
$etichette = @{ quota_quad = 'Quota di facce a quad'; facce_oltre_quattro_lati = 'Facce con piu'' di quattro lati'; spigoli_oltre_due_facce = 'Spigoli con piu'' di due facce'
    spigoli_di_bordo = 'Spigoli di bordo aperti'; spigoli_sciolti = 'Spigoli sciolti'; vertici_sciolti = 'Vertici sciolti'; facce_doppie = 'Facce doppie'
    facce_area_zero = 'Facce ad area zero'; normali_incoerenti = 'Normali incoerenti'; budget_triangoli = 'Triangoli contro il budget'
    scala_oggetto = 'Oggetti con scala diversa da 1'; dimensione_plausibile = 'Lato maggiore (m)'; origine = 'Oggetti con origine fuori posto' }
if ($Passaggio -eq 'modellazione') {
    $blender = (Get-Macchina).blender
    foreach ($m in @($blend, $fbx) | Where-Object { $_ }) {
        $json = Join-Path $cancelli "${Asset}_${Passaggio}_mesh_$($m.Extension.TrimStart('.')).json"
        Remove-Item $json -ErrorAction SilentlyContinue
        $arg = @('-b', '--python', "$PSScriptRoot\controlli\mesh.py", '--', '--file', $m.FullName, '--uscita', $json, '--origine', $Origine)
        if ($Budget -ge 0) { $arg += '--budget', $Budget }
        if ($m.Extension -eq '.blend') { foreach ($o in $Oggetto) { $arg += '--oggetto', $o } }
        if (-not (Test-Path $blender)) { Riga "Mesh: $($m.Name)" 'script (controlli/mesh.py)' "Blender non trovato in $blender" $false; continue }
        $ErrorActionPreference = 'Continue'; & $blender @arg 2>&1 | Out-Null; $ErrorActionPreference = 'Stop'
        $e = if (Test-Path $json) { Get-Content $json -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }
        if (-not $e -or $e.esito -eq 'errore') { Riga "Mesh: $($m.Name)" 'script (controlli/mesh.py)' "il controllo non e' riuscito a girare: $($e.errore)" $false; continue }
        $allegati.Add((& $relativo $json))
        foreach ($c in $e.controlli) {
            $valore = if ($c.valore -is [double]) { $c.valore.ToString($inv) } else { [string]$c.valore }
            $dove = if ($c.oggetti.Count -and -not $c.passa) { " [$(@($c.oggetti | Select-Object -First 4) -join ', ')$(if ($c.oggetti.Count -gt 4) { ', ...' })]" } else { '' }
            Riga "$($etichette[$c.nome]) ($($m.Name))" 'script (controlli/mesh.py)' "$valore (soglia: $($c.soglia))$dove" ([bool]$c.passa) $c.livello
        }
        foreach ($x in $e.non_misurato) { if (-not ($nonVerificato -match [regex]::Escape($x))) { $nonVerificato.Add("Mesh, ${x}: mesh.py non lo misura.") } }
    }
}

# --- controlli a mano ---
$listaAMano = @{
    modellazione = 'Misure contro la tavola', 'Controllo in grigio da 8 direzioni per 3 altezze', 'Imperfezioni (regola 19)'
    uv_texture   = 'Isole e area usata', 'Stiramento', 'Sovrapposizioni', 'Valori della texture'
    rig          = 'Nomi delle ossa', 'Pesi', 'Sei pose a numeri'
    animazione   = 'Lunghezze delle ossa, root, piedi', 'Scivolamento misurato in gioco', 'Asset su disco piu'' recenti dei sorgenti'
    import       = 'Asset segnato approvato in ASSET_LIST.md', 'Dimensioni contro Blender', 'Materiali assegnati', 'Collisioni'
    interazione  = 'I cinque criteri della scheda 07'
    scena        = 'Appoggio e compenetrazione', 'Passaggi e vani', 'Imperfezioni', 'Tempo di fotogramma'
    collaudo     = 'Collaudo fisso del tipo di asset (scheda 12) con foglio allegato', 'Nessun input esterno durante la prova'
}
$registrati = @()
foreach ($v in $AMano) {
    $p = $v -split '\|'
    if ($p.Count -lt 3 -or $p[2].Trim() -notmatch '^(si|s.|no)$') { Write-Error "-AMano vuole 'Controllo|valore|si' oppure 'Controllo|valore|no': $v"; exit 2 }
    $registrati += $p[0].Trim()
    Riga $p[0].Trim() 'a mano' $p[1].Trim() ($p[2].Trim() -ne 'no')
}
foreach ($c in $listaAMano[$Passaggio]) {
    if (-not ($registrati | Where-Object { $_ -like "$c*" -or $c -like "$_*" })) { $nonVerificato.Add("${c}: nessuno script, e non registrato con -AMano.") }
}

# --- esito ---
$bloccanti = @($righe | Where-Object { $_.Passa -eq $false -and $_.Livello -eq 'blocco' })
$avvisi = @($righe | Where-Object { $_.Passa -eq $false -and $_.Livello -eq 'avviso' })
$verde = -not $bloccanti.Count
$esito = if ($verde) { 'verde' } else { 'rosso' }
$minuti = if ($inizio) { [int][math]::Round(((Get-Date) - $inizio).TotalMinutes) } else { '' }
$oggi = (Get-Date).ToString('yyyy-MM-dd')

$t = New-Object Text.StringBuilder
[void]$t.AppendLine("# Esito del cancello: $Asset, $Passaggio`n")
[void]$t.AppendLine("Scritto da ``_tools/cancello.ps1`` il $((Get-Date).ToString('yyyy-MM-dd HH:mm')).`n")
[void]$t.AppendLine("| | |`n|---|---|")
[void]$t.AppendLine("| **Asset** | $Asset |")
[void]$t.AppendLine("| **Passaggio** | $Passaggio |")
[void]$t.AppendLine("| **Data** | $oggi |")
[void]$t.AppendLine("| **Esito** | $esito$(if ($verde -and $nonVerificato.Count) { " sui controlli eseguiti; $($nonVerificato.Count) voci non verificate, elencate sotto" })$(if ($avvisi.Count) { "; $($avvisi.Count) avvisi" }) |")
[void]$t.AppendLine("| **Giri di correzione** | $giri |")
[void]$t.AppendLine("| **Bocciature dell'utente** | $bocciatureTot |")
[void]$t.AppendLine("| **Minuti dall'apertura** | $(if ($minuti -ne '') { $minuti } else { 'non misurati: passaggio mai aperto con -Apri' }) |`n")
[void]$t.AppendLine("## Controlli`n")
[void]$t.AppendLine("| Controllo (dalla scheda del passaggio) | Come $([char]232) stato fatto | Valore | Passa |`n|---|---|---|---|")
foreach ($r in $righe) {
    $passa = if ($r.Passa) { $si } elseif ($r.Livello -eq 'avviso') { 'no (avviso)' } else { '**no**' }
    [void]$t.AppendLine("| $($r.Nome) | $($r.Come) | $($r.Valore -replace '\|', '/') | $passa |")
}
[void]$t.AppendLine("`n## Non verificato")
if ($nonVerificato.Count) { foreach ($n in $nonVerificato) { [void]$t.AppendLine("- $n") } } else { [void]$t.AppendLine('Niente.') }
[void]$t.AppendLine("`n## Allegati")
if ($allegati.Count) { foreach ($a in $allegati) { [void]$t.AppendLine("- ``$a``") } } else { [void]$t.AppendLine('Nessuno.') }
if ($Note) { [void]$t.AppendLine("`n## Note`n$Note") }
$fileEsito = Join-Path $cancelli "${Asset}_${Passaggio}.md"
[IO.File]::WriteAllText($fileEsito, $t.ToString().Replace("`r`n", "`n"), $utf8)

# --- stato e registro dei costi ---
if ($verde) {
    $costi = Join-Path $cartella '00_design\COSTI.csv'
    $testa = 'data,asset,passaggio,minuti,giri,bocciature_utente,crediti,spesa_usd,esito,note'
    if (-not (Test-Path $costi)) { [IO.File]::WriteAllText($costi, "$testa`n", $utf8) }
    $nota = (@($Note, $(if ($avvisi.Count) { "$($avvisi.Count) avvisi" }), $(if ($nonVerificato.Count) { "$($nonVerificato.Count) non verificati" })) | Where-Object { $_ }) -join '; '
    $riga = @($oggi, $Asset, $Passaggio, $minuti, $giri, $bocciatureTot, $Crediti, $SpesaUsd, $esito, ('"' + ($nota -replace '"', '""') + '"')) -join ','
    $attuale = [IO.File]::ReadAllText($costi)
    if ($attuale.Length -and -not $attuale.EndsWith("`n")) { $riga = "`n$riga" }
    [IO.File]::AppendAllText($costi, "$riga`n", $utf8)
    if (Test-Path $fileStato) { Remove-Item $fileStato }
} else {
    $nuovo = [ordered]@{ asset = $Asset; passaggio = $Passaggio; inizio = $(if ($stato) { $stato.inizio } else { $null }); giri = $giri; bocciature = $bocciatureTot }
    [IO.File]::WriteAllText($fileStato, ($nuovo | ConvertTo-Json), $utf8)
}

Write-Output "CANCELLO $($esito.ToUpper()): $Asset, $Passaggio (giro $giri). Esito: $fileEsito"
foreach ($b in $bloccanti) { Write-Output "  BLOCCO  $($b.Nome): $($b.Valore)" }
foreach ($a in $avvisi) { Write-Output "  avviso  $($a.Nome): $($a.Valore)" }
if ($nonVerificato.Count) { Write-Output "  Non verificato: $($nonVerificato.Count) voci (vedi l'esito)." }
if ($verde) { Write-Output "  Riga aggiunta a 00_design\COSTI.csv. Da fare a mano: aggiornare STATO.md." } else { Write-Output "  Nessuna riga in COSTI.csv: si scrive quando il cancello e' verde. Il giro e' contato." }

# --- bacheca del gioco: si rigenera a ogni cancello; un suo errore non cambia l'esito ---
try {
    $ErrorActionPreference = 'Continue'
    $argBacheca = @("$PSScriptRoot\bacheca.py", $cartella) + $(if ($verde) { @('--web') } else { @() })
    $b = & python @argBacheca 2>&1
    if ($LASTEXITCODE -eq 0) { Write-Output "  $($b | Select-Object -Last 1)" } else { Write-Output "  Bacheca non rigenerata: $($b | Select-Object -Last 1)" }
} catch { Write-Output "  Bacheca non rigenerata: $($_.Exception.Message)" }
exit $(if ($verde) { 0 } else { 1 })
