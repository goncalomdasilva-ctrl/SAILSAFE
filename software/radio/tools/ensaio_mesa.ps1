# Ensaio do corte com as duas placas ligadas ao mesmo PC (TEST-013, 014 e 015).
#
#   powershell -ExecutionPolicy Bypass -File software\radio\tools\ensaio_mesa.ps1 -Barco COM7 -Terra COM10
#
# SEM reles, ESCs ou motores ligados. Mede quando a placa do barco muda as
# saidas; que o rele abre mesmo ve-se depois, com ele ligado (TEST-012 e 016).
param([Parameter(Mandatory = $true)][string]$Barco, [Parameter(Mandatory = $true)][string]$Terra, [int]$Vezes = 5)
$ErrorActionPreference = 'Stop'
$relogio = [System.Diagnostics.Stopwatch]::StartNew()
$porta = @{}; $resto = @{ B = ''; T = '' }; $ultima = @{ B = ''; T = '' }
$script:falhas = 0; $script:piAte = $null; $script:piEm = 0

function Read-All {
    # O papel do Raspberry Pi: dizer o estado duas vezes por segundo.
    if ($script:piAte -and $relogio.ElapsedMilliseconds - $script:piEm -gt 500) {
        $script:piEm = $relogio.ElapsedMilliseconds
        $porta.B.Write("PI,$($script:piAte)`n")
    }
    foreach ($k in 'B', 'T') {
        if ($porta[$k].BytesToRead -eq 0) { continue }
        $partes = ($resto[$k] + $porta[$k].ReadExisting()) -split "`n"
        $resto[$k] = $partes[-1]
        for ($i = 0; $i -lt $partes.Count - 1; $i++) {
            $l = $partes[$i].Trim()
            if ($l -match '^(BARCO|TERRA),') { $ultima[$k] = $l }
            "$k $l"
        }
    }
    Start-Sleep -Milliseconds 2
}
# Espera uma linha; devolve os milissegundos que passaram, ou -1.
function Wait-For([string]$k, [string]$padrao, [int]$ms) {
    $t0 = $relogio.ElapsedMilliseconds
    while ($relogio.ElapsedMilliseconds - $t0 -lt $ms) {
        foreach ($l in @(Read-All)) { if ($l -match "^$k .*$padrao") { return [int]($relogio.ElapsedMilliseconds - $t0) } }
    }
    return -1
}
function Wait-Time([int]$ms) { $null = Wait-For 'B' 'nunca-aparece' $ms }
function Send-Line([string]$k, [string]$l) { $porta[$k].Write("$l`n") }
function Test-That([string]$nome, [bool]$ok, [string]$nota = '') {
    if (-not $ok) { $script:falhas++ }
    '{0}  {1}  {2}' -f $(if ($ok) { 'OK   ' } else { 'FALHA' }), $nome, $nota
}
function Start-Relays {
    Send-Line 'T' 'LIGAR'
    return (Wait-For 'B' 'reles=1' 2500) -ge 0 -and (Wait-For 'T' 'reles=1' 2500) -ge 0
}

foreach ($x in @(@('B', $Barco), @('T', $Terra))) {
    $p = New-Object System.IO.Ports.SerialPort $x[1], 115200
    $p.DtrEnable = $false; $p.RtsEnable = $true; $p.Open()
    $porta[$x[0]] = $p
}
try {
    Start-Sleep -Milliseconds 200
    $porta.B.RtsEnable = $false; $porta.T.RtsEnable = $false
    Test-That 'encontram-se sozinhas' ((Wait-For 'T' 'lig=1' 15000) -ge 0)
    Test-That 'nascem com os reles abertos' ($ultima.B -match 'reles=0,motivo=1')

    Send-Line 'T' 'LIGAR'
    Test-That 'interruptor por ligar: LIGAR recusado em terra' ((Wait-For 'T' 'OK ligar 2' 1500) -ge 0)
    Send-Line 'T' 'BANCADA'
    $null = Wait-For 'T' 'inter=1' 2000
    Send-Line 'T' 'LIGAR'
    Test-That 'Pi calado: o barco recusa' ((Wait-For 'B' 'reles=0.*pedido=2' 2500) -ge 0)
    $script:piAte = 'ARMED'; Wait-Time 1200
    Send-Line 'T' 'LIGAR'
    Test-That 'Pi armado: o barco recusa' ((Wait-For 'B' 'reles=0.*pedido=3' 2500) -ge 0)
    $script:piAte = 'DISARMED'; Wait-Time 1200
    Test-That 'Pi desarmado: liga' (Start-Relays)

    $tempos = @()
    for ($i = 0; $i -lt $Vezes; $i++) {
        Wait-Time (1000 + 170 * $i)
        Send-Line 'T' 'CORTAR'
        $tempos += Wait-For 'B' 'reles=0,motivo=3' 3000
        Wait-Time 1500
        if (-not (Start-Relays)) { $tempos += -1 }
    }
    Test-That 'CORTAR' ($tempos -notcontains -1 -and ($tempos | Measure-Object -Maximum).Maximum -le 600) "ms: $tempos"

    $tempos = @(); $volta = $true
    for ($i = 0; $i -lt $Vezes; $i++) {
        Wait-Time (1500 + 190 * $i)
        $porta.T.RtsEnable = $true                     # placa de terra apagada
        $tempos += Wait-For 'B' 'reles=0,motivo=4' 5000
        Wait-Time 500
        $porta.T.RtsEnable = $false
        $volta = $volta -and (Wait-For 'T' 'lig=1' 15000) -ge 0
        Send-Line 'T' 'BANCADA'
        Wait-Time 6000
        $volta = $volta -and $ultima.B -match 'lig=1,reles=0' -and $ultima.T -match 'reles=0'
        if (-not (Start-Relays)) { $tempos += -1 }
    }
    Test-That 'TEST-013: terra apagada, corta em 3 s ou menos' ($tempos -notcontains -1 -and ($tempos | Measure-Object -Maximum).Maximum -le 3000) "ms: $tempos"
    Test-That 'TEST-015: voltar a ter radio nao liga nada' $volta

    Send-Line 'B' 'BANCADA'; Wait-Time 500
    $antes = $ultima.B -match 'reles=1'
    Send-Line 'B' 'ENCRAVA'
    $t = Wait-For 'B' 'SAILSAFE radio' 5000
    $null = Wait-For 'B' 'BARCO,' 3000
    Test-That 'TEST-014: placa encravada reinicia com os reles abertos' ($antes -and $t -ge 0 -and $ultima.B -match 'reles=0,motivo=5') "ms: $t"
    $null = Wait-For 'T' 'lig=0' 5000
    Test-That 'e as duas voltam a encontrar-se' ((Wait-For 'T' 'lig=1,seguir=0,reles=0,motivo=5' 20000) -ge 0)
    "$($ultima.B)"; "$($ultima.T)"
} finally {
    $porta.B.Close(); $porta.T.Close()
}
if ($script:falhas) { "$($script:falhas) falhas"; exit 1 } else { 'Tudo certo.' }
