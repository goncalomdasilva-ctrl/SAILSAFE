# SAILSAFE · Revisão do GPS
12 de dezembro de 2026 · Execução local em Ubuntu através do WSL, sem motores, GPS ou ESP32 físicos.

## O que acontecia

O programa perguntava duas vezes por segundo onde estava o barco. O recetor enviava normalmente uma medição por segundo. Quando não havia novidades, o programa podia devolver a última posição durante 2,5 segundos e contá-la outra vez. Ao fim de dois segundos, uma só observação podia ocupar os cinco lugares necessários para guardar a partida.

## O que mudou

- Na aplicação principal com GPS, só uma frase GGA com hora, posição e qualidade válidas fornece uma nova amostra. Uma RMC sem dados de qualidade não contorna a verificação de satélites e HDOP. O leitor genérico mantém suporte para RMC. Um recetor configurado exclusivamente para RMC deixa de ser suficiente para o programa principal.
- A hora da medição distingue amostras, mesmo que o barco parado reporte coordenadas iguais. A hora de receção serve para calcular a idade. Repetir a mesma hora ou recuar não renova a posição. O leitor trata a mudança de dia.
- Conservam-se cinco amostras, janela de 15 segundos, dispersão máxima de 5 m e idade limite de 2,5 s. São critérios provisórios do projeto. Interromper as leituras além do limite reinicia a recolha da janela quando regressa o sinal. O ponto já gravado fica fixo durante a sessão.
- A posição tem de continuar recente na verificação antes de armar, na gravação depois da resposta do ESP32, ao voltar a armar e à entrada de NAV. O código de navegação com rumo simulado continua sujeito à proteção existente.
- O leitor recusa coordenadas fora dos limites, eixos trocados, hora inválida e valores não finitos. O simulador ganhou o cenário de relógio congelado e um canal de comandos exclusivo por processo.

## Evidência

| Ensaio | Resultado observado |
| --- | --- |
| 12 conjuntos Python já existentes | 228 testes passaram, incluindo sinais POSIX e FIFO |
| 9 novos testes de integração do leitor com o regresso | 9 passaram |
| Processo completo com duas portas virtuais | 10/10 verificações |
| Processo completo com hora congelada, recuperação e perda de sinal | 11/11 verificações |

No último ensaio, a leitura repetida não permitiu armar. A posição tinha 4,1 s quando o programa a registou como indisponível. Depois da recuperação, a aplicação gravou cinco medições distintas com coordenadas idênticas. Durante a missão, a última leitura atingiu 2,9 s no terceiro ciclo sem posição e o processo passou a DISARMED. É uma observação do ensaio, sem garantia de prazo real.

## Repetir apenas em simulação

A partir de software/raspberry_pi em Linux, com Python 3 e pyserial, os testes abaixo criam portas virtuais. O primeiro só utiliza objetos em memória.

```sh
python3 tests/test_gps_home.py
python3 -m tools.system_bench
python3 -m tools.system_bench --frozen
```

O antigo verificar_gps.py da primeira análise reproduz manualmente a lógica antiga. Para avaliar a correção, usar os testes acima, que exercitam o novo caminho de dados.

## O que ainda não ficou provado

A hora GGA não inclui data. A comparação modular admite avanços inferiores a 12 horas. Um salto de hora grande pode exigir reiniciar a sessão. A idade é calculada a partir da receção local. Uma série antiga de mensagens com horas crescentes entregue com atraso pode parecer atual. O teste de rajada confirma que uma única consulta ao leitor não enche a janela, mas não cobre todos os atrasos da UART. Falta comparar a hora GPS com uma referência independente e ensaiar perdas, reflexos, deriva e atraso com o recetor real.

Guardar o ponto de partida não demonstra um regresso autónomo. Não foi feito qualquer carregamento no Raspberry Pi ou ensaio de propulsão. O rumo do processo principal ainda é simulado. Permanecem em aberto a calibração por canal e a revisão do firmware registadas no relatório anterior.
