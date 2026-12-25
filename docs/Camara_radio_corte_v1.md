# SAILSAFE · Câmara, rádio LoRa e corte à distância

Versão 1 · 25 de dezembro de 2026 · Trabalho de secretária, com assistência de IA. **Nada disto está comprado, montado ou ensaiado.**

Desenho 3D em `hardware/mechanical/eletronica_v1/`. Compras em `docs/Lista_compras_2026-12-25.md`.

## 1. O que ficou decidido e o que falta confirmar

| Tema | Estado |
| --- | --- |
| Sem comando RC. O barco recebe coordenadas ou direções de uma página no telemóvel | Decidido por Gonçalo, 25-12 |
| Rádio LoRa de 868 MHz | Consequência da decisão anterior. Fecha OPEN-011 |
| Um relé por casco para cortar os motores, no mínimo 40 A | Decidido. Escolhido um de 80 A (secção 3) |
| Câmara dentro da caixa IP66, com janela | Decidido. Posição dependente da altura da tampa (OPEN-021) |
| Corte à distância feito por firmware do projeto, numa placa separada | **Por confirmar.** Altera a regra de OPEN-008 (secção 4, OPEN-020) |

## 2. Como fica ligado

```
Telemóvel ──Wi-Fi──► Placa LoRa em terra (+ interruptor físico de corte)
                            │ LoRa 869,5 MHz
                            ▼
                     Placa LoRa no barco ──USB──► Raspberry Pi ──USB──► ESP32 dos motores ──► ESCs
                            │                     (coordenadas,          (trava, teto de 30 %,
                            │ 2 fios por casco     rumo, estado)          failsafe)
                            ▼
                     Módulo MOSFET isolado ──► bobina do relé de cada casco
```

- A placa de rádio do barco é **outra placa**, não o ESP32 dos motores.
- Pela rádio seguem coordenadas, rumo pedido e estado. Nunca percentagens de motor: comandar continua a ser função do Pi.
- O telemóvel não fala LoRa. A placa em terra cria a rede Wi-Fi e a página.

### Potência, em cada casco

```
LiPo 3S (+) ─ fusível ─ loop key ─┬─ contacto do relé (30→87, NA) ─ ESC 40 A ─ jato
                                  │
                                  └─ bobina (86) … (85) ─ MOSFET isolado ─ (−) do casco
                                        └─ díodo 1N4007 em paralelo, risca do lado do (+)
```

- Corta no positivo e a bobina é alimentada pelo próprio casco, antes dos contactos, como definido na v1.12.
- Tirar a loop key também desliga a bobina.
- O terminal 87a fica sem ligação e isolado.
- O módulo MOSFET tem optoacoplador, por isso a corrente da bobina não atravessa a ponte.

## 3. Porque é que o relé é de 80 A e não de 40 A

Os ESCs são de 40 A (ZTW Shark). Um relé também de 40 A ficava a trabalhar no limite, e a hierarquia fixada na v1.12 é **fusível < relé < cabo**, com relé de 60–70 A.

O Rayex AM3-12CF aguenta 80 A no contacto normalmente aberto, custa 5,56 € e cumpre as duas condições.

- Bobina: 12 V, 167 mA (2 W) por casco.
- Terminais de potência largos, de 9,5 mm. Precisam de terminais próprios.
- **Não usar a base já cablada para a potência:** os fios são de 2,5 mm².

**Ponto a vigiar.** Com o relé depois da loop key, é o relé que passa a carregar os condensadores do ESC, e não o contacto anti-faísca da XT90-S. Isso pode, com o tempo, colar os contactos. Para o detetar, ligar a leitura de tensão do casco (A0 e A1 do ADS1015) **a jusante do relé**: com o relé aberto tem de ler 0 V.

## 4. OPEN-020 · O corte passa por firmware do projeto

A v1.12 exigia que o corte não passasse por software do projeto: canal PWM de um recetor RC direto ao relé. Sem comando RC isso deixa de ser possível. É um recuo, e estas são as compensações:

| Falha | O que abre os relés |
| --- | --- |
| Perda de rádio | 3 s sem mensagem válida de terra |
| Placa de rádio sem alimentação | Entrada do MOSFET a zero |
| Firmware da placa de rádio encravado | Watchdog de hardware reinicia a placa; no arranque as saídas estão a zero |
| Pi ou ESP32 dos motores encravados | Interruptor físico de corte em terra |
| Bateria da eletrónica vazia | Placa de rádio apaga-se |

Regras:

1. Relés normalmente abertos, energizados para andar.
2. Depois de abrir, só voltam a fechar com uma ordem explícita de terra **e** com o Pi em DISARMED. É a mesma lógica da trava de propulsão.
3. O corte em terra é um interruptor físico ligado à placa, e não só um botão na página.
4. As saídas não podem ser geradas por LEDC, pela razão de OPEN-019.
5. As loop keys mantêm-se. Protegem as mãos; o rádio protege o barco.

**Alternativa que respeita a regra original:** um conjunto RC barato usado só para o corte, com o LoRa para as coordenadas. Custa mais e acrescenta um aparelho na mão.

## 5. Rádio

