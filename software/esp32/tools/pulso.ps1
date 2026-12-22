# SAILSAFE - impulsos de bancada a partir do PC (Windows).
#
# Destrava com "L: 0 R: 0" e repete o comando de propulsao a cada 200 ms
# (o mesmo heartbeat do main.py/motor_bench) durante -Dur segundos, com
# rampa no primeiro segundo. Acaba SEMPRE com "L: 0 R: 0": fim do tempo,
# Ctrl+C, recusa do ESP32 ou erro. Se o script morrer a meio, o failsafe do
# ESP32 para os motores ao fim de 1 s na mesma.
#
# A seco (sem -Submerso): max 10 % e 1 s -- o jato arrefece com a agua que bombeia.
# Com -Submerso (admissao debaixo de agua, tubos do ESC ligados): ate 30 % e 30 s.
#
# Fechar o monitor serie antes (a porta so pode ter um dono). Na pasta SAILSAFE:
#   powershell -ExecutionPolicy Bypass -File software\esp32\tools\pulso.ps1 -Lado L -Pct 10
#   powershell -ExecutionPolicy Bypass -File software\esp32\tools\pulso.ps1 -Lado L -Pct 10 -Dur 3 -Submerso
param(
  [ValidateSet('L','R')][string]$Lado = 'L',
  [ValidateRange(1,30)][int]$Pct = 10,
  [ValidateRange(0.2,30)][double]$Dur = 1,
  [switch]$Submerso,
  [string]$Porta = 'COM7'
)

if (-not $Submerso -and ($Pct -gt 10 -or $Dur -gt 1)) {
  Write-Host "RECUSADO: a seco o maximo e 10 % e 1 s. Com o jato na agua, juntar -Submerso."
  exit 1
}

function Comando([int]$v) {
  if ($Lado -eq 'L') { "L: $v R: 0" } else { "L: 0 R: $v" }
}

$p = New-Object System.IO.Ports.SerialPort $Porta, 115200
$p.NewLine = "`n"
try {
  $p.Open()
  # Abrir a porta pode reiniciar o ESP32: esperar que arranque e limpar.
  Start-Sleep -Seconds 3
  [void]$p.ReadExisting()

  Write-Host ">> L: 0 R: 0   (destravar)"
  $p.Write("L: 0 R: 0`n")
  Start-Sleep -Milliseconds 100

  $inicio = Get-Date
  $ultimo = -1
  while ($true) {
    $t = ((Get-Date) - $inicio).TotalSeconds
    if ($t -ge $Dur) { break }
    $rampa = [math]::Min(1.0, $Dur)
    $v = [int][math]::Ceiling($Pct * [math]::Min(1.0, $t / $rampa))
    if ($v -lt 1) { $v = 1 }
    $cmd = Comando $v
    $p.Write("$cmd`n")
    if ($v -ne $ultimo) { Write-Host (">> {0}   (t={1:N1} s)" -f $cmd, $t); $ultimo = $v }
    Start-Sleep -Milliseconds 200
    $out = $p.ReadExisting()
    if ($out -match 'TRAVADA - ignorado|INVALIDO|FORA DO LIMITE|FAILSAFE') {
      Write-Host $out
      Write-Host "!! O ESP32 nao obedeceu - a parar."
      break
    }
  }
}
finally {
  if ($p.IsOpen) {
    $p.Write("L: 0 R: 0`n")
    Start-Sleep -Milliseconds 300
    Write-Host ">> L: 0 R: 0   (STOP)"
    Write-Host "---- ultima resposta do ESP32 ----"
    Write-Host $p.ReadExisting()
    $p.Close()
  }
}
