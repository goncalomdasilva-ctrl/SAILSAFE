# SAILSAFE · Câmara, rádio LoRa e corte à distância

Versão 1.1 · 26 de dezembro de 2026 · Trabalho de secretária, com assistência de IA. **Nada disto está comprado, montado ou ensaiado.**

Desenho 3D em `hardware/mechanical/eletronica_v1/` e na página `hardware/mechanical/madeira_corte_4mm/05_Barco_em_3D.html`. Compras em `docs/Lista_compras_2026-12-25.md`. O que fazer a seguir em `docs/Tarefas_2026-12-26.md`.

## 1. O que ficou decidido e o que falta confirmar

| Tema | Estado |
| --- | --- |
| Sem comando RC. O barco recebe coordenadas ou direções de uma página no telemóvel | Decidido por Gonçalo, 25-12 |
| Rádio LoRa de 868 MHz | Consequência da decisão anterior. Fecha OPEN-011 |
| Um relé por casco para cortar os motores, no mínimo 40 A | Decidido. Escolhido um de 80 A (secção 3) |
| Bateria de 2200 e o seu fusível em linha ficam dentro da caixa IP66 | Decidido por Gonçalo, 25-12 |
| Bocais dos jatos fixos, sem servos; manobra só diferencial | Decidido por Gonçalo, 25-12 |
| Câmara dentro da caixa IP66, com janela | Decidido. Posição dependente da altura da tampa (OPEN-021) |
| Corte à distância feito por firmware do projeto, numa placa separada | **Aceite pelo Gonçalo a 26-12-2026.** Altera a regra de OPEN-008 (secção 4, OPEN-020) |
| Arrumação da caixa, painel do motor e base da chave de corte | **Proposta** de 26-12, desenhada no 3D (secção 11). As ligações elétricas não mudaram |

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

## 10. Cabos, bucins e GND comum

### Saída da caixa

- **Na madeira, 3 furos de Ø20 na TR4** (lista R8, decisão de Gonçalo, 25-12), em vez da abertura de 90 × 24 da R7. Por eles só passa o cabo, de 4,5 mm, por isso há cerca de 7 mm de folga para cada lado.
- **Na caixa, 3 furos de Ø15,5 para bucins PG9**, na face de trás, com os centros a 30 mm uns dos outros e a 16 mm do fundo da caixa, por fora. Ver a folha 2 do gabarito. Confirmar o diâmetro no bucim.
- **Furar a caixa primeiro e confirmar a altura na madeira antes de mandar cortar.** As duas furações têm de ficar à mesma altura.
- Os dos lados levam um cabo para cada casco. **O do meio é reserva** e fica tapado.
- **Montam-se ao contrário:** corpo e aperto por dentro, O-ring entre o corpo e a parede, e só a porca por fora. Entre a caixa e a travessa há 6,5 mm.
- O bucim escolhido tem 6,5 mm de rosca. Chega para uma parede até 3 mm; com mais, usar um de rosca comprida.
- O ADS1015 fica na placa de ligações, à frente do bucim da direita, para o corpo do bucim caber.

### Um cabo de 6 fios para cada casco

É **um cabo já feito**, vendido ao metro: 6 fios finos, cada um de sua cor, dentro de uma manga redonda. Não se entrançam fios soltos: o bucim só veda à volta de uma manga redonda, e entre fios soltos passa água.

| Fio | Cor no desenho | Na caixa | No casco |
| --- | --- | --- | --- |
| 1 | Amarelo | ESP32, GPIO18 (esquerdo) ou GPIO19 (direito) | Sinal da ficha do ESC |
| 2 | Preto | GND da eletrónica | Fio preto da ficha do ESC |
| 3 | Azul | Placa LoRa, saída de corte | Entrada de sinal do módulo MOSFET |
| 4 | Branco | GND da eletrónica | GND do lado do sinal do módulo MOSFET |
| 5 | Vermelho | ADS1015, A0 (esquerdo) ou A1 (direito), com 2 kΩ para o GND | 10 kΩ ligados ao positivo, depois do relé |
| 6 | Verde | Reserva, ponta isolada | Reserva, ponta isolada |

As cores do cabo comprado podem ser outras. O que conta é usar a mesma cor nas duas pontas e escrever aqui qual é qual.

Montagem, por cada cabo:

1. Cortar cerca de 1 m, para sobrar folga dentro da caixa e do casco.
2. Passar o cabo inteiro, ainda com a manga, pelo casco, pela travessa, pelo furo da TR4 e pelo bucim.
3. Tirar a manga só nas pontas: cerca de 10 cm dentro da caixa e 15 cm no casco. A manga tem de passar o bucim por inteiro.
4. Descarnar cada fio e ligá-lo segundo a tabela.
5. Medir com o multímetro, fio a fio, antes de ligar as baterias.
6. Apertar o bucim só no fim.

- A resistência de 10 kΩ fica **no casco**, junto ao ponto de medida. Assim o fio fino nunca leva a bateria direta.
- A tensão da bateria de 2200 mede-se dentro da caixa, com outro par de 10 kΩ e 2 kΩ, em A2. Não sai nenhum cabo.
- **Não é precisa ficha de 6 pinos.** No casco, os fios 1 e 2 vão à ficha que o ESC já traz (com 2 pinos macho), o 3 e o 4 aos bornes do módulo e o 5 solda-se à resistência. Para tirar a caixa, desligam-se estes pontos e puxa-se o cabo.

### Bocais dos jatos: fixos

Sem servos, por agora (Gonçalo, 25-12): a manobra é só diferencial. Os bocais prendem-se a direito, os dois iguais, porque um desvio faz o barco puxar sempre para o mesmo lado. O esquema elétrico ainda mostra as saídas SRV_E e SRV_D.