- **Frequência:** 869,4–869,65 MHz, que permite 10 % de tempo de emissão e 500 mW ERP. Em 868,0–868,6 MHz o limite é 1 %.
- **Batimento de terra:** uma mensagem de 16 bytes por segundo, SF7 e 125 kHz, ocupa 51,5 ms, ou seja 5,2 %. Cabe na primeira faixa e **não cabe** na segunda.
- **Conteúdo:** identificador, número de sequência, seguir ou cortar, comando pendente e código de autenticação. O LoRa simples não é cifrado e qualquer pessoa pode emitir.
- **Do barco para terra**, de 2 em 2 s: posição, estado e tensões.
- **Antena:** passagem SMA no costado de estibordo, junto à popa da caixa, com a antena na vertical. Fica a cerca de 17 cm do GPS. Nunca ligar a placa sem antena.
- O GPS fica onde o modelo v6.4 já o tinha, por dentro da tampa. A secção 18.2 da arquitetura põe a antena por fora. Com tampa de plástico não é preciso furar; confirmar com `gps_bench`, tampa aberta e fechada.
- O BNO055 deve ser calibrado depois de montar rádio, antena e relés.

## 6. Câmara

- **Raspberry Pi Camera Module 3 Wide (SC0874)**, com o cabo de 15 pinos do Pi 4. Evitar a versão NoIR.
- Mantém-se a decisão de julho: grava a bordo e analisa-se em terra. Não entra no controlo do barco.
- Deve correr num processo próprio, para uma falha da câmara não tocar no `main.py`.
- Para detetar objetos em tempo real, a peça certa seria a Raspberry Pi AI Camera (85 a 90 €).

### Janela

A travessa T1 tapa os primeiros 36 mm da face de vante (madeira R7) e fica a 7 mm da caixa. Por isso a janela é baixa (60 × 40 mm) e fica toda acima da travessa, com a lente a 57 mm do fundo da caixa.

De fora para dentro: 4 parafusos M3 × 20 com anilha vedante, aro impresso, acrílico de 3 mm, junta de 1,5 mm, parede da caixa, suporte impresso com a câmara e porcas. A câmara prende com 4 M2 × 6 em ranhuras, com 2 mm de ajuste para cima e para baixo.

Verificado no modelo, por traçado de raios:

| Câmara | Tapado pelo aro | Tapado pelo barco |
| --- | --- | --- |
| Wide (102° × 67°) | 0 % | cerca de 21 %, só na parte de baixo da imagem |
| Normal (66° × 41°) | 0 % | praticamente nada |

Nenhuma peça nova choca com o barco v8 (madeira R7) nem com a eletrónica nas posições do v6.4. O aro passa só 1 mm acima da T1.

### OPEN-021 · Altura da tampa

A janela precisa de pelo menos **80 mm entre o fundo da caixa e a junta da tampa**. Esta medida não está em nenhum documento. Medir antes de furar. Com 82 mm ou mais, subir a janela 2 mm e recuperar a folga sobre a T1.

### Passagem dos cabos (madeira R7)

Os dois fios de comando de cada relé seguem com os outros fios finos: caixa → abertura de 90 × 24 na travessa do meio → casco. A potência continua dentro de cada casco. Na caixa, o furo de saída deve ficar do meio para bombordo, porque os fusíveis e o ADS1015 tapam o lado de estibordo.

## 7. Energia

A autonomia da eletrónica é hoje de 2,7 h a 7,2 W. A câmara a gravar deve somar 1 a 2 W (estimativa, por medir), o que dá **2,1 a 2,4 h**. O gatilho de regresso deve ser ajustado com o consumo real.

## 8. O que ainda falta no software

Nada disto existe ainda:

- firmware das duas placas de rádio e página do telemóvel;
- entrada de coordenadas no `main.py` a partir da placa de rádio;
- **rumo real no `main.py`.** Enquanto for simulado, o `nav_guard` recusa mandar propulsão, e o barco não vai a lado nenhum sozinho;
- gravação da câmara.

O Pi passa a ter duas placas ESP32 por USB. Confirmar que o `by-id` as distingue logo que cheguem; se não, usar `by-path`.

## 9. Ensaios antes da água

| ID | Ensaio | Passa se |
| --- | --- | --- |
| TEST-012 | Relé em bancada, sem ESC: ligar e desligar pela placa | Abre sempre que o sinal desaparece |
| TEST-013 | Desligar a placa de terra com os relés fechados | Os dois abrem em 3 s ou menos |
| TEST-014 | Encravar de propósito o firmware da placa de rádio | O watchdog reinicia-a e os relés abrem |
| TEST-015 | Repor a ligação depois do corte | Os relés **não** fecham sozinhos |
| TEST-016 | Tensão a jusante do relé aberto | 0 V nos dois cascos |
| TEST-017 | Caixa vazia, com janela e SMA montados e papel lá dentro, 10 min de chuveiro ou mangueira de todos os lados | Papel seco. IP66 cobre jatos de água, não submersão: não mergulhar |

Continuam primeiro na fila OPEN-019 (watchdog do ESP32 dos motores) e o ensaio dos ESCs. O corte à distância continua obrigatório antes de qualquer ensaio sem corda.
