# Percorsi di questa macchina, letti da _tools\macchina.json (fuori da git).
# Se il file manca o una voce manca, valgono i valori predefiniti qui sotto.
# Uso dentro uno script:   . "$PSScriptRoot\macchina.ps1";  $m = Get-Macchina;  $m.unreal
function Get-Macchina {
    $predefiniti = [ordered]@{
        unreal            = 'C:\Program Files\Epic Games\UE_5.9'
        blender           = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
        campioni_unreal   = 'C:\UnrealCampioni'
        strumenti_esterni = 'C:\Strumenti'
        file_chiave_gemini = ''
    }
    $file = Join-Path $PSScriptRoot 'macchina.json'
    if (Test-Path $file) {
        $letto = Get-Content $file -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($nome in @($predefiniti.Keys)) {
            $valore = $letto.$nome
            if ($valore) { $predefiniti[$nome] = [string]$valore }
        }
    }
    [pscustomobject]$predefiniti
}
