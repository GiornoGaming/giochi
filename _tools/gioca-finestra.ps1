# Guida la finestra di gioco aperta con prova-gioco.ps1: tasti, mouse e immagini della sola finestra,
# con la prova protetta dagli input esterni (scheda _docs\metodo\12_collaudo.md, punto 3).
# Uso:
#   _tools\gioca-finestra.ps1 -Azioni "a:1200","w:600","e","foto:passo1.png" -Cartella <dove salvare>
#   a:1200        tiene premuto A per 1200 ms          e        preme e rilascia E
#   shift+w:900   piu' tasti insieme                   attesa:800   aspetta 800 ms
#   giu:w         tiene giu' W finche' non arriva su:w (per fotografare mentre cammina: "giu:w","attesa:600","foto:x.png","su:w")
#   foto:file.png salva un'immagine della finestra     mouse:dx / mousev:dy  ruota / alza la visuale di tot pixel
#   clic:0.5,0.9  clic sinistro in un punto della finestra (frazioni di larghezza e altezza)
#   punta:0.5,0.9 porta solo il puntatore li'
# Tasti: w a s d e c f spazio shift esc invio su giu sinistra destra. "su" e "giu" da soli (o con i millisecondi)
# sono le frecce; seguiti da un tasto (giu:w, su:w) tengono e rilasciano.
#
# Protezione (audit 2026-12, proposta 16, punti 1-5):
#   - prima di partire: avviso a schermo e conto alla rovescia (-ContoAllaRovescia secondi, default 5);
#   - una sola finestra di gioco: se ne trova piu' di una si ferma (codice 3). -Gioco <cartella> guarda solo quel progetto;
#   - sorveglia l'ultimo input di Windows: se tastiera o mouse fisici si muovono, o la finestra perde il primo piano,
#     la prova non vale: rilascia i tasti, CANCELLA le immagini del tentativo e ripete una volta da capo;
#     al secondo disturbo si ferma e lo dice (codice 2);
#   - la prima foto quasi nera ferma la prova (codice 4): il livello non e' partito o gli shader non sono pronti;
#   - una sequenza che dura piu' di un minuto riceve un avviso: va divisa in blocchi brevi.
# Limite: la ripetizione riparte dallo stato in cui il gioco si trova, non riavvia il livello. Se la sequenza dipende
# dalla posizione di partenza, dopo un disturbo rilanciare prova-gioco.ps1 e rifare la prova.
# Codici di uscita: 0 prova valida, 1 errore, 2 disturbata due volte, 3 piu' finestre di gioco, 4 prima foto nera.
param(
    [Parameter(Mandatory)][string[]]$Azioni,
    [string]$Cartella = '.',
    [string]$Gioco = '',
    [ValidateRange(0, 60)][int]$ContoAllaRovescia = 5
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type -ReferencedAssemblies System.Windows.Forms, System.Drawing @'
using System; using System.Runtime.InteropServices;
public class GiocaFinestra {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int dx, int dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool GetLastInputInfo(ref LII i);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  public struct R { public int L, T, Ri, B; }
  public struct LII { public uint cbSize; public uint dwTime; }
  public static uint UltimoInput() { LII i = new LII(); i.cbSize = 8; GetLastInputInfo(ref i); return i.dwTime; }
}
// avviso a schermo che non ruba il primo piano
public class AvvisoProva : System.Windows.Forms.Form {
  protected override bool ShowWithoutActivation { get { return true; } }
}
'@

# --- una sola finestra di gioco: UnrealEditor lanciato con -game ---
$giochi = @(Get-CimInstance Win32_Process -Filter "Name like 'UnrealEditor%'" | Where-Object { $_.CommandLine -match '\s-game(\s|$)' })
if ($Gioco) {
    $radice = Split-Path $PSScriptRoot -Parent
    $cartellaGioco = if (Test-Path $Gioco) { (Resolve-Path $Gioco).Path } else { Join-Path $radice $Gioco }
    $giochi = @($giochi | Where-Object { $_.CommandLine.ToLower().Contains($cartellaGioco.ToLower()) })
}
if (-not $giochi.Count) { Write-Error 'Nessuna finestra di gioco aperta: lanciare prima prova-gioco.ps1'; exit 1 }
if ($giochi.Count -gt 1) {
    Write-Warning "Ci sono $($giochi.Count) finestre di gioco aperte (processi $($giochi.ProcessId -join ', ')): la prova non parte, non saprei quale guidare."
    foreach ($g in $giochi) { Write-Warning "  $($g.ProcessId): $($g.CommandLine)" }
    Write-Warning 'Chiuderne una (prova-gioco.ps1 chiude da solo quelle dello stesso progetto) e rilanciare.'
    exit 3
}
$h = (Get-Process -Id $giochi[0].ProcessId).MainWindowHandle
if ($h -eq [IntPtr]::Zero) { Write-Error "Il gioco (processo $($giochi[0].ProcessId)) non ha ancora una finestra."; exit 1 }
New-Item -ItemType Directory -Force $Cartella | Out-Null

# codici di scansione (i giochi leggono la posizione del tasto, non il carattere)
$scan = @{ w = 0x11; a = 0x1E; s = 0x1F; d = 0x20; e = 0x12; c = 0x2E; f = 0x21; spazio = 0x39; shift = 0x2A
           esc = 0x01; invio = 0x1C; su = 0x48; giu = 0x50; sinistra = 0x4B; destra = 0x4D }
# le frecce sono tasti "estesi": stesso codice del tastierino numerico piu' un segnale in piu'
$estesi = @('su', 'giu', 'sinistra', 'destra')

# durata stimata: i blocchi restano sotto il minuto
$stimaMs = 0
foreach ($az in $Azioni) {
    $n, $v = $az -split ':', 2
    if ($n -in 'mouse', 'mousev') { $stimaMs += [math]::Ceiling([math]::Abs([int]$v) / 20) * 10 }
    elseif ($n -in 'foto', 'punta', 'clic') { $stimaMs += 200 }
    elseif ($v -match '^\d+$') { $stimaMs += [int]$v } else { $stimaMs += 120 }
}
if ($stimaMs -gt 60000) { Write-Warning "La sequenza dura circa $([int]($stimaMs / 1000)) secondi: oltre il minuto un disturbo butta troppo lavoro. Dividerla in piu' chiamate." }

function Annuncia($secondi, $testo) {
    Write-Output "PROVA IN GIOCO: $testo Non toccare tastiera e mouse."
    if ($secondi -le 0) { return }
    $f = New-Object AvvisoProva
    $f.FormBorderStyle = 'None'; $f.TopMost = $true; $f.ShowInTaskbar = $false; $f.BackColor = [Drawing.Color]::FromArgb(180, 30, 30)
    $f.StartPosition = 'Manual'; $f.Width = 900; $f.Height = 110
    $area = [Windows.Forms.Screen]::PrimaryScreen.WorkingArea
    $f.Left = $area.Left + ($area.Width - $f.Width) / 2; $f.Top = $area.Top + 30
    $l = New-Object Windows.Forms.Label
    $l.Dock = 'Fill'; $l.TextAlign = 'MiddleCenter'; $l.ForeColor = [Drawing.Color]::White
    $l.Font = New-Object Drawing.Font 'Segoe UI', 20, ([Drawing.FontStyle]::Bold)
    $f.Controls.Add($l); $f.Show()
    for ($i = $secondi; $i -ge 1; $i--) {
        $l.Text = "PROVA IN GIOCO tra $i s`nnon toccare tastiera e mouse"
        $f.Refresh(); [Windows.Forms.Application]::DoEvents()
        Write-Output "  parte tra $i..."
        Start-Sleep -Seconds 1
    }
    $f.Close(); $f.Dispose()
}

$script:nostro = 0; $script:azione = 'avvio'; $script:tenuti = New-Object Collections.Generic.List[string]
$script:foto = New-Object Collections.Generic.List[string]
function Nostro { Start-Sleep -Milliseconds 5; $script:nostro = [GiocaFinestra]::UltimoInput() }
# Ultimo input diverso da quello mandato da noi = qualcuno ha toccato tastiera o mouse
function Controlla {
    $u = [GiocaFinestra]::UltimoInput()
    if ($u -ne $script:nostro) { throw "DISTURBO: input esterno alle $((Get-Date).ToString('HH:mm:ss')) durante '$($script:azione)' (tastiera o mouse fisici, o un altro programma)" }
    if ([GiocaFinestra]::GetForegroundWindow() -ne $h) { throw "DISTURBO: la finestra di gioco ha perso il primo piano alle $((Get-Date).ToString('HH:mm:ss')) durante '$($script:azione)'" }
}
function Aspetta($ms) {
    $fine = (Get-Date).AddMilliseconds($ms)
    while ((Get-Date) -lt $fine) { Start-Sleep -Milliseconds 40; Controlla }
}
function Tasto($t, [bool]$giu) {
    if (-not $scan.ContainsKey($t)) { throw "Tasto sconosciuto: $t" }
    $ex = if ($estesi -contains $t) { 1 } else { 0 }
    [GiocaFinestra]::keybd_event(0, [byte]$scan[$t], ($(if ($giu) { 0x8 } else { 0xA }) -bor $ex), [UIntPtr]::Zero)
    if ($giu) { if (-not $script:tenuti.Contains($t)) { $script:tenuti.Add($t) } } else { [void]$script:tenuti.Remove($t) }
}
function Rilascia-Tutto { foreach ($t in @($script:tenuti)) { Tasto $t $false } }
function Premi($tasti, $ms) {
    Controlla
    foreach ($t in $tasti) { Tasto $t $true }; Nostro
    Aspetta $ms
    [array]::Reverse($tasti); foreach ($t in $tasti) { Tasto $t $false }; Nostro
}
function Foto($file) {
    $r = New-Object GiocaFinestra+R; [GiocaFinestra]::GetWindowRect($h, [ref]$r) | Out-Null
    $bmp = New-Object System.Drawing.Bitmap ($r.Ri - $r.L), ($r.B - $r.T)
    $g = [System.Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc()
    [GiocaFinestra]::PrintWindow($h, $dc, 2) | Out-Null
    $g.ReleaseHdc($dc); $g.Dispose()
    $somma = 0; $n = 0
    for ($x = 1; $x -lt 20; $x++) { for ($y = 1; $y -lt 20; $y++) { $p = $bmp.GetPixel([int]($bmp.Width * $x / 20), [int]($bmp.Height * $y / 20)); $somma += $p.R + $p.G + $p.B; $n += 3 } }
    $dest = if ([IO.Path]::IsPathRooted($file)) { $file } else { Join-Path $Cartella $file }
    $bmp.Save($dest, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    $prima = -not $script:foto.Count
    $script:foto.Add($dest)
    Write-Output "Immagine: $dest"
    if ($prima -and ($somma / $n) -lt 4) { throw "NERA: la prima foto e' quasi nera (luminosita' media $([math]::Round($somma / $n, 1)) su 255): $dest" }
}
function Punta($val) {
    $fx, $fy = $val -split ',' | ForEach-Object { [double]::Parse($_, [Globalization.CultureInfo]::InvariantCulture) }
    $r = New-Object GiocaFinestra+R; [GiocaFinestra]::GetWindowRect($h, [ref]$r) | Out-Null
    Controlla
    [GiocaFinestra]::SetCursorPos([int]($r.L + $fx * ($r.Ri - $r.L)), [int]($r.T + $fy * ($r.B - $r.T))) | Out-Null; Nostro
    Aspetta 150
}
function Muovi($val, [bool]$verticale) {
    $passi = [math]::Ceiling([math]::Abs([int]$val) / 20); $d = [math]::Sign([int]$val) * 20
    for ($i = 0; $i -lt $passi; $i++) {
        Controlla
        if ($verticale) { [GiocaFinestra]::mouse_event(1, 0, $d, 0, [UIntPtr]::Zero) } else { [GiocaFinestra]::mouse_event(1, $d, 0, 0, [UIntPtr]::Zero) }
        Nostro; Start-Sleep -Milliseconds 10
    }
}
function Porta-Davanti {
    # Windows porta davanti una finestra solo se l'ultimo input e' "nostro": un Alt premuto e rilasciato sblocca il cambio
    for ($i = 0; $i -lt 2; $i++) {
        [GiocaFinestra]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [GiocaFinestra]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
        [GiocaFinestra]::ShowWindow($h, 9) | Out-Null
        [GiocaFinestra]::SetForegroundWindow($h) | Out-Null
        Start-Sleep -Milliseconds 400
        if ([GiocaFinestra]::GetForegroundWindow() -eq $h) { return $true }
    }
    return $false
}

# Un tentativo: tutta la sequenza. Restituisce '' se valida, altrimenti il motivo.
function Tentativo {
    $script:foto.Clear()
    if (-not (Porta-Davanti)) { return 'ERRORE: non riesco a portare la finestra di gioco in primo piano (i tasti finirebbero altrove)' }
    Nostro
    try {
        foreach ($az in $Azioni) {
            $nome, $val = $az -split ':', 2
            $script:azione = $az
            if ($nome -in 'giu', 'su' -and $val -and $val -notmatch '^\d+$') {
                Controlla
                foreach ($t in ($val -split '\+')) { Tasto $t ($nome -eq 'giu') }; Nostro
                continue
            }
            switch ($nome) {
                'foto'   { Foto $val }
                'attesa' { Aspetta ([int]$val) }
                'punta'  { Punta $val }
                'clic'   { Punta $val; [GiocaFinestra]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Nostro; Aspetta 80; [GiocaFinestra]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero); Nostro }
                'mousev' { Muovi $val $true }
                'mouse'  { Muovi $val $false }
                default  { Premi @($nome -split '\+') ($(if ($val) { [int]$val } else { 120 })) }
            }
        }
        Controlla
        if ($script:tenuti.Count) { Write-Warning "Tasti ancora giu' alla fine della sequenza ($($script:tenuti -join ', ')): rilasciati. Manca un su:." }
        return ''
    } catch {
        $m = $_.Exception.Message
        if ($m -notmatch '^(DISTURBO|NERA)') { Rilascia-Tutto; throw }
        return $m
    } finally { Rilascia-Tutto }
}
function Scarta-Foto {
    foreach ($f in $script:foto) { Remove-Item $f -ErrorAction SilentlyContinue }
    if ($script:foto.Count) { Write-Warning "Scartate $($script:foto.Count) immagini del tentativo disturbato." }
    $script:foto.Clear()
}

for ($giro = 1; $giro -le 2; $giro++) {
    Annuncia $ContoAllaRovescia $(if ($giro -eq 1) { "sta per partire ($($Azioni.Count) azioni, circa $([math]::Max(1, [int]($stimaMs / 1000))) s)." } else { 'si ripete da capo.' })
    $esiti = @(Tentativo)
    $motivo = [string]$esiti[-1]
    $esiti | Select-Object -SkipLast 1 | ForEach-Object { Write-Output $_ }
    if (-not $motivo) { Write-Output "PROVA VALIDA: nessun input esterno ($($script:foto.Count) immagini)$(if ($giro -eq 2) { ', al secondo tentativo' })."; exit 0 }
    if ($motivo -match '^ERRORE') { Write-Error $motivo; exit 1 }
    if ($motivo -match '^NERA') { Write-Warning $motivo; Write-Warning 'Prova fermata: controllare che il livello sia partito, poi rilanciare.'; exit 4 }
    Write-Warning $motivo
    Scarta-Foto
    if ($giro -eq 1) { Write-Warning 'Prova non valida: la ripeto una volta.' }
}
Write-Warning 'PROVA NON VALIDA: disturbata due volte. Mi fermo: nessuna immagine di questa prova va usata. Rilanciare a PC fermo.'
exit 2
