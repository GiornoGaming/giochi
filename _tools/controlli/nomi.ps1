# Controllo dei nomi dei file (regola 2 e _docs\CONVENZIONI.md). Usato da cancello.ps1.
# Uso dentro uno script:   . "$PSScriptRoot\controlli\nomi.ps1";  Test-NomeFile 'SM_Sedia.fbx' pubblicato
#   caratteri    solo lettere senza accento, numeri, punto, trattino, trattino basso (regola 2): blocco
#   convenzione  pubblicato: Prefisso_NomeInPascalCase.est (SM_, SK_, T_, AS_ ...), senza versione
#                lavoro: snake_case minuscolo con versione a tre cifre, es. sgabello_v003.blend: avviso
function Test-NomeFile {
    param([Parameter(Mandatory)][string]$Nome, [ValidateSet('pubblicato', 'lavoro')][string]$Tipo = 'pubblicato')
    $caratteri = $Nome -cmatch '^[A-Za-z0-9._-]+$'
    $convenzione = if ($Tipo -eq 'pubblicato') {
        $Nome -cmatch '^(SM|SK|SKEL|PHYS|T|M|MI|AS|AM|BS|Rig)_[A-Z][A-Za-z0-9]*(_[A-Za-z0-9]+)*\.[a-z0-9]+$' -and $Nome -cnotmatch '_v\d{3}\.'
    } else {
        $Nome -cmatch '^[a-z0-9]+(_[a-z0-9]+)*_v\d{3}\.[a-z0-9]+$'
    }
    [pscustomobject]@{ Nome = $Nome; Tipo = $Tipo; Caratteri = [bool]$caratteri; Convenzione = [bool]($caratteri -and $convenzione) }
}
