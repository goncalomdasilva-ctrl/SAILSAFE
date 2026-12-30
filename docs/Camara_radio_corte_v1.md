# SAILSAFE · Câmara, rádio LoRa e corte à distância

Versão 1.3 · 29 de dezembro de 2026 · Com assistência de IA. **As placas de rádio têm programa e foram ensaiadas na mesa, sem relés** (secção 9). O resto continua por montar.

Desenho 3D em `hardware/mechanical/eletronica_v1/` e na página `hardware/mechanical/madeira_corte_4mm/05_Barco_em_3D.html`. Compras em `docs/Lista_compras_2026-12-25.md`. O que fazer a seguir em `docs/Tarefas_2026-12-26.md`.

## 1. O que ficou decidido e o que falta confirmar

| Tema | Estado |
| --- | --- |
| Sem comando RC. O barco recebe coordenadas ou direções de uma página no telemóvel | Decidido por Gonçalo, 25-12 |
| Rádio LoRa de 868 MHz | Consequência da decisão anterior. Fecha OPEN-011 |
| Um relé por casco para cortar os motores, no mínimo 40 A | Decidido. Escolhido um de 80 A (secção 3) |
| Bateria de 2200 e o seu fusível em linha ficam dentro da caixa IP66 | Decidido por Gonçalo, 25-12 |
| Bocais dos jatos fixos, sem servos; manobra só diferencial | Decidido por Gonçalo, 25-12 |
| Câmara dentro da caixa IP66, com janela | Decidido. Caixa medida a 26-12, OPEN-021 fechada: lente a 50 mm do fundo (secção 6) |
| Corte à distância feito por firmware do projeto, numa placa separada | **Aceite pelo Gonçalo a 26-12-2026.** Altera a regra de OPEN-008 (secção 4, OPEN-020) |
| Arrumação da caixa, peças impressas, painel do motor e base da chave de corte | Pedido pelo Gonçalo a 26-12 e refeito à medida da caixa real (secção 11). As ligações elétricas não mudaram |
| Cintas que seguram a caixa ao barco | **Proposta** de 26-12 (secção 11) |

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
- **O módulo é feito por nós** (26-12): PC817, IRFZ44N, 1N4007 e três resistências por casco, segundo
  `hardware/mechanical/eletronica_v1/Interruptor_do_rele.png`. Onde este documento diz "módulo MOSFET", é esta placa.
  O 3D ainda mostra o módulo LR7843, de 30 × 18 mm. Falta conferir o espaço quando a placa estiver feita.
- Ensaio em bancada, antes de ligar ao barco: só o relé, sem ESC. Com 3,3 V no fio 3 o relé fecha; sem fio, ou com
  0 V, tem de abrir. Medir entre G e S: perto de 11 V ligado e 0 V desligado.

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

### Voltar para trás sem sinal (pedido do Gonçalo, 27-12) · OPEN-022

Choca com a primeira linha da tabela: com os relés abertos ao fim de 3 s, o barco fica parado e não pode voltar.
Proposta, em dois modos:

| Modo | Sem rádio durante 3 s | Quando os relés abrem na mesma |
| --- | --- | --- |
| **Ensaio** (o de origem, a cada arranque) | Relés abertos | Sempre |
| **Regresso** (escolhido em terra antes de sair) | O Pi volta pelo caminho percorrido, devagar | Fim do tempo máximo, GPS ou rumo inválidos, distância a casa a aumentar, Pi calado, ou ordem de corte assim que o rádio volte |

- O limite de tempo é contado pela placa de rádio, e não pelo Pi que está a conduzir.
- Em regresso e sem rádio **não há corte à distância**: só em água fechada, sem pessoas nem outros barcos.
- O modo Regresso só se programa depois de OPEN-019, do rumo real e do caminho gravado, com o modo Ensaio provado na água.

**Alternativa que respeita a regra original:** um conjunto RC barato usado só para o corte, com o LoRa para as coordenadas. Custa mais e acrescenta um aparelho na mão.

## 5. Rádio

