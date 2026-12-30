# Placas de rádio e corte à distância

Um só programa para as duas LilyGO T3 LoRa32 V1.6.1 (868 MHz). Quem é quem fica gravado na placa ao emparelhar.

| Placa | Nome | O que faz |
| --- | --- | --- |
| BARCO | E850 | Liga ao Raspberry Pi por USB e manda nos dois relés |
| TERRA | 804F | Cria a rede Wi-Fi e a página, e lê o interruptor físico de corte |

**Nunca ligar à corrente sem a antena enroscada.**

## Usar

1. Ligar as duas. Encontram-se sozinhas em poucos segundos.
2. No telemóvel, ligar à rede `SAILSAFE`. A senha está no ecrã da placa de terra.
3. Abrir `192.168.4.1`. Se o telemóvel avisar que a rede não tem internet, escolher ficar ligado.

## Mandar o barco por pontos

**Por agora só em simulação:** o `main.py` ainda não lê o rumo verdadeiro, e sem ele recusa começar.

Em casa, com internet, uma vez por cada sítio:

1. Abrir `mapa.html` no site do projeto e escolher onde o barco vai para a água.
2. Conferir o contorno, ligar o telemóvel à rede `SAILSAFE` e passar o mapa. Fica guardado na placa TERRA.

No local, no separador **Mapa**:

1. Tocar nos pontos, por ordem. Arrastar muda um ponto de sítio; tocar nele deixa apagá-lo.
2. Escolher o que faz no fim: voltar pelos mesmos pontos (de origem) ou parar no último.
3. **Enviar ao barco.** Só envia, não anda.
4. Ligar os motores em **Motores**, voltar ao **Mapa** e segurar **Segurar para começar**.

- **Parar** põe o Pi em DISARMED; dá para continuar do mesmo sítio. **Voltar já** regressa pelos pontos por onde já passou. **CORTAR** está sempre à vista e tira a corrente.
- Depois de um corte o barco nunca continua sozinho: liga-se outra vez e segura-se para continuar.
- Até 30 pontos, todos a menos de 300 m da partida (`--alcance` no `main.py`).
- A página avisa se uma linha passa por terra ou a menos de 8 m da margem, mas deixa enviar. O contorno vem do OpenStreetMap: pode estar antigo, o nível da água muda, e não mostra pedras nem boias.
- Sem mapa também funciona, só com a grelha e a posição do barco.

## Pinos

| Placa | Pino | Vai a |
| --- | --- | --- |
| BARCO | 4 | Corte de bombordo, fio 3 do cabo |
| BARCO | 12 | Corte de estibordo, fio 3 do cabo |
| BARCO | GND | Fio 4 dos dois cabos |
| TERRA | 4 e GND | Interruptor. **Fechado = pode andar; aberto ou fio partido = corte** |

Os pinos 4 e 12 foram medidos nas duas placas a 29-12: nada os puxa para cima, por isso ficam em baixo enquanto a placa arranca. O 12 tem de estar em baixo no arranque; o PC817 ajuda. **Não usar o cartão SD**, que partilha estes pinos.

## Quando corta

- Botão CORTAR, ou interruptor de terra aberto.
- 2,8 s sem uma mensagem válida de terra. Com os motores ligados a terra fala a cada 0,6 s, por isso são precisas quatro perdidas de seguida.
- A terra deixa de ouvir o barco durante 4 s.
- A placa do barco encrava: o watchdog reinicia-a.

Depois de cortar, só volta a ligar com uma ordem nova na página **e** com o Raspberry Pi em DISARMED.

O telemóvel perder o Wi-Fi **não corta**: quem segura a ligação ao barco é a placa de terra, e o interruptor dela continua a funcionar.

## Gravar

**As duas placas têm de levar a mesma versão.** O tamanho das mensagens mudou a 30-12: uma nova e uma antiga não se ouvem.

Placa `TTGO LoRa32-OLED`, revisão `TTGO LoRa32 V2.1 (1.6.1)`. Bibliotecas RadioLib **8** e U8g2. Depois, com as duas ligadas ao PC:

