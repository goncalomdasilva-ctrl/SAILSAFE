# Emparelha as duas placas de radio: a mesma chave nova nas duas, e a cada uma o seu papel.
#
#   powershell -ExecutionPolicy Bypass -File software\radio\tools\emparelhar.ps1 -Barco COM7 -Terra COM10
#
# As duas tem de ter ja o programa radio.ino e a antena enroscada.
# A chave e sorteada aqui, vai direta para as placas e nao fica escrita em lado
# nenhum. Se uma placa for trocada, corre-se isto outra vez com as duas.
param([Parameter(Mandatory = $true)][string]$Barco, [Parameter(Mandatory = $true)][string]$Terra)
$ErrorActionPreference = 'Stop'

function Wait-Line($porta, [string]$texto, [int]$segundos) {
    $fim = (Get-Date).AddSeconds($segundos)
    while ((Get-Date) -lt $fim) {
        try { $l = $porta.ReadLine() } catch [TimeoutException] { continue }
        if ($l -like "*$texto*") { return $l.Trim() }
        if ($l -like 'ERRO*') { throw "$($porta.PortName): $($l.Trim())" }
    }
    throw "$($porta.PortName): nao respondeu '$texto'"
}

function Set-Board([string]$nome, [string]$papel, [string]$chave) {
    $p = New-Object System.IO.Ports.SerialPort $nome, 115200
    $p.ReadTimeout = 300
    $p.NewLine = "`n"
    $p.DtrEnable = $false
    $p.RtsEnable = $true          # reinicia a placa, para comecar com os reles abertos
    $p.Open()
    try {
        Start-Sleep -Milliseconds 200
        $p.RtsEnable = $false
        $null = Wait-Line $p 'SAILSAFE radio' 8
        Start-Sleep -Milliseconds 800
        $p.WriteLine("CHAVE $chave")
        $null = Wait-Line $p 'OK chave' 5
        $p.WriteLine("PAPEL $papel")
        $null = Wait-Line $p 'OK a reiniciar' 5
        return Wait-Line $p 'SAILSAFE radio' 8
    } finally { $p.Close() }
}

$b = New-Object byte[] 16
$sorte = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$sorte.GetBytes($b)
$chave = -join ($b | ForEach-Object { $_.ToString('x2') })

$r1 = Set-Board $Barco 'BARCO' $chave
$r2 = Set-Board $Terra 'TERRA' $chave
$r1
$r2
$m1 = [regex]::Match($r1, 'chave ([0-9A-F]{4})').Groups[1].Value
$m2 = [regex]::Match($r2, 'chave ([0-9A-F]{4})').Groups[1].Value
if ($m1 -ne $m2 -or $r1 -notlike '*papel BARCO*' -or $r2 -notlike '*papel TERRA*') { throw 'As placas nao ficaram iguais. Correr outra vez.' }
'Emparelhadas.'