- **Frequência:** 869,4–869,65 MHz, que permite 10 % de tempo de emissão e 500 mW ERP. Em 868,0–868,6 MHz o limite é 1 %.
- **Batimento de terra:** uma mensagem de 14 bytes, SF7 e 125 kHz, ocupa 46 ms. Sai uma por segundo com os motores cortados (4,6 %) e uma a cada 0,6 s com eles ligados (7,7 %). Cabe na primeira faixa e **não cabe** na segunda.
- **Porquê 0,6 s:** com uma por segundo, duas perdidas de seguida passavam os 2,8 s e cortavam. Em simulação, com 15 % de perdas, eram 82 cortes por hora sem ninguém mandar; agora são 7, e com 5 % de perdas passaram de 9 a zero. O tempo de corte não mudou.
- **Conteúdo:** identificador, número de sequência, seguir ou cortar, comando pendente e código de autenticação. O LoRa simples não é cifrado e qualquer pessoa pode emitir.
- **Do barco para terra**, 39 bytes: posição, estado, tensões e ponto da rota. Responde a cada batimento com os motores cortados (8,2 %) e a um em cada dois com eles ligados (6,8 %); se uma resposta falhar, a terra pede logo outra. O barco nunca toma a iniciativa, para não falar por cima de uma ordem de corte. Só se anuncia quando não ouve ninguém, já com os relés abertos.
- **Antena:** passagem SMA na face de trás da caixa, ao centro, a 52 mm do fundo (furo de 6,5 mm), com a antena na vertical. Fica a cerca de 13 cm do GPS. Nunca ligar a placa sem antena.
- O GPS fica por dentro da tampa, com a antena numa mesa impressa, a cerca de 1 cm dela. A secção 18.2 da arquitetura põe a antena por fora. Com tampa de plástico não é preciso furar; confirmar com `gps_bench`, tampa aberta e fechada.
- O BNO055 deve ser calibrado depois de montar rádio, antena e relés.

## 6. Câmara

- **Raspberry Pi Camera Module 3 Wide (SC0874)**, com o cabo de 15 pinos do Pi 4. Evitar a versão NoIR.
- Mantém-se a decisão de julho: grava a bordo e analisa-se em terra. Não entra no controlo do barco.
- Deve correr num processo próprio, para uma falha da câmara não tocar no `main.py`.
- Para detetar objetos em tempo real, a peça certa seria a Raspberry Pi AI Camera (85 a 90 €).

### Janela

A travessa T1 tapa os primeiros 36 mm da face da frente e a aba da caixa começa aos 65 mm. A janela tem de caber entre as duas: aro de 64 × 32,5 mm, abertura de 36 × 19 mm e lente a 50 mm do fundo da caixa. A parede leva só um furo de 20 mm para a lente e 4 de 3,2 mm para os parafusos.

De fora para dentro: 4 parafusos M3 × 20 com anilha vedante, aro impresso, acrílico de 3 mm, junta de 1,5 mm, parede da caixa, suporte impresso e porcas M3 metidas no suporte. A câmara prende ao suporte com 4 parafusos M2 × 8 de cabeça de embeber e porcas.

O suporte conta com uma parede de 4 mm, para a lente ficar a 1 mm do acrílico. Se a parede for mais fina, meter anilhas M3 entre ela e o suporte até dar 4 mm.

Verificado no modelo com a caixa real, por traçado de raios:

| Câmara | Tapado pelo aro | Tapado pelo barco |
| --- | --- | --- |
| Wide (102° × 67°) | 0 % | cerca de 37 %, só na parte de baixo da imagem |
| Normal (66° × 41°) | 0 % | cerca de 27 %, só na parte de baixo da imagem |

É mais do que na versão anterior (21 %), porque a aba da caixa obrigou a baixar a lente 7 mm. Quem tapa é a travessa da frente. A primeira água que se vê fica a cerca de 40 cm à frente da proa, e o horizonte fica livre.

### OPEN-021 · Medidas da caixa (fechada a 26-12-2026)

| Medida | Valor usado |
| --- | --- |
| Base, por fora | 189 × 139 mm |
| Aba, por fora | 200 × 156 mm; começa a 65 mm do fundo |
| Altura com a tampa | 100 mm |
| Paredes | 4 mm; abrem para cima (3,4° à frente e atrás, 4,3° dos lados) |
| Pinos do fundo | 8 mm de altura; 12 têm furo para parafuso |
| Fechos e dobradiças | Fechos do lado direito do barco, dobradiças do lado esquerdo |

