<#
Crea un nuovo gioco copiando _template (regola 13).
Uso:  .\_tools\nuovo-gioco.ps1 -Nome TorreDelBottino
      .\_tools\nuovo-gioco.ps1 -Nome PipelineTest -Sandbox
      .\_tools\nuovo-gioco.ps1 -Nome TorreDelBottino -Repository   # solo dopo la richiesta dell'utente

Senza -Repository il gioco e' pronto per diventare un repository (licenze, .gitignore, .gitattributes,
modelli di PR, TERZI.md, METODO.txt) ma non lo e'.
Con -Repository inizializza git in locale (ramo main, LFS, hook dei controlli) e STAMPA i comandi gh
per creare il repository remoto nell'organizzazione GiornoGaming: non li lancia, non fa commit ne' push.
Dettaglio: _docs/PUBBLICAZIONE.md.
#>
param(
    [Parameter(Mandatory)][string]$Nome,
    [switch]$Sandbox,
    [switch]$Repository
)
$ErrorActionPreference = 'Stop'

if ($Nome -cnotmatch '^[A-Z][A-Za-z0-9]{2,30}$') {
    throw "Nome non valido: '$Nome'. Usa PascalCase, solo lettere e numeri, 3-31 caratteri (es. TorreDelBottino)."
}

$radice   = Split-Path -Parent $PSScriptRoot
$template = Join-Path $radice '_template'
$dest     = if ($Sandbox) { Join-Path $radice "_sandbox\$Nome" } else { Join-Path $radice $Nome }

if (Test-Path $dest) { throw "Esiste gia': $dest" }

# Versione del metodo: etichetta metodo-* di giochi (con i commit successivi, se ce ne sono).
$metodo = (& git -C $radice describe --tags --match 'metodo-*' --always 2>$null)
if (-not $metodo) { $metodo = 'metodo-sconosciuto' }
if ($metodo -notlike 'metodo-*') { $metodo = "metodo-senza-etichetta-$metodo" }

Copy-Item $template $dest -Recurse

# I modelli di .gitignore e .gitattributes stanno in _git/ per non agire dentro giochi: qui prendono il loro nome.
Move-Item (Join-Path $dest '_git\gitignore')     (Join-Path $dest '.gitignore')
Move-Item (Join-Path $dest '_git\gitattributes') (Join-Path $dest '.gitattributes')
Remove-Item (Join-Path $dest '_git') -Recurse

$data = Get-Date -Format 'yyyy-MM-dd'
$slug = $Nome.ToLowerInvariant()
$daSostituire = Get-ChildItem $dest -Recurse -File -Force | Where-Object {
    $_.Extension -in '.md', '.py', '.html', '.json', '.txt' -or $_.Name -in 'LICENSE', 'LICENSE-ASSETS', 'CODEOWNERS'
}
foreach ($f in $daSostituire) {
    $t = [IO.File]::ReadAllText($f.FullName)
    $t = $t.Replace('__NOME_GIOCO__', $Nome).Replace('__DATA__', $data).Replace('__RADICE_GIOCO__', $dest).
        Replace('__SLUG__', $slug).Replace('__METODO__', $metodo)
    # In _sandbox il gioco sta una cartella piu' sotto: i rimandi alle regole comuni salgono di un livello in piu'.
    if ($Sandbox -and $f.Extension -eq '.md') {
        $t = $t -replace '(?<![./\w])((?:\.\./)+)(?=CLAUDE\.md|_docs/|_reference/)', '../$1'
    }
    [IO.File]::WriteAllText($f.FullName, $t, (New-Object Text.UTF8Encoding $false))
}

$nCartelle = (Get-ChildItem $dest -Recurse -Directory -Force).Count
Write-Output "Creato: $dest ($nCartelle cartelle), metodo $metodo"

# Controllo della struttura (regola 13): stesse voci del template (con _git/ diventato .gitignore e .gitattributes),
# nessun segnaposto rimasto.
$attesi = Get-ChildItem $template -Recurse -Force | ForEach-Object { $_.FullName.Substring($template.Length) } |
    Where-Object { $_ -notlike '\_git*' }
$attesi = @($attesi) + '\.gitignore', '\.gitattributes'
$trovati = Get-ChildItem $dest -Recurse -Force | ForEach-Object { $_.FullName.Substring($dest.Length) }
$mancanti = @($attesi | Where-Object { $trovati -notcontains $_ })
$segnaposto = @($daSostituire | Select-String -Pattern '__NOME_GIOCO__|__DATA__|__RADICE_GIOCO__|__SLUG__|__METODO__' -List |
    ForEach-Object { $_.Path })
if ($mancanti.Count -or $segnaposto.Count) {
    if ($mancanti.Count)   { Write-Output "Mancano rispetto al template: $($mancanti -join ', ')" }
    if ($segnaposto.Count) { Write-Output "Segnaposto non sostituiti in: $($segnaposto -join ', ')" }
    Write-Error 'Struttura incompleta.'; exit 1
}
Write-Output "Struttura completa: $($attesi.Count) voci come nel template, nessun segnaposto rimasto."

# La cartella madre deve ignorare il gioco (lista bianca di .gitignore, regola 10).
$relativo = $dest.Substring($radice.Length + 1).Replace('\', '/') + '/'
& git -C $radice check-ignore -q $relativo
if ($LASTEXITCODE -ne 0) {
    Write-Warning "La cartella madre NON ignora $relativo : controlla .gitignore (mai aggiungere !/$Nome/)."
}

if (-not $Repository) { return }

# --- Repository locale (solo su richiesta dell'utente) ---
Push-Location $dest
try {
    & git init -q -b main
    if ($LASTEXITCODE -ne 0) { throw 'git init non riuscito.' }
    & git lfs install --local | Out-Null
    Copy-Item (Join-Path $PSScriptRoot 'hooks\pre-commit') '.git\hooks\pre-commit' -Force

    $email = (& git config user.email)
    Write-Output ''
    Write-Output "Repository git locale creato in $dest (ramo main, LFS attivo, hook dei controlli). Nessun commit."
    if (-not $email) {
        Write-Warning 'git non ha un user.email: impostalo prima del primo commit (email privata di GitHub, sotto).'
    } elseif ($email -notlike '*@users.noreply.github.com') {
        Write-Warning "I commit userebbero l'email '$email', che finirebbe pubblica. Usa l'email privata di GitHub:"
        Write-Warning "  git -C `"$dest`" config user.email `"<id>+<utente>@users.noreply.github.com`""
    }
} finally {
    Pop-Location
}

Write-Output ''
Write-Output 'Comandi per il repository remoto (NON lanciati: li lancia l utente, o Claude dopo un ok esplicito):'
Write-Output "  cd `"$dest`""
Write-Output "  gh repo create GiornoGaming/$Nome --private --source . --remote origin --description `"$Nome - Creo il mio gioco in IA`""
Write-Output '  git add -A'
Write-Output "  git commit -s -m `"$Nome`: struttura dal template ($metodo)`""
Write-Output '  git push -u origin main'
Write-Output 'Prima del push: controlla che TERZI.md e il .gitignore escludano tutti gli asset di terzi.'
Write-Output 'Il repository nasce privato. Pubblico solo dopo il collaudo e su richiesta: gh repo edit --visibility public --accept-visibility-change-consequences'
exit 0
