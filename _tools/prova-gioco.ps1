# Apre direttamente il gioco sul livello di prova, senza passare dall'editor di Unreal.
# Uso:
#   _tools\prova-gioco.ps1 -Gioco _sandbox\Faro
#   _tools\prova-gioco.ps1 -Gioco Faro -Mappa /Game/Faro/Maps/L_StanzaFaro -SchermoIntero
#   -Risoluzione 1920x1080 (o 2560x1440) per controllare l'interfaccia ai formati veri; senza, finestra 1600x900
# Senza -Mappa parte il livello predefinito del progetto (GameDefaultMap in Config\DefaultEngine.ini).
# Esc non chiude il gioco: si esce con Alt+F4 oppure con il tasto ò (console) e il comando "exit".
param(
    [Parameter(Mandatory)][string]$Gioco,
    [string]$Mappa = '',
    [switch]$SchermoIntero,
    [string]$Risoluzione = '1600x900',
    [string]$Cattura = '',
    [string[]]$Extra = @(),
    [string]$Motore = ''
)
# Senza -Motore il percorso di Unreal viene da _tools\macchina.json (vedi macchina.ps1 e AVVIO.md).
if (-not $Motore) { . "$PSScriptRoot\macchina.ps1"; $Motore = (Get-Macchina).unreal }

$radice = Split-Path $PSScriptRoot -Parent
$cartella = if (Test-Path $Gioco) { (Resolve-Path $Gioco).Path } else { Join-Path $radice $Gioco }
$progetto = Get-ChildItem (Join-Path $cartella '07_progetti\unreal') -Recurse -Filter *.uproject -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $progetto) { Write-Error "Nessun progetto Unreal in $cartella\07_progetti\unreal"; exit 1 }

$editor = Join-Path $Motore 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path $editor)) { Write-Error "Unreal non trovato in $Motore"; exit 1 }

$argomenti = @("`"$($progetto.FullName)`"")
if ($Mappa) { $argomenti += $Mappa }
$argomenti += '-game'
if ($SchermoIntero) { $argomenti += '-fullscreen' } else { $rx, $ry = $Risoluzione -split 'x'; $argomenti += '-windowed', "-ResX=$rx", "-ResY=$ry" }
# argomenti in piu' per il gioco, es. -Extra '-RegistraAudio' (registra l'uscita audio del giro, vedi PIPELINE.md, Audio)
$argomenti += $Extra

# Un editor e al massimo una finestra di gioco per progetto: le finestre di gioco gia aperte
# su questo progetto tengono bloccati i file e fanno fallire i salvataggi dell'editor.
$aperti = @(Get-CimInstance Win32_Process -Filter "Name like 'UnrealEditor%'" |
    Where-Object { $_.CommandLine -and $_.CommandLine.ToLower().Contains($progetto.FullName.ToLower()) })
$giochi = @($aperti | Where-Object { $_.CommandLine -match '\s-game(\s|$)' })
$editorAperti = @($aperti | Where-Object { $_.CommandLine -notmatch '\s-game(\s|$)' })
foreach ($v in $giochi) {
    $proc = Get-Process -Id $v.ProcessId -ErrorAction SilentlyContinue
    if (-not $proc) { continue }
    $proc.CloseMainWindow() | Out-Null
    if (-not $proc.WaitForExit(8000)) { Stop-Process -Id $v.ProcessId -Force }
    Write-Output "Chiusa la finestra di gioco precedente (processo $($v.ProcessId))."
}
if ($editorAperti.Count -gt 1) {
    Write-Warning "Ci sono $($editorAperti.Count) editor aperti su $($progetto.BaseName) (processi $($editorAperti.ProcessId -join ', ')): tenerne uno solo, altrimenti i salvataggi si sovrascrivono."
}
if ($editorAperti.Count -ge 1) {
    Write-Output "Editor aperto su questo progetto (processo $($editorAperti[0].ProcessId)): chiudere la finestra di gioco prima di salvare nell'editor."
}

$p = Start-Process $editor -ArgumentList $argomenti -PassThru
Write-Output "Gioco avviato: $($progetto.BaseName) (processo $($p.Id)). Uscita: Alt+F4."

# -Cattura file.png: aspetta che la finestra sia pronta e ne salva un'immagine (il gioco resta aperto)
if ($Cattura) {
    Add-Type -AssemblyName System.Drawing
    Add-Type 'using System; using System.Runtime.InteropServices; public class FinestraGioco { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f); public struct R { public int L, T, Ri, B; } }'
    $inizio = Get-Date
    do { Start-Sleep -Milliseconds 800; $g = Get-Process -Id $p.Id -ErrorAction SilentlyContinue } until (-not $g -or $g.MainWindowTitle -or ((Get-Date) - $inizio).TotalSeconds -gt 120)
    if (-not $g -or -not $g.MainWindowTitle) { Write-Error 'La finestra di gioco non si e'' aperta.'; exit 1 }
    Start-Sleep 10   # tempo per caricare il livello e compilare gli shader
    [FinestraGioco]::SetForegroundWindow($g.MainWindowHandle) | Out-Null; Start-Sleep 2
    $r = New-Object FinestraGioco+R; [FinestraGioco]::GetWindowRect($g.MainWindowHandle, [ref]$r) | Out-Null
    $img = New-Object System.Drawing.Bitmap ($r.Ri - $r.L), ($r.B - $r.T)
    # PrintWindow legge la finestra del gioco anche se un'altra finestra la copre (CopyFromScreen prendeva quella sopra)
    $gr = [System.Drawing.Graphics]::FromImage($img); $dc = $gr.GetHdc()
    $ok = [FinestraGioco]::PrintWindow($g.MainWindowHandle, $dc, 2); $gr.ReleaseHdc($dc)
    if (-not $ok) { $gr.CopyFromScreen($r.L, $r.T, 0, 0, $img.Size) }
    $img.Save($Cattura); $gr.Dispose(); $img.Dispose()
    Write-Output "Immagine salvata: $Cattura"
}