Vêm de fotografias com régua e de medidas do Gonçalo. O erro esperado é de 2 a 3 mm no total. O tabuleiro tem 4 a 5 mm de folga para cada lado e os furos que o prendem são rasgos. As medidas estão num só ficheiro, `tools/caixa_ip66.py`, que o modelo 3D e o gabarito leem.

## 7. Energia

A autonomia da eletrónica é hoje de 2,7 h a 7,2 W. A câmara a gravar deve somar 1 a 2 W (estimativa, por medir), o que dá **2,1 a 2,4 h**. O gatilho de regresso deve ser ajustado com o consumo real.

## 8. O que ainda falta no software

O programa das duas placas e a página do telemóvel já existem, em `software/radio`, e o `main.py --radio` diz à placa em que estado está e obedece ao corte (ensaiado no Raspberry Pi a 30-12, sem relés nem motores). Falta:

- gravar nas duas placas a versão com o mapa, a rota e as ordens (30-12), que já passou num PC com a cadeia inteira;
- **rumo real no `main.py`.** Enquanto for simulado, o `nav_guard` recusa mandar propulsão, e o barco não vai a lado nenhum sozinho;
- gravação da câmara.

O Pi tem duas placas por USB e o `by-id` distingue-as (confirmado a 30-12): a de rádio tem `595D003916` no nome, a dos motores não tem número.

## 9. Ensaios antes da água

| ID | Ensaio | Passa se |
| --- | --- | --- |
| TEST-012 | Relé em bancada, sem ESC: ligar e desligar pela placa | Abre sempre que o sinal desaparece |
| TEST-013 | Desligar a placa de terra com os relés fechados | Os dois abrem em 3 s ou menos. **Placas: passou a 29-12, 1,9 a 2,7 s em 5 vezes.** Falta com relés |
| TEST-014 | Encravar de propósito o firmware da placa de rádio | O watchdog reinicia-a e os relés abrem. **Placas: passou a 29-12, 2,0 s.** Falta com relés |
| TEST-015 | Repor a ligação depois do corte | Os relés **não** fecham sozinhos. **Placas: passou a 29-12, 5 vezes.** Falta com relés |
| TEST-016 | Tensão a jusante do relé aberto | 0 V nos dois cascos |
| TEST-017 | Caixa vazia, com janela e SMA montados e papel lá dentro, 10 min de chuveiro ou mangueira de todos os lados | Papel seco. IP66 cobre jatos de água, não submersão: não mergulhar |

Continuam primeiro na fila OPEN-019 (watchdog do ESP32 dos motores) e o ensaio dos ESCs. O corte à distância continua obrigatório antes de qualquer ensaio sem corda.

## 10. Cabos, bucins e GND comum

### Saída da caixa

- **Na madeira, 2 furos de Ø14 na TR4** (lista R9), a 33 mm um do outro e a 28 mm da borda de baixo da peça. Por eles só passa o cabo, de 4,5 mm: a folga serve para acertar com a caixa.
- **Na caixa, 2 furos de Ø12,7 para os bucins PG7 que já há**, na face de trás, a 16,5 mm para cada lado do meio e a 24 mm do fundo da caixa, por fora. Ver a folha 2 do gabarito.
- **Primeiro a madeira, depois a caixa.** Põe-se a caixa no lugar e marca-se com um lápis através dos 2 furos da TR4. Se o lápis e o gabarito não baterem certo, vale o lápis.
- PG7: broca escalonada até 12 mm e depois lima redonda, até o bucim entrar.
- **Montam-se ao contrário:** corpo e aperto por dentro, anel entre o corpo e a parede, e só a contraporca por fora. Entre a caixa e a travessa há 13 mm.
- A rosca tem de atravessar o anel e a parede de 4 mm e ainda agarrar a contraporca. Ver isso no bucim antes de furar.
- Cada bucim leva o cabo de um casco. Deixou de haver bucim de reserva: se um dia for preciso outro cabo, há espaço na face de trás, acima da travessa.
- No fim, vedar os cabos na madeira com silicone, para a água do convés não entrar na travessa, que é oca.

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

## 11. Arrumação