### GND comum

Não é preciso um cabo à parte. O fio preto da ficha do ESC é a única ligação entre o negativo de cada casco e o GND da eletrónica (regra de 19-07, mantida).

1. Com tudo desligado, confirmar com o multímetro que o fio preto da ficha tem continuidade com o fio preto grosso do ESC. Se não tiver, o ESC é isolado e esta secção não serve.
2. Ligar o fio 2 dos dois cascos ao GND da eletrónica.
3. Isolar o fio vermelho da ficha dos dois ESCs (saída de 5 V).
4. Nunca juntar os positivos das baterias, nem ligar o GND do sinal ao GND da saída no módulo MOSFET.

### Dentro do casco

O bloco de cada casco mede 592 × 108 × 138 mm. Os cortes fazem-se por cima, à mão, **antes de colar o convés**. As medidas partem da frente do bloco e da face virada para o meio do barco; o outro casco é igual, visto ao espelho. No 3D, o botão **Espuma** mostra cada corte.

| Corte | Da frente | Da face de dentro | Fundo |
| --- | --- | --- | --- |
| Bateria do motor | 54,5 a 227,5 mm | 25 a 95 mm | 66 mm |
| Relé e ESC | 415 mm até ao fim | 26,5 a 81,5 mm | 122 mm |
| Motor e camisa | últimos 44 mm | 29 a 79 mm | até ao fundo do bloco |
| Canal do cabo de 6 fios | 273 a 415 mm | 11 a 37 mm | 24 mm |
| Canal da bateria ao motor | 227,5 a 415 mm | 66 a 82 mm | 30 mm |
| Folga por baixo da chave de corte | 308 a 366 mm | 66 a 97 mm | 32 mm |
| Encaixe da L1 | 230 a 400 mm | 38 a 66 mm | 8 mm |
| Encaixe da L2 | primeiros 45 mm | 38 a 66 mm | 8 mm |

A folga da chave e o corte do motor são novos (26-12): sem eles, a tomada XT90-S e a camisa do motor batiam na espuma. Entre os canais e a L1 sobra 1 mm ou nada; se essa parede se desfizer, não faz mal.

Vedar a abertura da P8 à volta dos cabos, para a água da zona do motor não entrar no alojamento da bateria.

### O que falta medir na caixa

1. Do fundo, por fora, até à junta da tampa (OPEN-021).
2. Espessura da parede.
3. Comprimento, largura e altura por fora, em baixo e em cima, porque muitas caixas são inclinadas.
4. Largura e comprimento úteis por dentro, entre os pilares dos cantos.
5. Onde estão fechos, charneiras e nervuras nas faces da frente, de trás e da direita.

## 11. Arrumação proposta

Proposta de 26-12, feita no modelo 3D para os fios ficarem curtos, com as duas pontas à vista e desmontáveis. **Nada foi montado.** O programa `tools/confere_eletronica.py` confirma que cada fio toca numa peça em cada ponta, que nenhum atravessa outro, a madeira ou a espuma, e que nenhuma curva é apertada de mais: 113 fios, 72 componentes, 0 erros. As medidas dos componentes são de anúncio ou de catálogo; confirmar com os reais.

| Conjunto | O que leva | Porquê |
| --- | --- | --- |
| Tabuleiro, chapa de 3 mm, 171 × 146 | Tudo o que vai na caixa, menos janela, antena, interruptor e bucins | Monta-se e ensaia-se fora da caixa, e o fundo não se fura |
| Placa de ligações, 90 × 70 | ESP32 em suportes, bornes dos dois cascos, ADS1015, resistências, fichas da rádio e dos sensores | Um só sítio para soldar e medir |
| Painel do motor, 150 × 80 × 4, um por casco | Módulo, relé, ESC, díodo e resistência de 10 kΩ | Sai inteiro pela escotilha |
| Base impressa da chave de corte, uma por casco | A tomada XT90-S | Tapa o rasgo do convés, e a força de puxar vai para a madeira |

### Placa de ligações

| Ponto | Vai a |
| --- | --- |
| Borne 1 | GPIO18 (bombordo) ou GPIO19 (estibordo) |
| Bornes 2 e 4 | GND |
| Borne 3 | Ficha da placa de rádio, corte desse casco |
| Borne 5 | A0 (bombordo) ou A1 (estibordo), com 2 kΩ e 1 µF para o GND |
| Borne 6 | Livre |
| Fio que vem do interruptor | 10 kΩ e depois A2, com 2 kΩ e 1 µF para o GND |
| Ficha dos sensores | Pinos 1 (3,3 V), 3 (dados), 5 (relógio) e 9 (GND) do Raspberry Pi, para o ADS1015 e o BNO055 |

A numeração dos bornes é a do cabo de 6 fios (secção 10). A lista completa, com cores, secções e comprimentos, está em `hardware/mechanical/eletronica_v1/Lista_de_fios.csv`.

### Interruptor da eletrónica

Lugar proposto: face de trás da caixa, 34 mm para estibordo do centro e 65 mm acima do fundo, por fora, com um furo de 12,2 mm. Fica por cima da travessa, à mão com a caixa fechada. **Ainda não está no gabarito de furação**: juntar depois de medir a caixa e de escolher o interruptor.

### Tubos de água

O percurso desenhado é jato → ESC → camisa do motor → fora, e está por confirmar em bancada. O cotovelo de entrada da camisa vem virado para trás e, pela fotografia, acaba a cerca de 1,6 mm da P5: o tubo não cabe. No modelo está rodado para cima.