```powershell
powershell -ExecutionPolicy Bypass -File software\radio\tools\emparelhar.ps1 -Barco COM7 -Terra COM10
```

```powershell
powershell -ExecutionPolicy Bypass -File software\radio\tools\ensaio_mesa.ps1 -Barco COM7 -Terra COM10
```

O primeiro sorteia uma chave nova e grava-a nas duas; não fica escrita em mais lado nenhum. O segundo ensaia o corte e mede os tempos, **sem relés nem motores ligados**.

A lógica (`corte.h`) testa-se num PC:

```bash
g++ -std=c++11 -Wall -Wextra -o /tmp/tc software/radio/tests/test_corte.cpp && /tmp/tc
```

O mapa, desde a resposta do OpenStreetMap até ao que a página da placa lê:

```bash
node software/radio/tests/test_mapa.mjs
```

A cadeia toda sem placas: página, TERRA, BARCO e `main.py`, numa viagem inteira com 15 % das mensagens perdidas. Só em Linux, com `g++`, Playwright e pyserial:

```bash
node software/radio/tests/pc/cadeia.js
```

## Pela série, a 115200

| Linha | Quem | Para quê |
| --- | --- | --- |
| `PI,DISARMED,lat,lon,rumo,vel,vBB,vEB,vElet,rota,passo,chegou,sim,ordem,resposta,casaLat,casaLon` | Pi → barco | Pelo menos uma vez por segundo. Só o estado é obrigatório (`DISARMED`, `ARMED` ou `NAV`) |
| `ROTA,nome,n,fim,lat,lon,…` | barco → Pi | A rota completa, em graus × 10⁷. Repete a cada 2 s até o Pi dizer esse nome |
| `ORDEM,senha,tipo,rota` | barco → Pi | 1 começar, 2 voltar, 3 parar. Repete a cada 0,3 s, no máximo 3 s, até o Pi responder a essa senha |
| `BANCADA` | as duas | Só até reiniciar. No barco dispensa o Pi; em terra, o interruptor. **Nunca na água**, e o programa do Pi nunca a deve mandar |
| `ENCRAVA` | em bancada | Encrava de propósito, para ensaiar o watchdog |
| `LIGAR`, `CORTAR` | terra | O mesmo que os botões da página |

Abrir a porta série pode reiniciar a placa, e reiniciar corta.

## Com o Raspberry Pi

Ligar a placa BARCO por USB e ver o nome dela, que não muda entre arranques:

```bash
ls -l /dev/serial/by-id/
```

É o que tem `595D003916`. Depois, dentro de `software/raspberry_pi`, com esse nome no fim:

```bash
python3 main.py --radio /dev/serial/by-id/NOME_DA_PLACA
```

A ordem é sempre esta:

1. O Pi arranca em DISARMED e a página passa a dizer "desarmado".
2. **Ligar os motores na página.** A placa só aceita com o Pi em DISARMED.
3. **Armar no Pi** (`a`). O `main.py` recusa se os relés não estiverem fechados.

Se os relés abrirem, ou se a placa se calar 2,5 s, o Pi manda parar e volta a DISARMED. Para continuar, repete-se tudo: página e depois Pi.

A posição verdadeira só aparece com `--gps`. O rumo e as tensões ainda não seguem para a página: o `main.py` não lê o BNO055 nem o ADS1015.

Para ensaiar uma rota sem água e sem motores, com o barco inventado no lago que se quiser:

```bash
python3 main.py --sim --sim-em 38.7561,-9.1533 --radio /dev/serial/by-id/NOME_DA_PLACA
```

A página diz então "Barco em simulação".

## O que falta

- Ensaiar ARM e corte com o ESP32 dos motores ligado ao Raspberry Pi. Sem ele, passou a 30-12.
- Gravar nas duas placas a versão com o mapa e ensaiá-la nelas. Até agora só passou num PC, com o programa das placas inteiro e o rádio a fingir.
- Rumo verdadeiro no `main.py`. Sem ele, uma rota só anda em simulação.
- Ensaiar com os relés ligados (TEST-012 e TEST-016) e medir o alcance na rua.