Refeita a 26-12 à medida da caixa real e das fotografias, para os fios ficarem curtos, com as duas pontas à vista e desmontáveis. **Nada foi impresso nem montado.** O programa `tools/confere_eletronica.py` confirma que cada fio toca numa peça em cada ponta, que nenhum atravessa outro, a madeira ou a espuma, e que nenhuma curva é apertada de mais: 114 fios, 79 componentes, 0 erros.

| Conjunto | O que leva | Porquê |
| --- | --- | --- |
| Tabuleiro impresso | Tudo o que vai na caixa, menos janela, antena, interruptor e bucins. Aparafusa em 6 dos pinos do fundo | Monta-se e ensaia-se fora da caixa, e o fundo não se fura |
| Ponte dos sensores, impressa | Placa de rádio, GPS e BNO055, por cima do Raspberry Pi | A bússola fica longe dos fios de potência, e o GPS perto da tampa |
| Placa de ligações, 90 × 70 | ESP32 em suportes, bornes dos dois cascos, ADS1015, resistências, fichas da rádio e dos sensores | Um só sítio para soldar e medir |
| Painel do motor, 150 × 80 × 4, um por casco | Módulo, relé, ESC, díodo e resistência de 10 kΩ | Sai inteiro pela escotilha |
| Base impressa da chave de corte, uma por casco | A tomada XT90-S | Tapa o rasgo do convés, e a força de puxar vai para a madeira |

### Peças para imprimir

PETG, camadas de 0,2 mm, 4 paredes, 40 % de enchimento, sem suportes. Os ficheiros já estão na posição de imprimir, em `hardware/mechanical/eletronica_v1/imprimir/`.

| Ficheiro | Qtd | Tamanho (mm) | Peso |
| --- | --- | --- | --- |
| `tabuleiro.stl` | 1 | 174 × 122 × 28 | 55 g |
| `ponte_dos_sensores.stl` | 1 | 79 × 62 × 9 | 11 g |
| `suporte_antena_gps.stl` | 1 | 38 × 29 × 12 | 3 g |
| `janela_aro_exterior.stl` | 1 | 64 × 32,5 × 4 | 5 g |
| `janela_suporte_camara.stl` | 1 | 64 × 32,5 × 3,8 | 6 g |
| `chave_corte_base.stl` | 2 | 26 × 44 × 10 | 4 g cada |

São cerca de 90 g ao todo. O aro e o suporte de versões anteriores já não servem.

- O Raspberry Pi aperta-se ao tabuleiro com 4 espaçadores de latão M2,5 × 20, macho-fêmea. A ponte aparafusa por cima deles. **Latão e não ferro**, porque o ferro baralha a bússola.
- O Pi recebe os 5 V pelos pinos 4 (com ponte para o 2) e 6 (GND), a partir dos dois WAGO com o condensador. **Nunca ligar o USB-C do Pi ao mesmo tempo.**
- No casco de bombordo, o ESC monta-se com a etiqueta virada para a placa, para o positivo ficar também em cima. No módulo MOSFET contam os nomes dos terminais, e não o sítio onde estão.

### O que segura a caixa (proposta)

- Duas cintas de 20 mm com fivela passam por cima da tampa, a 60 mm para cada lado do meio. Não deixam a caixa levantar nem a tampa abrir.
- As pontas aparafusam ao cimo das travessas T1 e T2, com os 4 parafusos compridos e as anilhas que vieram com a caixa. Antes de fechar a T2, colar por dentro 2 peças C1 onde esses parafusos entram.
- Para os lados, encosta a 4 batentes de 2 peças C1 cada, com cerca de 5 mm de neopreno.
- As 4 patilhas cinzentas que vieram no saco devem ser os pés da caixa para a aparafusar a uma parede. Não são precisas.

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

Face de trás da caixa, 36 mm para estibordo do centro e 50 mm acima do fundo, por fora, com um furo de 12,2 mm. Fica por cima da travessa, à mão com a caixa fechada, e já está no gabarito. Se o interruptor comprado pedir outro furo, vale o dele.

### Tubos de água

O percurso é o da bancada: jato → ESC → camisa do motor → fora. Ainda não se viu água a sair no fim. O cotovelo de entrada da camisa vem virado para trás e, pela fotografia, acaba a cerca de 1,6 mm da P5: o tubo não cabe. No modelo está rodado para cima.
